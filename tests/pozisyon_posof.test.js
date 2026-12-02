// site-patches/gorunum-ana.js: posOf NBA pozisyonu + CM_POS_READY (3 Aralik 2026). Calistir: node tests/pozisyon_posof.test.js
const fs = require('fs'), assert = require('assert'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'site-patches', 'gorunum-ana.js'), 'utf8');
const a = src.indexOf('var CM_POSG=null'), b = src.indexOf('function dvpRows');
assert(a > 0 && b > a, 'blok bulunamadi');
function run(fetchImpl) {
  const calls = { clear: 0, refresh: 0 };
  const code = `var posOv={'900':'SG'};function posOf(id){return 'SF'}function clearModelCache(){calls.clear++}function refreshView(){calls.refresh++}
${src.slice(a, b)}
return {posOf:()=>posOf, ready:()=>CM_POS_READY};`;
  const api = new Function('fetch', 'calls', code)(fetchImpl, calls);
  return { api, calls };
}
const J = { g: { '2026-11-01': { 1: 'PF', 2: 'C', 3: 'PG' }, '2026-11-02': { 1: 'PF', 2: 'C' }, '2026-11-03': { 1: 'C', 2: 'C', 4: 'SG' } } };
(async () => {
  const ok = run(() => Promise.resolve({ ok: true, json: () => Promise.resolve(J) }));
  assert.strictEqual(ok.api.ready(), false);
  assert.strictEqual(ok.api.posOf()(1), 'SF'); // yuklenmeden eski tahmin
  await new Promise(r => setTimeout(r, 20));
  assert.strictEqual(ok.api.ready(), true);
  assert.strictEqual(ok.api.posOf()(1), 'PF'); // 3 baslangic: PF,PF,C -> PF
  assert.strictEqual(ok.api.posOf()(2), 'C');
  assert.strictEqual(ok.api.posOf()(3), 'SF');  // 1 baslangic: eski tahmin
  assert.strictEqual(ok.api.posOf()(900), 'SG'); // elle secim her zaman onde
  assert.strictEqual(ok.calls.clear, 1); assert.strictEqual(ok.calls.refresh, 1);
  const bad = run(() => Promise.resolve({ ok: false }));
  await new Promise(r => setTimeout(r, 20));
  assert.strictEqual(bad.api.ready(), false); // yuklenemedi: bayrak false kalir (karne beklemede durur)
  assert.strictEqual(bad.api.posOf()(1), 'SF');
  const thrown = run(() => Promise.reject(new Error('x')));
  await new Promise(r => setTimeout(r, 20));
  assert.strictEqual(thrown.api.ready(), false);
  console.log('PASS pozisyon_posof');
})().catch(e => { console.error(e); process.exit(1); });
