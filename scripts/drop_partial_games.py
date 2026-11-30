"""ESPN yedeginde eksik kalan YENI takim-maclarini seed'den cikarir (1 Aralik 2026).

Neden: ESPN'de eslesmeyen tek bir oyuncu (yeni/two-way) bir takimin dakika toplamini
kapatmaz; tests/test_box_quality.py bunu yakalayip TUM koşuyu iptal ediyordu ve o gunun
diger maclari da cekilmiyordu. Bu betik yalniz `onceki` dosyada OLMAYAN ve dakika
kapanisina uymayan (tarih, takim) satirlarini siler; eski kayitlara dokunmaz.
Silinen maclar --days 7 penceresi sayesinde sonraki koşularda yeniden denenir.
Kullanim: python scripts/drop_partial_games.py onceki.json seed/data.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from box_quality import team_games  # noqa: E402


def drop_new_partials(before, after):
    """after'i yerinde duzeltir; silinen (tarih, takim) listesini dondurur."""
    ci = {n: i for i, n in enumerate(after['cols'])}
    old = set(team_games(before)) if before else set()
    bad = [k for k, v in team_games(after).items() if not v['ok'] and k not in old]
    if not bad:
        return []
    badset = set(bad)
    dates, teams = after['dates'], after['teams']
    after['rows'] = [r for r in after['rows']
                     if (dates[r[ci['d']]], teams[r[ci['t']]]) not in badset]
    return sorted(bad)


def main(argv):
    before = json.loads(Path(argv[1]).read_text(encoding='utf-8'))
    p = Path(argv[2])
    after = json.loads(p.read_text(encoding='utf-8'))
    dropped = drop_new_partials(before, after)
    for d, t in dropped:
        print(f'::warning::Eksik box score, bu mac yazilmadi (sonraki kosuda yeniden denenir): {d} {t}')
    if dropped:
        p.write_text(json.dumps(after, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'drop_partial_games: {len(dropped)} takim-mac cikarildi')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
