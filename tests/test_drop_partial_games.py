"""drop_partial_games: yalniz YENI eksik takim-maclari silinir (1 Aralik 2026)."""
import copy, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from drop_partial_games import drop_new_partials  # noqa: E402
from box_quality import partial_games  # noqa: E402


class Drop(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((ROOT / 'seed' / 'data.json').read_text(encoding='utf-8'))
        self.ci = {n: i for i, n in enumerate(self.d['cols'])}

    def test_yeni_eksik_mac_silinir_digerleri_kalir(self):
        before = copy.deepcopy(self.d)
        after = copy.deepcopy(self.d)
        ci = self.ci
        # son tarihe 'eksik' bir takim-mac ekle: tek oyuncu 30 dk
        last = after['rows'][-1]
        new = list(last); new[ci['d']] = len(after['dates']); new[ci['min']] = 30
        after['dates'].append('2099-01-01')
        after['rows'].append(new)
        n = len(after['rows'])
        out = drop_new_partials(before, after)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0][0], '2099-01-01')
        self.assertEqual(len(after['rows']), n - 1)
        self.assertEqual(after['rows'], before['rows'])

    def test_eski_eksik_kayitlara_dokunmaz(self):
        before = copy.deepcopy(self.d)
        after = copy.deepcopy(self.d)
        out = drop_new_partials(before, after)
        self.assertEqual(out, [])
        self.assertEqual(after['rows'], before['rows'])


if __name__ == '__main__':
    unittest.main()
