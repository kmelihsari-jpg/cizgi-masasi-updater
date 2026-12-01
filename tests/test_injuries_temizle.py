import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from injuries_temizle import temizle


class InjuriesTemizle(unittest.TestCase):
    def test_liste_bosalir_sekil_korunur(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'injuries.json'
            p.write_text(json.dumps({'date': '13 Kasim 19:31', 'source': 'ESPN',
                                     'list': {'Marcus Smart': ['OUT', 'ceza', '']}}), encoding='utf-8')
            self.assertEqual(temizle(p), 1)
            j = json.loads(p.read_text(encoding='utf-8'))
            self.assertEqual(j['list'], {})
            self.assertEqual(set(j), {'date', 'source', 'list'})
            self.assertNotIn('Smart', p.read_text(encoding='utf-8'))

    def test_dosya_yoksa_hata_vermez(self):
        self.assertEqual(temizle(Path('/nonexistent/injuries.json')), 0)

    def test_workflow_adimi_siralamasi(self):
        wf = (ROOT / '.github/workflows/cizgi-masasi-otomatik-pages.yml').read_text(encoding='utf-8')
        self.assertIn('scripts/injuries_temizle.py', wf)
        self.assertLess(wf.index('Mevcut siteyi koruyarak yayin paketini hazirla'), wf.index('injuries_temizle.py'))
        self.assertLess(wf.index('injuries_temizle.py'), wf.index('Canli sakatlik butonlarini siteye uygula'))


if __name__ == '__main__':
    unittest.main()
