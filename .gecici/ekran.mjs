// GEÇİCİ: çalıştırıcıdaki hazır Chrome'u protokolüyle sürer; paket kurulmaz.
import { spawn } from 'node:child_process'; import fs from 'node:fs';
const G = +process.argv[2] || 0, PORT = 9333 + G;
fs.mkdirSync('cikti', { recursive: true });
spawn('google-chrome', ['--headless=new', '--remote-debugging-port=' + PORT, '--no-first-run', '--hide-scrollbars', '--user-data-dir=/tmp/ch' + G, 'about:blank'], { stdio: 'ignore' });
const bekle = ms => new Promise(r => setTimeout(r, ms));
let v; for (let i = 0; i < 40 && !v; i++) { await bekle(300); try { v = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); } catch {} }
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let no = 0; const soz = new Map(), din = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const s = soz.get(d.id); soz.delete(d.id); d.error ? s[1](new Error(d.error.message)) : s[0](d.result); } else din.forEach(f => f(d)); };
const cdp = (method, params = {}, sessionId) => new Promise((a, b) => { const id = ++no; soz.set(id, [a, b]); ws.send(JSON.stringify({ id, method, params, sessionId })); });
const rapor = { tarayici: v.Browser, kosu: [] };
async function kosu(ad, yol, w, h, { azalt = false, dokunma = w < 900, anasayfa = true } = {}) {
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); const { sessionId: s } = await cdp('Target.attachToTarget', { targetId, flatten: true });
  const c = (m, p) => cdp(m, p, s), hatalar = [];
  din.push(d => { if (d.sessionId !== s) return; if (d.method === 'Runtime.exceptionThrown') hatalar.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') hatalar.push(d.params.entry.text + ' ' + (d.params.entry.url || '')); if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') hatalar.push(JSON.stringify(d.params.args)); });
  await c('Page.enable'); await c('Runtime.enable'); await c('Log.enable');
  await c('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: dokunma }); await c('Emulation.setTouchEmulationEnabled', { enabled: dokunma });
  await c('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: azalt ? 'reduce' : 'no-preference' }, ...(dokunma ? [{ name: 'hover', value: 'none' }, { name: 'pointer', value: 'coarse' }] : [])] });
  const js = async e => { const r = await c('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  const cek = async n => { const r = await c('Page.captureScreenshot', { format: 'jpeg', quality: 82 }); fs.writeFileSync(`cikti/${ad}-${n}.jpg`, Buffer.from(r.data, 'base64')); };
  await c('Page.navigate', { url: 'http://127.0.0.1:8080' + yol }); await bekle(700); if (anasayfa) await cek('0a'); await bekle(6500); await cek('0b');
  const tasan = `(()=>{const W=document.documentElement.clientWidth,o=[];document.querySelectorAll('body *').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width||(r.right<=W+1&&r.left>=-1))return;let p=e.parentElement,k=false;while(p&&p!==document.body){const c=getComputedStyle(p);if(c.overflowX!=='visible'){k=true;break}p=p.parentElement}if(!k&&!e.closest('.atla'))o.push(e.tagName+'.'+e.className+' '+Math.round(r.left)+'..'+Math.round(r.right))});return {W,sw:document.documentElement.scrollWidth,o:o.slice(0,8)}})()`;
  const sonuc = { ad, w, h, azalt, tasma: await js(tasan) };
  if (anasayfa) {
    sonuc.yigin = await js(`(()=>{const h=[...document.querySelectorAll('#harfler span')].map(e=>{const r=e.getBoundingClientRect();return [e.textContent,Math.round(r.left),Math.round(r.right),Math.round(r.top)]});return {uyur:document.getElementById('duser').className,ik:[...document.querySelectorAll('.ik')].map(e=>{const r=e.getBoundingClientRect();return [e.getAttribute('aria-label'),Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]}),h,ipucu:document.getElementById('ipucu').getBoundingClientRect().bottom,menu:[document.querySelector('.marka').getBoundingClientRect().right,document.querySelector('.menu').getBoundingClientRect().left]}})()`);
    const git = async (n, y, ms = 1100) => { await js(`(()=>{document.documentElement.style.scrollBehavior='auto';scrollTo(0,${y});})()`); await bekle(ms); await cek(n); };
    const yer = (q, p) => `(()=>{const e=document.querySelector('${q}'),r=e.getBoundingClientRect();return r.top+scrollY+(r.height-innerHeight)*${p}})()`;
    let n = 1; for (const q of ['#sandik', '#birdie']) for (const p of [.05, .5, .95]) await git(`${n++}-${q.slice(1)}${p}`, yer(q, p), 700);
    await git(`${n++}-duvar`, `document.querySelector('.duvarb').offsetTop`, 1900); await git(`${n++}-duvar2`, `document.querySelector('.duvarb').offsetTop+innerHeight*.85`, 1900); await git(`${n++}-duvar3`, `document.querySelector('.duvarb').offsetTop+innerHeight*1.7`, 1900);
    await git(`${n++}-ters`, `document.querySelector('.ters').getBoundingClientRect().top+scrollY`, 1500); await git(`${n++}-son`, 'document.body.scrollHeight', 1500); sonuc.tasmaSon = await js(tasan);
    await js(`document.querySelectorAll('.tus').forEach(t=>t.click());document.getElementById('kopya').click();document.querySelector('#liste button').click()`); await git(`${n++}-salla`, 0, 500); await js(`document.getElementById('boz').click()`); await bekle(330); await cek(`${n++}-salla2`); await bekle(5500); await cek(`${n++}-salla3`);
    sonuc.uyur = await js(`document.getElementById('duser').className`);
  }
  sonuc.hatalar = hatalar; rapor.kosu.push(sonuc); await cdp('Target.closeTarget', { targetId });
}
const isler = [['tr320', '/tr/', 320, 568], ['tr390', '/tr/', 390, 844], ['en390', '/', 390, 844], ['en820', '/', 820, 1180], ['en1440', '/', 1440, 900], ['tr1440', '/tr/', 1440, 900], ['tr844y', '/tr/', 844, 390], ['tr1920', '/tr/', 1920, 1080], ['tr390az', '/tr/', 390, 844, { azalt: true }], ['en1440az', '/', 1440, 900, { azalt: true }],
  ['tennis390', '/tennis-smash/tr/', 390, 844, { anasayfa: false }], ['padel1440', '/padel-smash/tr/', 1440, 900, { anasayfa: false }]];
for (const i of isler.filter((_, n) => n % 4 === G)) try { await kosu(...i); } catch (e) { rapor.kosu.push({ ad: i[0], coktu: String(e.stack) }); }
fs.writeFileSync(`cikti/rapor${G}.json`, JSON.stringify(rapor, null, 1)); process.exit(0);
