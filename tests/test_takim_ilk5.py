import sys, subprocess, tempfile, json, textwrap
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import takim_ilk5_patch as P

FIX = (ROOT / 'tests/fixtures/gorunum-diger-canli-20261203.js').read_text(encoding='utf-8')

def test_idempotent_and_failclosed():
    out = P.patch(FIX)
    assert P.MARKER in out and out != FIX
    assert P.patch(out) == out
    for bad in (FIX.replace('const ELG={G:', 'const ELX={G:')):
        try:
            P.patch(bad)
        except RuntimeError:
            continue
        raise AssertionError('uyusmazlikta hata vermeli')

def run_node(posg, rows):
    out = P.patch(FIX)
    s = out.find('let lp=null;'); e = out.find('const ELG=', s) + len('const ELG=')
    block = out[s:e - len('const ELG=')]
    code = textwrap.dedent('''
      const POSO=['PG','SG','SF','PF','C'];
      const t='SAS',P={},byP={};
      const rows=%s;let roster=[];
      for(const r of rows){P[r.id]={id:r.id};byP[r.id]=r.g;roster.push({p:P[r.id]})}
      const teamDS=()=>new Set(rows.flatMap(r=>r.g.map(x=>x.ds)));
      var CM_POSG=%s;
      let starters=[];
      %s
      console.log(JSON.stringify({n:starters.map(r=>r.p.id),lp}));
    ''') % (json.dumps(rows), json.dumps(posg), block)
    p = subprocess.run(['node', '-e', code], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout.strip().splitlines()[-1])

def mk(ids_started, extra=()):
    rows = []
    for i in list(ids_started) + list(extra):
        rows.append({'id': i, 'g': [{'t': 'SAS', 'ds': '2026-12-01', 'start': 1 if i in ids_started else 0}]})
    return rows

def test_lineup_used():
    r = run_node({'g': {'2026-12-01': {'1': 'PG', '2': 'SG', '3': 'SF', '4': 'PF', '5': 'C'}}}, mk([1, 2, 3, 4, 5], [9]))
    assert sorted(r['n']) == [1, 2, 3, 4, 5] and r['lp']['5'] == 'C'

def test_fallbacks():
    r = run_node(None, mk([1, 2, 3, 4, 5]))
    assert r['lp'] is None and len(r['n']) == 5
    r = run_node({'g': {'2026-12-01': {'1': 'PG', '2': 'PG', '3': 'SF', '4': 'PF', '5': 'C'}}}, mk([1, 2, 3, 4, 5]))
    assert r['lp'] is None
    r = run_node({'g': {}}, mk([1, 2, 3, 4], [9]))
    assert r['n'] == [] and r['lp'] is None

if __name__ == '__main__':
    for k, v in list(globals().items()):
        if k.startswith('test_'):
            v(); print('ok', k)
