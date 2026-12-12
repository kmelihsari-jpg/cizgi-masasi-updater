import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import eski_safari_kur as k

with tempfile.TemporaryDirectory() as d:
    site = Path(d)
    (site / 'ekler.js').write_text("var lines=" + k.OLD + ".filter(Boolean);\n", encoding='utf-8')
    (site / 'index.html').write_text('<head></head><body><script src="ekler.js?v=1"></script>'
                                     '<script src="gorunum-ana.js?v=2"></script></body>', encoding='utf-8')
    assert k.apply(site) == []
    once = (site / 'index.html').read_text(encoding='utf-8'), (site / 'ekler.js').read_text(encoding='utf-8')
    assert k.apply(site) == []
    assert once == ((site / 'index.html').read_text(encoding='utf-8'), (site / 'ekler.js').read_text(encoding='utf-8'))
    assert k.NEW in once[1] and k.OLD not in once[1]
    assert once[0].index('cm-eski-safari') < once[0].index('ekler.js?v=' + k.VERSION)
    assert once[0].count('id="cm-eski-safari"') == 1
    assert 'gorunum-ana.js?v=' + k.VERSION in once[0]

for name in ('gorunum-ana.js', 'barem-gecmisi.js', 'canli-sakatlik.js'):
    assert '(?<' not in (ROOT / 'site-patches' / name).read_text(encoding='utf-8'), name
assert '\n  load();\n' not in (ROOT / 'site-patches/barem-gecmisi.js').read_text(encoding='utf-8')
wf = (ROOT / '.github/workflows/cizgi-masasi-otomatik-pages.yml').read_text(encoding='utf-8')
assert wf.count('scripts/eski_safari_kur.py') == 1
assert 'Push-Main' in (ROOT / 'scripts/tracking_1930_aktar.ps1').read_text(encoding='utf-8')
print('ESKI SAFARI + ARSIV + PUSH TESTI GECTI')
