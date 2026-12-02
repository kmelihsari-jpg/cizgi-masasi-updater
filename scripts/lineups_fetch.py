#!/usr/bin/env python3
"""NBA gunluk ilk 5 dosyasindan (00_daily_lineups_YYYYMMDD.json) resmi pozisyonlari seed/positions.json'a yazar.

Okuma Cloudflare Worker uzerinden yapilir (stats.nba.com GitHub IP'lerini engelleyebilir):
  <WORKER>/api/lineups?d=YYYYMMDD

Cikti seed/positions.json:
  {"updated": ISO, "g": {"2026-11-30": {"<pid>": "PF", ...}}, "p": {"<pid>": "PF"}, "n": {"<pid>": 7}}
  g: o gun ILK 5'te baslayan oyuncunun resmi pozisyonu. SADECE seed/data.json'da o gun start=1 olanlar
     yazilir (dosya mac oncesi "Expected" olabilir; gercekte baslayan veridedir).
  p: oyuncunun en sik ilk 5 pozisyonu (esitlikte en yeni). n: kac ilk 5 kaydi var.
Mevcut kayitlar silinmez/ezilmez (sadece-ekleme); hata durumunda cikis kodu 0 ve dosya degismez.
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

POS = {'PG', 'SG', 'SF', 'PF', 'C'}
DEFAULT_BASE = 'https://cizgi-masasi-api.k-melihsari.workers.dev/api/lineups'


def fetch_day(base, ymd, attempts=3, timeout=25):
    last = None
    for i in range(attempts):
        try:
            req = Request(base + '?d=' + ymd, headers={'Accept': 'application/json',
                                                      'User-Agent': 'cizgi-masasi-updater'})
            with urlopen(req, timeout=timeout) as r:
                d = json.load(r)
            if not isinstance(d, dict) or not isinstance(d.get('games'), list):
                raise ValueError('games listesi yok')
            return d
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1 + 2 * i)
    raise last


def starters_from_day(day):
    """{pid: pos} (dosyadaki tum listelenen ilk 5 oyunculari)."""
    out = {}
    for g in day.get('games', []):
        for side in ('homeTeam', 'awayTeam'):
            for p in (g.get(side) or {}).get('players', []):
                pos = str(p.get('position') or '').upper()
                pid = p.get('personId')
                if pid and pos in POS:
                    out[str(pid)] = pos
    return out


def started_in_data(data):
    """{(tarih, pid_str)} data.json'da start=1 olan satirlar."""
    ci = {n: i for i, n in enumerate(data['cols'])}
    s = set()
    for r in data['rows']:
        if r[ci['start']]:
            s.add((data['dates'][r[ci['d']]], str(r[ci['pid']])))
    return s


def mode_positions(g):
    cnt, last = {}, {}
    for date in sorted(g):
        for pid, pos in g[date].items():
            cnt.setdefault(pid, Counter())[pos] += 1
            last[pid] = pos
    p, n = {}, {}
    for pid, c in cnt.items():
        top = max(c.values())
        best = [k for k, v in c.items() if v == top]
        p[pid] = last[pid] if last[pid] in best else best[0]
        n[pid] = sum(c.values())
    return p, n


def build(data, old, getter, today_dates=None, log=print):
    """old: onceki positions.json (ya da None). getter(ymd)->gun dict. Yeni dict + rapor dondurur."""
    g = {d: dict(v) for d, v in (old or {}).get('g', {}).items()}
    started = started_in_data(data)
    report = {'fetched': 0, 'failed': [], 'added': 0, 'skipped_not_started': 0, 'conflicts': []}
    for date in sorted(set(data['dates'])):
        if date in g:
            continue
        ymd = date.replace('-', '')
        try:
            day = getter(ymd)
        except Exception as e:  # noqa: BLE001
            report['failed'].append(f'{date}: {str(e)[:80]}')
            continue
        report['fetched'] += 1
        listed = starters_from_day(day)
        got = {}
        for pid, pos in listed.items():
            if (date, pid) in started:
                got[pid] = pos
            else:
                report['skipped_not_started'] += 1
        if got:
            g[date] = got
            report['added'] += len(got)
    p, n = mode_positions(g)
    new = {'updated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'g': g, 'p': p, 'n': n}
    return new, report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default='seed/data.json')
    ap.add_argument('--out', default='seed/positions.json')
    ap.add_argument('--base', default=os.environ.get('LINEUPS_URL', DEFAULT_BASE))
    a = ap.parse_args(argv)
    data = json.loads(Path(a.data).read_text(encoding='utf-8'))
    out = Path(a.out)
    old = json.loads(out.read_text(encoding='utf-8')) if out.is_file() else None
    new, rep = build(data, old, lambda ymd: fetch_day(a.base, ymd))
    print(f"lineups_fetch: {rep['fetched']} gun cekildi, {rep['added']} ilk 5 kaydi eklendi, "
          f"{rep['skipped_not_started']} oyuncu data.json'da baslamadigi icin atlandi")
    for f in rep['failed']:
        print('::warning::lineups okunamadi ' + f)
    if old is not None and new['g'] == old.get('g'):
        print('lineups_fetch: degisiklik yok')
        return 0
    if not new['g']:
        print('::warning::lineups_fetch: hic kayit uretilemedi, dosya yazilmadi')
        return 0
    tmp = out.with_suffix('.tmp')
    tmp.write_text(json.dumps(new, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n', encoding='utf-8')
    os.replace(tmp, out)
    print(f"lineups_fetch: {out} yazildi ({len(new['g'])} gun, {len(new['p'])} oyuncu)")
    return 0


if __name__ == '__main__':
    sys.exit(main())
