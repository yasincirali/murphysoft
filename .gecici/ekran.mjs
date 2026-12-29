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
async function kosu(ad, yol, w, h, tikla, azalt) {
  const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' }); const { sessionId: s } = await cdp('Target.attachToTarget', { targetId, flatten: true });
  const c = (m, p) => cdp(m, p, s), hatalar = []; din.push(d => { if (d.sessionId === s && d.method === 'Runtime.exceptionThrown') hatalar.push(d.params.exceptionDetails.exception?.description); });
  await c('Page.enable'); await c('Runtime.enable'); await c('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 900 });
  if (azalt) await c('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  const js = async e => (await c('Runtime.evaluate', { expression: e, returnByValue: true })).result.value;
  await c('Page.navigate', { url: 'http://127.0.0.1:8080' + yol }); await bekle(5000);
  const o = [], olc = k => js(`JSON.stringify({k:'${k}',ust:Math.round(document.getElementById('${k}').getBoundingClientRect().top),menu:Math.round(document.querySelector('.menu').getBoundingClientRect().bottom)})`);
  if (!tikla) o.push(await olc(yol.split('#')[1])); else for (const k of ['tennis', 'padel', 'kepler', 'tennis']) { await js(`document.documentElement.style.scrollBehavior='';scrollTo({top:0,behavior:'instant'})`); await bekle(400); await js(`document.querySelector('.ik[href="#${k}"]').click()`); await bekle(3500); o.push(await olc(k)); if (k !== 'kepler') { const r = await c('Page.captureScreenshot', { format: 'jpeg', quality: 80 }); fs.writeFileSync(`cikti/${ad}-${k}${o.length}.jpg`, Buffer.from(r.data, 'base64')); } }
  rapor.kosu.push({ ad, o, hatalar }); await cdp('Target.closeTarget', { targetId });
}
const isler = [['tr390', '/tr/', 390, 844, 1], ['en1440', '/', 1440, 900, 1], ['az390', '/tr/', 390, 844, 1, 1], ['hash390', '/tr/#padel', 390, 844, 0], ['tr320', '/tr/', 320, 568, 1], ['hash1440', '/tr/#rafim', 1440, 900, 0]];
for (const i of isler.filter((_, n) => n % 4 === G)) try { await kosu(...i); } catch (e) { rapor.kosu.push({ ad: i[0], coktu: String(e.stack) }); }
fs.writeFileSync(`cikti/rapor${G}.json`, JSON.stringify(rapor)); process.exit(0);
