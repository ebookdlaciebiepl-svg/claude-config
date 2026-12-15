// Render wizualizacji 3D do JPG (2400×1800): node render.js [katalog_three]
// UKLAD=propozycja node render.js … → nowa propozycja aranżacji (plan-3d-propozycja*.jpg)
// UKLAD=luksus node render.js … → wersja premium (plan-3d-luksus*.jpg)
// aranzacja.html ładuje three.js z CDN (jsDelivr). Bez dostępu do CDN podaj lokalną kopię pakietu
// three@0.160.0 (np. z `npm pack three@0.160.0`) – zapytania do CDN zostaną obsłużone z dysku.
const http = require('http');
const fs = require('fs');
const path = require('path');
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }

const ROOT = path.resolve(__dirname, '../../../..');        // korzeń repozytorium (fonty marki w assets/)
const THREE_DIR = process.argv[2];
const OUT = path.resolve(__dirname, '..');
const TYPY = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf' };

const serwer = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPY[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => serwer.listen(0, '127.0.0.1', r));
  const port = serwer.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 2400, height: 1800 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('Błąd strony:', e.message));
  if (THREE_DIR) {
    await page.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**', route => {
      const rel = new URL(route.request().url()).pathname.replace('/npm/three@0.160.0/', '');
      route.fulfill({ path: path.join(THREE_DIR, rel), contentType: 'text/javascript' });
    });
  }
  const PROP = process.env.UKLAD === 'propozycja', LUX = process.env.UKLAD === 'luksus';
  const nazwa = LUX ? 'plan-3d-luksus' : PROP ? 'plan-3d-propozycja' : 'plan-3d-aranzacja';
  const widoki = [['1', nazwa + '.jpg'], ['2', nazwa + '-widok-2.jpg']];
  const extra = (process.env.SIATKA ? '&grid=1' : '') + (LUX ? '&layout=luksus' : PROP ? '&layout=propozycja' : '');
  for (const [v, plik] of widoki) {
    await page.goto(`http://127.0.0.1:${port}/oferty/murarska/plan/3d/aranzacja.html?view=${v}${extra}`);
    await page.waitForFunction(() => window.__gotowe === true, null, { timeout: 300000 });
    const out = process.env.SIATKA ? path.join(process.env.SIATKA, plik) : path.join(OUT, plik);
    await page.screenshot({ path: out, type: 'jpeg', quality: 92 });
    console.log('zapisano', out);
  }
  await browser.close();
  serwer.close();
})();
