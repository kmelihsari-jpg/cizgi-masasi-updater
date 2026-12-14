#!/usr/bin/env python3
"""Takas sonrasi oyuncu takimlarini seed/data.json 'players' listesinde gunceller (14 Aralik 2026).

Neden: update_nba_cdn.py yeni oyuncu eklerken takimi yazar ama var olan oyuncunun takimini
hic degistirmez. Takas edilen oyuncu sitede (P[id].team) eski takimda kaliyor, iddaa
eslesmesi (takim ev/deplasmanda olmali) de bu yuzden basarisiz oluyordu.

Kurallar (sirasiyla):
  1) Oyuncunun EN SON mac satirindaki takim esas alinir.
  2) seed/takim-duzeltme.json'daki elle kayit, oyuncunun o tarihten SONRA maci yoksa uygulanir
     (takas edildi ama yeni takiminda henuz oynamadi). Yeni takimda oynadiginda 1. kural gecerli.
  3) Takimi bos (null) oyuncu, son maci veri sonuna en fazla BOS_GUN gun uzaksa doldurulur
     (cok eskiden oynayip serbest kalanlar bos kalir).
Yalniz 'players' listesinin takim alani degisir; mac satirlari, id'ler, sira degismez.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

BOS_GUN = 14


def son_maclar(data):
    ci = {n: i for i, n in enumerate(data['cols'])}
    D, T = data['dates'], data['teams']
    son = {}
    for r in data['rows']:
        pid, di, ti = r[ci['pid']], r[ci['d']], r[ci['t']]
        if di is None or ti is None:
            continue
        tarih = D[di]
        takim = T[ti] if isinstance(ti, int) else ti
        if pid not in son or tarih >= son[pid][0]:
            son[pid] = (tarih, takim)
    return son


def guncelle(data, duzeltme=None):
    """data'yi yerinde degistirir; degisiklik listesi [(pid, ad, eski, yeni, neden)] dondurur."""
    takimlar = set(data['teams'])
    son = son_maclar(data)
    veri_sonu = max(data['dates']) if data['dates'] else None
    elle = (duzeltme or {}).get('oyuncular', {})
    degisen = []
    for p in data['players']:
        pid, ad, eski = p[0], p[1], p[2]
        yeni, neden = eski, ''
        mac = son.get(pid)
        if mac:
            tarih, takim = mac
            if eski is None:
                if veri_sonu and (dt.date.fromisoformat(veri_sonu) - dt.date.fromisoformat(tarih)).days <= BOS_GUN:
                    yeni, neden = takim, f'son mac {tarih}'
            elif takim != eski:
                yeni, neden = takim, f'son mac {tarih}'
        k = elle.get(str(pid))
        if k and k.get('t') in takimlar:
            if not mac or mac[0] <= k.get('tarih', ''):
                if k['t'] != yeni:
                    yeni, neden = k['t'], 'elle: ' + str(k.get('kaynak', ''))
        if yeni != eski:
            p[2] = yeni
            degisen.append((pid, ad, eski, yeni, neden))
    return degisen


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default='seed/data.json')
    ap.add_argument('--duzeltme', default='seed/takim-duzeltme.json')
    a = ap.parse_args(argv)
    yol = Path(a.data)
    data = json.loads(yol.read_text(encoding='utf-8'))
    dz = Path(a.duzeltme)
    duzeltme = json.loads(dz.read_text(encoding='utf-8')) if dz.is_file() else None
    degisen = guncelle(data, duzeltme)
    for pid, ad, eski, yeni, neden in degisen:
        print(f'takim_guncelle: {ad} ({pid}) {eski} -> {yeni} [{neden}]')
    if not degisen:
        print('takim_guncelle: degisiklik yok')
        return 0
    # update_nba_cdn.py / merge_tracking.py ile ayni bicim
    metin = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'
    tmp = yol.with_suffix('.tmp')
    tmp.write_text(metin, encoding='utf-8')
    os.replace(tmp, yol)
    print(f'takim_guncelle: {len(degisen)} oyuncu guncellendi')
    return 0


if __name__ == '__main__':
    sys.exit(main())
