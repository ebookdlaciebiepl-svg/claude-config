// Rolka RBS przed/po + dzień/wieczór: node build.js plik.json [--preview=t1,t2,...]
// Nowa rolka: skopiuj przyklad_rolka_dziennoc.json, podmień pokoje/zdjęcia/teksty; pokój z "noc": null dostaje syntetyczny wieczór.
// Ścieżki względne w JSON (imgDir, logo, logoEnd, qr, music.file, out, cover, sheet) liczone są względem pliku JSON.
const fs = require('fs'), path = require('path'), { execFileSync, spawnSync } = require('child_process');
const { chromium } = require('playwright');
const jsQR = require('jsqr'), { PNG } = require('pngjs');

const DIR = __dirname, FONTS_DIR = path.join(DIR, 'fonts');
const cfgPath = path.resolve(process.argv[2] || 'rolka_dziennoc.json');
const JD = path.dirname(cfgPath), cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
cfg.imgDir = 'file://' + path.resolve(JD, cfg.imgDir); cfg.logo = 'file://' + path.resolve(JD, cfg.logo); if (cfg.logoEnd) cfg.logoEnd = 'file://' + path.resolve(JD, cfg.logoEnd); cfg.qr = 'file://' + path.resolve(JD, cfg.qr);
const FPS = 30, WORKERS = 3;
const WORK = path.join(DIR, 'work', path.basename(cfgPath, '.json')); fs.mkdirSync(WORK, { recursive: true });
const ff = (...a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a], { stdio: ['ignore', 'pipe', 'inherit'] });
const preview = (process.argv.find((a) => a.startsWith('--preview=')) || '').slice(10);

const font = (fam, file, w) => ['latin', 'latin-ext'].map((s) => `@font-face{font-family:'${fam}';font-weight:${w};src:url('file://${path.join(FONTS_DIR, file.replace('SUB', s))}') format('woff2')}`).join('');
const FONTS = [500, 700, 800, 900].map((w) => font('Montserrat', `montserrat-SUB-${w}-normal.woff2`, w)).join('') + font('Anton', 'anton-SUB-400-normal.woff2', 400);
const html = `<!doctype html><html><head><meta charset="utf-8"><style>${FONTS}${fs.readFileSync(path.join(DIR, 'style.css'), 'utf8')}</style></head><body>
<div id="root"><div id="content"></div></div>
<img id="clogo" src="${cfg.logo}">
<script>const CFG=${JSON.stringify(cfg)};</script><script src="file://${path.join(DIR, 'page.js')}"></script></body></html>`;
const htmlPath = path.join(WORK, 'page.html'); fs.writeFileSync(htmlPath, html);

async function openPage(browser) {
  const p = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', (e) => { console.error('BŁĄD STRONY', e); process.exit(1); });
  await p.goto('file://' + htmlPath);
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map((i) => i.decode().catch(() => { throw new Error('brak obrazu ' + i.src); }))); });
  return p;
}

(async () => {
  const browser = await chromium.launch({ args: ['--disable-web-security', '--allow-file-access-from-files'] });
  const first = await openPage(browser);
  const info = await first.evaluate(() => ({ total: window.TOTAL, scenes: window.SCENES }));
  const T = +info.total.toFixed(3), N = Math.round(T * FPS);
  fs.writeFileSync(path.join(WORK, 'sceny.json'), JSON.stringify(info, null, 1));
  console.log('długość', T, 's, klatek', N);

  if (preview) { // szybki podgląd wybranych chwil
    for (const t of preview.split(',').map(Number)) { await first.evaluate((x) => window.seek(x), t); await first.screenshot({ path: path.join(WORK, `prev_${t}.png`) }); }
    await browser.close(); return;
  }

  // 1) klatki
  const FR = path.join(WORK, 'frames'); fs.rmSync(FR, { recursive: true, force: true }); fs.mkdirSync(FR);
  const pages = [first]; for (let k = 1; k < WORKERS; k++) pages.push(await openPage(browser));
  let done = 0;
  await Promise.all(pages.map(async (p, k) => {
    for (let i = k; i < N; i += WORKERS) {
      await p.evaluate((x) => window.seek(x), i / FPS);
      await p.screenshot({ path: path.join(FR, String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 93 });
      if (++done % 150 === 0) console.log('klatki', done, '/', N);
    }
  }));
  await browser.close();

  // 2) dźwięk: muzyka (loudnorm -16 LUFS dwuprzebiegowo -> volume -> fade) + SFX wg osi czasu scen
  execFileSync(path.join(DIR, 'make_sfx.sh'));
  const m = cfg.music, mus = path.join(WORK, 'music.wav');
  const pre = ['-ss', String(m.start || 0), '-t', String(T), '-i', path.resolve(JD, m.file)];
  const st = spawnSync('ffmpeg', ['-hide_banner', ...pre, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  const j = JSON.parse(st.slice(st.lastIndexOf('{'), st.lastIndexOf('}') + 1));
  ff(...pre, '-af', `loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true,volume=${m.volume},afade=t=in:d=${m.fadeIn},afade=t=out:st=${T - m.fadeOut}:d=${m.fadeOut}`, '-ar', '48000', '-ac', '2', mus);
  // bez szumowych efektów (whoosh usunięty); akcent przejścia i wysokość klik/pop/dzwonka z JSON (rooms[].accent, rooms[].pitch)
  const V = Object.assign({ click: 0.12, pop: 0.06, chime: 0.06, chime2: 0.07, drop: 0.08, glass: 0.07, ding: 0.05, pluck: 0.08, marimba: 0.08, kalimba: 0.07, vibes: 0.07 }, cfg.sfxVol || {});
  const ev = [];
  const add = (f, at, p = 1) => { if (at >= 0 && at < T - 0.2) ev.push({ f, at, p }); };
  let ri = 0;
  info.scenes.forEach((s) => {
    const t = s.start;
    if (s.kind === 'hook') { add('click', 0.3); add('chime', 0.32); add('pop', 0.85); add('pop', 1.0, 1.06); add('pop', 1.12, 1.12); }
    if (s.kind === 'room') { const r = cfg.rooms[ri++], p = r.pitch || 1;
      add('pop', t + 0.15, p); add(r.accent, t + 1.4); add('pop', t + 1.72, p * 1.06); add('click', t + 3.45, p); add('chime', t + 3.47, p); }
    if (s.kind === 'end') { add('pop', t + 0.07); add('pop', t + 0.32, 1.06); add('pop', t + 0.72, 1.12); add('chime2', t + 0.9); }
  });
  const ins = ['-i', mus], fl = [];
  ev.forEach((e, k) => { ins.push('-i', path.join(DIR, 'sfx', e.f + '.wav')); const d = Math.round(e.at * 1000);
    fl.push(`[${k + 1}]${e.p !== 1 ? `asetrate=${Math.round(48000 * e.p)},aresample=48000,` : ''}volume=${V[e.f]},adelay=${d}|${d}[e${k}]`); });
  fs.writeFileSync(path.join(WORK, 'sfx_events.json'), JSON.stringify(ev));
  const mix = path.join(WORK, 'mix.wav');
  ff(...ins, '-filter_complex', fl.join(';') + ';[0]' + ev.map((_, k) => `[e${k}]`).join('') + `amix=inputs=${ev.length + 1}:normalize=0:duration=first[a]`, '-map', '[a]', '-ar', '48000', '-ac', '2', mix);

  // 3) wideo
  const out = path.resolve(JD, cfg.out); fs.mkdirSync(path.dirname(out), { recursive: true });
  ff('-framerate', String(FPS), '-i', path.join(FR, '%05d.jpg'), '-i', mix, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(N / FPS), '-movflags', '+faststart', out);
  // okładka, arkusz kontrolny, test QR na ostatniej klatce
  fs.copyFileSync(path.join(FR, String(Math.round(cfg.coverAt * FPS)).padStart(5, '0') + '.jpg'), path.join(WORK, 'cover.jpg'));
  ff('-i', path.join(WORK, 'cover.jpg'), path.resolve(JD, cfg.cover));
  const rs = info.scenes.filter((s) => s.kind === 'room'), es = info.scenes[info.scenes.length - 1];
  const times = [0.15, 1.5, ...rs.map((s, i) => s.start + [0.9, 2.5, 4.4][i % 3]), rs[rs.length - 1].start + 0.9, es.start + 0.8, T - 0.1];
  const sel = times.slice(0, 12).map((t) => Math.min(N - 1, Math.round(t * FPS)));
  ff(...sel.flatMap((i) => ['-i', path.join(FR, String(i).padStart(5, '0') + '.jpg')]), '-filter_complex',
    sel.map((_, k) => `[${k}]scale=360:640[v${k}]`).join(';') + ';' + sel.map((_, k) => `[v${k}]`).join('') + `xstack=inputs=${sel.length}:layout=` + sel.map((_, k) => `${(k % 6) * 360}_${Math.floor(k / 6) * 640}`).join('|'), path.resolve(JD, cfg.sheet));
  const last = path.join(WORK, 'last.png'); ff('-sseof', '-0.1', '-i', out, '-frames:v', '1', last);
  const png = PNG.sync.read(fs.readFileSync(last)); const qr = jsQR(new Uint8ClampedArray(png.data), png.width, png.height);
  console.log('QR na ostatniej klatce:', qr ? qr.data : 'NIE ODCZYTANO', qr && qr.data === cfg.qrExpect ? 'OK' : 'NIEZGODNY');
  console.log('klatki arkusza (s):', sel.map((i) => (i / FPS).toFixed(2)).join(', '));
  console.log('gotowe:', out);
})();
