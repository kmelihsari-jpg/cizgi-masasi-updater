#!/usr/bin/env python3
"""Cizgi Masasi: mac oncesi immutable Kasa kaydi + istatistikten sonuc.
Snapshot: mevcut yayinlanan JS modelini headless Chromium icinde calistirir.
Settle: yalnizca oynandigi dogrulanmis NBA maclarinin sonucunu hesaplar.
"""
import argparse, datetime as dt, json, os, pathlib, sys, time
from zoneinfo import ZoneInfo

START = '2026-11-21'
VALID = {'PTS','REB','AST','STL','BLK','3PM','SRA','RA'}
TZ=ZoneInfo('Europe/Istanbul')

def load(p, default=None):
    p=pathlib.Path(p)
    return json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else default

def dump(p, obj):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    temp=p.with_suffix(p.suffix+'.tmp');temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');temp.replace(p)

def as_docs(raw):
    if isinstance(raw,dict): return list(raw.get('docs') or [])
    if isinstance(raw,list): return raw
    return []

MAC_MAX=3

def game_key(p):
    """Ayni mac = ayni iki takim (sirasi onemsiz)."""
    return tuple(sorted([str(p.get('team')),str(p.get('opp'))]))

def game_counts(items):
    out={}
    for p in items:
        k=game_key(p);out[k]=out.get(k,0)+1
    return out

def valid_pick(p, starts, now):
    try:
        odd=float(p['odd']); n=int(p['n']); line=float(p['line']); pid=int(p['id'])
        game=starts[(p['date'],p['team'],p['opp'])]
        if not(1<odd<100 and n>0 and pid>0 and p['mk'] in VALID and abs(line-(n-.5))<.0001):return False
        return game>now+60
    except (ValueError,TypeError,KeyError): return False

WORKER_API = 'https://cizgi-masasi-api.k-melihsari.workers.dev/api/espn-injuries'

def worker_sakatlik_taze(max_hours=3):
    """Sakatlik Worker'inda en az bir basarili ESPN toplamasi max_hours icinde olmali.
    Ulasilamazsa/bayatsa False doner (yeni Karne yazilmaz)."""
    import urllib.request
    try:
        req = urllib.request.Request(WORKER_API, headers={'Accept': 'application/json', 'User-Agent': 'CizgiMasasiKarne/1.0'})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read().decode('utf-8'))
        last = d.get('last_check')
        if not d.get('success') or not last or int(d.get('count', 0)) < 20:
            return False, 'Worker ESPN verisi yok/az'
        t = dt.datetime.fromisoformat(str(last).replace(' ', 'T')).replace(tzinfo=dt.timezone.utc)
        h = (dt.datetime.now(dt.timezone.utc) - t).total_seconds() / 3600
        if h < -0.05 or h > max_hours:
            return False, f'Worker ESPN toplamasi {h:.1f} saat once'
        return True, f'Worker ESPN toplamasi {h:.1f} saat once'
    except Exception as exc:
        return False, 'Worker okunamadi: ' + str(exc)[:120]

# --- Sakatlik firsati (27 Kasim 2026): sunucu tarafi. Onceki saatin sakatlik goruntusuyle karsilastirip yeni OUT'a gore
# model.js injOppItems'ten bahis uretir, doc.injPicks'e ekler (Kasa/Vitrin sayacina degil, ayri defter). Eskiden bunu yalnizca
# acik bir tarayici uretiyordu; Karne injPicks hep bos kaliyordu.
SNAP_MAX_H=20      # onceki goruntu bundan eskiyse olay uretme (haber bayat olur / veri bosluğu)
SNAP_MIN_PLAYERS=80  # bundan az oyuncu okunduysa goruntuyu kaydetme (veri sorunu)
INJ_MAX_EVENTS=12  # tek seferde bundan fazla yeni OUT = liste sifirlanmis/bozulmus say, olay uretme
INJ_PER_PLAYER=2
INJ_JS = """(arg) => {
  const now=Date.now(),snap={},evs=[];
  for(const id of Object.keys(P)){const p=P[id];if(!p||!byP[p.id])continue;const all=byP[p.id];if(all.length<5||mpg(p.id)<20)continue;
    const i=injOf(p.name),st=(i&&i[0])?String(i[0]):'';snap[p.id]=st;
    if(st==='OUT'&&arg&&arg.prev&&arg.prev[p.id]!=='OUT')evs.push({id:p.id,name:p.name,team:p.team,from:arg.prev[p.id]||''})}
  const inj=[];
  if(arg&&arg.prev&&evs.length&&evs.length<=12){for(const ev of evs){const news={id:ev.id,name:ev.name,from:ev.from,to:'OUT',at:now};
    let items=[];try{items=injOppItems(ev,now,news)}catch(e){items=[]}
    for(const c of items)inj.push(Object.assign({},c,{_day:dayKey(c.gt)}))}}
  return {snap,evCount:evs.length,hadPrev:!!(arg&&arg.prev),inj}}"""

def load_prev_snap(path,now):
    """(ham dosya, kullanilabilir onceki goruntu | None)."""
    raw=load(path,None);prev=None
    if isinstance(raw,dict) and isinstance(raw.get('snap'),dict):
        try:
            h=(now*1000-int(raw.get('ts',0)))/3600000
            if 0<=h<=SNAP_MAX_H:prev=raw['snap']
        except (TypeError,ValueError):pass
    return raw,prev

def add_inj_picks(inj_res,old_by_day,docs,stamp,odds_updated,data_updated,now):
    """Yeni OUT'tan dogan sakatlik firsatlarini doc.injPicks'e ekler (kayitlar sadece eklenir). Eklenen sayisini doner."""
    if not inj_res or not inj_res.get('inj'):return 0
    by_day={}
    for c in inj_res['inj']:
        try:
            day=c['_day'];pid=int(c['id']);odd=float(c['odd']);n=int(c['n']);line=float(c['line']);gt=float(c['gt'])/1000
            if not(c['mk'] in VALID and pid>0 and 1<odd<100 and n>0 and abs(line-(n-.5))<.0001 and now+60<gt<=now+16*3600):continue
            if c.get('tag')!='inj' or not c.get('team') or not c.get('opp'):continue
        except (KeyError,TypeError,ValueError):continue
        by_day.setdefault(day,[]).append(c)
    added=0
    for day,items in sorted(by_day.items()):
        doc=old_by_day.get(day)
        if doc and any(k in doc for k in ('early','searly','iearly')):continue
        base=(doc.get('picks',[])+doc.get('injPicks',[])) if doc else []
        kasa={(int(p['id']),p['mk']) for p in (doc.get('picks',[]) if doc else [])}
        have={(int(p['id']),p['mk']) for p in (doc.get('injPicks',[]) if doc else [])}
        per={}
        for p in (doc.get('injPicks',[]) if doc else []):per[int(p['id'])]=per.get(int(p['id']),0)+1
        mac=game_counts(base);new=[]
        for c in sorted(items,key=lambda x:-float(x.get('ev') or 0)):
            pid=int(c['id']);key=(pid,c['mk'])
            if key in kasa or key in have:continue
            if per.get(pid,0)>=INJ_PER_PLAYER:continue
            gk=game_key(c)
            if mac.get(gk,0)>=MAC_MAX:continue
            item={k:v for k,v in c.items() if k!='_day'};item['capturedAt']=stamp
            new.append(item);have.add(key);per[pid]=per.get(pid,0)+1;mac[gk]=mac.get(gk,0)+1
        if not new:continue
        if not doc:
            doc=dict(date=day,saved=stamp,first=[{'id':c['id'],'mk':c['mk'],'name':c['name'],'team':c['team']} for c in new],
                     picks=[],shadow=[],injPicks=[],dataUpdated=data_updated,oddsUpdated=odds_updated,source='github-actions-headless',locked=True)
            docs.append(doc);old_by_day[day]=doc
        doc.setdefault('injPicks',[]).extend(new);added+=len(new)
        print('INJ',day,'sakatlik firsati eklendi:',[(c['name'],c['mk'],c['line'],c['odd']) for c in new])
    return added

def save_snap(path,prev_raw,inj_res,now,stamp):
    """Sakatlik goruntusunu (id -> durum) yazar; icerik degismediyse ve 3 saatten yeniyse dosyaya dokunmaz."""
    if not inj_res or not isinstance(inj_res.get('snap'),dict) or len(inj_res['snap'])<SNAP_MIN_PLAYERS:
        print('SAKATLIK GORUNTUSU: yeterli oyuncu okunmadi, kaydedilmedi');return False
    snap=inj_res['snap']
    if isinstance(prev_raw,dict) and prev_raw.get('snap')==snap:
        try:
            if 0<=(now*1000-int(prev_raw.get('ts',0)))/3600000<3:return False
        except (TypeError,ValueError):pass
    dump(path,{'ts':int(now*1000),'updated':stamp,'snap':snap})
    print('SAKATLIK GORUNTUSU: kaydedildi (%d oyuncu, %d yeni OUT)'%(len(snap),inj_res.get('evCount',0)));return True

def snapshot(args):
    from playwright.sync_api import sync_playwright, TimeoutError as BrowserTimeout
    raw=load(args.output, {'docs':[]}); docs=as_docs(raw)
    odds=load(args.odds)
    data=load(args.data)
    if not isinstance(odds,dict) or not isinstance(data,dict):raise RuntimeError('Seed data/odds yok')
    now=time.time();stamp=dt.datetime.now(dt.timezone.utc).isoformat()
    age=(now*1000-int(odds.get('ts',0)))/3600000
    data_age=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(data['updated'].replace('Z','+00:00'))).total_seconds()/3600
    # Barem akisi 18:30/19:30/20:30, snapshot ~15 dk sonra; GitHub cron gecikmesi icin 75 dk tolerans.
    # 6 saatlik eski baremle yeni bahis onerisi dondurma.
    if age<0 or age>1.25 or data_age<0 or data_age>16:
        print(f'SKIP: veri bayat (iddaa={age:.1f}h, istatistik={data_age:.1f}h)');return False
    if not odds.get('rows'):print('SKIP: iddaa baremi yok');return False
    wok, wmsg = worker_sakatlik_taze()
    if not wok:
        print('SKIP: sakatlik dogrulanamadi -', wmsg);return False
    print('Sakatlik kaynagi:', wmsg)
    # Onceki geceyi silemez; ayni gece icin picks ilk kayitla kilitlenir.
    old_by_day={d.get('date'):d for d in docs}
    out=[]
    today_tr=dt.datetime.now(TZ).date().isoformat()
    # Site and headless model must use the exact same confirmed-return safeguards.
    from karne_returning import patch_site, records
    confirmed=records(args.confirmed)
    snap_path=pathlib.Path(getattr(args,'sakatlik_snap','seed/sakatlik-snap.json'))
    prev_raw,prev_snap=load_prev_snap(snap_path,now)
    inj_res=None
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':os.environ['CM_CHROMIUM']} if os.environ.get('CM_CHROMIUM') else {}))
        page=browser.new_page(locale='tr-TR',timezone_id='Europe/Istanbul',service_workers='block')
        page.on('console', lambda m: print('BROWSER',m.type,m.text[:180]) if m.type=='error' else None)
        # Site JS modelini aynen kullan, fakat verileri guncel GitHub seed dosyalarindan ver.
        def intercept(route):
            u=route.request.url.split('?')[0]
            if u.endswith('/model.js'):
                response=route.fetch()
                content=patch_site(response.text(),confirmed)
                return route.fulfill(response=response,body=content)
            if u.endswith('/data.json'):
                return route.fulfill(status=200,body=json.dumps(data),content_type='application/json')
            if u.endswith('/iddaa-lines.json'):
                return route.fulfill(status=200,body=json.dumps(odds),content_type='application/json')
            return route.continue_()
        page.route('**/*',intercept)
        try:
            page.goto(args.site,wait_until='domcontentloaded',timeout=45000)
            # Veri modelinin ardindan sakatlik snapshot'inin da yuklenmesini bekle.
            # Sakatlik: sayfanin kullandigi Worker verisi (window.CMREMOTE) yuklenmeden ve Worker 3 saatten eskiyse fail closed.
            page.wait_for_function("typeof D!=='undefined' && D && D.players && typeof pickSplit==='function' && typeof IDDRAW!=='undefined' && IDDRAW && IDDRAW.rows && IDDRAW.rows.length > 0 && typeof window.CMREMOTE!=='undefined' && window.CMREMOTE && (window.CMREMOTE.espn || (window.CMREMOTE.list && Object.keys(window.CMREMOTE.list).length>0)) && (typeof CM_POS_READY==='undefined' || CM_POS_READY===true)", timeout=45000)
            result=page.evaluate('''() => {
              const now=Date.now(), out=[];
              // Gecenin bitimine kadar: 3 gunluk takvim degil, yalnizca yakin 16 saat.
              const MAX_AHEAD=16*3600*1000;
              function eligible(c,day){
                if(!c || !c.id || !c.team || !c.opp || !c.mk)return false;
                const p=P && P[c.id];
                if(!p || p.team!==c.team || !byP || !byP[p.id])return false;
                if(byP[p.id].length<5 || mpg(p.id)<22 || !cmReturnAllowed(p,day))return false;
                if(noBet(injOf(p.name)))return false;
                const game=slate.find(g=>dayKey(g.ts)===day &&
                  ((g.home===c.team && g.away===c.opp)||(g.away===c.team && g.home===c.opp)));
                return !!game && game.ts>now+60000 && game.ts<=now+MAX_AHEAD;
              }
              for(const day of dayList()) {
                if(day < '2026-11-21')continue;
                const games=slate.filter(g=>dayKey(g.ts)===day && g.ts>now+60000 && g.ts<=now+MAX_AHEAD);
                if(!games.length)continue;
                const doc=tonightDoc(day,null,now);
                if(!doc)continue;
                doc.picks=(doc.picks||[]).filter(c=>eligible(c,day));
                doc.shadow=(doc.shadow||[]).filter(c=>eligible(c,day)).slice(0,15);
                out.push({day,games:games.map(g=>({ts:g.ts,home:g.home,away:g.away})),doc});
              }
              return {out,updated:D.updated,oddsAt:IDDRAW.ts};
            }''')
            inj_res=page.evaluate(INJ_JS,{'prev':prev_snap})
        except BrowserTimeout as exc:
            raise RuntimeError('Sayfa/model/sakatlik (CMREMOTE) hazir degil; yeni Karne yazilmadi') from exc
        finally:browser.close()
    for entry in result['out']:
        day=entry['day'];
        games=entry['games']; starts={}
        for g in games:
            starts[(day,g['home'],g['away'])]=g['ts']/1000
            starts[(day,g['away'],g['home'])]=g['ts']/1000
        doc=entry['doc'];picks=[]
        for p in doc.get('picks',[]):
            p['date']=day
            if valid_pick(p,starts,now):picks.append({k:v for k,v in p.items() if k!='date'})
        # Barem yok / dogrulanamayan secim Kasa'ya giremez.
        # JS tarafindaki oyuncu/sakatlik ve mac filtresinden gecen Tribun adaylari.
        shadow=doc.get('shadow',[])[:15]
        if not picks and not shadow:continue
        previous=old_by_day.get(day)
        if previous:
            # Onceki secimleri/sonuclari degistirme. Sonraki barem okumalarinda
            # sadece yeni acilan oyuncu secimlerini (mac baslamadan) ekle.
            if any(k in previous for k in ('early','earlyAt','searly')):
                print('SETTLED LOCK',day);continue
            keys={int(p['id']) for p in previous.get('picks',[])+previous.get('injPicks',[])}
            # Ayni mactan en fazla MAC_MAX bahis: onceki kayitlar + yeni eklenenler birlikte sayilir (kayitlar degismez).
            mac_say=game_counts(previous.get('picks',[])+previous.get('injPicks',[]))
            added=[]
            for p in picks:
                if int(p['id']) in keys:continue
                gk=game_key(p)
                if mac_say.get(gk,0)>=MAC_MAX:continue
                mac_say[gk]=mac_say.get(gk,0)+1
                added.append(dict(p,capturedAt=stamp))
            if added:
                previous.setdefault('picks',[]).extend(added)
                previous.setdefault('first',[]).extend(added)
            sh_keys={(p['id'],p['mk']) for p in previous.get('shadow',[])}
            new_shadow=[p for p in shadow if (p['id'],p['mk']) not in sh_keys]
            room=max(0,15-len(previous.get('shadow',[])))
            if room:previous.setdefault('shadow',[]).extend(new_shadow[:room])
            if added or (room and new_shadow):
                print('APPENDED',day,'newKasa=',len(added),'newTribun=',min(room,len(new_shadow)))
                out.append(day)
            else:print('LOCKED',day,'degisecek yeni aday yok')
            continue
        picks=[dict(p,capturedAt=stamp) for p in picks]
        saved=dict(date=day,saved=stamp,first=picks+shadow,picks=picks,shadow=shadow,injPicks=[],
                   dataUpdated=result['updated'],oddsUpdated=odds.get('updated'),source='github-actions-headless',locked=True)
        docs.append(saved);old_by_day[day]=saved
        print('FROZEN',day,'kasa=',len(picks),'tribun=',len(shadow))
        out.append(day)
    inj_n=add_inj_picks(inj_res,old_by_day,docs,stamp,odds.get('updated'),result.get('updated'),now)
    if inj_n:out.append('inj')
    save_snap(snap_path,prev_raw,inj_res,now,stamp)
    if not out:print('NO CHANGE: yeni gece/kayit yok');return False
    docs=sorted((d for d in docs if d.get('date','')>=START),key=lambda x:x['date'])
    dump(args.output,{'startDate':START,'startBalance':100,'generatedAt':stamp,'docs':docs})
    return True

def settle(args):
    docs=as_docs(load(args.output,{'docs':[]})); data=load(args.data)
    if not data:raise RuntimeError('data bulunamadi')
    col={k:i for i,k in enumerate(data['cols'])};team=data['teams'];dates=data['dates'];bygame={};played={};latest=dates[-1]
    for row in data['rows']:
        date=dates[row[col['d']]];team_name=team[row[col['t']]];opp=team[row[col['o']]]
        played[(date,team_name,opp)]=True
        pid=int(row[col['pid']]);vals={k:row[col[k]] for k in ('pts','reb','ast','stl','blk','fg3m')}
        bygame[(date,pid)]=vals
    def v(vals,mk):
        if mk=='3PM':return vals['fg3m']
        if mk=='SRA':return vals['pts']+vals['reb']+vals['ast']
        if mk=='RA':return vals['reb']+vals['ast']
        return vals[mk.lower()]
    changed=False;resolved=0
    for doc in docs:
        day=doc['date'];
        if day<START:continue
        for key,early in (('picks','early'),('shadow','searly'),('injPicks','iearly')):
            items=doc.get(key,[]);old=doc.get(early,[]);new=[]
            for i,p in enumerate(items):
                val0=old[i] if i<len(old) else None
                if val0 is not None: new.append(val0);continue
                vals=bygame.get((day,int(p['id'])))
                if vals:
                    r=v(vals,p['mk']);new.append(r);resolved+=1
                elif played.get((day,p.get('team'),p.get('opp'))):
                    new.append('dnp');resolved+=1
                else:new.append(None)
            if new!=old:doc[early]=new;changed=True
    if changed:
        dump(args.output,{'startDate':START,'startBalance':100,'generatedAt':dt.datetime.now(dt.timezone.utc).isoformat(),'docs':docs})
    print('SETTLE', 'changed='+str(changed),'resolved='+str(resolved),'statsLatest='+latest)
    return changed

def main():
    a=argparse.ArgumentParser();a.add_argument('mode',choices=['snapshot','settle']);a.add_argument('--data',default='seed/data.json');a.add_argument('--odds',default='seed/iddaa-lines.json');a.add_argument('--output',default='seed/karne.json');a.add_argument('--site',default='https://cizgi-masasi.pages.dev/');a.add_argument('--confirmed',default='seed/confirmed-active.json');a.add_argument('--sakatlik-snap',default='seed/sakatlik-snap.json');args=a.parse_args()
    return snapshot(args) if args.mode=='snapshot' else settle(args)
if __name__=='__main__':
    try:main()
    except Exception as e:print('ERROR',repr(e),file=sys.stderr);sys.exit(1)
