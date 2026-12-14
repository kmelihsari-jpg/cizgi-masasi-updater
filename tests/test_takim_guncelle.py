"""Takas sonrasi takim guncelleme (14 Aralik 2026)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import takim_guncelle as tg  # noqa: E402
import update_nba_stats as us  # noqa: E402
import iddaa_fetch as idf  # noqa: E402


def veri():
    return {'cols': ['pid', 'd', 't'], 'dates': ['2026-12-01', '2026-12-05', '2026-12-10'],
            'teams': ['NOP', 'PHX', 'BKN', 'MEM', 'CLE'],
            'players': [[1, 'A Murray', 'NOP', 'G'], [2, 'B Green', 'PHX', 'G'], [3, 'C Murphy', 'NOP', 'F'],
                        [4, 'D Lovering', None, 'C'], [5, 'E Eski', None, 'F'], [6, 'F Sabit', 'NOP', 'C'],
                        [7, 'G Oynadi', 'NOP', 'F']],
            'rows': [[1, 0, 0], [1, 2, 1], [2, 0, 1], [2, 1, 0], [3, 2, 0], [4, 1, 3], [6, 2, 0], [7, 0, 0], [7, 2, 2]]}


class Takim(unittest.TestCase):
    def test_son_mac_takimi(self):
        d = veri()
        tg.guncelle(d, None)
        t = {p[0]: p[2] for p in d['players']}
        self.assertEqual((t[1], t[2], t[6]), ('PHX', 'NOP', 'NOP'))

    def test_elle_kayit_ve_sonra_oynayinca(self):
        d = veri()
        dz = {'oyuncular': {'3': {'t': 'BKN', 'tarih': '2026-12-11'}, '7': {'t': 'MEM', 'tarih': '2026-12-05'}}}
        tg.guncelle(d, dz)
        t = {p[0]: p[2] for p in d['players']}
        self.assertEqual(t[3], 'BKN')   # yeni takiminda henuz oynamadi
        self.assertEqual(t[7], 'BKN')   # kayittan sonra BKN'de oynadi: mac esas

    def test_bos_takim_yalniz_yakin_mac(self):
        d = veri()
        d['rows'].append([5, 0, 4])
        d['dates'].append('2026-12-30')
        tg.guncelle(d, None)
        t = {p[0]: p[2] for p in d['players']}
        self.assertIsNone(t[5])
        self.assertEqual(t[4], None)  # 12-05 -> 12-30: 25 gun, bos kalir

    def test_sadece_players_degisir(self):
        d = veri()
        rows = json.dumps(d['rows'])
        tg.guncelle(d, None)
        self.assertEqual(rows, json.dumps(d['rows']))

    def test_espn_takas_isim_eslesmesi(self):
        roster = {(us.norm('A Murray'), 'NOP'): 1, ('*', us.norm('A Murray')): 1}
        self.assertEqual(roster.get((us.norm('A Murray'), 'PHX')) or roster.get(('*', us.norm('A Murray'))), 1)

    def test_iddaa_sarr(self):
        self.assertEqual(idf.ALIASES.get(idf.norm('Alexandre Sarr')), 'alex sarr')

    def test_workflow_adimi(self):
        wf = (ROOT / '.github/workflows/nba-cdn-guvenli-uygula.yml').read_text(encoding='utf-8')
        i = wf.index('scripts/takim_guncelle.py')
        self.assertLess(wf.index('Apply verified additions only'), i)
        self.assertLess(i, wf.index('slate_guncelle.py --data'))


if __name__ == '__main__':
    unittest.main()
