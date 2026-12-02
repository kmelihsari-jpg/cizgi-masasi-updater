"""nba_cdn_source.make_request: Worker proxy yalniz URL ve token doluysa kullanilir (3 Aralik 2026)."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nba_cdn_source as src  # noqa: E402


class MakeRequest(unittest.TestCase):
    def setUp(self):
        self.old = {k: os.environ.pop(k, None) for k in ('CDN_PROXY_URL', 'CDN_PROXY_TOKEN')}

    def tearDown(self):
        for k, v in self.old.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v

    def test_varsayilan_dogrudan_cdn(self):
        r = src.make_request('staticData/scheduleLeagueV2_1.json')
        self.assertEqual(r.full_url, src.BASE + 'staticData/scheduleLeagueV2_1.json')

    def test_token_yoksa_dogrudan(self):
        os.environ['CDN_PROXY_URL'] = 'https://x.workers.dev/api/cdn'
        r = src.make_request('a.json')
        self.assertTrue(r.full_url.startswith(src.BASE))

    def test_proxy(self):
        os.environ['CDN_PROXY_URL'] = 'https://x.workers.dev/api/cdn'
        os.environ['CDN_PROXY_TOKEN'] = 'tok'
        r = src.make_request('liveData/boxscore/boxscore_0022600001.json')
        self.assertEqual(r.full_url, 'https://x.workers.dev/api/cdn?p=liveData/boxscore/boxscore_0022600001.json')
        self.assertEqual(r.get_header('Authorization'), 'Bearer tok')

    def test_http_proxy_reddedilir(self):
        os.environ['CDN_PROXY_URL'] = 'http://x.workers.dev/api/cdn'
        os.environ['CDN_PROXY_TOKEN'] = 'tok'
        with self.assertRaises(ValueError):
            src.make_request('a.json')


if __name__ == '__main__':
    unittest.main()
