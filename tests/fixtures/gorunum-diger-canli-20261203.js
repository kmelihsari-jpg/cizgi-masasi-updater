/* Çizgi Masası · gorunum-diger.js — diğer sekmeler: Sakatlar, Takım, Cheat sheet, Hit rate, İddaa tarama. Klasik betik (global kapsam); index.html'deki sırayla yüklenir. */
function renderInj(){
  const p=P[S.pid],g=byP[S.pid],own=injOf(p.name);const mates=Object.values(P).filter(m=>m.team===p.team&&m.id!==p.id&&byP[m.id]);
  const hurt=mates.map(m=>({m,i:injOf(m.name)})).filter(x=>x.i).sort((a,b)=>mpg(b.m.id)-mpg(a.m.id)).slice(0,6);
  const oppHurt=Object.values(P).filter(m=>m.team===S.opp&&byP[m.id]&&mpg(m.id)>=15).map(m=>({m,i:injOf(m.name)})).filter(x=>x.i);
  const mis=missedStreak(p);const g0=gameOf(p.team);const chips=[];
  hurt.forEach(({m})=>{const h=new Set(byP[m.id].map(x=>x.d));const n=g.filter(x=>x.t===p.team&&!h.has(x.d)).length;if(n&&mpg(m.id)>=14)chips.push(`<button class="chip-btn" data-out="${m.id}" aria-pressed="${S.outs.includes(String(m.id))}">${esc(shortName(m.name))} yokken<small>${n}M</small></button>`)});
  if(g0){const h=g0.home===p.team;const n=g.filter(x=>x.home===(h?1:0)).length;chips.push(`<button class="chip-btn" data-setloc="${h?'h':'a'}" aria-pressed="${S.loc===(h?'h':'a')}">${h?'Ev':'Deplasman'}<small>${n}M</small></button>`)}
  const ev=eventFor(p.team);const big=ev?.spread!=null&&Math.abs(ev.spread)>=10;
  let h='';
  if(own)h+=`<div class="warnline bad"><b>${esc(p.name)}: ${own[0]}.</b> ${esc(own[1]||'')}${own[2]?` · ${esc(own[2])}`:''}</div>`;
  else if(mis>=1)h+=`<div class="warnline"><b>Dikkat:</b> takımının son ${mis} maçında oynamadı.</div>`;
  if(g0){const ri=restInfo(p.team,dayKey(g0.ts));if(ri?.b2b||ri?.three){const sp=b2bSplit(p.id,S.mk);h+=`<div class="warnline"><b>${ri.b2b?'Back-to-back:':'Yoğun takvim:'}</b> ${ri.b2b?'takımı dün gece de oynadı':'son 4 gecede 3. maçı'}${ri.three&&ri.b2b?', son 4 gecede 3. maçı':''}.${sp.b&&sp.b.n>=3&&sp.r?` B2B maçlarında ${fmt(sp.b.m)} dk, ${MK[S.mk].label} ort. ${fmt(sp.b.v)} (dinlenmişken ${fmt(sp.r.m)} dk, ${fmt(sp.r.v)}; ${sp.b.n} B2B maçı).`:''}</div>`}else if(ri?.rest>=2)h+=`<div class="warnline okline"><b>Dinlenmiş:</b> takım ${ri.rest} gündür oynamadı.</div>`}
  if(big)h+=`<div class="warnline"><b>Maç kopabilir:</b> fark beklentisi ${fmt(Math.abs(ev.spread))}. Üstlerde dakika riski var, gerekirse beklenen dakikayı düşür.</div>`;
  const ad=outAdj(p,S.mk);if(!own&&ad.outs.length&&ad.f!==1)h+=`<div class="warnline"><b class="boost">${esc(ad.outs.map(m=>shortName(m.name)).join(', '))} OUT:</b> ${MK[S.mk].label} beklentisi ${ad.f>1?'+':''}%${fmt((ad.f-1)*100,0)} ${ad.f>1?'artırıldı':'değişti'}${ad.n?` (o yokken oynadığı ${ad.n} maça göre)`:' (o yokken maçı yok, genel tahmin)'}. Sadece o maçları görmek için aşağıdaki "yokken" filtresini aç.</div>`;
  {const mt=Object.values(P).filter(m=>m.team===p.team&&m.id!==p.id&&byP[m.id]&&mpg(m.id)>=8).sort((a,b)=>mpg(b.id)-mpg(a.id));const io=mt.filter(m=>injOf(m.name)?.[0]==='OUT'),pl=mt.filter(m=>injOf(m.name)?.[0]!=='OUT');
  h+=`<div class="rows outrow"><button class="chip-btn" id="own-out">${own?.[0]==='OUT'?'Oynuyor olarak işaretle':'Bu oyuncuyu OUT işaretle'}</button><select id="mate-out" aria-label="Takım arkadaşını OUT işaretle"><option value="">Takımından birini OUT seç…</option>${pl.length?`<optgroup label="OUT işaretle">${pl.map(m=>{const i=injOf(m.name);return `<option value="${esc(norm(m.name))}">${esc(m.name)} · ${fmt(mpg(m.id),0)} dk${i?' · '+i[0]:''}</option>`}).join('')}</optgroup>`:''}${io.length?`<optgroup label="Şu an OUT (seç: oynuyor yap)">${io.map(m=>`<option value="${esc(norm(m.name))}">↺ ${esc(m.name)}</option>`).join('')}</optgroup>`:''}</select></div>`}
  if(hurt.length)h+=`<div class="rows">${hurt.map(({m,i})=>`<span class="tag" title="${esc(i[1]||'')}">${esc(m.name)} <span class="st ${i[0]}">${i[0]}</span></span>`).join('')}</div>`;
  else h+=`<span class="note">Takım sakatlık listesinde önemli bir isim yok.</span>`;
  if(oppHurt.length)h+=`<div class="note">Rakipte: ${oppHurt.map(({m,i})=>`${esc(m.name)} (${i[0]})`).join(', ')}</div>`;
  if(chips.length)h+=`<div class="chips"><span class="lab">Önerilen filtre</span>${chips.join('')}</div>`;
  {const hd=$('phead'),vp=$('view-player'),st=own?.[0],bad=st&&st!=='P';hd.querySelector('.ph-st')?.remove();vp.classList.toggle('p-out',st==='OUT');vp.classList.toggle('p-q',!!bad&&st!=='OUT');
   if(bad){const L={OUT:'OUT',D:'Doubtful',Q:'Şüpheli',DTD:'Şüpheli',GTD:'Maç saati karar'}[st]||st;const t=String(own[1]||'').trim(),src=own[2]?String(own[2]):'';const hasSrc=/\([^)]*\d{1,2}[:.]\d{2}[^)]*\)\s*$/.test(t);const tl=LIVE?new Date(LIVE.ts).toLocaleTimeString('tr-TR',{timeZone:TZ,hour:'2-digit',minute:'2-digit'}):'';const ex=hasSrc||/işaretle/i.test(t)?'':(LIVE?` (${String(LIVE.src||'liste').replace(/\s*\d{1,2}[:.]\d{2}/g,'').replace(/\s+/g,' ').trim()} ${tl})`:'');
    const el=document.createElement('div');el.className='ph-st '+(st==='OUT'?'out':'q');el.innerHTML=`<span class="ph-stb">${esc(L)}</span><span class="ph-stt">${esc(t||'Sebep yazılmamış')}${esc(ex)}${src?` · ${esc(src)}`:''}</span>`;hd.querySelector('.pcx-id').after(el)}}
  $('injbox').innerHTML=h;$('own-out').onclick=()=>markOut(norm(p.name));$('mate-out').onchange=e=>{if(e.target.value)markOut(e.target.value)};
}
function renderCheat(){
  const day=$('c-day').value,pos=$('c-pos').value,mk=$('c-mk').value,only=$('c-only').checked;let rows=cheatRows(day,pos,mk);if(only)rows=rows.filter(r=>r.hot);if($('c-up').checked)rows=rows.filter(r=>r.trend?.tag==='up');rows=rows.slice(0,60);const hasOdd=rows.some(r=>r.il);
  const cats=[['PTS','PTS'],['REB','REB'],['AST','AST'],['3PM','3PM'],['STL','STL'],['BLK','BLK']];const onSet=new Set(MK[mk].c.map(c=>DVK[c]));
  const cell=(r,k)=>{const v=DVP.t[r.opp]?.[r.po]?.v?.[k],q=rankStat(r.opp,r.po,k);return `<td class="cell ${rkCls(q)} ${onSet.has(k)?'on':''}">${fmt(v)}<small>#${q}</small></td>`};
  $('cheat').innerHTML=rows.length?`<table><thead><tr><th class="l">Savunma</th><th class="l">Poz.</th><th class="l">Oyuncu</th><th>Çizgi</th>${hasOdd?'<th>Oran</th>':''}<th>L10</th><th>L5</th><th>Rakiple</th><th>Son 3 dk</th>${cats.map(([k,l])=>`<th class="${onSet.has(k)?'sel':''}">${l}</th>`).join('')}${MK[mk].c.length>1?`<th class="sel">${MK[mk].label}</th>`:''}<th class="l"></th></tr></thead><tbody>${rows.map(r=>{const over=v=>v!=null&&v>r.line?'over':'';const combo=MK[mk].c.length>1?`<td class="cell ${rkCls(r.rk)} on">${fmt(MK[mk].c.reduce((s,c)=>s+(DVP.t[r.opp]?.[r.po]?.v?.[DVK[c]]??0),0))}<small>#${r.rk}</small></td>`:'';return `<tr class="click" data-p="${r.p.id}" data-m="${mk}" tabindex="0"><td class="l"><b>${r.opp}</b></td><td class="l">${r.po}</td><td class="l">${esc(r.p.name)} <span class="note">${r.p.team}</span>${r.inj?` <span class="st ${r.inj[0]}">${r.inj[0]}</span>`:''}</td><td>${r.il?r.line:'~'+r.line}</td>${hasOdd?`<td>${r.il?fmt(r.il.odd,2):'–'}</td>`:''}<td class="${over(r.l10)}">${fmt(r.l10)}</td><td class="${over(r.l5)}">${fmt(r.l5)}</td><td class="${over(r.h2)}">${fmt(r.h2)}${r.h2n?` <span class="note">(${r.h2n})</span>`:''}</td><td class="${r.trend?.tag==='up'?'pos':r.trend?.tag==='down'?'neg':''}">${r.trend?fmt(r.trend.l3)+(r.trend.tag==='up'?' ↑':r.trend.tag==='down'?' ↓':''):'–'}</td>${cats.map(([k])=>cell(r,k)).join('')}${combo}<td class="l">${r.hot?'<span class="pill go">Fırsat</span>':''}</td></tr>`}).join('')}</tbody></table>`:'<p class="note">Bu filtrelerde oyuncu yok.</p>';clampRows($('cheat'),'tbody tr',20);
}
function withoutTable(t,both){const src=id=>both?(HIST[id]||[]).concat(byP[id]||[]):(byP[id]||[]);const cur=new Set(D.dates);const roster=Object.values(P).filter(p=>p.team===t&&byP[p.id]);const keys=roster.filter(m=>mpg(m.id)>=24);const res=[];
  for(const m of keys){const mg=src(m.id).filter(x=>x.t===t);if(mg.length<3)continue;const md=new Set(mg.map(x=>x.ds));const span=mg.map(x=>x.ds).sort(),lo=span[0],hi=(()=>{const last=span.at(-1),tl=[...teamDS(t)].sort().at(-1);return tl&&tl>last?tl:last})();/*CM_TAKIM_SON_YOKLUK_V1*/
    const teamDays=[...teamDS(t)].filter(d=>d>=lo&&d<=hi&&(both||cur.has(d)));const missed=teamDays.filter(d=>!md.has(d)).length;if(missed<2)continue;
    const rows=[];for(const p of roster){if(p.id===m.id||mpg(p.id)<8)continue;const pool=src(p.id).filter(x=>x.t===t&&x.ds>=lo&&x.ds<=hi);const w=pool.filter(x=>md.has(x.ds)),wo=pool.filter(x=>!md.has(x.ds));if(wo.length<2||w.length<3)continue;const a=(arr,k)=>sum(arr,x=>x[k])/arr.length;
      rows.push({p,n:wo.length,dm:a(wo,'min')-a(w,'min'),dp:a(wo,'pts')-a(w,'pts'),dr:a(wo,'reb')-a(w,'reb'),da:a(wo,'ast')-a(w,'ast')})}
    rows.sort((a,b)=>(b.dm+b.dp)-(a.dm+a.dp));if(rows.length)res.push({m,missed,rows:rows.slice(0,4),inj:injOf(m.name)})}
  return res}
function renderTeam(){const sel=$('t-sel');const day=dayList()[0];const tonight=slate.filter(s=>dayKey(s.ts)===day).flatMap(s=>[s.away,s.home]);const all=[...new Set(D.teams)].sort();
  if(!S.team)S.team=tonight[0]||all[0];sel.innerHTML=`<optgroup label="Bu gece">${tonight.map(t=>`<option ${t===S.team?'selected':''}>${t}</option>`).join('')}</optgroup><optgroup label="Tüm takımlar">${all.filter(t=>!tonight.includes(t)).map(t=>`<option ${t===S.team?'selected':''}>${t}</option>`).join('')}</optgroup>`;
  if(window.ROT===undefined){window.ROT=null;fetch('rotation.json?v='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.json():false).catch(()=>false).then(j=>{window.ROT=j||false;if(!$('view-team').hidden)renderTeam()})}
  if(!window.__tvBound){window.__tvBound=1;$('view-team').addEventListener('click',e=>{if(e.target.closest('[data-ij]')||e.target.closest('[data-wo]'))return;const k=e.target.closest('[data-wk]');if(k){S.woKey=Number(k.dataset.wk);renderTeam();return}const o=e.target.closest('[data-rot]');if(o){const id=Number(o.dataset.rot);S.rotOpen=S.rotOpen===id?null:id;renderTeam();return}const c=e.target.closest('[data-pc]');if(c)goPlayer(Number(c.dataset.pc))})}
  const safe=(id,fn)=>{try{$(id).innerHTML=fn()}catch(err){console.error(err);$(id).innerHTML='<p class="note">Bu bölüm yüklenemedi.</p>'}};
  const t=S.team,rec=teamRecord(t),g=slate.filter(s=>s.home===t||s.away===t).sort((a,b)=>a.ts-b.ts)[0],opp=g?(g.home===t?g.away:g.home):null,ri=g?restInfo(t,dayKey(g.ts)):null,pc=paceOf(t);
  const prk=pc!=null?Object.keys(D.pace||{}).map(paceOf).filter(x=>x!=null).sort((a,b)=>b-a).indexOf(pc)+1:null;
  const POSO=['PG','SG','SF','PF','C'],ordr=r=>{const i=POSO.indexOf(posOf(r.p.id));return i<0?9:i};
  const roster=Object.values(P).filter(p=>p.team===t&&byP[p.id]&&byP[p.id].some(x=>x.t===t)).map(p=>{const a=byP[p.id].filter(x=>x.t===t),l5=a.slice(-5),kn=a.filter(x=>x.pot!=null||x.rc!=null);const av=(arr,k)=>arr.length?sum(arr,x=>x[k])/arr.length:null;return {p,n:a.length,ms:av(a,'min'),m5:av(l5,'min'),st:kn.length?kn.filter(x=>x.start).length/kn.length:null,pts:av(a,'pts'),reb:av(a,'reb'),ast:av(a,'ast'),f3:av(a,'fg3m'),inj:injOf(p.name)}}).sort((a,b)=>b.m5-a.m5);
  let starters=roster.filter(r=>r.st!=null&&r.n>=3).sort((a,b)=>b.st-a.st||b.m5-a.m5).slice(0,5);
  if(starters.length<5)starters=starters.concat(roster.filter(r=>!starters.includes(r)).slice(0,5-starters.length));
  const ELG={G:['PG','SG'],'G-F':['SG','SF'],'F-G':['SF','SG'],F:['SF','PF'],'F-C':['PF','C'],'C-F':['C','PF'],C:['C']},slotPos={};
  if(starters.length===5){const cost=(r,s)=>{const id=r.p.id,g=posOf(id);if(posOv[id])return posOv[id]===POSO[s]?0:10;const el=ELG[P[id].np]||[g];return el.includes(POSO[s])?(POSO[s]===g?0:.5):Math.min(...el.map(x=>Math.abs(POSO.indexOf(x)-s)))*2+1};let best=1e9,bp=null;const rec=(i,used,acc,perm)=>{if(acc>=best)return;if(i===5){best=acc;bp=perm.slice();return}for(let s=0;s<5;s++)if(!(used&(1<<s))){perm[i]=s;rec(i+1,used|1<<s,acc+cost(starters[i],s),perm)}};rec(0,0,0,[]);if(bp)starters.forEach((r,i)=>slotPos[r.p.id]=POSO[bp[i]])}
  const tpos=r=>slotPos[r.p.id]||posOf(r.p.id);
  starters=starters.slice().sort((a,b)=>POSO.indexOf(tpos(a))-POSO.indexOf(tpos(b)));
  const bench=roster.filter(r=>!starters.includes(r));
  // başlık
  safe('t-head',()=>{const tc=TC[t]||'#5A6470';const ds={};for(const id in byP)for(const x of byP[id])if(x.t===t)ds[x.ds]=x.win;const form=Object.keys(ds).sort().slice(-5).map(k=>ds[k]);const fw=form.filter(Boolean).length;const outs=roster.filter(r=>r.inj?.[0]==='OUT'&&mpg(r.p.id)>=12);
    return `<div class="tv-hero" style="--tc:${tc}"><div class="tv-id"><i></i><div><h2>${t}</h2><div class="tv-rec"><b>${rec.w}-${rec.l}</b> bu sezon${ri?.b2b?' <span class="rtag b2b">B2B</span>':''}</div></div></div><div class="tv-stats">`+
    `<div class="tv-s"><span class="tv-k">Son 5 maç</span><span class="tv-form">${form.map(w=>`<i class="${w?'w':'l'}" title="${w?'Galibiyet':'Mağlubiyet'}">${w?'G':'M'}</i>`).join('')||'–'}</span><small>${form.length?fw+'-'+(form.length-fw):''}</small></div>`+
    (pc!=null?`<div class="tv-s"><span class="tv-k">Tempo</span><b>${fmt(pc)}</b><small>${prk}. en hızlı</small></div>`:'')+
    (g?`<div class="tv-s"><span class="tv-k">Sıradaki</span><b>${g.home===t?'vs':'@'} ${opp}</b><small>${dayLabel(dayKey(g.ts))} ${tm(g.ts)}</small></div>`:'')+
    `<div class="tv-s"><span class="tv-k">Sakat (OUT)</span><b class="${outs.length?'neg':''}">${outs.length||'Yok'}</b><small>${outs.slice(0,3).map(r=>esc(shortName(r.p.name))).join(', ')}${outs.length>3?' +'+(outs.length-3):''}</small></div></div></div>`});
  // eşleşme
  safe('t-match',()=>{if(!g||!opp)return '<h3 class="ksub">Eşleşme</h3><p class="note">Bu takımın yakın maçı yok.</p>';
    const MS4=['PTS','REB','AST','3PM'],weak=[];for(const po of POSO)for(const m of MS4){const r=rankFor(opp,po,m);if(r!=null)weak.push({po,m,r})}weak.sort((a,b)=>a.r-b.r);
    const out=o=>o.inj?.[0]==='OUT';
    return `<h3 class="ksub">Eşleşme · ${t} ${g.home===t?'vs':'@'} ${opp}</h3><p class="note">${opp} savunmasının, ilk 5 oyuncunun pozisyonuna verdiği istatistikteki sırası. 1 en çok veren (yeşil, iyi eşleşme).</p>`+
    `<div class="tv-weak"><span class="tv-k">${opp} en çok nerede veriyor</span>${weak.slice(0,3).map(w=>`<span class="tv-pill" style="--c:${rkCol(w.r)}">${w.po} ${MK[w.m].label} <b>#${w.r}</b></span>`).join('')}</div>`+
    `<div class="tablewrap"><table class="tv-mtab"><thead><tr><th class="l">Oyuncu</th>${MS4.map(m=>`<th>${MK[m].label}</th>`).join('')}</tr></thead><tbody>${starters.map(r=>{const po=tpos(r);return `<tr class="click${out(r)?' out':''}" data-p="${r.p.id}"><td class="l"><span class="pf-who">${ib(r.p)}<b>${esc(shortName(r.p.name))}</b> <span class="tv-pos">${po}</span>${r.inj?` <span class="st ${r.inj[0]}">${r.inj[0]}</span>`:''}</span></td>${MS4.map(m=>{const k=rankFor(opp,po,m);return `<td>${k==null?'–':`<span class="tv-rk" style="--c:${rkCol(k)}">#${k}</span>`}</td>`}).join('')}</tr>`}).join('')}</tbody></table></div>`});
  // rotasyon
  safe('t-rot',()=>{const bar=r=>{const w=v=>Math.max(0,Math.min(100,(v||0)/40*100));return `<div class="tv-bar" title="Son 5 maç ${fmt(r.m5)} dk, sezon ${fmt(r.ms)} dk"><i style="width:${w(r.m5)}%"></i><u style="left:${w(r.ms)}%"></u></div>`};
    const arr=r=>{const d=r.m5-r.ms;return d>=4?' <span class="pos">↑</span>':d<=-4?' <span class="neg">↓</span>':''};
    const chip=r=>{const o=r.inj?.[0]==='OUT';return `<button type="button" class="tsw${o?'':' on'}" data-ij="${esc(norm(r.p.name))}" role="switch" aria-checked="${!o}" aria-label="${esc(r.p.name)}: ${o?'OUT':'oynuyor'}" title="${o?'OUT (dokun: oynuyor)':'Oynuyor (dokun: OUT)'}"><i></i><span>${o?'OUT':''}</span></button>`};
    const st=r=>`<div class="tv-st${r.inj?.[0]==='OUT'?' out':''}${S.rotOpen===r.p.id?' open':''}" data-rot="${r.p.id}"><div class="tv-top">${ib(r.p)}<b>${esc(shortName(r.p.name))}</b><span class="tv-pos">${tpos(r)}</span></div>${bar(r)}<div class="tv-row2"><span><b>${fmt(r.m5)}</b> dk${arr(r)}</span><span>${fmt(r.pts)}p ${fmt(r.reb)}r ${fmt(r.ast)}a</span></div>${chip(r)}</div>`;
    const bn=r=>`<div class="tv-bn${r.inj?.[0]==='OUT'?' out':''}${S.rotOpen===r.p.id?' open':''}" data-rot="${r.p.id}"><span class="pf-who">${ib(r.p)}<b>${esc(r.p.name)}</b>${r.inj&&r.inj[0]!=='OUT'?` <span class="st ${r.inj[0]}">${r.inj[0]}</span>`:''}</span>${bar(r)}<span class="tv-min"><b>${fmt(r.m5)}</b> dk${arr(r)}</span><span class="tv-line">${fmt(r.pts)}p ${fmt(r.reb)}r ${fmt(r.ast)}a</span>${chip(r)}</div>${S.rotOpen===r.p.id?rotDetail(r):''}`;
    const rotInfo=r=>{const T=ROT&&ROT.t&&ROT.t[t];if(!T)return null;const nn=norm(r.p.name);return T.p.find(x=>norm(x.n)===nn)||null};
    const clk=s=>{const q=Math.min(Math.floor(s/720),3),rem=720-(s-q*720);return 'Q'+(q+1)+' '+Math.floor(rem/60)+':'+('0'+(rem%60)).slice(-2)};
    const rotDetail=r=>{const head=`<div class='tv-dh'><b>${esc(r.p.name)}</b><button class='act' data-pc='${r.p.id}'>Oyuncu sayfası</button></div>`;
      if(ROT===null)return `<div class='tv-det'>${head}<p class='note'>Rotasyon verisi yükleniyor…</p></div>`;
      const T=ROT&&ROT.t&&ROT.t[t],i=rotInfo(r);
      if(!ROT||!T||!i)return `<div class='tv-det'>${head}<p class='note'>Bu oyuncu için maç içi dakika verisi yok.</p></div>`;
      const cells=q=>Array.from({length:12},(_,k)=>{const v=i.b[q*12+k];return `<i style='background:color-mix(in srgb,var(--accent) ${v}%,var(--line))' title='Q${q+1} ${k+1}. dk: %${v}'></i>`}).join('');
      return `<div class='tv-det'>${head}<div class='tv-strip'>${[0,1,2,3].map(q=>`<div class='tv-q'><span>Q${q+1}</span><div>${cells(q)}</div></div>`).join('')}</div><div class='tv-ds'><span>İlk 5: <b>${i.st}/${i.gp}</b> maç</span>`+
      (i.fe!=null?`<span>İlk giriş: <b>ort. ${clk(i.fe)}</b> (${i.fn} maçta yedek çıktı)</span>`:'')+
      `<span>Q4: <b>${fmt(i.q4)} dk</b>/maç</span><span>Q4 son 5 dk sahada: <b>%${i.l5}</b> maçta</span><span>En uzun 3 kesintisiz süre ort.: <b>${fmt(i.lg)} dk</b></span></div><p class='note' style='margin-top:8px'>Her kutu 1 dakika; koyuluk, oyuncunun oynadığı ${i.gp} maçta o dakikada sahada olma oranı. Kaynak: Hashtag Basketball · ${T.g} maç, ${T.d} itibarıyla.</p></div>`};
    const bl=bench.filter(r=>r.m5>=3||r.ms>=3),first=bl.slice(0,7),rest=bl.slice(7);
    return `<div class="tv-lab">İlk 5</div><div class="tv-sts">${starters.map(st).join('')}</div>${starters.some(r=>r.p.id===S.rotOpen)?rotDetail(starters.find(r=>r.p.id===S.rotOpen)):''}<div class="tv-lab">Yedekler</div>${first.map(bn).join('')||'<p class="note">Yedek verisi yok.</p>'}${rest.length?`<details class="tv-more"><summary>${rest.length} oyuncu daha</summary>${rest.map(bn).join('')}</details>`:''}`});
  // kim yokken
  safe('t-wo',()=>{const both=!!S.woBoth;const W=withoutTable(t,both);const sg=v=>`<span class="${v>=.5?'pos':v<=-.5?'neg':''}">${v>=0?'+':''}${fmt(v)}</span>`;
    const seg=`<div class="segs"><button class="seg-b" data-wo="0" aria-pressed="${!both}">Bu sezon</button><button class="seg-b" data-wo="1" aria-pressed="${both}">Bu + geçen sezon</button></div>`;
    if(!W.length)return seg+(both?'<p class="note">Bu takımın kilit oyuncuları yeterince maç kaçırmamış.</p>':'<p class="note">Bu sezon kilit oyuncular henüz yeterince maç kaçırmamış. "Bu + geçen sezon" seçeneğine bak.</p>');
    const key=W.find(x=>x.m.id===S.woKey)||W.find(x=>x.inj?.[0]==='OUT')||W[0];
    return seg+`<div class="tv-chips">${W.map(x=>`<button class="tv-chip" data-wk="${x.m.id}" aria-pressed="${x===key}">${ib(x.m)}${esc(shortName(x.m.name))}${x.inj?.[0]==='OUT'?'<em>OUT</em>':''}<small>${x.missed} maç</small></button>`).join('')}</div>`+
    `<div class="tv-wh"><b>${esc(key.m.name)} yokken</b> <span>${key.missed} maç (${both?'bu ve geçen sezon':'bu sezon'})${key.inj?.[0]==='OUT'?' · şu an OUT':''}</span></div><div class="wo"><table><thead><tr><th class="l">Oyuncu</th><th>Maç</th><th>Dk</th><th>PTS</th><th>REB</th><th>AST</th></tr></thead><tbody>${key.rows.map(r=>`<tr class="click" data-p="${r.p.id}"><td class="l"><span class="pf-who">${ib(r.p)}${esc(r.p.name)}</span></td><td>${r.n}</td><td>${sg(r.dm)}</td><td>${sg(r.dp)}</td><td>${sg(r.dr)}</td><td>${sg(r.da)}</td></tr>`).join('')}</tbody></table></div>`});
  // savunma ısı haritası
  safe('t-tr',()=>{if(!TR)return '<p class="note">TeamRankings verisi yüklenmedi.</p>';
    const USED=new Set(Object.values(TRSRC));
    const G=[['Tempo ve hücum',[['Tempo','possessions-per-game',1,'poz/maç'],['Sayı','points-per-game',1,''],['Hücum verimliliği','offensive-efficiency',2,'sayı/poz'],['Şut isabeti (eFG%)','effective-field-goal-pct',1,'%'],['3\'lük denemesi','three-pointers-attempted-per-game',1,'/maç'],['Serbest atış denemesi','free-throws-attempted-per-game',1,'/maç'],['Şut denemesi','field-goals-attempted-per-game',1,'/maç']]],
      ['Savunma: rakibe verdikleri',[['Rakibe verilen sayı','opponent-points-per-game',1,''],['Savunma verimliliği','defensive-efficiency',2,'sayı/poz'],['Rakip eFG%','opponent-effective-field-goal-pct',1,'%'],['Rakibin 3\'lük denemesi','opponent-three-pointers-attempted-per-game',1,'/maç'],['Rakibin 3\'lük isabeti','opponent-three-pointers-made-per-game',1,'/maç'],['Rakibe verilen serbest atış','opponent-free-throws-attempted-per-game',1,'/maç']]],
      ['Ribaund, asist, top',[['Ribaund','total-rebounds-per-game',1,'/maç'],['Rakibe verilen ribaund','opponent-total-rebounds-per-game',1,'/maç'],['Asist','assists-per-game',1,'/maç'],['Rakibe verilen asist','opponent-assists-per-game',1,'/maç'],['Top kaybı','turnovers-per-game',1,'/maç'],['Rakibin top kaybı','opponent-turnovers-per-game',1,'/maç'],['Top çalma','steals-per-game',1,'/maç'],['Blok','blocks-per-game',1,'/maç']]]];
    const f=(v,d)=>v==null?'–':Number(v).toFixed(d);
    const rk=(key,tm)=>{const t=TR.s[key]?.t;if(!t||!t[tm])return null;const v=t[tm][1];return 1+Object.values(t).filter(a=>a[1]>v).length};
    const row=([lab,key,d,u])=>{const a=TR.s[key]?.t?.[t];if(!a)return '';const r=rk(key,t),c=rkCol(r),l3=a[2],dl=a[1]&&l3!=null?l3/a[1]-1:0,ar=Math.abs(dl)>=.04?`<em class="${dl>0?'up':'dn'}" title="Son 3 maç sezon ortalamasına göre">${dl>0?'▲':'▼'} ${f(l3,d)}</em>`:'';
      return `<div class="trx-r${USED.has(key)?' used':''}"><span class="trx-l">${lab}${USED.has(key)?'<i title="Öneri hesabına giriyor">modelde</i>':''}</span><span class="trx-v"><b>${f(a[1],d)}</b><small>${u}</small>${ar}</span><span class="trx-bar" title="30 takım içinde ${r}. sıra"><i style="width:${Math.round((31-r)/30*100)}%;background:${c}"></i></span><span class="trx-k" style="--c:${c}">#${r}</span><span class="trx-s"><small>Ev</small> ${f(a[4],d)} <small>Dep</small> ${f(a[5],d)}</span></div>`};
    return `<div class="trx"><p class="trx-lg"><i style="background:${rkCol(1)}"></i> yeşil: bahislerin üstüne (over) oynayana iyi, <i style="background:${rkCol(30)}"></i> kırmızı: kötü. Sıra 1 = değeri 30 takım içinde en yüksek. ▲▼ son 3 maçın ortalaması sezondan %4+ saparsa çıkar.</p><div class="trx-g">${G.map(([h,rs])=>`<section><h4>${h}</h4>${rs.map(row).join('')}</section>`).join('')}</div></div>`});
  safe('t-def',()=>{const MS=['PTS','REB','AST','3PM','STL','BLK'];
    return `<div class="tv-hm"><div></div>${MS.map(m=>`<div class="hd">${MK[m].label}</div>`).join('')}${POSO.map(po=>`<div class="pl">${po}</div>`+MS.map(m=>{const r=rankFor(t,po,m);return r==null?'<div class="c" style="--c:#555">–</div>':`<div class="c${r<=5||r>=26?' top':''}" style="--c:${rkCol(r)}" title="${po} ${MK[m].label}: ${r}. sıra">${r}</div>`}).join('')).join('')}</div><div class="tv-lg"><span>1 · en çok veren</span><i style="background:linear-gradient(90deg,${rkCol(1)},${rkCol(10)},${rkCol(20)},${rkCol(30)})"></i><span>30 · en az veren</span></div>`})}
function renderSak(){const day=S.hDay||dayList()[0];const gs=slate.filter(g=>dayKey(g.ts)===day).sort((a,b)=>a.ts-b.ts);let nOut=0,nQ=0,nP=0,nAv=0;
  const STL={OUT:'Oynamayacak',D:'Şüpheli, zayıf',Q:'Şüpheli',P:'Muhtemelen oynar',DTD:'Günlük takip',GTD:'Maç saati karar'};
  const teamBlock=(t,opp,home)=>{const L=Object.values(P).filter(p=>p.team===t&&byP[p.id]).map(p=>({p,i:injOf(p.name)})).filter(x=>x.i).sort((a,b)=>(SEV[a.i[0]]??5)-(SEV[b.i[0]]??5)||mpg(b.p.id)-mpg(a.p.id));
    const statusCounts={OUT:0,UNCERTAIN:0,P:0,AVAILABLE:0};
    L.forEach(x=>{const s=x.i[0];if(s==='OUT'){nOut++;statusCounts.OUT++}else if(s==='P'){nP++;statusCounts.P++}else if(s==='AVAILABLE'){nAv++;statusCounts.AVAILABLE++}else{nQ++;statusCounts.UNCERTAIN++}});
    const statusSummary=[statusCounts.OUT?statusCounts.OUT+' OUT':null,statusCounts.UNCERTAIN?statusCounts.UNCERTAIN+' şüpheli':null,statusCounts.P?statusCounts.P+' muhtemel':null,statusCounts.AVAILABLE?statusCounts.AVAILABLE+' uygun':null].filter(Boolean).join(' · ')||'Raporlanan yok';
    const fresh=L.filter(x=>x.i[0]==='OUT'&&missedStreak(x.p)<2&&mpg(x.p.id)>=20);let W=null;if(fresh.length){W=withoutTable(t,false);if(!W.length)W=withoutTable(t,true)}
    const ben=m=>{const w=W?.find(z=>z.m.id===m.id);return w?w.rows.slice(0,3).map(r=>`<span class="skb">${esc(shortName(r.p.name))} <b>${r.dm>=0?'+':''}${fmt(r.dm,0)} dk</b></span>`).join(''):''};
    const note=x=>{const t2=String(x.i[1]||'');const m=t2.match(/^(.*?)\s*\(([^)]*)\)\s*$/);return m?`<span>${esc(m[1])}</span><em>${esc(m[2])}</em>`:`<span>${esc(t2.slice(0,90))}</span>`};
    return `<div class="sk2-team${L.length?'':' none'}"><button class="sk2-th" data-team="${t}"><i style="background:${TC[t]||'#666'}"></i><b>${home?'':'@ '}${t}</b><span>${statusSummary}</span></button>${L.map(x=>{const fr=fresh.includes(x);const b=fr?ben(x.p):'';return `<button class="sk2-row" data-team="${t}" data-pid="${x.p.id}">${pav(x.p,'pav-s')}<span class="sk2-n"><b>${esc(x.p.name)}</b><small><span class="sk2-m">${fmt(mpg(x.p.id),0)} dk/maç</span>${note(x)}</small>${b?`<span class="sk2-ben">Yokken artanlar ${b}</span>`:''}</span><span class="sk2-st ${x.i[0]}" title="${STL[x.i[0]]||''}">${x.i[0]}</span></button>`}).join('')}</div>`};
  const html=gs.map(g=>{const a=teamBlock(g.away,g.home,false),b=teamBlock(g.home,g.away,true),na=a.includes('sk2-team none'),nb=b.includes('sk2-team none');return `<section class="sk2-game"><div class="sk2-gh"><b>${tm(g.ts)}</b><span>${g.away} @ ${g.home}</span></div><div class="sk2-cols${na!==nb?' one':''}${na&&nb?' none2':''}">${na&&!nb?a+b:!na&&nb?b+a:a+b}</div></section>`}).join('');
  $('sak-sum').innerHTML=gs.length?`<span class="skc"><b>${gs.length}</b> maç</span><span class="skc out"><b>${nOut}</b> oynamayacak</span><span class="skc q"><b>${nQ}</b> şüpheli</span><span class="skc"><b>${nP}</b> muhtemel</span><span class="skc"><b>${nAv}</b> uygun</span>`:'<span class="note">Bu gün maç yok.</span>';
  $('sak-list').innerHTML=html;$('sak-src').textContent=LIVE?`Son güncelleme ${new Date(LIVE.ts).toLocaleTimeString('tr-TR',{timeZone:TZ,hour:'2-digit',minute:'2-digit'})} · ${String(LIVE.src||'canlı liste').replace(/\s*\d{1,2}[:.]\d{2}/g,'').replace(/\s+/g,' ').trim()}`:`Akşam listesi (${INJ?.date||'–'})`}
function renderStreaks(){
  const day=$('x-sday').value,gs=slate.filter(s=>dayKey(s.ts)===day);const MIN={PTS:10,REB:4,AST:3,'3PM':1,STL:1,BLK:1,RA:6,SRA:15};const out={};
  for(const g of gs)for(const[t,opp]of[[g.away,g.home],[g.home,g.away]])for(const p of Object.values(P)){
    if(p.team!==t||!byP[p.id]||byP[p.id].length<5||mpg(p.id)<15)continue;const inj=injOf(p.name);if(inj?.[0]==='OUT'||missedStreak(p)>=2)continue;const all=$('x-ls').checked?(HIST[p.id]||[]).concat(byP[p.id]):byP[p.id];
    for(const mk of Object.keys(MK)){const vs=all.map(x=>val(x,mk)),T=Math.min(...vs.slice(-5));if(T<MIN[mk])continue;let n=0;for(let i=vs.length-1;i>=0&&vs[i]>=T;i--)n++;const il=lineFor(p.id,mk);(out[mk]??=[]).push({p,opp,T,n,il,inj})}}
  $('sgrid').innerHTML=Object.keys(MK).map(mk=>{const ls=$('x-ls').checked;const l=(out[mk]||[]).sort((a,b)=>ls?b.n-a.n||b.T-a.T:b.T-a.T||b.n-a.n);return `<div class="scol"><div class="s2h"><h4>${MK[mk].label}</h4><span>${(out[mk]||[]).length} oyuncu</span></div>${l.length?l.map(r=>`<button class="srow s2" data-p="${r.p.id}" data-m="${mk}" data-l="${r.T-.5}">${pav(r.p,'pav-s')}<span class="s2w"><b>${esc(r.p.name)}${r.inj?` <span class="st ${r.inj[0]}">${r.inj[0]}</span>`:''}</b><small>${r.p.team} – ${r.opp}${r.il?` <em>iddaa ${r.il.n}+ ${fmt(r.il.odd,2)}</em>`:''}</small></span><span class="s2r"><b>${r.T}+</b><span class="s2d">${'<i></i>'.repeat(Math.min(r.n,10))}</span><small>${r.n} maçtır</small></span></button>`).join(''):'<p class="note">Bu türde seri yok.</p>'}</div>`}).join('')||'<p class="note">Bu gün maç yok.</p>';document.querySelectorAll('#sgrid .scol').forEach(c=>clampRows(c,'.srow',6));
}
function renderHit(){
  const md=S.xMode||'streak';$('x-mode').querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===md));$('x-streak').hidden=md!=='streak';$('x-table').hidden=md!=='table';if(md==='streak'){renderStreaks();return}
  const day=$('x-day').value,mk=$('x-mk').value,key=$('x-sort').value,minP=Number($('x-min').value),alt=$('x-alt').checked;
  const gs=slate.filter(s=>dayKey(s.ts)===day),teams=[...new Set(gs.flatMap(g=>[g.away,g.home]))].sort();
  const tsel=$('x-team'),tv=tsel.value;tsel.innerHTML='<option value="">Hepsi</option>'+teams.map(t=>`<option ${t===tv?'selected':''}>${t}</option>`).join('');const team=tsel.value;
  const MINL={PTS:8,REB:3,AST:2,'3PM':1,STL:1,BLK:1,RA:5,SRA:12};const rows=[];
  for(const g of gs)for(const[t,opp]of[[g.away,g.home],[g.home,g.away]]){if(team&&t!==team)continue;for(const p of Object.values(P)){
    if(p.team!==t||!byP[p.id]||byP[p.id].length<3||mpg(p.id)<15)continue;const inj=injOf(p.name);if(inj?.[0]==='OUT'||missedStreak(p)>=2)continue;
    const all=byP[p.id],l5=all.slice(-5),l10=all.slice(-10),l20=(HIST[p.id]||[]).concat(all).slice(-20),av10=sum(l10,x=>val(x,mk))/l10.length;
    const il=lineFor(p.id,mk),ml=il?null:mktLine(p.id,mk),main=il?il.line:ml?ml.line:Math.floor(av10)+.5;if(!il&&!ml&&main<MINL[mk])continue;
    const ls=[main];if(alt)for(let k=1;k<=3;k++){const l=main-k;if(l>=.5&&l>=main*.45)ls.push(l)}
    const po=posOf(p.id),rk=rankFor(opp,po,mk);
    for(const line of ls){const ilx=lineFor(p.id,mk);const odx=(lines[p.id]?.[mk]||[]).find(x=>x.line===line)||null;const r={p,opp,po,rk,line,il:odx,main:line===main,av10,inj,h5:hitOf(l5,mk,line,'over'),h10:hitOf(l10,mk,line,'over'),h20:hitOf(l20,mk,line,'over')};r.ev=r.il&&r.h10.n?r.h10.p*r.il.odd-1:null;rows.push(r)}}}
  const order={h10:['h10','h5','h20'],h5:['h5','h10','h20'],h20:['h20','h10','h5'],ev:['h10','h5','h20']}[key],fk=key==='ev'?'h10':key;
  const list=rows.filter(r=>(r[fk].p??0)>=minP&&(key!=='ev'||r.ev!=null)).sort((a,b)=>{if(key==='ev'&&b.ev!==a.ev)return b.ev-a.ev;for(const k of order){const d=(b[k].p??-1)-(a[k].p??-1);if(Math.abs(d)>1e-9)return d}return b.line-a.line});
  $('x-note').textContent=`${list.length} satır · ${gs.length} maç`+(list.length>150?' · ilk 150 gösteriliyor':'');
  const cell=(h,k)=>`<td class="hc ${h.p==null?'':hitCls(h.p)} ${k===key?'on':''}">${h.p==null?'–':pct(h.p)}<small>${h.h}/${h.n}</small></td>`;
  $('hitt').innerHTML=list.length?`<table><thead><tr><th class="l">Oyuncu</th><th class="l">Rakip</th><th class="l">Bahis</th><th>Oran</th><th>Gereken</th><th class="${key==='ev'?'sel':''}">Değer</th><th class="${key==='h5'?'sel':''}">L5</th><th class="${key==='h10'?'sel':''}">L10</th><th class="${key==='h20'?'sel':''}">L20</th><th>L10 ort.</th><th>Son 10</th><th></th></tr></thead><tbody>${list.slice(0,150).map(r=>`<tr class="click" data-p="${r.p.id}" data-m="${mk}" data-l="${r.line}" tabindex="0"><td class="l"><span class="pf-who">${ib(r.p)}<span>${esc(r.p.name)} <span class="note">${r.p.team} · ${r.po}</span></span></span>${r.inj?` <span class="st ${r.inj[0]}">${r.inj[0]}</span>`:''}</td><td class="l">${r.opp}${r.rk?` <span class="note">#${r.rk}</span>`:''}</td><td class="l"><b>${MK[mk].label} ${r.line+.5}+</b>${r.il?'':r.main?' <span class="note">~</span>':' <span class="note">alt</span>'}</td><td>${r.il?fmt(r.il.odd,2):'–'}</td><td>${r.il?pct(1/r.il.odd):'–'}</td><td class="${r.ev==null?'':r.ev>0?'ok':'ko'}">${r.ev==null?'–':(r.ev>=0?'+':'')+fmt(r.ev*100,0)+'%'}</td>${cell(r.h5,'h5')}${cell(r.h10,'h10')}${cell(r.h20,'h20')}<td>${fmt(r.av10)}</td><td>${spkStat(r.p.id,mk,r.line,'over')}</td><td><button class="addk" data-add="${r.p.id}|${mk}|${r.line}|over|${r.il?r.il.odd:''}" aria-label="Kupona ekle">+</button></td></tr>`).join('')}</tbody></table>`:'<p class="note">Bu filtrelerde oyuncu yok. "En az" değerini düşürebilirsin.</p>';clampRows($('hitt'),'tbody tr',20);
}
function renderScan(){
  if(!SCAN)SCAN=scanRows();const mk=$('s-mk').value,gm=$('s-game').value,minN=Number($('s-min').value),go=$('s-go').checked,hide=$('s-inj').checked;
  const rows=SCAN.filter(r=>(!mk||r.mk===mk)&&(!gm||gameOf(r.p.team)?.home===gm)&&r.n>=minN&&(!go||r.a.tag==='go')&&(!hide||(r.inj?.[0]!=='OUT'&&r.mis<2))).sort((a,b)=>b.a.ev-a.a.ev);
    $('scan-note').textContent=`${SCAN.length} barem tarandı, ${rows.length} satır gösteriliyor. Karar, model ile oranın yarı yarıya karışımına göre verilir. Yine de oynamadan önce oyuncuya tıklayıp kontrol et.`;
  $('scan').innerHTML=rows.length?`<table><thead><tr><th class="l">Oyuncu</th><th class="l">Maç</th><th class="l">Bahis</th><th>Oran</th><th>Model</th><th>Düzeltilmiş</th><th>Değer</th><th>Beklenti</th><th>L10</th><th>Rakip</th><th>Maç</th><th class="l">Not</th></tr></thead><tbody>${rows.slice(0,80).map(r=>{const tags=[];if(r.inj)tags.push(r.inj[0]);if(r.mis>=1)tags.push(`son ${r.mis} maç yok`);if(r.big)tags.push('kopabilir');if(r.role==='st')tags.push('ilk 5');return `<tr class="click" data-p="${r.id}" data-m="${r.mk}" tabindex="0"><td>${esc(r.p.name)}</td><td class="l">${r.p.team} – ${r.opp} · ${r.ev?tm(r.ev.d*1000):''}</td><td class="l"><b>${MK[r.mk].label} ${r.l.n}+</b></td><td>${fmt(r.l.odd,2)}</td><td>${pct(r.a.model)}</td><td>${pct(r.a.w)}</td><td class="${r.a.ev>0?'pos':'neg'}">${r.a.ev>=0?'+':''}${fmt(r.a.ev*100,0)}%</td><td>${fmt(r.mu)}</td><td>${r.hr.h}/${r.hr.n}</td><td>${r.rk??'–'}/30</td><td>${r.n}</td><td class="l">${esc(tags.join(' · '))}</td></tr>`}).join('')}</tbody></table>`:(SCAN.length?'<p class="note">Bu filtrelerde bahis yok. "Sadece Oynanır" seçeneğini kapatıp bakabilirsin.</p>':'<p class="note">Henüz barem yok. Yukarıya iddaa baremlerini yapıştır, site hepsini hesaplayıp sıralasın.</p>');
}

/* --- Sorgu sekmesi (eski <script id="qry-ui">) --- */

var QRY_INIT=false,QB=null,QCH=[],QSD=undefined,QSA=0;
function qq(id){return document.getElementById(id)}
function qryStarts(){
  if(QSD===undefined){QSD=null;fetch('starts-2526.json',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(j=>{if(!j||!j.rows||!j.dates)return;const set=new Set(j.rows.map(r=>r[0]+'|'+j.dates[r[1]])),ds=new Set(j.dates);QSD={set,ds};QSA=0;if(!qq('view-qry').hidden)renderQry()}).catch(()=>{})}
  const n=Object.keys(HIST).length;
  if(QSD&&n&&QSA!==n){for(const id in HIST)HIST[id].forEach(g=>{if(QSD.ds.has(g.ds))g.gs=QSD.set.has(id+'|'+g.ds)?1:0});QSA=n}
}
function qryZ(ds){return ds<'2026-08-01'?'L':'C'}
function qryBuild(){
  const key=Object.keys(HIST).length+'|'+Object.keys(byP).length;
  if(QB&&QB.key===key)return QB;
  const ros={},span={},tm={};
  const add=(id,g)=>{
    if(!(g.min>0))return;
    id=Number(id);const z=qryZ(g.ds);
    (ros[g.t+'|'+g.ds]??=new Set()).add(id);
    const k=z+'|'+g.t+'|'+id,s=span[k];
    if(!s){span[k]={a:g.ds,b:g.ds,n:1,m:g.min,t:g.t};(tm[z+'|'+g.t]??=[]).push(id)}
    else{if(g.ds<s.a)s.a=g.ds;if(g.ds>s.b)s.b=g.ds;s.n++;s.m+=g.min}
  };
  for(const id in byP)byP[id].forEach(g=>add(id,g));
  for(const id in HIST)HIST[id].forEach(g=>add(id,g));
  const SB={L:['2025-10-01','2026-07-01'],C:['2026-08-01','2027-07-01']},pt={};
  for(const k in span){const q=k.split('|');(pt[q[0]+'|'+q[2]]??=[]).push(span[k])}
  for(const key in pt){const arr=pt[key].sort((x,y)=>x.a<y.a?-1:1),z=key[0];
    const pid=Number(key.slice(2)),la=arr[arr.length-1];
    if(z==='C'){arr[0].a=SB[z][0];if(P[pid]&&P[pid].team===la.t)la.b=SB[z][1]}
    else{if(arr[0].n>=15)arr[0].a=SB[z][0];if(la.n>=15)la.b=SB[z][1]}}
  QB={key,ros,span,tm};return QB;
}
function qryName(id){return P[id]?P[id].name:'#'+id+' (adı yok)'}
function qryMates(pid,ss){
  const B=qryBuild(),groups=[],seen={};
  const rows=[];
  if(ss!=='last')(byP[pid]||[]).forEach(g=>{if(g.min>0)rows.push('C|'+g.t)});
  if(ss!=='cur')(HIST[pid]||[]).forEach(g=>{if(g.min>0)rows.push('L|'+g.t)});
  rows.forEach(k=>{seen[k]=1});
  Object.keys(seen).sort().reverse().forEach(zt=>{
    const list=(B.tm[zt]||[]).filter(id=>id!==Number(pid)).map(id=>{const s=B.span[zt+'|'+id];return {id,n:s.n,m:s.m}}).filter(x=>x.n>=3);
    list.sort((a,b)=>(P[b.id]?1:0)-(P[a.id]?1:0)||b.m-a.m);
    if(list.length)groups.push({label:(zt[0]==='C'?'Bu sezon':(histSeason||'Geçen sezon'))+' · '+zt.slice(2),list});
  });
  return groups;
}
function qryFillMates(){
  const pid=qryPid(),sel=qq('q-tm');
  if(!pid){sel.innerHTML='<option value="">Seç</option>';return}
  const gr=qryMates(pid,qq('q-ss').value),taken=new Set(QCH.map(c=>c.id));
  sel.innerHTML='<option value="">Seç</option>'+gr.map(g=>{const l=g.list.filter(x=>!taken.has(x.id));return l.length?'<optgroup label="'+g.label+'">'+l.map(x=>'<option value="'+x.id+'">'+qryName(x.id).replace(/</g,'&lt;')+' ('+x.n+' maç)</option>').join('')+'</optgroup>':''}).join('');
  sel.value='';
}
function qryChips(){
  qq('q-chips').innerHTML=QCH.map(c=>'<span style="display:inline-flex;gap:2px;margin-right:6px"><button class="chip-btn" data-qm="'+c.id+'" aria-pressed="true" title="Oynarken / yokken arasında geçiş">'+qryName(c.id).replace(/</g,'&lt;')+' · '+(c.mode==='out'?'Yokken':'Oynarken')+'</button><button class="chip-btn" data-qx="'+c.id+'" aria-label="Kaldır">×</button></span>').join('');
}
function qryInit(){
  if(QRY_INIT)return;QRY_INIT=true;
  qq('q-pll').innerHTML=Object.values(P).map(p=>p.name).sort().map(n=>'<option value="'+n.replace(/"/g,'&quot;')+'"></option>').join('');
  qq('q-mk').innerHTML=Object.keys(MK).map(k=>'<option value="'+k+'">'+MK[k].label+'</option>').join('');
  qq('q-op').innerHTML='<option value="">Hepsi</option>'+(D.teams||[]).slice().sort().map(t=>'<option value="'+t+'">'+t+'</option>').join('');
  ['q-mk','q-st','q-lc','q-op','q-b2','q-rg'].forEach(id=>qq(id).addEventListener('change',renderQry));
  qq('q-ln').addEventListener('input',renderQry);
  qq('q-pl').addEventListener('input',()=>{QCH=[];qryChips();qryFillMates();renderQry()});
  qq('q-ss').addEventListener('change',()=>{qryFillMates();renderQry()});
  qq('q-tm').addEventListener('change',()=>{const id=Number(qq('q-tm').value);if(id&&!QCH.some(c=>c.id===id))QCH.push({id,mode:'out'});qryChips();qryFillMates();renderQry()});
  qq('q-chips').addEventListener('click',e=>{const m=e.target.closest('[data-qm]'),x=e.target.closest('[data-qx]');if(m){const c=QCH.find(c=>c.id===Number(m.dataset.qm));if(c)c.mode=c.mode==='out'?'with':'out'}else if(x){QCH=QCH.filter(c=>c.id!==Number(x.dataset.qx))}else return;qryChips();qryFillMates();renderQry()});
  if(S.pid&&P[S.pid])qq('q-pl').value=P[S.pid].name;
  qryFillMates();
}
function qryPid(){const v=qq('q-pl').value;if(!v)return null;const k=norm(v);return byName[ALIAS[k]||k]||null}
function qryVal(g,cols){let s=0;for(const c of cols){const v=g[c];if(v==null)return null;s+=v}return s}
function qryAvg(a,cols){return a.length?(a.reduce((x,g)=>x+qryVal(g,cols),0)/a.length).toFixed(1):'-'}
function renderQry(){
  qryInit();qryStarts();
  const note=qq('q-note'),kpi=qq('q-kpi'),bars=qq('q-bars'),tab=qq('q-tab'),cmp=qq('q-cmp'),ttl=qq('q-ttl'),cth=qq('q-ct');
  const pid=qryPid();
  cmp.innerHTML='';
  if(!pid){ttl.textContent='';note.textContent='Listeden bir oyuncu seç.';kpi.innerHTML='';bars.innerHTML='';cth.innerHTML='';qq('q-ch').hidden=true;tab.innerHTML='';return}
  const ss=qq('q-ss').value,mk=qq('q-mk').value,st=qq('q-st').value,lc=qq('q-lc').value,op=qq('q-op').value,b2=qq('q-b2').value,rg=qq('q-rg').value;
  const line=parseFloat(String(qq('q-ln').value).replace(',','.'));
  const cols=MK[mk].c;
  let all=[];
  if(ss!=='last')(byP[pid]||[]).forEach(g=>all.push(Object.assign({},g,{sz:'cur'})));
  if(ss!=='cur')(HIST[pid]||[]).forEach(g=>all.push(Object.assign({},g,{sz:'last'})));
  all.forEach(g=>{g.sv=g.start!=null?g.start:(g.gs!=null?g.gs:null)});
  all.sort((a,b)=>a.ds<b.ds?-1:a.ds>b.ds?1:0);
  let noStart=0;
  let f=all.filter(g=>{
    if(g.min==null||g.min<=0)return false;
    if(st!=='all'){if(g.sv==null){noStart++;return false}if(st==='s'&&g.sv!==1)return false;if(st==='b'&&g.sv===1)return false}
    if(lc==='h'&&g.home!==1)return false;
    if(lc==='a'&&g.home===1)return false;
    if(op&&g.o!==op)return false;
    if(b2!=='all'){const y=dayAdd(g.ds,-1),was=teamDS(g.t).has(y);if(b2==='b2b'&&!was)return false;if(b2==='rest'&&was)return false}
    return qryVal(g,cols)!=null;
  });
  let mnote='';
  if(QCH.length){
    const B=qryBuild(),lab=QCH.map(c=>qryName(c.id)+(c.mode==='out'?' yokken':' oynarken')).join(' + ');
    const valid=[],hit=[];
    f.forEach(g=>{
      const z=qryZ(g.ds);let ok=true,all=true;
      for(const c of QCH){const s=B.span[z+'|'+g.t+'|'+c.id];if(!s||g.ds<s.a||g.ds>s.b){ok=false;break}const r=B.ros[g.t+'|'+g.ds],pl=!!(r&&r.has(c.id));if((c.mode==='with')!==pl)all=false}
      if(ok){valid.push(g);if(all)hit.push(g)}
    });
    const miss=valid.filter(g=>hit.indexOf(g)<0);
    cmp.innerHTML='<div class="hit"><small>'+lab+'</small><b>'+qryAvg(hit,cols)+'</b><span>'+MK[mk].label+' ort. · '+hit.length+' maç</span></div><div><small>Diğer maçlar (takım arkadaşları takımdayken)</small><b>'+qryAvg(miss,cols)+'</b><span>'+MK[mk].label+' ort. · '+miss.length+' maç</span></div>';
    f=hit;mnote=' · '+lab;
  }
  if(rg==='f5')f=f.slice(0,5);else if(rg==='l5')f=f.slice(-5);else if(rg==='l10')f=f.slice(-10);else if(rg==='l20')f=f.slice(-20);
  const p=P[pid];
  let nt=MK[mk].label+' · '+f.length+' maç'+mnote;
  if(noStart)nt+=' · geçen sezonun '+noStart+' maçı ilk 5 verisi olmadığı için filtreye girmedi';
  ttl.textContent=p.name;note.textContent=nt;
  if(!f.length){kpi.innerHTML='';bars.innerHTML='';cth.innerHTML='';qq('q-ch').hidden=true;tab.innerHTML='<div class="qempty">Bu filtrelerle maç yok.</div>';return}
  qq('q-ch').hidden=false;
  const vals=f.map(g=>qryVal(g,cols));
  const avg=vals.reduce((a,b)=>a+b,0)/vals.length;
  const mn2=f.reduce((a,g)=>a+g.min,0)/f.length;
  const hasLine=isFinite(line);
  const over=hasLine?vals.filter(v=>v>line).length:0;
  const sorted=vals.slice().sort((a,b)=>a-b),mid=sorted.length%2?sorted[(sorted.length-1)/2]:(sorted[sorted.length/2-1]+sorted[sorted.length/2])/2;
  const pc=hasLine?Math.round(over/f.length*100):0;
  kpi.innerHTML='<div class="k1"><b>'+f.length+'</b><span>Maç</span></div><div class="k2"><b>'+avg.toFixed(1)+'</b><span>Ortalama '+MK[mk].label+' · medyan '+mid+'</span></div><div class="'+(hasLine?(pc>=50?'g':'r'):'')+'"><b>'+(hasLine?'%'+pc:'-')+'</b><span>'+(hasLine?'Çizgiyi geçti ('+over+'/'+f.length+')':'Çizgi gir')+'</span></div><div><b>'+mn2.toFixed(1)+'</b><span>Ort. dakika</span></div>';
  const shown=f.slice(-30),mx=Math.max.apply(null,shown.map(g=>qryVal(g,cols)).concat(hasLine?[line]:[]),1);
  cth.innerHTML='<span>Son '+shown.length+' maç (eskiden yeniye)</span><span>'+(hasLine?'<em class="o">Üst</em><em class="u">Alt</em>':'<em>'+MK[mk].label+'</em>')+'</span>';
  bars.innerHTML=(hasLine?'<div class="qline" style="bottom:'+(line/mx*84)+'px"><span>'+line+'</span></div>':'')+shown.map(g=>{const v=qryVal(g,cols);return '<i title="'+g.ds+' · '+v+'" class="'+(hasLine?(v>line?'o':'u'):'')+'" style="height:'+Math.max(3,v/mx*84)+'px"></i>'}).join('');
  const cs=[['pts','PTS'],['reb','REB'],['ast','AST'],['fg3m','3PM'],['stl','STL'],['blk','BLK']];
  const rows=f.slice().reverse().map(g=>{
    const role=g.sv==null?'-':g.sv===1?'<span class="qp s">İlk 5</span>':'<span class="qp b">Yedek</span>';
    const v=qryVal(g,cols);
    return '<tr><td class="l">'+g.ds+(g.sz==='last'?' <small>'+(histSeason||'geçen')+'</small>':'')+'</td><td>'+(g.home===1?'':'@')+g.o+'</td><td>'+role+'</td><td>'+g.min+'</td>'+cs.map(c=>'<td'+(cols.indexOf(c[0])>=0?' class="qs"':'')+'>'+(g[c[0]]==null?'-':g[c[0]])+'</td>').join('')+(hasLine?'<td><span class="qp '+(v>line?'o':'u')+'">'+(v>line?'Üst':'Alt')+'</span></td>':'')+'</tr>'}).join('');
  tab.innerHTML='<table><thead><tr><th class="l">Tarih</th><th>Rakip</th><th>Rol</th><th>Dk</th>'+cs.map(c=>'<th>'+c[1]+'</th>').join('')+(hasLine?'<th>Çizgi</th>':'')+'</tr></thead><tbody>'+rows+'</tbody></table>';
}

