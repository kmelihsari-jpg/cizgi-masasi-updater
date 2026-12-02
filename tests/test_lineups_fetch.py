"""scripts/lineups_fetch.py (3 Aralik 2026)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import lineups_fetch as lf  # noqa: E402

DATA = {'cols': ['pid', 'd', 'start'], 'dates': ['2026-11-30', '2026-12-01'], 'teams': [],
        'rows': [[1, 0, 1], [2, 0, 1], [3, 0, 0], [1, 1, 1], [2, 1, 1]]}


def day(*pairs):
    return {'games': [{'homeTeam': {'players': [{'personId': p, 'position': s} for p, s in pairs]}, 'awayTeam': {'players': []}}]}


class T(unittest.TestCase):
    def test_sadece_baslayanlar_yazilir(self):
        new, rep = lf.build(DATA, None, lambda ymd: day((1, 'PF'), (3, 'C'), (2, 'SG')))
        self.assertEqual(new['g']['2026-11-30'], {'1': 'PF', '2': 'SG'})
        self.assertEqual(rep['skipped_not_started'], 2)  # pid 3 iki gunde de baslamadi (11/30 satir start=0, 12/01 satiri yok)

    def test_mod_ve_esitlikte_en_yeni(self):
        g = {'2026-11-01': {'1': 'PF'}, '2026-11-02': {'1': 'C'}, '2026-11-03': {'1': 'C'}, '2026-11-04': {'2': 'SG'}}
        p, n = lf.mode_positions(g)
        self.assertEqual(p['1'], 'C'); self.assertEqual(n['1'], 3)
        g2 = {'2026-11-01': {'1': 'PF'}, '2026-11-02': {'1': 'C'}}
        self.assertEqual(lf.mode_positions(g2)[0]['1'], 'C')

    def test_eski_kayit_ezilmez_ve_hata_atlanir(self):
        old = {'g': {'2026-11-30': {'1': 'C'}}}
        calls = []
        def getter(ymd):
            calls.append(ymd)
            raise RuntimeError('403')
        new, rep = lf.build(DATA, old, getter)
        self.assertEqual(new['g']['2026-11-30'], {'1': 'C'})
        self.assertEqual(calls, ['20261201'])  # 11/30 zaten var, tekrar cekilmez
        self.assertEqual(len(rep['failed']), 1)

    def test_gecersiz_pozisyon_atlanir(self):
        self.assertEqual(lf.starters_from_day(day((1, 'G'), (2, 'PF'), (3, None))), {'2': 'PF'})


if __name__ == '__main__':
    unittest.main()
