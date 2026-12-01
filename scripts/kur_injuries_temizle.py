#!/usr/bin/env python3
"""Yayin workflow'una injuries.json temizleme adimini ekler (tekrar calistirilabilir)."""
from pathlib import Path

WF = Path('.github/workflows/cizgi-masasi-otomatik-pages.yml')
HEDEF = '      - name: Canli sakatlik butonlarini siteye uygula\n'
ADIM = ('      - name: Eski statik sakatlik listesini temizle (canli NBA/ESPN esas)\n'
        '        run: python3 scripts/injuries_temizle.py public/injuries.json\n\n')

text = WF.read_text(encoding='utf-8')
if 'scripts/injuries_temizle.py' in text:
    print('Adim zaten var, degisiklik yok')
else:
    if text.count(HEDEF) != 1:
        raise SystemExit('Hedef adim bulunamadi veya birden fazla; workflow degistirilmedi')
    WF.write_text(text.replace(HEDEF, ADIM + HEDEF, 1), encoding='utf-8', newline='')
    print('Workflow adimi eklendi')
