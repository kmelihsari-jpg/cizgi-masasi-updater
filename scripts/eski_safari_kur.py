#!/usr/bin/env python3
"""Eski iPhone/Safari uyumu (yayin paketine uygulanir, tekrar calistirilabilir).

1) ekler.js: regex lookbehind (Safari < 16.4 dosyayi hic calistiramiyor) kaldirilir.
2) index.html: Array.prototype.at yoksa (Safari < 15.4) kucuk bir dolgu eklenir.
3) Degisen dosyalarin ?v= etiketi yenilenir.
Yayini durdurmaz; beklenmeyen durumda Actions uyarisi yazar.
"""
import argparse
import re
from pathlib import Path

VERSION = '20261213a'
OLD = r"body.split(/(?<=\.)\s+/)"
NEW = r"body.replace(/\.\s+/g,'.\u0001').split('\u0001')"
POLYFILL = ('<script id="cm-eski-safari">if(!Array.prototype.at){Object.defineProperty(Array.prototype,"at",'
            '{configurable:true,writable:true,value:function(i){i=Math.trunc(i)||0;if(i<0)i+=this.length;'
            'return i<0||i>=this.length?undefined:this[i]}})}</script>\n')
BUMP = ('ekler.js', 'gorunum-ana.js', 'barem-gecmisi.js')


def apply(site: Path):
    warnings = []
    ekler = site / 'ekler.js'
    code = ekler.read_bytes().decode('utf-8')
    if OLD in code:
        ekler.write_bytes(code.replace(OLD, NEW).encode('utf-8'))
    elif NEW not in code:
        warnings.append('ekler.js beklenen satiri icermiyor')

    index = site / 'index.html'
    html = index.read_bytes().decode('utf-8')
    if 'id="cm-eski-safari"' not in html:
        html, n = re.subn(r'(?=<script\b)', lambda m: POLYFILL, html, count=1)
        if not n:
            warnings.append('index.html icinde script etiketi yok')
    for name in BUMP:
        html = re.sub(r'(src="%s)(\?v=[^"]*)?"' % re.escape(name), lambda m: m.group(1) + '?v=' + VERSION + '"', html)
    index.write_bytes(html.encode('utf-8'))

    for js in sorted(site.glob('*.js')):
        text = js.read_text(encoding='utf-8', errors='replace')
        if '(?<=' in text or '(?<!' in text:
            warnings.append(js.name + ' icinde lookbehind var')
    return warnings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--site', default='public')
    for warning in apply(Path(parser.parse_args().site)):
        print('::warning::Eski Safari: ' + warning)
    print('Eski Safari yamasi tamam.')


if __name__ == '__main__':
    main()
