#!/usr/bin/env python3
"""Yayin paketindeki eski injuries.json (13 Kasim ESPN listesi) bos listeyle degistirilir.

Sebep: app.js injOf, canli (NBA resmi / ESPN) listede olmayan oyuncu icin bu statik dosyaya duser.
Eski dosyadaki OUT kayitlari (ornek: Marcus Smart ceza notu) sonradan duzelse de silinmiyordu.
Dosya adi ve sekli ayni kalir (date, source, list); sadece list bos olur.
"""
import json
import sys
from pathlib import Path


def temizle(path):
    path = Path(path)
    if not path.exists():
        print('INJURIES: dosya yok, atlandi')
        return 0
    old = json.loads(path.read_text(encoding='utf-8-sig'))
    n = len(old.get('list', {})) if isinstance(old, dict) else 0
    new = {'date': '', 'source': 'canli NBA resmi rapor / ESPN (statik liste kullanilmiyor)', 'list': {}}
    path.write_text(json.dumps(new, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('INJURIES: eski statik liste temizlendi (%d kayit)' % n)
    return n


if __name__ == '__main__':
    temizle(sys.argv[1] if len(sys.argv) > 1 else 'public/injuries.json')
