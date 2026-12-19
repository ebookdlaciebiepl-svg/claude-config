// Skrypt strony: buduje DOM z CFG i ustawia każdą klatkę deterministycznie przez seek(t).
/* global CFG */
const $ = (h) => { const d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild; };
const cl = (x) => Math.max(0, Math.min(1, x));
const pr = (t, a, b) => cl((t - a) / (b - a));
const eOut = (p) => 1 - Math.pow(1 - p, 3);
const eIO = (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
const eBack = (p) => { const c = 1.9, c3 = c + 1; return p <= 0 ? 0 : 1 + c3 * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const IMG = (f) => CFG.imgDir + '/' + f;

// piktogramy rysowane ręcznie (stroke = currentColor)
const S = (inner, vb = '0 0 100 100') => `<svg viewBox="${vb}" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`;
const ICON = {
  hammer: S('<path d="M30 70L62 38"/><path d="M50 26l14-10 22 22-10 14z" fill="currentColor"/><path d="M24 76l8 8"/>'),
  brush: S('<path d="M70 18l12 12-30 30-12-12z"/><path d="M40 48c-12 0-18 8-18 16 0 6-4 10-8 12 14 6 34 2 36-16"/>'),
  ruler: S('<rect x="12" y="34" width="76" height="32" rx="4"/><path d="M26 34v12M38 34v8M50 34v12M62 34v8M74 34v12"/>'),
  tiles: S('<rect x="16" y="16" width="30" height="30" rx="3"/><rect x="54" y="16" width="30" height="30" rx="3"/><rect x="16" y="54" width="30" height="30" rx="3"/><rect x="54" y="54" width="30" height="30" rx="3"/>'),
  check: S('<path d="M24 52l18 18 36-40" stroke-width="10"/>'),
  sun: S('<circle cx="50" cy="50" r="16" fill="currentColor"/><g class="rays"><path d="M50 12v10M50 78v10M12 50h10M78 50h10M23 23l7 7M70 70l7 7M23 77l7-7M70 30l7-7"/></g>'),
  moon: S('<path d="M64 18a32 32 0 1 0 18 46A26 26 0 0 1 64 18z" fill="currentColor"/>'),
  bulb: S('<path d="M36 62c-8-6-12-14-12-22a26 26 0 0 1 52 0c0 8-4 16-12 22v8H36z" fill="currentColor"/><path d="M38 80h24M42 90h16"/>'),
  door: S('<path d="M24 88V14h52v74"/><path d="M14 88h72"/><circle cx="64" cy="52" r="3" fill="currentColor"/>'),
  pin: S('<path d="M50 90S22 60 22 40a28 28 0 0 1 56 0c0 20-28 50-28 50z"/><circle cx="50" cy="40" r="10"/>'),
  phone: S('<path d="M30 14l12 18-8 8c4 10 12 18 22 22l8-8 18 12-6 16C46 82 18 54 14 20z" fill="currentColor"/>'),
  switch: S('<rect x="22" y="10" width="56" height="80" rx="10"/><rect class="lever" x="38" y="26" width="24" height="48" rx="6" fill="currentColor"/>'),
  spark: '<svg viewBox="0 0 100 100"><path d="M50 0C54 38 62 46 100 50C62 54 54 62 50 100C46 62 38 54 0 50C38 46 46 38 50 0z" fill="currentColor"/></svg>',
};

const R = document.getElementById('root');
const CT = document.getElementById('content');
const scenes = []; let T0 = 0;
const addScene = (kind, dur, el, data) => { scenes.push({ kind, start: T0, end: T0 + dur, el, data }); T0 += dur; CT.appendChild(el); };

// ---------- HOOK ----------
{
  const h = CFG.hook;
  const el = $(`<div class="scene"><img class="full" src="${IMG(h.panels[2].img)}" style="object-position:${h.panels[2].pos}">
    ${h.panels.map((p, i) => `<div class="panel" style="left:${i * 360}px"><img src="${IMG(p.img)}" style="object-position:${p.pos}"></div>`).join('')}
    <div class="div" style="left:356px"></div><div class="div" style="left:716px"></div>
    <div class="glow hookglow"></div><div class="flash"></div>
    <div class="sw">${ICON.switch}</div></div>`);
  addScene('hook', h.dur, el);
  const ui = $(`<div class="sceneui">
    ${h.panels.map((p, i) => `<div class="plab ${i ? 'y' : ''}" style="left:${i * 360 + 180}px"><span>${esc(p.label)}</span></div>`).join('')}
    <div class="cbox"><div class="kick">${esc(h.kicker)}</div><div class="big p3d hookt"><span>${esc(h.title)}</span></div><div class="sub">${esc(h.sub)}</div></div></div>`);
  R.appendChild(ui); scenes[0].ui = ui;
}
// ---------- POKOJE ----------
CFG.rooms.forEach((r) => {
  const noc = r.noc || r.po, synth = !r.noc;
  const glow = r.glow.map(([x, y]) => `radial-gradient(circle at ${x}% ${y}%, rgba(255,190,90,.95) 0, rgba(255,160,60,.45) 9%, rgba(255,140,40,0) 26%)`).join(',');
  const el = $(`<div class="scene"><div class="kb">
      <img class="przed" src="${IMG(r.przed)}" style="object-position:${r.pos.przed}">
      <img class="po" src="${IMG(r.po)}" style="object-position:${r.pos.po}">
      <img class="noc" src="${IMG(noc)}" style="object-position:${r.pos.noc || r.pos.po}">
    </div>
    <div class="dusk"></div><div class="glow" style="background:${glow}"></div>
    ${r.stars ? [0, 1, 2, 3, 4].map((k) => `<div class="star" style="left:${r.stars[0] * 10.8 + [-120, -50, 30, 90, 140][k]}px;top:${r.stars[1] * 19.2 + [-30, 40, -60, 20, -10][k]}px">${ICON.spark}</div>`).join('') : ''}
    <div class="wline"></div><div class="ring"></div><div class="flash"></div></div>`);
  addScene('room', CFG.roomDur, el, { ...r, synth });
  const ui = $(`<div class="sceneui">
    <div class="badge"><i class="b-tool">${ICON[r.tool]}</i><i class="b-check">${ICON.check}</i><i class="b-sun">${ICON.sun}</i><i class="b-moon">${ICON.moon}</i><i class="b-bulb">${ICON.bulb}</i></div>
    <div class="tag"><span>${esc(r.tagline)}</span></div>
    <div class="cbox room"><div class="kick">${esc(r.name)}</div>
      <div class="big p3d w l0"><span>PRZED</span></div><div class="big p3d l1"><span>PO · DZIEŃ</span></div><div class="big p3d l2"><span>PO · WIECZÓR</span></div>
      <div class="sub s0">${esc(CFG.subPrzed || "zdjęcie obecne")}</div><div class="sub s1">${esc(CFG.sub || "propozycja aranżacji · wizualizacja")}</div></div></div>`);
  R.appendChild(ui); scenes[scenes.length - 1].ui = ui;
});
// ---------- PLANSZA KOŃCOWA RBS ----------
{
  const e = CFG.end;
  addScene('end', e.dur, $(`<div class="scene endbg"><div class="flash"></div></div>`));
  const ui = $(`<div class="sceneui">
    <img class="elogo" src="${CFG.logoEnd || CFG.logo}"><div class="etitle p3d"><span>${esc(e.title)}</span></div>
    <div class="ecta"><span>${esc(e.cta.replace(/\*\*/g, ''))}</span></div>
    <div class="eph"><div class="ering"></div><i class="ephi">${ICON.phone}</i><span>${esc(e.phone)}</span></div>
    <div class="email">${esc(e.email)}</div>
    <div class="eqrw"><div class="eqring"></div><img class="eqr" src="${CFG.qr}"></div><div class="ecap"><span>${esc(e.qrCaption)}</span></div></div>`);
  R.appendChild(ui); scenes[scenes.length - 1].ui = ui;
}
window.TOTAL = T0;
window.SCENES = scenes.map((s) => ({ kind: s.kind, start: s.start, end: s.end, name: s.data && s.data.name }));

// ---------- animacja ----------
const q = (root, sel) => root.querySelector(sel);
const st = (el, o) => { if (el) Object.assign(el.style, o); };
const popS = (el, t, at, d = 0.42, from = 0.2) => { const p = pr(t, at, at + d); st(el, { opacity: cl(p * 3), transform: `scale(${p ? from + (1 - from) * eBack(p) : from})` }); return p; };
const popXY = (el, t, at, base, d = 0.42) => { const p = pr(t, at, at + d); st(el, { opacity: cl(p * 3), transform: `${base} scale(${p ? 0.2 + 0.8 * eBack(p) : 0.2})` }); };
const slide = (el, t, at, dx = 0, dy = 40, d = 0.4) => { const p = eOut(pr(t, at, at + d)); st(el, { opacity: p, transform: `translate(${(1 - p) * dx}px,${(1 - p) * dy}px)` }); };
const kb = (img, u, dur, dir = 1, base = 1.04) => st(img, { transform: `scale(${base + 0.08 * (u / dur)}) translate(${dir * (u / dur - 0.5) * 18}px,${(u / dur - 0.5) * -10}px)` });
const fade = (el, t, a, b) => st(el, { opacity: 1 - pr(t, a, b) });
const entry = (s, u) => { // zoom-punch + błysk na wejściu sceny
  const kbx = q(s.el, '.kb'); const p = eOut(pr(u, 0, 0.35));
  if (kbx) st(kbx, { transform: `scale(${1.14 - 0.14 * p})` });
  st(q(s.el, '.flash'), { opacity: 0.55 * (1 - pr(u, 0, 0.28)) });
};

function seekHook(s, u) {
  const el = s.el, ui = s.ui;
  const dark = u < 0.3 ? 0.07 : 0.07 + 0.93 * eOut(pr(u, 0.3, 0.55));
  st(q(el, '.full'), { filter: `brightness(${dark + (u > 0.3 ? 0.6 * (1 - pr(u, 0.3, 0.7)) : 0)})`, transform: `scale(${1.08 - 0.04 * pr(u, 0, 2.8)})` });
  st(q(el, '.flash'), { opacity: u < 0.3 ? 0 : 0.75 * (1 - pr(u, 0.3, 0.55)) });
  const sw = q(el, '.sw'); const ps = pr(u, 0, 0.25), out = pr(u, 0.45, 0.7);
  st(sw, { opacity: cl(ps * 3) * (1 - out), transform: `translate(-50%,-50%) scale(${(0.3 + 0.7 * eBack(ps)) * (1 + 0.5 * out)})`, color: u >= 0.3 ? '#F2C94C' : '#cfc8b8' });
  st(q(sw, '.lever'), { transform: `translateY(${u >= 0.3 ? -10 : 10}px)` });
  el.querySelectorAll('.panel').forEach((p, i) => {
    const w = eOut(pr(u, 0.45 + i * 0.15, 0.85 + i * 0.15));
    st(p, { clipPath: `inset(0 0 ${(1 - w) * 100}% 0)` }); kb(q(p, 'img'), u, 2.8, i % 2 ? -1 : 1, 1.02);
  });
  el.querySelectorAll('.div').forEach((d, i) => st(d, { transform: `scaleY(${eOut(pr(u, 0.6 + i * 0.15, 1.0 + i * 0.15))})` }));
  st(q(el, '.hookglow'), { opacity: u < 0.3 ? 0 : 0.35 + 0.15 * Math.sin(u * 6) });
  ui.querySelectorAll('.plab').forEach((l, i) => popXY(l, u, 0.85 + i * 0.15, 'translateX(-50%)'));
  slide(q(ui, '.cbox'), u, 0.8, 0, 120, 0.35);
  slide(q(ui, '.kick'), u, 0.95, -60, 0);
  popS(q(ui, '.hookt'), u, 1.1, 0.5, 0.1);
  slide(q(ui, '.sub'), u, 1.35, 0, 20);
}

function seekRoom(s, u) {
  const el = s.el, ui = s.ui, r = s.data, D = CFG.roomDur;
  const P1 = 1.4, P2 = 1.9, D1 = 3.0, L = 3.45;
  entry(s, u);
  const przed = q(el, '.przed'), po = q(el, '.po'), noc = q(el, '.noc');
  kb(przed, u, D, 1); kb(po, u, D, -1); kb(noc, u, D, -1);
  // przed -> po
  const w = eIO(pr(u, P1, P2)); const line = q(el, '.wline'), ring = q(el, '.ring');
  st(line, { opacity: 0 }); st(ring, { opacity: 0 });
  let clip = 'none', poOp = 1;
  if (r.fx === 'wipeX') { clip = `inset(0 ${(1 - w) * 100}% 0 0)`; st(line, { opacity: w > 0 && w < 1 ? 1 : 0, left: `${w * 1080 - 5}px`, top: 0, width: '10px', height: '1920px' }); }
  if (r.fx === 'wipeXr') { clip = `inset(0 0 0 ${(1 - w) * 100}%)`; st(line, { opacity: w > 0 && w < 1 ? 1 : 0, left: `${(1 - w) * 1080 - 5}px`, top: 0, width: '10px', height: '1920px' }); }
  if (r.fx === 'wipeY') { clip = `inset(0 0 ${(1 - w) * 100}% 0)`; st(line, { opacity: w > 0 && w < 1 ? 1 : 0, top: `${w * 1920 - 5}px`, left: 0, width: '1080px', height: '10px' }); }
  if (r.fx === 'circle') {
    const [cx, cy] = r.circleAt || [50, 45]; const rad = w * 1250;
    clip = `circle(${rad}px at ${cx}% ${cy}%)`;
    st(ring, { opacity: w > 0 && w < 1 ? 1 : 0, left: `${cx * 10.8 - rad}px`, top: `${cy * 19.2 - rad}px`, width: `${2 * rad}px`, height: `${2 * rad}px` });
  }
  let punch = 1;
  if (r.fx === 'flash') { poOp = u >= P1 + 0.15 ? 1 : 0; punch = 1 + 0.2 * (1 - eOut(pr(u, P1 + 0.15, P2 + 0.1))); }
  st(po, { clipPath: r.fx === 'flash' ? 'none' : clip, opacity: u < P1 ? 0 : poOp, transform: po.style.transform + ` scale(${punch})` });
  const fl = r.fx === 'flash' ? 0.9 * (1 - pr(u, P1 + 0.15, P1 + 0.5)) * (u >= P1 + 0.1 ? 1 : pr(u, P1, P1 + 0.1)) : 0;
  if (u > 0.35) st(q(el, '.flash'), { opacity: fl });
  // dzień -> wieczór: ściemnienie, klik, rozbłysk lamp
  const dusk = u < L ? 0.62 * eIO(pr(u, D1, L)) : (r.synth ? 0.62 - 0.4 * eOut(pr(u, L, L + 0.4)) : 0.62 * (1 - eOut(pr(u, L, L + 0.35))));
  st(q(el, '.dusk'), { opacity: dusk });
  const on = u >= L; const bloom = on ? 1 - eOut(pr(u, L, L + 0.6)) : 0;
  st(noc, { opacity: on ? (r.synth ? 1 : eOut(pr(u, L, L + 0.2))) : 0,
    filter: (r.synth ? 'brightness(.7) saturate(1.25) sepia(.28) contrast(1.08)' : '') + ` brightness(${1 + 0.55 * bloom})` });
  st(q(el, '.glow'), { opacity: on ? 0.4 + 0.6 * bloom + 0.06 * Math.sin(u * 9) : 0 });
  el.querySelectorAll('.star').forEach((x, k) => st(x, { opacity: on ? 0.5 + 0.5 * Math.sin(u * 7 + k * 1.7) : 0, transform: `scale(${0.6 + 0.4 * Math.sin(u * 5 + k)})` }));
  // napisy
  slide(q(ui, '.cbox'), u, 0, 0, 90, 0.35);
  slide(q(ui, '.kick'), u, 0.1, -60, 0, 0.3);
  const l0 = q(ui, '.l0'); popS(l0, u, 0.12, 0.42, 0.3); if (u > P1 + 0.15) st(l0, { opacity: 1 - pr(u, P1 + 0.15, P1 + 0.3) });
  const l1 = q(ui, '.l1'); popS(l1, u, P1 + 0.3, 0.42, 0.15); if (u > L - 0.1) st(l1, { opacity: 1 - pr(u, L - 0.1, L) });
  popS(q(ui, '.l2'), u, L + 0.02, 0.45, 0.15);
  const s0 = q(ui, '.s0'); slide(s0, u, 0.25, 0, 16, 0.3); if (u > P1 + 0.15) st(s0, { opacity: 1 - pr(u, P1 + 0.15, P1 + 0.3) }); // PRZED: stan bieżący
  slide(q(ui, '.s1'), u, P1 + 0.3, 0, 16, 0.3); // PO: propozycja aranżacji · wizualizacja
  popXY(q(ui, '.tag'), u, P1 + 0.45, 'translateX(-50%)', 0.45);
  // piktogram w rogu
  const B = ui.querySelector('.badge'); popS(B, u, 0.15, 0.4, 0.3);
  const ic = (c, a, b) => { const e = q(B, c); const pin = pr(u, a, a + 0.3), pout = b ? pr(u, b, b + 0.2) : 0; st(e, { opacity: cl(pin * 3) * (1 - pout), transform: `scale(${(0.3 + 0.7 * eBack(pin)) * (1 - 0.5 * pout)}) rotate(${(1 - pin) * -90 + pout * 90}deg)` }); };
  ic('.b-tool', 0.15, P1); ic('.b-check', P1, P2 + 0.05); ic('.b-sun', P2 + 0.1, D1 + 0.1); ic('.b-moon', D1 + 0.15, L); ic('.b-bulb', L, null);
  st(q(B, '.b-sun .rays'), { transform: `rotate(${u * 60}deg)`, transformOrigin: '50px 50px' });
  st(B, { boxShadow: on ? `0 0 ${30 + 40 * bloom + 10 * Math.sin(u * 8)}px ${8 + 14 * bloom}px rgba(255,200,60,.75)` : '0 8px 24px rgba(0,0,0,.45)' });
}

function seekEnd(s, u) {
  st(q(s.el, '.flash'), { opacity: 0.5 * (1 - pr(u, 0, 0.28)) });
  const ui = s.ui;
  popS(q(ui, '.elogo'), u, 0.05, 0.5, 0.2);
  popS(q(ui, '.etitle'), u, 0.3, 0.5, 0.1);
  slide(q(ui, '.ecta'), u, 0.55, 0, 24);
  const ph = q(ui, '.eph'); const pp = pr(u, 0.7, 1.15); st(ph, { opacity: cl(pp * 3), transform: `translateX(-50%) scale(${pp ? (0.2 + 0.8 * eBack(pp)) * (1 + 0.03 * Math.sin(Math.max(0, u - 1.15) * 6)) : 0.2})` });
  const rp = u > 1.15 ? ((u - 1.15) % 0.9) / 0.9 : 0; st(q(ui, '.ering'), { opacity: u > 1.15 ? 0.8 * (1 - rp) : 0, transform: `scale(${1 + 0.15 * rp})` });
  st(q(ui, '.ephi'), { transform: `rotate(${u > 1.2 && Math.sin(u * 3) > 0 ? 12 * Math.sin(u * 30) : 0}deg)` });
  slide(q(ui, '.email'), u, 0.95, 0, 20);
  slide(q(ui, '.eqrw'), u, 0.85, 0, 120, 0.45); // QR nieruchomy od ~1,3 s do końca
  const qp = u > 1.4 ? ((u - 1.4) % 1.1) / 1.1 : 0; st(q(ui, '.eqring'), { opacity: u > 1.4 ? 0.9 * (1 - qp) : 0, transform: `scale(${1 + 0.12 * qp})` });
  slide(q(ui, '.ecap'), u, 1.1, 0, 14);
}
const FN = { hook: seekHook, room: seekRoom, end: seekEnd };
window.seek = (t) => {
  scenes.forEach((s) => {
    const on = t >= s.start && (t < s.end || s === scenes[scenes.length - 1]);
    s.el.style.display = on ? 'block' : 'none'; if (s.ui) s.ui.style.display = on ? 'block' : 'none';
    if (on) FN[s.kind](s, t - s.start);
  });
  const b = document.getElementById('clogo'); const pb = pr(t, 0.9, 1.3), endOn = t >= scenes[scenes.length - 1].start;
  st(b, { display: endOn ? 'none' : 'block', opacity: cl(pb * 3), transform: `scale(${pb ? 0.3 + 0.7 * eBack(pb) : 0.3})` });
};
