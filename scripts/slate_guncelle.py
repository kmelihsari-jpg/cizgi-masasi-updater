"""Maç takvimini (data.json 'slate') NBA CDN fikstüründen yeniler.

slate satırı: [UTC ISO zaman, deplasman, ev sahibi]  (sitede away=s[1], home=s[2]).
- Önümüzdeki GUN_ILERI gün (ET) için normal sezon / NBA Cup maçlarını ekler.
- Eski satırlar son GUN_GERI gün için korunur (daha eskisi atılır), aynı maç iki kez yazılmaz.
- NBA CDN fikstürü alınamazsa (ör. 403) ya da boş gelirse ESPN scoreboard'dan (gün gün) kurar.
- İkisi de alınamaz ya da boş/bozuk gelirse data.json'a DOKUNMAZ (çıkış kodu 0, ::warning:: basar).
Kullanım: python scripts/slate_guncelle.py --data seed/data.json [--fikstur dosya.json] [--espn-fikstur dosya.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))

ET = ZoneInfo('America/New_York')
GUN_ILERI = 7
GUN_GERI = 10
ESPN_SCOREBOARD = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?limit=50&dates='
NBA_TAKIMLAR = {'ATL', 'BOS', 'BKN', 'CHA', 'CHI', 'CLE', 'DAL', 'DEN', 'DET', 'GSW', 'HOU', 'IND', 'LAC', 'LAL', 'MEM',
                'MIA', 'MIL', 'MIN', 'NOP', 'NYK', 'OKC', 'ORL', 'PHI', 'PHX', 'POR', 'SAC', 'SAS', 'TOR', 'UTA', 'WAS'}
ESPN_KOD = {'NY': 'NYK', 'GS': 'GSW', 'SA': 'SAS', 'NO': 'NOP', 'UTAH': 'UTA', 'WSH': 'WAS', 'PHO': 'PHX'}
ESPN_ATLA = {'STATUS_POSTPONED', 'STATUS_CANCELED', 'STATUS_CANCELLED', 'STATUS_SUSPENDED'}
MAC_ID = re.compile(r'00[26]\d{7}')  # 002 normal sezon (Cup grup/çeyrek/yarı dahil), 006 Cup finali


def _utc(s):
    s = str(s or '').strip()
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?Z', s):
        return None
    try:
        return datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(timezone.utc)
    except ValueError:
        return None


def _iso(t):
    return t.strftime('%Y-%m-%dT%H:%M:%SZ')


def fikstur_maclari(schedule, simdi):
    bugun = simdi.astimezone(ET).date()
    son = bugun + timedelta(days=GUN_ILERI)
    out = []
    for blok in (schedule.get('leagueSchedule') or {}).get('gameDates') or []:
        for g in blok.get('games') or []:
            if not MAC_ID.fullmatch(str(g.get('gameId', ''))):
                continue
            t = _utc(g.get('gameDateTimeUTC'))
            away = (g.get('awayTeam') or {}).get('teamTricode')
            home = (g.get('homeTeam') or {}).get('teamTricode')
            if not t or not away or not home:
                continue
            if bugun - timedelta(days=1) <= t.astimezone(ET).date() <= son:
                out.append([_iso(t), away, home])
    return out


def espn_gunleri(simdi):
    bugun = simdi.astimezone(ET).date()
    return [bugun + timedelta(days=i) for i in range(-1, GUN_ILERI + 1)]


def espn_maclari(gunluk, simdi):
    """gunluk: {YYYYMMDD: ESPN scoreboard JSON}. Yalnız 30 NBA takımı arasındaki, saati belli,
    ertelenmemiş/iptal edilmemiş maçlar alınır (All-Star/gösteri maçları takım kontrolünden geçmez)."""
    bugun = simdi.astimezone(ET).date()
    son = bugun + timedelta(days=GUN_ILERI)
    out = {}
    for sb in gunluk.values():
        if not isinstance(sb, dict):  # bozuk gün atlanır, diğer günler kullanılır
            continue
        for ev in sb.get('events') or []:
            if not isinstance(ev, dict):
                continue
            comp = (ev.get('competitions') or [{}])[0]
            if not isinstance(comp, dict):
                continue
            if comp.get('timeValid') is False:
                continue
            durum = (((comp.get('status') or ev.get('status') or {}).get('type')) or {}).get('name')
            if durum in ESPN_ATLA:
                continue
            t = _utc(comp.get('date') or ev.get('date'))
            taraf = {}
            for c in comp.get('competitors') or []:
                kod = str(((c.get('team') or {}).get('abbreviation')) or '').strip().upper()
                taraf[c.get('homeAway')] = ESPN_KOD.get(kod, kod)
            away, home = taraf.get('away'), taraf.get('home')
            if not t or away not in NBA_TAKIMLAR or home not in NBA_TAKIMLAR or away == home:
                continue
            if bugun - timedelta(days=1) <= t.astimezone(ET).date() <= son:
                out[(_iso(t), away, home)] = [_iso(t), away, home]
    return sorted(out.values())


def espn_getir(simdi):
    gunluk = {}
    for g in espn_gunleri(simdi):
        anahtar = g.strftime('%Y%m%d')
        req = urllib.request.Request(ESPN_SCOREBOARD + anahtar, headers={
            'User-Agent': 'CizgiMasasi/1.0 (personal NBA stats viewer)', 'Accept': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                gunluk[anahtar] = json.load(r)
        except Exception as e:  # tek gün alınamazsa diğer günler yine kullanılır
            print('UYARI: ESPN scoreboard alinamadi', anahtar, e)
    return gunluk


def birlestir(eski, yeni, simdi):
    """Eski satırlardan yalnız son GUN_GERI gün; yeni fikstür aynı (gün, deplasman, ev) maçı ezer."""
    sinir = simdi - timedelta(days=GUN_GERI)
    def anahtar(s):
        t = _utc(s[0])
        return (t.astimezone(ET).date().isoformat() if t else s[0], s[1], s[2])
    tablo = {}
    for s in eski or []:
        t = _utc(s[0]) if isinstance(s, list) and len(s) >= 3 else None
        if t and t >= sinir:
            tablo[anahtar(s)] = [s[0], s[1], s[2]]
    for s in yeni:
        tablo[anahtar(s)] = s
    return sorted(tablo.values(), key=lambda s: (s[0], s[1], s[2]))


def yaz(path, data):
    from update_nba_cdn import write_atomic
    write_atomic(path, data)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default='seed/data.json')
    ap.add_argument('--fikstur', help='Test için yerel fikstür JSON dosyası')
    ap.add_argument('--espn-fikstur', help='Test için yerel ESPN JSON dosyası: {YYYYMMDD: scoreboard}')
    ap.add_argument('--simdi', help='Test için UTC zaman (ISO, Z ile)')
    a = ap.parse_args(argv)
    simdi = _utc(a.simdi) if a.simdi else datetime.now(timezone.utc)
    yeni, kaynak = [], 'NBA CDN'
    try:
        if a.fikstur:
            schedule = json.loads(Path(a.fikstur).read_text(encoding='utf-8'))
        else:
            from nba_cdn_source import fetch_json
            schedule = fetch_json('staticData/scheduleLeagueV2_1.json')
        yeni = fikstur_maclari(schedule, simdi)
        if not yeni:
            print('UYARI: NBA CDN fiksturunde onumuzdeki gunler icin mac yok/okunamadi')
    except Exception as e:  # ağ hatası (ör. 403): ESPN yedeğine geçilir
        print('UYARI: NBA CDN fiksturu alinamadi:', e)
    if not yeni:
        kaynak = 'ESPN yedegi'
        try:
            if a.espn_fikstur:
                gunluk = json.loads(Path(a.espn_fikstur).read_text(encoding='utf-8'))
            elif a.fikstur:
                gunluk = {}  # test modu: ağa çıkılmaz
            else:
                gunluk = espn_getir(simdi)
            yeni = espn_maclari(gunluk if isinstance(gunluk, dict) else {}, simdi)
        except Exception as e:
            print('UYARI: ESPN fiksturu okunamadi:', e)
            yeni = []
    if not yeni:
        print('::warning::Mac takvimi (slate) yenilenemedi: NBA CDN ve ESPN bos/okunamadi; slate degismedi')
        return 0
    print('SLATE KAYNAK:', kaynak, '-', len(yeni), 'mac')
    path = Path(a.data)
    data = json.loads(path.read_text(encoding='utf-8'))
    eski = data.get('slate') or []
    son = birlestir(eski, yeni, simdi)
    if son == eski:
        print('SLATE: degisiklik yok,', len(son), 'mac')
        return 0
    data['slate'] = son
    yaz(path, data)
    gunler = sorted({_utc(s[0]).astimezone(ET).date().isoformat() for s in son if _utc(s[0]) >= simdi})
    print(f'SLATE GUNCELLENDI: {len(eski)} -> {len(son)} mac; gelecek gunler (ET): {", ".join(gunler)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
