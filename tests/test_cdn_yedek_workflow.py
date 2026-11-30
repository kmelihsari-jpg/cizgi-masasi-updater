"""nba-cdn-guvenli-uygula.yml: CDN basarisizsa ESPN yedegi (29 Kasim 2026)."""
import re
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # PyYAML yoksa test atlanir
    yaml = None

WF = Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'nba-cdn-guvenli-uygula.yml'


@unittest.skipIf(yaml is None, 'PyYAML yok')
class CdnYedek(unittest.TestCase):
    def setUp(self):
        self.doc = yaml.safe_load(WF.read_text(encoding='utf-8'))
        self.steps = self.doc['jobs']['apply']['steps']
        self.apply = next(s for s in self.steps if s['name'] == 'Apply verified additions only')

    def test_adim_sirasi_ayni(self):
        adlar = [s['name'] for s in self.steps]
        self.assertLess(adlar.index('Apply verified additions only'),
                        adlar.index('Mac takvimini (slate) NBA fiksturunden yenile'))
        self.assertLess(adlar.index('Back up original seed as a workflow artifact'),
                        adlar.index('Apply verified additions only'))

    def test_once_cdn_sonra_espn(self):
        run = self.apply['run']
        self.assertEqual(self.apply.get('shell'), 'bash')
        i_cdn = run.index('update_nba_cdn.py --site seed --days 7 --apply')
        i_espn = run.index('update_nba_stats.py --site seed --days 7 --limit 160')
        self.assertLess(i_cdn, i_espn)
        self.assertIn('else', run[i_cdn:i_espn])

    def test_espn_hata_durur(self):
        run = self.apply['run']
        self.assertIn('PIPESTATUS[0]', run)
        self.assertIn('Insufficient roster match', run)
        self.assertIn('git checkout -- seed/data.json', run)
        self.assertEqual(len(re.findall(r'exit 1', run)), 3)

    def test_eksik_mac_atlanir(self):
        run = self.apply['run']
        self.assertIn('drop_partial_games.py /tmp/cizgi-onceki-data.json seed/data.json', run)
        self.assertLess(run.index('Insufficient roster match'), run.index('drop_partial_games.py'))

    def test_commit_adimi_yalniz_data_json(self):
        commit = next(s for s in self.steps if s['name'] == 'Commit verified seed updates')
        self.assertIn('git add -- seed/data.json', commit['run'])
        self.assertNotIn('--force', commit['run'])

    def test_yayin_tetigi_degismedi(self):
        self.assertEqual(list(self.doc[True].keys()), ['workflow_dispatch'])


if __name__ == '__main__':
    unittest.main()
