#!/usr/bin/env python3
"""Takim sekmesi ilk 5: takimin SON macindaki gercek ilk 5 + o macin NBA pozisyon etiketleri.

Eski mantik: sezon boyu en cok baslayan 5 oyuncu + np (G/F/C) tabanli slot tablosu.
Yeni mantik: takimin en son oynadigi macta start=1 olan tam 5 oyuncu varsa onlari al;
CM_POSG (positions.json) o gunun etiketlerini 5 farkli gecerli pozisyonla veriyorsa onlari kullan.
Aksi halde eski mantik aynen calisir. Yalnizca YAYINLANAN gorunum-diger.js degistirilir;
idempotenttir, beklenen kod bulunamazsa hata verir (yayin durur).
"""
from pathlib import Path
import argparse

MARKER = '/*CM_TAKIM_ILK5_V1*/'

A_OLD = 'const ELG={G:'
A_NEW = (
    'let lp=null;' + MARKER + '\n'
    '  {try{const ld=[...teamDS(t)].sort().at(-1);if(ld){'
    'const st5=roster.filter(r=>byP[r.p.id].some(x=>x.t===t&&x.ds===ld&&x.start));'
    'if(st5.length===5){starters=st5;'
    'const GD=typeof CM_POSG!==\'undefined\'&&CM_POSG&&CM_POSG.g&&CM_POSG.g[ld];'
    'if(GD){const m={},u=new Set();let ok=true;'
    'for(const r of st5){const q=GD[r.p.id];if(!q||!POSO.includes(q)||u.has(q)){ok=false;break}u.add(q);m[r.p.id]=q}'
    'if(ok)lp=m}}}}catch(e){console.error(e)}}\n'
    '  const ELG={G:'
)
B_OLD = 'if(starters.length===5){const cost='
B_NEW = 'if(!lp&&starters.length===5){const cost='
C_OLD = 'const tpos=r=>slotPos[r.p.id]||posOf(r.p.id);'
C_NEW = 'const tpos=r=>(lp&&lp[r.p.id])||slotPos[r.p.id]||posOf(r.p.id);'


def patch(src: str) -> str:
    if MARKER in src:
        return src
    s = src.find('function renderTeam')
    if s < 0:
        raise RuntimeError('renderTeam bulunamadi; site kodu degismis, yayin durduruldu')
    e = src.find('\nfunction renderSak', s)
    if e < 0:
        e = len(src)
    body = src[s:e]
    for old in (A_OLD, B_OLD, C_OLD):
        if body.count(old) != 1:
            raise RuntimeError('renderTeam beklenen bicimde degil (%s); yayin durduruldu' % old[:30])
    body = body.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW).replace(C_OLD, C_NEW)
    return src[:s] + body + src[e:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site', default='public')
    a = ap.parse_args()
    path = Path(a.site) / 'gorunum-diger.js'
    src = path.read_text(encoding='utf-8')
    out = patch(src)
    if out != src:
        path.write_text(out, encoding='utf-8')
        print('UYGULANDI: Takim ilk 5 son mac + NBA pozisyonu')
    else:
        print('ZATEN UYGULANMIS: Takim ilk 5 yamasi')


if __name__ == '__main__':
    main()
