// Motion-graphics player for Shorts. Every frame is a pure function of t: window.seek(t).
// Data: ?data=<path to film.json> (written by engine/motion.py).
const W = 1080, H = 1920;
const cv = document.getElementById('film');
const ctx = cv.getContext('2d');
const Q = new URLSearchParams(location.search);
const D = await (await fetch(Q.get('data'))).json();

// ---------------------------------------------------------------- math
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const easeIO = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const spring = (t, f = 13, d = 6) => t <= 0 ? 0 : 1 - Math.exp(-d * t) * Math.cos(f * t);
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const hash = (s) => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
const noise1 = (x, seed = 0) => { const i = Math.floor(x), f = x - i, r = (k) => rng(hash(seed + ':' + k))(); const u = f * f * (3 - 2 * f); return lerp(r(i), r(i + 1), u) * 2 - 1; };

// ---------------------------------------------------------------- themes
const THEMES = {
  dark:   { bg0: '#070a12', bg1: '#111a2e', fg: '#ffffff', acc: '#ffb21a', acc2: '#3fa9ff', sub: '#8a93a8', cap: 'IDB', capSize: 80, upper: true, capY: 1330, hud: 'label', panel: '#151c2c', line: '#2a3550' },
  heist:  { bg0: '#09080c', bg1: '#1a1016', fg: '#ffffff', acc: '#ff3b3b', acc2: '#ffb21a', sub: '#8d8590', cap: 'IDX', capSize: 66, upper: false, capY: 1320, hud: 'stats', panel: '#16131a', line: '#2c2530' },
  light:  { bg0: '#f6f1ea', bg1: '#ece4f6', fg: '#16151a', acc: '#ff5a1f', acc2: '#7a5cff', sub: '#8a8378', cap: 'IDB', capSize: 76, upper: true, capY: 1330, hud: 'top', panel: '#ffffff', line: '#e2dace' },
  doodle: { bg0: '#efe7d6', bg1: '#e8dec9', fg: '#2a2622', acc: '#e0452b', acc2: '#2f6fd6', sub: '#7a7064', cap: 'Hand', capSize: 92, upper: false, capY: 1300, hud: 'none', panel: '#fbf7ee', line: '#2a2622' },
  neon:   { bg0: '#05030c', bg1: '#120a2a', fg: '#ffffff', acc: '#19f0ff', acc2: '#ff2bd6', sub: '#7d77a8', cap: 'Unb', capSize: 64, upper: true, capY: 1330, hud: 'label', panel: '#0f0b22', line: '#2a2156' },
};
const T = Object.assign({}, THEMES[D.theme || 'dark'], D.colors || {});
const FPS = D.fps || 30;

// ---------------------------------------------------------------- assets
const IMG = {};
await Promise.all([...new Set(D.scenes.flatMap((s) => (s.els || []).filter((e) => e.src).map((e) => e.src)))].map((src) => new Promise((res) => {
  const im = new Image(); im.onload = () => { IMG[src] = im; res(); }; im.onerror = () => res(); im.src = src;
})));
await document.fonts.load('80px IDB'); await document.fonts.load('80px IDX'); await document.fonts.load('40px Mono');
await document.fonts.load('80px Hand'); await document.fonts.load('80px Unb'); await document.fonts.load('40px IM'); await document.fonts.load('40px RMono');

// grain tiles
const GRAIN = [0, 1, 2, 3].map((k) => {
  const c = document.createElement('canvas'); c.width = 270; c.height = 480;
  const g = c.getContext('2d'), id = g.createImageData(270, 480), r = rng(99 + k);
  for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  g.putImageData(id, 0, 0); return c;
});

// ---------------------------------------------------------------- draw helpers
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function font(f, size, weight = '') { ctx.font = `${weight} ${size}px ${f}`.trim(); }
function glow(color, blur) { ctx.shadowColor = color; ctx.shadowBlur = blur; }
function noGlow() { ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; }
function alphaCol(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }
function textW(s) { return ctx.measureText(s).width; }
function wobbleLine(pts, seed, t, amp = 3) { // hand-drawn line that "boils" 8 times a second
  const b = Math.floor(t * 8); ctx.beginPath();
  pts.forEach(([x, y], i) => { const r = rng(hash(seed + ':' + b + ':' + i)); const px = x + (r() - .5) * amp, py = y + (r() - .5) * amp; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
}

// ---------------------------------------------------------------- timing
const SC = D.scenes;
const WORDS = D.words || [];
const AMP = D.amp || [];
const ampAt = (t) => AMP[Math.max(0, Math.min(AMP.length - 1, Math.round(t * FPS)))] || 0;
function sceneAt(t) { let i = 0; for (let k = 0; k < SC.length; k++) if (t >= SC[k].t0 - 0.12) i = k; return i; }

// ---------------------------------------------------------------- backgrounds
function background(t, si) {
  const s = SC[si], tint = s.tint || T.acc2;
  if (D.theme === 'light') {
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, T.bg0); g.addColorStop(1, T.bg1); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    for (let k = 0; k < 3; k++) { // soft pastel blobs drifting
      const x = W * (.2 + .6 * (.5 + .5 * Math.sin(t * .15 + k * 2.1))), y = H * (.25 + .5 * (.5 + .5 * Math.cos(t * .11 + k * 1.7)));
      const rg = ctx.createRadialGradient(x, y, 0, x, y, 520); rg.addColorStop(0, alphaCol(['#ffd6c2', '#d9ccff', '#c8f0e4'][k], .55)); rg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
    }
    return;
  }
  if (D.theme === 'doodle') {
    ctx.fillStyle = T.bg0; ctx.fillRect(0, 0, W, H);
    const r = rng(7); ctx.fillStyle = 'rgba(120,100,70,0.05)';
    for (let i = 0; i < 400; i++) ctx.fillRect(r() * W, r() * H, 2 + r() * 3, 2 + r() * 3);
    return;
  }
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, T.bg0); g.addColorStop(1, T.bg1); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // colored light of the current scene, crossfading
  const prev = si > 0 ? (SC[si - 1].tint || T.acc2) : tint, k = easeOut((t - s.t0 + .12) / .6);
  for (const [col, a] of [[prev, 1 - k], [tint, k]]) {
    if (a <= 0) continue;
    const rg = ctx.createRadialGradient(W / 2, 860, 0, W / 2, 860, 760); rg.addColorStop(0, alphaCol(col, .28 * a)); rg.addColorStop(1, alphaCol(col, 0));
    ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
  }
  if (D.theme === 'neon') { // perspective grid floor
    ctx.strokeStyle = alphaCol(T.acc2, .22); ctx.lineWidth = 2;
    for (let i = -10; i <= 10; i++) { ctx.beginPath(); ctx.moveTo(W / 2 + i * 40, 1150); ctx.lineTo(W / 2 + i * 260, H); ctx.stroke(); }
    for (let j = 0; j < 12; j++) { const y = 1150 + Math.pow((j + (t * .8) % 1) / 12, 2) * (H - 1150); ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
  }
  if (D.theme === 'heist') { ctx.fillStyle = 'rgba(255,255,255,0.025)'; for (let y = (t * 40) % 6; y < H; y += 6) ctx.fillRect(0, y, W, 1); }
  // dust
  const r = rng(11);
  for (let i = 0; i < 46; i++) {
    const x0 = r() * W, y0 = r() * H, sp = 8 + r() * 20, sz = 1 + r() * 2.5;
    const y = ((y0 - t * sp) % H + H) % H, x = x0 + Math.sin(t * .4 + i) * 12;
    ctx.fillStyle = `rgba(255,255,255,${.06 + .12 * r()})`; ctx.beginPath(); ctx.arc(x, y, sz, 0, 7); ctx.fill();
  }
}

// ---------------------------------------------------------------- HUD
let prevStats = null;
function hud(t, si) {
  const s = SC[si];
  // channel watermark: barely visible, top right. No other name labels (Dima: keep videos clean)
  if (D.watermark !== false) { font('IDX', 30); ctx.fillStyle = alphaCol(D.theme === 'light' || D.theme === 'doodle' ? '#000000' : '#ffffff', .2); ctx.textAlign = 'right'; ctx.fillText(D.watermark || 'лайков', W - 70, T.hud === 'stats' && D.stats ? 420 : 300); }
  if (T.hud === 'stats' && D.stats) {
    // stat bar: values per scene, numbers tween between scenes
    const cur = s.stats || {}, pv = si > 0 ? (SC[si - 1].stats || {}) : cur, k = easeOut((t - s.t0) / .8);
    const x0 = 70, y0 = 268, w = W - 140;
    ctx.fillStyle = 'rgba(0,0,0,0.45)'; rr(x0, y0, w, 104, 18); ctx.fill(); ctx.strokeStyle = alphaCol('#ffffff', .08); ctx.lineWidth = 2; ctx.stroke();
    const cols = D.stats, cw = w / cols.length;
    cols.forEach((c, i) => {
      const x = x0 + 26 + i * cw;
      font('Mono', 20, 600); ctx.fillStyle = T.sub; ctx.textAlign = 'left'; ctx.fillText(c.label, x, y0 + 36);
      let v = cur[c.key] ?? c.value ?? '';
      if (typeof v === 'number') { const a = typeof pv[c.key] === 'number' ? pv[c.key] : v; v = Math.round(lerp(a, v, k)); if (Math.abs(v) >= 10000) v = v.toLocaleString('ru-RU').replace(/\u00a0|,/g, ' '); }
      font('Mono', 36, 800); ctx.fillStyle = c.color || T.fg;
      ctx.fillText(`${v}${c.suffix || ''}`, x, y0 + 80);
      if (c.bar) { // risk bar
        const vv = typeof v === 'number' ? v : parseFloat(String(v).replace(/ /g, '')) || 0;
        ctx.fillStyle = alphaCol('#ffffff', .12); rr(x + 110, y0 + 62, cw - 150, 10, 5); ctx.fill();
        ctx.fillStyle = T.acc; rr(x + 110, y0 + 62, (cw - 150) * clamp(vv / 100), 10, 5); ctx.fill();
      }
    });
  }
}

// ---------------------------------------------------------------- element entrance / exit
function enter(e, lt) {
  const from = e.from || 'pop', p = spring(lt, 12, 7), q = easeOut(lt / .45);
  const o = { dx: 0, dy: 0, sc: 1, a: clamp(lt / .12), rot: 0 };
  if (from === 'pop') o.sc = .35 + .65 * p;
  else if (from === 'up') o.dy = (1 - p) * 260;
  else if (from === 'down') o.dy = -(1 - p) * 260;
  else if (from === 'left') o.dx = -(1 - p) * 700;
  else if (from === 'right') o.dx = (1 - p) * 700;
  else if (from === 'drop') { o.dy = -(1 - q) * 900; o.sc = 1 + .12 * Math.max(0, Math.sin(clamp((lt - .45) / .25) * Math.PI)) * (lt > .45 ? 1 : 0); }
  else if (from === 'slam') { o.sc = 1 + 1.6 * (1 - easeOut(lt / .22)); o.rot = (e.rot || -8) * Math.PI / 180; o.a = clamp(lt / .08); }
  else if (from === 'fade') o.a = clamp(lt / .4);
  else if (from === 'none') o.a = 1;
  return o;
}

// ---------------------------------------------------------------- visual library
const V = {};
V.text = (e, lt, t) => { // kinetic headline, accent words in *stars*
  const size = e.size || 130; font(e.font || (D.theme === 'doodle' ? 'Hand' : D.theme === 'neon' ? 'Unb' : 'IDB'), size, e.font === 'Unb' || D.theme === 'neon' ? 800 : '');
  const lines = String(e.text).split('\n'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  lines.forEach((ln, li) => {
    const parts = ln.split(/(\*[^*]+\*)/).filter(Boolean); let total = 0;
    parts.forEach((p) => total += textW(p.replace(/\*/g, '')));
    let x = -total / 2; const y = (li - (lines.length - 1) / 2) * size * 1.02;
    parts.forEach((p) => {
      const acc = p.startsWith('*'), s = p.replace(/\*/g, ''), w = textW(s);
      ctx.fillStyle = acc ? (e.acc || T.acc) : (e.color || T.fg);
      if (acc && D.theme !== 'light' && D.theme !== 'doodle') glow(alphaCol(e.acc || T.acc, .6), 40);
      ctx.textAlign = 'left'; ctx.fillText(s, x, y); noGlow(); x += w;
    });
  });
  ctx.textBaseline = 'alphabetic';
};
V.chip = (e) => { // numbered chip: [01] ВОДА
  font('IDB', e.size || 46); const n = e.n || '', s = e.text || '';
  const nw = n ? textW(n) + 34 : 0, sw = textW(s), w = nw + sw + 48, h = (e.size || 46) * 1.55;
  ctx.fillStyle = 'rgba(0,0,0,0.55)'; if (D.theme === 'light' || D.theme === 'doodle') ctx.fillStyle = '#ffffff';
  rr(-w / 2, -h / 2, w, h, 16); ctx.fill(); ctx.strokeStyle = alphaCol(e.color || T.acc, .9); ctx.lineWidth = 3; ctx.stroke();
  if (n) { ctx.fillStyle = e.color || T.acc; rr(-w / 2 + 12, -h / 2 + 10, nw - 6, h - 20, 10); ctx.fill(); ctx.fillStyle = '#0b0b0b'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(n, -w / 2 + 9 + nw / 2, 3); }
  ctx.fillStyle = D.theme === 'light' || D.theme === 'doodle' ? T.fg : '#ffffff'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(s, -w / 2 + nw + 24, 3); ctx.textBaseline = 'alphabetic';
};
V.tag = (e) => { // small mono plate
  font('Mono', e.size || 28, 700); const parts = String(e.text).split('|'); const pad = 22;
  const ws = parts.map((p) => textW(p)); const w = ws.reduce((a, b) => a + b, 0) + pad * 2 * parts.length; const h = (e.size || 28) * 1.9;
  let x = -w / 2;
  parts.forEach((p, i) => {
    const bw = ws[i] + pad * 2; ctx.fillStyle = i === parts.length - 1 && parts.length > 1 ? (e.color || T.acc) : 'rgba(0,0,0,0.6)';
    if (D.theme === 'light' && !(i === parts.length - 1 && parts.length > 1)) ctx.fillStyle = '#1b1b1b';
    rr(x, -h / 2, bw, h, 8); ctx.fill(); ctx.fillStyle = i === parts.length - 1 && parts.length > 1 ? '#0b0b0b' : '#ffffff';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(p, x + bw / 2, 2); x += bw;
  });
  ctx.textBaseline = 'alphabetic';
};
V.stamp = (e, lt) => {
  font('IDB', e.size || 110); const s = e.text, w = textW(s) + 80, h = (e.size || 110) * 1.3;
  ctx.strokeStyle = e.color || T.acc; ctx.lineWidth = 12; rr(-w / 2, -h / 2, w, h, 18); ctx.stroke();
  ctx.fillStyle = e.color || T.acc; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s, 0, 6); ctx.textBaseline = 'alphabetic';
};
V.drop = (e, lt, t) => {
  const c = e.color || '#3fa9ff', b = Math.sin(t * 2) * 10; ctx.translate(0, b);
  glow(alphaCol(c, .9), 90); const g = ctx.createLinearGradient(0, -160, 0, 140); g.addColorStop(0, '#9fdcff'); g.addColorStop(1, c);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, -170); ctx.bezierCurveTo(70, -60, 120, 0, 120, 50); ctx.arc(0, 50, 120, 0, Math.PI); ctx.bezierCurveTo(-120, 0, -70, -60, 0, -170); ctx.fill(); noGlow();
  ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.beginPath(); ctx.ellipse(-48, 40, 18, 40, -.3, 0, 7); ctx.fill();
};
V.jar = (e, lt, t) => {
  const c = e.color || '#ffa31a'; glow(alphaCol(c, .8), 110);
  ctx.fillStyle = c; rr(-150, -130, 300, 300, 60); ctx.fill(); noGlow();
  const g = ctx.createLinearGradient(-150, 0, 150, 0); g.addColorStop(0, 'rgba(255,255,255,0.0)'); g.addColorStop(.25, 'rgba(255,255,255,0.35)'); g.addColorStop(.4, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; rr(-150, -130, 300, 300, 60); ctx.fill();
  ctx.fillStyle = '#7a3d12'; rr(-125, -190, 250, 70, 18); ctx.fill(); ctx.fillStyle = '#5c2c0b'; ctx.fillRect(-125, -140, 250, 14);
  if (e.label) { ctx.fillStyle = '#fff4dc'; rr(-110, -30, 220, 110, 16); ctx.fill(); font('IDB', 56); ctx.fillStyle = '#7a3d12'; ctx.textAlign = 'center'; ctx.fillText(e.label, 0, 45); }
};
V.phone = (e, lt, t) => {
  ctx.fillStyle = '#0d0f14'; rr(-170, -320, 340, 640, 54); ctx.fill(); ctx.strokeStyle = '#3a4152'; ctx.lineWidth = 8; ctx.stroke();
  const g = ctx.createLinearGradient(0, -300, 0, 300); g.addColorStop(0, e.screen || '#1f2b4d'); g.addColorStop(1, '#0d1020');
  ctx.fillStyle = g; rr(-148, -296, 296, 592, 40); ctx.fill(); ctx.fillStyle = '#000'; rr(-50, -284, 100, 26, 13); ctx.fill();
  if (e.time) { font('IDS', 74); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText(e.time, 0, -150); }
  (e.notes || []).forEach((n, i) => {
    const k = spring(lt - .3 - i * .35); if (k <= 0) return;
    ctx.save(); ctx.translate(0, -70 + i * 120); ctx.scale(k, k);
    ctx.fillStyle = 'rgba(255,255,255,0.92)'; rr(-132, -46, 264, 96, 22); ctx.fill();
    ctx.fillStyle = e.color || T.acc; rr(-118, -30, 44, 44, 12); ctx.fill();
    font('IDX', 24); ctx.fillStyle = '#111'; ctx.textAlign = 'left'; ctx.fillText(n.split('|')[0], -62, -6);
    const sub = n.split('|')[1] || ''; let fs = 20; font('IM', fs); while (textW(sub) > 186 && fs > 12) font('IM', --fs);
    ctx.fillStyle = '#555'; ctx.fillText(sub, -62, 24); ctx.restore();
  });
};
V.heart = (e, lt, t) => {
  const c = e.color || '#ff3b5c', beat = 1 + .12 * Math.pow(Math.max(0, Math.sin(t * (e.bpm || 80) / 60 * Math.PI * 2)), 8);
  ctx.save(); ctx.scale(beat, beat); glow(alphaCol(c, .9), 70); ctx.fillStyle = c;
  ctx.beginPath(); ctx.moveTo(0, 70); ctx.bezierCurveTo(-140, -20, -90, -130, 0, -60); ctx.bezierCurveTo(90, -130, 140, -20, 0, 70); ctx.fill(); noGlow(); ctx.restore();
  if (e.ecg !== false) { // ECG trace
    ctx.strokeStyle = c; ctx.lineWidth = 6; glow(c, 20); ctx.beginPath();
    const span = 900, prog = clamp(lt / 1.2);
    for (let x = 0; x <= span * prog; x += 6) {
      const ph = ((x + t * 300) % 300) / 300; let y = 0;
      if (ph > .4 && ph < .45) y = -90; else if (ph >= .45 && ph < .5) y = 70; else if (ph >= .5 && ph < .53) y = -30;
      const px = -span / 2 + x, py = 260 + y; x ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
    }
    ctx.stroke(); noGlow();
  }
};
V.building = (e, lt, t) => {
  const cols = e.cols || 5, rows = e.rows || 9, w = 520, h = 820, cw = w / cols, rh = h / rows;
  ctx.fillStyle = e.color || '#1c2438'; ctx.fillRect(-w / 2 - 30, -h / 2 - 40, w + 60, h + 80);
  const off = e.off !== undefined ? e.off : 0, r = rng(hash('b' + (e.seed || 1)));
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) {
    const order = r(), lit = order > off * clamp(lt / (e.offTime || 2.5)) + (e.dark || 0);
    ctx.fillStyle = lit ? (r() > .2 ? '#ffcf6b' : '#ffe8a8') : '#0a0d16';
    if (lit) glow('rgba(255,190,80,0.6)', 18);
    ctx.fillRect(-w / 2 + i * cw + 16, -h / 2 + j * rh + 14, cw - 32, rh - 28); noGlow();
  }
  if (e.sign) { ctx.fillStyle = '#0a0d16'; rr(-150, -h / 2 - 120, 300, 70, 10); ctx.fill(); font('Mono', 30, 700); ctx.fillStyle = '#cfd6e6'; ctx.textAlign = 'center'; ctx.fillText(e.sign, 0, -h / 2 - 74); }
};
V.city = (e, lt, t) => { // skyline across the frame (draw at y = ground)
  const r = rng(hash('city' + (e.seed || 3)));
  for (let layer = 0; layer < 2; layer++) {
    let x = -620;
    while (x < 620) {
      const bw = 90 + r() * 120, bh = (layer ? 300 : 200) + r() * (layer ? 260 : 300);
      ctx.fillStyle = layer ? '#141b2e' : '#0c1120'; ctx.fillRect(x, -bh, bw, bh);
      for (let wy = -bh + 24; wy < -20; wy += 44) for (let wx = x + 14; wx < x + bw - 24; wx += 34) {
        const on = r() > (e.dark || .55) && noise1(t * .3 + wx * .01 + wy, 7) > -.6;
        if (on) { ctx.fillStyle = r() > .5 ? '#ffc861' : '#ffe39a'; ctx.fillRect(wx, wy, 16, 22); }
      }
      x += bw + 6;
    }
    ctx.translate(0, 0);
  }
};
V.window = (e, lt, t) => { // lit window with silhouette
  ctx.fillStyle = '#0d1018'; ctx.fillRect(-300, -380, 600, 760);
  glow('rgba(255,200,90,0.8)', 60); ctx.fillStyle = '#ffc04d'; ctx.fillRect(-150, -220, 300, 380); noGlow();
  ctx.fillStyle = '#e9a93a'; ctx.fillRect(-150, -30, 300, 8); ctx.fillRect(-4, -220, 8, 380);
  if (e.figure !== false) { const sway = Math.sin(t * .8) * 6; ctx.fillStyle = '#120c08'; ctx.beginPath(); ctx.arc(sway, -90, 52, 0, 7); ctx.fill(); rr(-85 + sway, -40, 170, 220, 60); ctx.fill(); }
};
V.door = (e, lt, t) => {
  ctx.fillStyle = '#20160f'; rr(-210, -420, 420, 840, 12); ctx.fill();
  ctx.strokeStyle = '#3a2a1c'; ctx.lineWidth = 10; ctx.strokeRect(-170, -380, 340, 340); ctx.strokeRect(-170, 0, 340, 380);
  ctx.fillStyle = '#c9a25a'; ctx.beginPath(); ctx.arc(150, 30, 18, 0, 7); ctx.fill();
  if (e.light) { glow('rgba(255,210,120,0.9)', 50); ctx.fillStyle = '#ffd27a'; ctx.fillRect(-210, 418, 420, 8); noGlow(); }
  if (e.knock) { const k = Math.floor(t * 3) % 2; if (k) { font('IDB', 54); ctx.fillStyle = T.acc; ctx.textAlign = 'center'; ctx.fillText('ТУК', 270, -200); } }
};
V.bignum = (e, lt, t) => {
  const k = easeOut(lt / (e.dur || 1.4)), v = lerp(e.from || 0, e.to, k);
  const s = (e.fmt === '1' ? v.toFixed(1).replace('.', ',') : e.fmt === 'raw' ? String(Math.round(v)) : Math.round(v).toLocaleString('ru-RU').replace(/,/g, ' ')) + (e.suffix || '');
  font(e.font || (D.theme === 'neon' ? 'Unb' : 'IDB'), e.size || 220, 800); ctx.textAlign = 'center';
  ctx.fillStyle = e.color || T.acc; if (D.theme !== 'light') glow(alphaCol(e.color || T.acc, .55), 60);
  ctx.fillText((e.prefix || '') + s, 0, 60); noGlow();
  if (e.label) { font('IDS', 44); ctx.fillStyle = T.fg; ctx.fillText(e.label, 0, 150); }
};
V.versus = (e, lt, t) => { // two number cards: A vs B
  [[-1, e.a], [1, e.b]].forEach(([side, c], i) => {
    const k = spring(lt - i * .25); if (k <= 0) return;
    ctx.save(); ctx.translate(side * 230, 0); ctx.scale(k, k);
    ctx.fillStyle = T.panel; rr(-200, -170, 400, 340, 28); ctx.fill(); ctx.strokeStyle = i ? T.acc : T.line; ctx.lineWidth = 4; ctx.stroke();
    font('Mono', 24, 700); ctx.fillStyle = T.sub; ctx.textAlign = 'center'; ctx.fillText(c.label, 0, -100);
    font('IDB', c.size || 96); ctx.fillStyle = i ? T.acc : T.fg; ctx.fillText(c.value, 0, 30);
    if (c.note) { font('IM', 26); ctx.fillStyle = T.sub; ctx.fillText(c.note, 0, 100); }
    ctx.restore();
  });
  if (lt > .3) { font('IDB', 54); ctx.fillStyle = T.sub; ctx.textAlign = 'center'; ctx.fillText('VS', 0, 20); }
};
V.bars = (e, lt, t) => {
  const items = e.items, n = items.length, bh = 110, gap = 80, max = Math.max(...items.map((i) => i.value));
  items.forEach((it, i) => {
    const y = (i - (n - 1) / 2) * (bh + gap), k = easeOut((lt - .15 * i) / .9);
    font('IDX', 46); ctx.fillStyle = T.fg; ctx.textAlign = 'left'; ctx.fillText(it.label, -440, y - bh / 2 - 16);
    ctx.fillStyle = alphaCol(T.fg, .08); rr(-440, y - bh / 2 + 0, 880, bh * .7, 14); ctx.fill();
    ctx.fillStyle = it.color || (i === e.hi ? T.acc : T.acc2); rr(-440, y - bh / 2, Math.max(20, 880 * it.value / max * k), bh * .7, 14); ctx.fill();
    font('Mono', 40, 800); ctx.fillStyle = D.theme === 'light' ? '#fff' : '#0b0b0b'; ctx.textAlign = 'right';
    ctx.fillText(it.text || String(Math.round(it.value * k)), -440 + Math.max(20, 880 * it.value / max * k) - 18, y - bh / 2 + bh * .48);
  });
};
V.waves = (e, lt, t) => { // sea: amplitude goes from -> to at "drop" seconds
  const w = e.w || 900, h = e.h || 420, k = e.drop !== undefined ? easeIO((lt - e.drop) / 1.2) : 0, amp = lerp(e.amp0 || 70, e.amp1 ?? 70, k);
  ctx.save(); rr(-w / 2, -h / 2, w, h, 36); ctx.clip();
  ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(-w / 2, -h / 2, w, h);
  ['#0d3b7a', '#1560c0', '#2f8cff'].forEach((c, L) => {
    ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(-w / 2, h / 2);
    for (let x = -w / 2; x <= w / 2; x += 10) ctx.lineTo(x, -20 + L * 50 + Math.sin(x / 90 + t * (1.4 + L * .4) + L) * amp * (1 - L * .2));
    ctx.lineTo(w / 2, h / 2); ctx.closePath(); ctx.fill();
  });
  ctx.restore(); ctx.strokeStyle = alphaCol('#ffffff', .15); ctx.lineWidth = 3; rr(-w / 2, -h / 2, w, h, 36); ctx.stroke();
};
V.chart = (e, lt, t) => {
  const pts = e.points || [3, 4, 3.5, 5, 6, 5.5, 7, 9], n = pts.length, w = 820, h = 480, mx = Math.max(...pts), mn = Math.min(...pts);
  ctx.fillStyle = T.panel; rr(-w / 2 - 40, -h / 2 - 90, w + 80, h + 160, 28); ctx.fill(); ctx.strokeStyle = T.line; ctx.lineWidth = 3; ctx.stroke();
  if (e.title) { font('Mono', 26, 700); ctx.fillStyle = T.sub; ctx.textAlign = 'left'; ctx.fillText(e.title, -w / 2, -h / 2 - 40); }
  ctx.strokeStyle = alphaCol(T.fg, .07); ctx.lineWidth = 2; for (let j = 0; j < 5; j++) { const y = -h / 2 + j * h / 4; ctx.beginPath(); ctx.moveTo(-w / 2, y); ctx.lineTo(w / 2, y); ctx.stroke(); }
  const prog = clamp(lt / (e.dur || 1.6)) * (n - 1), col = e.color || (pts[n - 1] >= pts[0] ? '#2fe08a' : T.acc);
  ctx.strokeStyle = col; ctx.lineWidth = 8; ctx.lineJoin = 'round'; glow(alphaCol(col, .7), 24); ctx.beginPath();
  let lx = 0, ly = 0;
  for (let i = 0; i <= Math.floor(prog) + 1 && i < n; i++) {
    const f = i <= prog ? 1 : prog - Math.floor(prog); const i0 = Math.min(i, n - 1), ip = Math.max(0, i - 1);
    const vx = lerp(ip, i0, i === 0 ? 1 : f), vy = lerp(pts[ip], pts[i0], i === 0 ? 1 : f);
    lx = -w / 2 + vx / (n - 1) * w; ly = h / 2 - (vy - mn) / (mx - mn || 1) * h; i ? ctx.lineTo(lx, ly) : ctx.moveTo(lx, ly);
  }
  ctx.stroke(); noGlow(); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(lx, ly, 14, 0, 7); ctx.fill();
  if (e.price) { font('IDB', 44); ctx.fillStyle = col; ctx.textAlign = 'right'; ctx.fillText(e.price, w / 2, -h / 2 - 34); }
};
V.card = (e, lt, t) => { // UI window
  const w = e.w || 820, h = e.h || 520, dark = D.theme !== 'light';
  ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20;
  ctx.fillStyle = dark ? '#f4f4f6' : '#ffffff'; rr(-w / 2, -h / 2, w, h, 26); ctx.fill(); noGlow(); ctx.shadowOffsetY = 0;
  ['#ff5f57', '#febc2e', '#28c840'].forEach((c, i) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(-w / 2 + 36 + i * 30, -h / 2 + 34, 9, 0, 7); ctx.fill(); });
  if (e.url) { ctx.fillStyle = '#ececf0'; rr(-w / 2 + 140, -h / 2 + 18, w - 180, 34, 17); ctx.fill(); font('IM', 20); ctx.fillStyle = '#777'; ctx.textAlign = 'left'; ctx.fillText(e.url, -w / 2 + 160, -h / 2 + 42); }
  let y = -h / 2 + 120;
  if (e.title) { font('IDB', e.titleSize || 52); ctx.fillStyle = '#16151a'; ctx.textAlign = 'left'; ctx.fillText(e.title, -w / 2 + 44, y); y += 70; }
  (e.rows || []).forEach((row, i) => {
    const k = easeOut((lt - .25 - i * .18) / .35); if (k <= 0) return;
    ctx.globalAlpha *= k; const hi = i === e.hi;
    if (hi) { ctx.fillStyle = alphaCol(e.color || T.acc, .14); rr(-w / 2 + 30, y - 40, w - 60, 58, 12); ctx.fill(); }
    font(hi ? 'IDX' : 'IM', 32); ctx.fillStyle = hi ? (e.color || T.acc) : '#3a3940'; ctx.textAlign = 'left';
    const [a, b] = row.split('|'); ctx.fillText(a, -w / 2 + 48, y);
    if (b) { ctx.textAlign = 'right'; font('Mono', 28, 700); ctx.fillText(b, w / 2 - 48, y); }
    ctx.globalAlpha /= k; y += 66;
  });
  if (e.button) { const k = spring(lt - .9); if (k > 0) { ctx.save(); ctx.translate(0, h / 2 - 80); ctx.scale(k, k); font('IDB', 34); const bw = textW(e.button) + 90; ctx.fillStyle = e.color || T.acc; rr(-bw / 2, -36, bw, 72, 36); ctx.fill(); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText(e.button, 0, 12); ctx.restore(); } }
};
V.list = (e, lt, t) => { // mono table rows, one highlighted
  const rows = e.rows, w = 860, rh = 54; font('Mono', 26, 600);
  ctx.fillStyle = T.panel; rr(-w / 2 - 20, -rows.length * rh / 2 - 90, w + 40, rows.length * rh + 130, 22); ctx.fill(); ctx.strokeStyle = T.line; ctx.lineWidth = 2; ctx.stroke();
  if (e.title) { ctx.fillStyle = T.sub; ctx.textAlign = 'left'; ctx.letterSpacing = '3px'; ctx.fillText(e.title, -w / 2 + 10, -rows.length * rh / 2 - 40); ctx.letterSpacing = '0px'; }
  rows.forEach((r, i) => {
    const k = clamp((lt - i * .06) / .2); if (k <= 0) return; const y = -rows.length * rh / 2 + i * rh + 30, hi = i === e.hi && lt > (e.hiAt || .8);
    if (hi) { ctx.fillStyle = alphaCol(T.acc, .25); ctx.fillRect(-w / 2, y - 36, w, rh - 4); }
    ctx.globalAlpha *= k; ctx.fillStyle = hi ? T.acc : alphaCol(T.fg, .75); const cols = r.split('|');
    cols.forEach((c, j) => { ctx.textAlign = j === cols.length - 1 && j > 0 ? 'right' : 'left'; ctx.fillText(c, j === cols.length - 1 && j > 0 ? w / 2 - 10 : -w / 2 + 10 + j * 300, y); });
    ctx.globalAlpha /= k;
  });
};
V.grid = (e, lt, t) => { // many small tiles appearing (agents, people, days)
  const n = e.n || 70, cols = e.cols || 10, sz = e.size || 64, gap = 14, rows = Math.ceil(n / cols), r = rng(5);
  const w = cols * (sz + gap) - gap, h = rows * (sz + gap) - gap;
  for (let i = 0; i < n; i++) {
    const k = clamp((lt - i * (e.speed || .015)) / .15); if (k <= 0) continue;
    let x = -w / 2 + (i % cols) * (sz + gap), y = -h / 2 + Math.floor(i / cols) * (sz + gap);
    const on = (e.on || []).includes(i) || (e.onFrac && r() < e.onFrac), rs = r();
    if (e.rise && on) { const rl = Math.max(0, lt - (e.riseAt || 1) - rs * .8); y -= rl * rl * 120 * (.6 + rs); x += Math.sin(t * 2 + i) * 10 * Math.min(1, rl); ctx.globalAlpha *= clamp(1 - rl / 2.2); }
    ctx.fillStyle = on ? (e.color || T.acc) : alphaCol(T.fg, .14); ctx.globalAlpha *= k;
    if (e.shape === 'dot') { if (on) glow(alphaCol(e.color || T.acc, .8), 20); ctx.beginPath(); ctx.arc(x + sz / 2, y + sz / 2, sz / 2, 0, 7); ctx.fill(); noGlow(); } else { rr(x, y, sz, sz, 12); ctx.fill(); }
    if (e.faces && on) { ctx.fillStyle = '#111'; ctx.fillRect(x + sz * .28, y + sz * .38, 6, 9); ctx.fillRect(x + sz * .62, y + sz * .38, 6, 9); }
    ctx.globalAlpha /= k;
  }
  if (e.label) { font('IDX', 40); ctx.fillStyle = T.fg; ctx.textAlign = 'center'; ctx.fillText(e.label, 0, h / 2 + 80); }
};
V.clock = (e, lt, t) => {
  const r = 230, sp = e.speed || 1; ctx.fillStyle = D.theme === 'light' ? '#fff' : T.panel; glow(alphaCol(T.acc, .4), 40); ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); noGlow();
  ctx.strokeStyle = T.fg; ctx.lineWidth = 12; ctx.stroke();
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; ctx.lineWidth = i % 3 ? 5 : 10; ctx.beginPath(); ctx.moveTo(Math.sin(a) * (r - 20), -Math.cos(a) * (r - 20)); ctx.lineTo(Math.sin(a) * (r - 50), -Math.cos(a) * (r - 50)); ctx.stroke(); }
  const hA = (e.hour || 10) / 12 * Math.PI * 2 + t * sp * .5, mA = t * sp * 6;
  ctx.lineCap = 'round'; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(hA) * 120, -Math.cos(hA) * 120); ctx.stroke();
  ctx.strokeStyle = T.acc; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(mA) * 180, -Math.cos(mA) * 180); ctx.stroke(); ctx.lineCap = 'butt';
  ctx.fillStyle = T.acc; ctx.beginPath(); ctx.arc(0, 0, 16, 0, 7); ctx.fill();
};
V.timer = (e, lt, t) => {
  const sec = Math.max(0, (e.from ?? 600) + (e.dir === 'up' ? 1 : -1) * lt * (e.speed || 1));
  const hh = Math.floor(sec / 3600), mm = Math.floor(sec % 3600 / 60), ss = Math.floor(sec % 60);
  const s = (hh ? String(hh).padStart(2, '0') + ':' : '') + String(mm).padStart(2, '0') + ':' + String(ss).padStart(2, '0');
  font('Mono', e.size || 170, 800); ctx.textAlign = 'center'; ctx.fillStyle = e.color || T.acc; glow(alphaCol(e.color || T.acc, .6), 50); ctx.fillText(s, 0, 60); noGlow();
  if (e.label) { font('Mono', 30, 700); ctx.fillStyle = T.sub; ctx.letterSpacing = '6px'; ctx.fillText(e.label, 0, -110); ctx.letterSpacing = '0px'; }
};
V.planet = (e, lt, t) => {
  const c = e.color || '#ff8a3d', r = e.r || 200; glow(alphaCol(c, .7), 80);
  const g = ctx.createRadialGradient(-r * .4, -r * .4, 10, 0, 0, r); g.addColorStop(0, e.hi || '#fff3d6'); g.addColorStop(.3, c); g.addColorStop(1, e.shade || '#2a0d00');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); noGlow();
  if (e.earth) { // continents
    ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.clip(); ctx.fillStyle = 'rgba(80,200,120,0.85)';
    const off = (t * 30) % (r * 4);
    for (const [x, y, rx, ry] of [[-60, -60, 90, 60], [70, 40, 70, 100], [-120, 90, 60, 40], [150, -90, 50, 35]]) for (const k of [0, 1]) { ctx.beginPath(); ctx.ellipse(x + off - k * r * 4, y, rx, ry, .4, 0, 7); ctx.fill(); }
    ctx.restore();
  }
  if (e.axis) { // tilted axis that can wobble
    const a = ((e.tilt ?? 23) + (e.wobble ? Math.sin(t * 2.2) * e.wobble * clamp((lt - .6) / 1) : 0)) * Math.PI / 180;
    ctx.strokeStyle = e.axisColor || T.acc; ctx.lineWidth = 8; ctx.setLineDash([24, 14]); glow(alphaCol(e.axisColor || T.acc, .8), 20);
    ctx.beginPath(); ctx.moveTo(-Math.sin(a) * r * 1.5, Math.cos(a) * r * 1.5); ctx.lineTo(Math.sin(a) * r * 1.5, -Math.cos(a) * r * 1.5); ctx.stroke(); ctx.setLineDash([]); noGlow();
  }
  if (e.ring) { ctx.strokeStyle = alphaCol('#ffe2b8', .7); ctx.lineWidth = 14; ctx.beginPath(); ctx.ellipse(0, 0, r * 1.7, r * .38, -.25, Math.PI * 1.05, Math.PI * 1.95, true); ctx.stroke(); }
};
V.icon = (e, lt, t) => { // simple flat icons
  const k = e.name, c = e.color || T.acc, s = (e.size || 1); ctx.scale(s, s);
  if (D.theme !== 'light' && D.theme !== 'doodle') glow(alphaCol(c, .7), 60);
  ctx.fillStyle = c; ctx.strokeStyle = c; ctx.lineWidth = 26; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (k === 'lock') { rr(-130, -20, 260, 220, 34); ctx.fill(); ctx.beginPath(); ctx.arc(0, -40, 95, Math.PI, 0); ctx.stroke(); ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(0, 70, 28, 0, 7); ctx.fill(); }
  else if (k === 'coin') { ctx.beginPath(); ctx.arc(0, 0, 170, 0, 7); ctx.fill(); noGlow(); ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(0, 0, 130, 0, 7); ctx.stroke(); font('IDB', 170); ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.textAlign = 'center'; ctx.fillText(e.text || '₽', 0, 62); }
  else if (k === 'bolt') { ctx.beginPath(); ctx.moveTo(40, -220); ctx.lineTo(-110, 30); ctx.lineTo(0, 30); ctx.lineTo(-40, 220); ctx.lineTo(110, -40); ctx.lineTo(0, -40); ctx.closePath(); ctx.fill(); }
  else if (k === 'question' || k === 'exclaim') { font('IDB', 380); ctx.textAlign = 'center'; ctx.fillText(k === 'question' ? '?' : '!', 0, 130); }
  else if (k === 'check') { ctx.beginPath(); ctx.moveTo(-130, 0); ctx.lineTo(-30, 100); ctx.lineTo(150, -110); ctx.stroke(); }
  else if (k === 'cross') { ctx.beginPath(); ctx.moveTo(-120, -120); ctx.lineTo(120, 120); ctx.moveTo(120, -120); ctx.lineTo(-120, 120); ctx.stroke(); }
  else if (k === 'warning') { ctx.beginPath(); ctx.moveTo(0, -190); ctx.lineTo(190, 150); ctx.lineTo(-190, 150); ctx.closePath(); ctx.fill(); noGlow(); font('IDB', 200); ctx.fillStyle = '#111'; ctx.textAlign = 'center'; ctx.fillText('!', 0, 120); }
  else if (k === 'fire') { const f = Math.sin(t * 9) * 8; ctx.beginPath(); ctx.moveTo(0, -200 - f); ctx.bezierCurveTo(140, -60, 150, 60, 0, 170); ctx.bezierCurveTo(-150, 60, -120, -40, -40, -100); ctx.bezierCurveTo(-30, -40, 10, -60, 0, -200 - f); ctx.fill(); ctx.fillStyle = '#ffe28a'; ctx.beginPath(); ctx.ellipse(0, 90, 55, 80 + f, 0, 0, 7); ctx.fill(); }
  else if (k === 'moon') { const g = ctx.createRadialGradient(-60, -60, 10, 0, 0, 180); g.addColorStop(0, '#ffffff'); g.addColorStop(1, c); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 170, 0, 7); ctx.fill(); noGlow();
    ctx.fillStyle = 'rgba(120,120,150,0.22)'; for (const [x, y, r] of [[-50, -40, 38], [60, 30, 28], [-20, 80, 22], [70, -70, 18], [-90, 40, 16]]) { ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); } }
  else if (k === 'sun') { ctx.beginPath(); ctx.arc(0, 0, 120, 0, 7); ctx.fill(); ctx.lineWidth = 22; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + t * .3; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 160, Math.sin(a) * 160); ctx.lineTo(Math.cos(a) * 215, Math.sin(a) * 215); ctx.stroke(); } }
  else if (k === 'eye') { ctx.beginPath(); ctx.moveTo(-220, 0); ctx.quadraticCurveTo(0, -170, 220, 0); ctx.quadraticCurveTo(0, 170, -220, 0); ctx.fill(); noGlow(); ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(Math.sin(t) * 30, 0, 70, 0, 7); ctx.fill(); }
  else if (k === 'key') { ctx.beginPath(); ctx.arc(-110, 0, 80, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-30, 0); ctx.lineTo(190, 0); ctx.moveTo(140, 0); ctx.lineTo(140, 60); ctx.moveTo(90, 0); ctx.lineTo(90, 45); ctx.stroke(); }
  else if (k === 'bell') { ctx.beginPath(); ctx.moveTo(-150, 110); ctx.quadraticCurveTo(-120, 90, -120, -10); ctx.quadraticCurveTo(-110, -150, 0, -150); ctx.quadraticCurveTo(110, -150, 120, -10); ctx.quadraticCurveTo(120, 90, 150, 110); ctx.closePath(); ctx.fill(); ctx.beginPath(); ctx.arc(0, 140, 34, 0, 7); ctx.fill(); }
  else if (k === 'battery') { const lv = e.level ?? clamp(1 - lt / 3); ctx.lineWidth = 18; rr(-200, -100, 380, 200, 30); ctx.stroke(); ctx.fillRect(190, -40, 30, 80); ctx.fillStyle = lv < .25 ? '#ff3b3b' : c; rr(-176, -76, 332 * lv, 152, 16); ctx.fill(); }
  else if (k === 'skull') { ctx.beginPath(); ctx.arc(0, -30, 160, Math.PI * .85, Math.PI * 2.15); ctx.lineTo(80, 150); ctx.lineTo(-80, 150); ctx.closePath(); ctx.fill(); noGlow(); ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(-60, -20, 42, 0, 7); ctx.arc(60, -20, 42, 0, 7); ctx.fill(); }
  else if (k === 'pill') { ctx.save(); ctx.rotate(-.6); rr(-200, -75, 400, 150, 75); ctx.fill(); noGlow(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.roundRect(0, -75, 200, 150, [0, 75, 75, 0]); ctx.fill(); ctx.restore(); }
  else if (k === 'brain') { ctx.beginPath(); for (const [x, y, r] of [[-80, -40, 100], [60, -60, 110], [100, 40, 90], [-60, 60, 95], [0, 0, 90]]) { ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, 7); } ctx.fill(); noGlow(); ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(0, -150); ctx.bezierCurveTo(-30, -60, 30, 20, 0, 150); ctx.stroke(); }
  ctx.lineCap = 'butt'; noGlow();
};
V.image = (e, lt, t, sd) => { // AI illustration or photo in a rounded card, or full frame (mode: full)
  const im = IMG[e.src]; if (!im) return;
  const dur = sd || 4, p = clamp(lt / dur), z = (e.zoom === 'out' ? lerp(1.12, 1.0, p) : lerp(1.0, 1.1, p));
  if (e.mode === 'full') {
    ctx.save(); ctx.resetTransform(); const sc = Math.max(W / im.width, H / im.height) * z;
    ctx.drawImage(im, W / 2 - im.width * sc / 2 + (e.pan || 0) * p * 60, H / 2 - im.height * sc / 2, im.width * sc, im.height * sc);
    const g = ctx.createLinearGradient(0, 0, 0, H); const cl = e.clean || D.captions === false; g.addColorStop(0, `rgba(0,0,0,${cl ? .12 : .35})`); g.addColorStop(.45, `rgba(0,0,0,${cl ? 0 : .05})`); g.addColorStop(.62, `rgba(0,0,0,${cl ? .05 : .55})`); g.addColorStop(1, `rgba(0,0,0,${cl ? .3 : .85})`);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); return;
  }
  const w = e.w || 860, h = e.h || 860; ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 60; ctx.shadowOffsetY = 24; ctx.fillStyle = '#000'; rr(-w / 2, -h / 2, w, h, 36); ctx.fill(); noGlow(); ctx.shadowOffsetY = 0;
  rr(-w / 2, -h / 2, w, h, 36); ctx.clip(); const sc = Math.max(w / im.width, h / im.height) * z;
  ctx.drawImage(im, -im.width * sc / 2, -im.height * sc / 2 + (e.oy || 0), im.width * sc, im.height * sc); ctx.restore();
  ctx.strokeStyle = alphaCol('#ffffff', D.theme === 'light' ? .9 : .14); ctx.lineWidth = D.theme === 'light' ? 10 : 3; rr(-w / 2, -h / 2, w, h, 36); ctx.stroke();
};
V.person = (e, lt, t, sd, el) => { // small flat character (hoodie guy)
  const c = e.color || '#ff7a1a', skin = e.skin || '#f2c29b', hair = e.hair || '#2b1d14', pose = e.pose || 'idle';
  const bob = Math.sin(t * 3) * 4, shake = pose === 'scared' ? Math.sin(t * 40) * 4 : 0, walk = pose === 'walk' ? Math.sin(t * 8) : 0;
  ctx.translate(shake, bob); const s = e.size || 1; ctx.scale(s, s);
  ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.ellipse(0, 250, 90, 16, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = '#2b3550'; ctx.lineWidth = 30; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-28, 140); ctx.lineTo(-28 - walk * 30, 238); ctx.moveTo(28, 140); ctx.lineTo(28 + walk * 30, 238); ctx.stroke();
  ctx.strokeStyle = c; ctx.lineWidth = 28;
  const arms = { idle: [[-70, 20, -90, 110], [70, 20, 90, 110]], wave: [[-70, 20, -90, 110], [70, 20, 140, -60 + Math.sin(t * 10) * 25]], scared: [[-70, 20, -130, -80], [70, 20, 130, -80]],
    think: [[-70, 20, -90, 110], [70, 20, 20, -20]], point: [[-70, 20, -90, 110], [70, 20, 190, -10]], happy: [[-70, 20, -140, -70], [70, 20, 140, -70]], walk: [[-70, 20, -90 + walk * 30, 110], [70, 20, 90 - walk * 30, 110]] }[pose] || [];
  ctx.beginPath(); for (const [x1, y1, x2, y2] of arms) { ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); } ctx.stroke();
  ctx.fillStyle = c; rr(-80, -10, 160, 165, 50); ctx.fill(); ctx.fillStyle = 'rgba(0,0,0,0.12)'; rr(-40, 70, 80, 40, 14); ctx.fill();
  ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(0, -90, 82, 0, 7); ctx.fill();
  ctx.fillStyle = hair; ctx.beginPath(); ctx.arc(0, -104, 84, Math.PI * 1.02, Math.PI * 1.98); ctx.fill(); ctx.beginPath(); ctx.ellipse(-30, -150, 50, 26, -.3, 0, 7); ctx.fill();
  const blink = (t % 3.3) < .12, ex = (e.look || 0) * 8;
  ctx.fillStyle = '#1a1a1a';
  if (blink) { ctx.fillRect(-34 + ex, -88, 20, 5); ctx.fillRect(14 + ex, -88, 20, 5); }
  else if (pose === 'scared') { ctx.beginPath(); ctx.arc(-24 + ex, -88, 12, 0, 7); ctx.arc(24 + ex, -88, 12, 0, 7); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(-24 + ex, -88, 5, 0, 7); ctx.arc(24 + ex, -88, 5, 0, 7); ctx.fill(); }
  else { ctx.beginPath(); ctx.arc(-24 + ex, -86, 8, 0, 7); ctx.arc(24 + ex, -86, 8, 0, 7); ctx.fill(); }
  const a = e.speak ? ampAt(t) : 0, mo = pose === 'scared' ? 18 : pose === 'happy' ? 12 : 4 + a * 22;
  ctx.fillStyle = '#5a1f1f'; ctx.beginPath(); ctx.ellipse(ex, -48, pose === 'happy' ? 26 : 16, mo / 2 + 2, 0, 0, 7); ctx.fill();
  if (pose === 'scared') { ctx.fillStyle = '#7fd3ff'; ctx.beginPath(); ctx.ellipse(70, -130, 10, 16, 0, 0, 7); ctx.fill(); }
  ctx.lineCap = 'butt';
};
V.silhouette = (e, lt, t) => { // hooded figure, rim light
  const c = e.color || T.acc; ctx.translate(0, Math.sin(t * .8) * 6);
  glow(alphaCol(c, .9), 60); ctx.fillStyle = '#050407';
  ctx.beginPath(); ctx.moveTo(-260, 380); ctx.quadraticCurveTo(-250, 60, -140, 0); ctx.quadraticCurveTo(-170, -260, 0, -300); ctx.quadraticCurveTo(170, -260, 140, 0); ctx.quadraticCurveTo(250, 60, 260, 380); ctx.closePath(); ctx.fill(); noGlow();
  ctx.fillStyle = '#000'; ctx.beginPath(); ctx.ellipse(0, -120, 90, 110, 0, 0, 7); ctx.fill();
  if (e.eyes) { ctx.fillStyle = c; glow(c, 20); ctx.fillRect(-45, -130, 30, 8); ctx.fillRect(15, -130, 30, 8); noGlow(); }
};
V.mascot = (e, lt, t) => { // channel mascot: pastel gem with a face
  const s = e.size || 1, a = e.speak !== false ? ampAt(t) : 0, bob = Math.sin(t * 2.4) * 10, sq = 1 + a * .05;
  ctx.translate(0, bob); ctx.scale(s * (2 - sq), s * sq);
  ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.beginPath(); ctx.ellipse(0, 250 - bob, 150, 22, 0, 0, 7); ctx.fill();
  const P = [[0, -230], [200, -115], [200, 115], [0, 230], [-200, 115], [-200, -115]], C = ['#c9b8ff', '#ffc4d6', '#ffd9b0', '#b8f0dc', '#a9d8ff', '#e2c8ff'];
  for (let i = 0; i < 6; i++) { const [x1, y1] = P[i], [x2, y2] = P[(i + 1) % 6]; ctx.fillStyle = C[i]; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2); ctx.closePath(); ctx.fill(); }
  ctx.strokeStyle = '#2a2433'; ctx.lineWidth = 9; ctx.lineJoin = 'round'; ctx.beginPath(); P.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); ctx.stroke();
  ctx.strokeStyle = 'rgba(42,36,51,0.18)'; ctx.lineWidth = 4; ctx.beginPath(); P.forEach(([x, y]) => { ctx.moveTo(0, 0); ctx.lineTo(x, y); }); ctx.stroke();
  const blink = (t % 3.7) < .12, mood = e.mood || 'happy', lx = (e.look || 0) * 10;
  for (const sx of [-1, 1]) {
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(sx * 62, -30, 40, blink ? 4 : 50, 0, 0, 7); ctx.fill(); ctx.strokeStyle = '#2a2433'; ctx.lineWidth = 6; ctx.stroke();
    if (!blink) { ctx.fillStyle = '#2a2433'; ctx.beginPath(); ctx.arc(sx * 62 + lx, -22, 20, 0, 7); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(sx * 62 + lx + 7, -30, 7, 0, 7); ctx.fill(); }
    if (mood === 'angry') { ctx.strokeStyle = '#2a2433'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(sx * 30, -78); ctx.lineTo(sx * 96, -96); ctx.stroke(); }
  }
  ctx.fillStyle = 'rgba(255,120,150,0.45)'; ctx.beginPath(); ctx.ellipse(-120, 40, 30, 16, 0, 0, 7); ctx.ellipse(120, 40, 30, 16, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#5a2030'; const mo = mood === 'shock' ? 40 : 8 + a * 46;
  ctx.beginPath(); if (mood === 'happy' && a < .1) { ctx.arc(0, 50, 34, 0, Math.PI); } else ctx.ellipse(0, 62, 30, mo / 2 + 4, 0, 0, 7); ctx.fill();
};
V.stick = (e, lt, t, sd) => { // doodle stick figure with boiling lines
  const sd2 = hash(e.id || 'st'), pose = e.pose || 'idle', wv = pose === 'wave' ? Math.sin(t * 9) * 30 : 0;
  ctx.strokeStyle = T.line; ctx.lineWidth = 9; ctx.lineCap = 'round';
  ctx.beginPath(); const b = Math.floor(t * 8), rr2 = rng(sd2 + b); ctx.ellipse(rr2() * 3, -170, 52 + rr2() * 3, 56, 0, 0, 7); ctx.stroke();
  wobbleLine([[0, -112], [0, 60]], sd2 + 'b', t); ctx.stroke();
  wobbleLine([[0, 60], [-50, 190]], sd2 + 'l', t); ctx.stroke(); wobbleLine([[0, 60], [50, 190]], sd2 + 'r', t); ctx.stroke();
  const A = { idle: [[-70, 40], [70, 40]], wave: [[-70, 40], [100, -100 + wv]], up: [[-90, -110], [90, -110]], think: [[-70, 40], [24, -150]], point: [[-70, 40], [150, -60]] }[pose] || [[-70, 40], [70, 40]];
  wobbleLine([[0, -70], A[0]], sd2 + 'a', t); ctx.stroke(); wobbleLine([[0, -70], A[1]], sd2 + 'c', t); ctx.stroke();
  ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(-18, -178, 6, 0, 7); ctx.arc(18, -178, 6, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.arc(0, -158, 18, .2, Math.PI - .2); ctx.stroke(); ctx.lineCap = 'butt';
};
V.hang = (e, lt, t) => { // doodle pull-up bar with a stick figure hanging (mood: strain|calm|happy, shake, fire, sweat, stretch)
  const sd2 = hash(e.id || 'hg'), mood = e.mood || 'calm', bw = e.bw || 300, by = -300;
  ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineWidth = 14;
  wobbleLine([[-bw, by], [bw, by]], sd2 + 'bar', t); ctx.stroke();
  ctx.lineWidth = 10; wobbleLine([[-bw + 20, by], [-bw + 20, 330]], sd2 + 'p1', t); ctx.stroke(); wobbleLine([[bw - 20, by], [bw - 20, 330]], sd2 + 'p2', t); ctx.stroke();
  const sh = e.shake ? Math.sin(t * 55) * 5 : 0, sw = (e.swing ?? 0.05) * Math.sin(t * 2.2), st = 1 + (e.stretch ? .08 * easeOut(lt / 1.2) : 0);
  ctx.save(); ctx.translate(sh, by); ctx.rotate(sw); ctx.lineWidth = 9;
  const hx = 70; // hands on bar
  ctx.beginPath(); ctx.arc(-hx, 0, 13, 0, 7); ctx.arc(hx, 0, 13, 0, 7); ctx.fillStyle = e.fire ? '#e0452b' : T.line; ctx.fill();
  wobbleLine([[-hx, 0], [0, 150 * st]], sd2 + 'a1', t); ctx.stroke(); wobbleLine([[hx, 0], [0, 150 * st]], sd2 + 'a2', t); ctx.stroke();
  const b = Math.floor(t * 8), r2 = rng(sd2 + b); ctx.beginPath(); ctx.ellipse(r2() * 3, 92 * st, 48 + r2() * 3, 52, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(-17, 84 * st, 6, 0, 7); ctx.arc(17, 84 * st, 6, 0, 7); ctx.fill();
  ctx.beginPath();
  if (mood === 'happy') ctx.arc(0, 104 * st, 16, .2, Math.PI - .2); else if (mood === 'strain') { ctx.moveTo(-18, 116 * st); ctx.lineTo(-6, 108 * st); ctx.lineTo(6, 116 * st); ctx.lineTo(18, 108 * st); } else { ctx.moveTo(-14, 112 * st); ctx.lineTo(14, 112 * st); }
  ctx.stroke();
  wobbleLine([[0, 146 * st], [0, 330 * st]], sd2 + 'b', t); ctx.stroke();
  const lg = Math.sin(t * 3) * 8; wobbleLine([[0, 330 * st], [-34 + lg, 470 * st]], sd2 + 'l', t); ctx.stroke(); wobbleLine([[0, 330 * st], [34 + lg, 470 * st]], sd2 + 'r', t); ctx.stroke();
  if (e.fire) { for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) { const fl = (t * 3 + k / 3) % 1; ctx.strokeStyle = alphaCol(k % 2 ? '#ffb21a' : '#e0452b', 1 - fl); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(sx * hx + (k - 1) * 18, -10 - fl * 110); ctx.quadraticCurveTo(sx * hx + (k - 1) * 18 + 18, -40 - fl * 110, sx * hx + (k - 1) * 18, -70 - fl * 110); ctx.stroke(); } ctx.strokeStyle = T.line; }
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.globalAlpha *= 1; ctx.beginPath(); ctx.ellipse((k ? 70 : -70), 70 * st + f * 120, 9, 14, 0, 0, 7); ctx.fill(); } }
  ctx.restore(); ctx.lineCap = 'butt';
};
V.squat = (e, lt, t) => { // doodle stick figure doing squats, side view. speed (reps/s), mood: calm|strain|happy, fire (thighs burn), sweat, shake,
  // stuck (frozen low and trembling, can't stand up), reps: true small counter "xN" (n0 start), depth 0..1, ground: false
  const sd2 = hash(e.id || 'sq'), mood = e.mood || 'calm', sp = e.speed ?? .8, n0 = e.n0 || 0;
  const ph = lt * sp, d = e.stuck ? .82 + Math.sin(t * 40) * .03 : (e.depth ?? 1) * (1 - Math.cos(ph * 2 * Math.PI)) / 2;
  const sh = e.shake || e.stuck ? Math.sin(t * 55) * 4 : 0;
  ctx.save(); ctx.translate(sh, -250); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.ground !== false) { wobbleLine([[-260, 478], [260, 478]], sd2 + 'g', t); ctx.stroke(); }
  const F = [0, 470], L1 = 78, L2 = 74, hip = [-95 * d, 470 - 148 + 120 * d];
  const dx = F[0] - hip[0], dy = F[1] - hip[1], dd = Math.min(L1 + L2 - .01, Math.hypot(dx, dy));
  const a0 = Math.atan2(dy, dx), a1 = Math.acos(clamp((L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd), -1, 1));
  const knee = [hip[0] + L1 * Math.cos(a0 - a1), hip[1] + L1 * Math.sin(a0 - a1)];
  const lean = .62 * d, tl = 180, sho = [hip[0] + Math.sin(lean) * tl, hip[1] - Math.cos(lean) * tl];
  const head = [sho[0] + Math.sin(lean) * 62, sho[1] - Math.cos(lean) * 62];
  wobbleLine([hip, knee, F], sd2 + 'lg', t); ctx.stroke();
  wobbleLine([[F[0], F[1]], [F[0] + 44, F[1]]], sd2 + 'ft', t); ctx.stroke();
  wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
  const aa = lerp(Math.PI / 2 - .15, -.05, d) + Math.sin(t * 2) * .03, al = 140;
  wobbleLine([sho, [sho[0] + Math.cos(aa) * al, sho[1] + Math.sin(aa) * al]], sd2 + 'ar', t); ctx.stroke();
  const b = Math.floor(t * 8), r2 = rng(sd2 + b); ctx.beginPath(); ctx.ellipse(head[0] + r2() * 3, head[1], 46 + r2() * 3, 50, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(head[0] + 4, head[1] - 8, 6, 0, 7); ctx.arc(head[0] + 28, head[1] - 8, 6, 0, 7); ctx.fill();
  ctx.beginPath(); const mx = head[0] + 16, my = head[1] + 18;
  if (mood === 'happy') ctx.arc(mx, my - 6, 15, .2, Math.PI - .2); else if (mood === 'strain' || e.stuck) { ctx.moveTo(mx - 17, my + 4); ctx.lineTo(mx - 6, my - 4); ctx.lineTo(mx + 6, my + 4); ctx.lineTo(mx + 17, my - 4); } else { ctx.moveTo(mx - 13, my); ctx.lineTo(mx + 13, my); }
  ctx.stroke();
  if (e.fire) { const mid = [(hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2]; for (let k = 0; k < 3; k++) { const fl = (t * 3 + k / 3) % 1; ctx.strokeStyle = alphaCol(k % 2 ? '#ffb21a' : '#e0452b', 1 - fl); ctx.lineWidth = 10; const x0 = mid[0] + (k - 1) * 24; ctx.beginPath(); ctx.moveTo(x0, mid[1] - 14 - fl * 100); ctx.quadraticCurveTo(x0 + 18, mid[1] - 44 - fl * 100, x0, mid[1] - 74 - fl * 100); ctx.stroke(); } ctx.strokeStyle = T.line; }
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 58 : -52), head[1] + f * 140, 9, 14, 0, 0, 7); ctx.fill(); } }
  if (e.stuck) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 6; for (const s2 of [-1, 1]) { ctx.beginPath(); ctx.moveTo(knee[0] + s2 * 30, knee[1] - 20); ctx.lineTo(knee[0] + s2 * 44, knee[1] - 34); ctx.stroke(); } }
  if (e.reps) { const n = n0 + Math.floor(ph + .5); font('Hand', 96); ctx.fillStyle = e.repColor || '#e0452b'; ctx.textAlign = 'center'; ctx.fillText('×' + n, 200, 120); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.plank = (e, lt, t) => { // doodle stick figure in a forearm plank, side view. mood: calm|strain|happy, shake (arms tremble), fire (belly burns),
  // sweat, sag 0..1 (hips drop: bad form, red cross), timer: true big M:SS above (t0 start sec, rate speed), wall: true = wall sit instead of plank
  const sd2 = hash(e.id || 'pl'), mood = e.mood || 'calm', sh = e.shake ? Math.sin(t * 55) * 4 : 0, br = Math.sin(t * 2.2) * 4;
  ctx.save(); ctx.translate(sh, 0); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  const G = 130; if (e.ground !== false) { wobbleLine([[-330, G + 8], [330, G + 8]], sd2 + 'g', t); ctx.stroke(); }
  let head, belly, face = 1;
  if (e.wall) {
    wobbleLine([[-190, -380], [-190, G + 8]], sd2 + 'w', t); ctx.stroke();
    // slide 0..1 (or keyframes): slides down the wall onto the floor; oneleg: second leg straight forward; fire burns the thighs
    const sl = kfv(e.slide, 0, lt), dy = sl * 125;
    const hip = [-150, -10 + dy], sho = [-150, -190 + br + dy], knee = [lerp(30, 40, sl), lerp(-10, -70, sl)], foot = [lerp(30, 90, sl), G];
    head = [-140, -250 + br + dy]; belly = [-60, -40 + dy * .5];
    wobbleLine([hip, knee, foot], sd2 + 'lg', t); ctx.stroke(); wobbleLine([[foot[0], G], [foot[0] + 44, G]], sd2 + 'ft', t); ctx.stroke();
    if (e.oneleg) { const tip = [lerp(230, 200, sl), lerp(hip[1] - 30, G - 4, sl)]; wobbleLine([hip, tip], sd2 + 'l2', t); ctx.stroke(); wobbleLine([tip, [tip[0] + 10, tip[1] - 40]], sd2 + 'f2', t); ctx.stroke(); }
    wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke(); wobbleLine([sho, [-40, -120 + dy], [10, -150 + dy]], sd2 + 'ar', t); ctx.stroke();
    if (sl > .6 && e.mark !== false) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 9; const c = [150, -170]; ctx.beginPath(); ctx.moveTo(c[0] - 26, c[1] - 26); ctx.lineTo(c[0] + 26, c[1] + 26); ctx.moveTo(c[0] + 26, c[1] - 26); ctx.lineTo(c[0] - 26, c[1] + 26); ctx.stroke(); ctx.strokeStyle = T.line; ctx.lineWidth = 10; }
  } else {
    const sag = (e.sag || 0) * 70, elb = [-210, G], hand = [-110, G], sho = [-205, -10 + br], foot = [260, G - 6];
    const hip = [40, (sho[1] + foot[1]) / 2 - 18 + sag];
    head = [-275, -40 + br]; belly = [-60, hip[1] - 20]; face = -1;
    wobbleLine([sho, elb, hand], sd2 + 'ar', t); ctx.stroke();
    wobbleLine([sho, hip], sd2 + 'tr', t); ctx.stroke(); wobbleLine([hip, foot], sd2 + 'lg', t); ctx.stroke();
    wobbleLine([[foot[0], foot[1]], [foot[0] + 26, G + 4]], sd2 + 'ft', t); ctx.stroke();
    if (e.sag) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 9; const c = [hip[0] + 60, hip[1] - 70]; ctx.beginPath(); ctx.moveTo(c[0] - 24, c[1] - 24); ctx.lineTo(c[0] + 24, c[1] + 24); ctx.moveTo(c[0] + 24, c[1] - 24); ctx.lineTo(c[0] - 24, c[1] + 24); ctx.stroke(); ctx.strokeStyle = T.line; ctx.lineWidth = 10; }
  }
  const b = Math.floor(t * 8), r2 = rng(sd2 + b); ctx.beginPath(); ctx.ellipse(head[0] + r2() * 3, head[1], 46 + r2() * 3, 50, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  const ex = head[0] + face * 16; ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(ex - 12, head[1] - 8, 6, 0, 7); ctx.arc(ex + 12, head[1] - 8, 6, 0, 7); ctx.fill();
  ctx.beginPath(); const mx = ex, my = head[1] + 18;
  if (mood === 'happy') ctx.arc(mx, my - 6, 15, .2, Math.PI - .2); else if (mood === 'strain') { ctx.moveTo(mx - 17, my + 4); ctx.lineTo(mx - 6, my - 4); ctx.lineTo(mx + 6, my + 4); ctx.lineTo(mx + 17, my - 4); } else { ctx.moveTo(mx - 13, my); ctx.lineTo(mx + 13, my); }
  ctx.stroke();
  if (e.fire) for (let k = 0; k < 3; k++) { const fl = (t * 3 + k / 3) % 1; ctx.strokeStyle = alphaCol(k % 2 ? '#ffb21a' : '#e0452b', 1 - fl); ctx.lineWidth = 10; const x0 = belly[0] + (k - 1) * 30; ctx.beginPath(); ctx.moveTo(x0, belly[1] - 10 - fl * 100); ctx.quadraticCurveTo(x0 + 18, belly[1] - 40 - fl * 100, x0, belly[1] - 70 - fl * 100); ctx.stroke(); }
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 50 : -50), head[1] + 30 + f * 120, 9, 14, 0, 0, 7); ctx.fill(); } }
  if (e.timer) { const s = Math.max(0, (e.t0 || 0) + lt * (e.rate ?? 1)), lim = e.limit ?? 9e9, v = Math.min(s, lim), m = Math.floor(v / 60), ss = Math.floor(v % 60);
    font('Hand', e.tsize || 130); ctx.textAlign = 'center'; ctx.fillStyle = v >= (e.red ?? 180) ? '#e0452b' : (e.tcolor || T.line); ctx.fillText(m + ':' + String(ss).padStart(2, '0'), e.tx ?? 0, e.ty ?? -260); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.scale = (e, lt, t) => { // rating scale: coloured zones left to right, pointer slides to val. zones: [{to, label, color}], max, val (number or [[sec, v]]),
  // unit (" сек"), title (above), w (width px). Zone under the pointer lights up and its label grows
  const ink = e.ink || (D.theme === 'doodle' || D.theme === 'light' ? T.line : T.fg), zs = e.zones || [], max = e.max || (zs.length ? zs[zs.length - 1].to : 100), W = e.w || 900, H = e.h || 100, x0 = -W / 2;
  const mn = e.min || 0, sc = (x) => (x - mn) / (max - mn), v = clamp(kfv(e.val, mn, lt), mn, max), px = x0 + W * sc(v);
  if (e.title) { font('Hand', e.tsize || 84); ctx.textAlign = 'center'; ctx.fillStyle = ink; ctx.fillText(e.title, 0, -190); }
  let from = mn, cur = -1; zs.forEach((z, i) => { if (v >= from && (v < z.to || i === zs.length - 1)) cur = cur < 0 ? i : cur; from = z.to; });
  from = mn; zs.forEach((z, i) => {
    const a = x0 + W * sc(from), b = x0 + W * sc(z.to), on = i === cur;
    ctx.fillStyle = on ? z.color : alphaCol(z.color, .35); ctx.fillRect(a + 3, -H / 2 + (on ? -8 : 0), b - a - 6, H + (on ? 16 : 0));
    font('Hand', on ? 60 : 38); ctx.textAlign = 'center'; ctx.fillStyle = on ? z.color : alphaCol(ink, .6); ctx.fillText(z.label, (a + b) / 2, H / 2 + (on ? 80 : 58));
    from = z.to; });
  ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.strokeRect(x0, -H / 2, W, H);
  ctx.fillStyle = ink; ctx.beginPath(); ctx.moveTo(px, -H / 2 - 6); ctx.lineTo(px - 22, -H / 2 - 44); ctx.lineTo(px + 22, -H / 2 - 44); ctx.closePath(); ctx.fill();
  font('Hand', 76); ctx.textAlign = 'center'; ctx.fillText(Math.round(v) + (e.unit ?? ''), clamp(px, x0 + 90, -x0 - 90), -H / 2 - 60);
};
V.pushup = (e, lt, t) => { // doodle stick figure doing push-ups, side view (head left). speed (reps/s), mood: calm|strain|happy, fire (chest+arms burn), sweat, shake,
  // stuck (frozen at bottom, trembling), flop (falls flat on the floor), knees (push-ups from the knees), sag (hips drop, red cross), reps: true counter "xN" (n0), up: true holds the top
  const sd2 = hash(e.id || 'pu'), mood = e.mood || 'calm', sp = e.speed ?? .7, n0 = e.n0 || 0, ph = lt * sp;
  let d = e.up ? 0 : e.stuck ? .85 + Math.sin(t * 40) * .03 : (1 - Math.cos(ph * 2 * Math.PI)) / 2;
  if (e.flop) d = Math.min(1.25, easeOut((lt - (e.flopAt || 0)) / .25) * 1.25);
  const sh = (e.shake || e.stuck) ? Math.sin(t * 55) * 4 : 0;
  ctx.save(); ctx.translate(sh, 0); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  const G = 130; if (e.ground !== false) { wobbleLine([[-340, G + 8], [340, G + 8]], sd2 + 'g', t); ctx.stroke(); }
  const hand = [-170, G], foot = e.knees ? [150, G - 4] : [270, G - 6];
  const sho = [-170, G - lerp(150, 34, Math.min(d, 1)) + (d > 1 ? (d - 1) * 60 : 0)];
  const L1 = 78, L2 = 76, dx = hand[0] - sho[0], dy = hand[1] - sho[1], dd = Math.min(L1 + L2 - .01, Math.hypot(dx, dy));
  const a0 = Math.atan2(dy, dx), a1 = Math.acos(clamp((L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd), -1, 1));
  const elb = [sho[0] + L1 * Math.cos(a0 + a1), sho[1] + L1 * Math.sin(a0 + a1)];
  const sag = (e.sag || 0) * 60, hip = [lerp(sho[0], foot[0], .52), lerp(sho[1], foot[1], .52) + sag];
  const dir = [sho[0] - hip[0], sho[1] - hip[1]], dl = Math.hypot(...dir), head = [sho[0] + dir[0] / dl * 70, sho[1] + dir[1] / dl * 70 - 18];
  wobbleLine([sho, elb, hand], sd2 + 'ar', t); ctx.stroke();
  wobbleLine([[hand[0], hand[1]], [hand[0] - 30, hand[1]]], sd2 + 'hd', t); ctx.stroke();
  wobbleLine([sho, hip], sd2 + 'tr', t); ctx.stroke();
  if (e.knees) { const knee = [foot[0], G - 4], ft = [foot[0] + 90, G - 70]; wobbleLine([hip, knee, ft], sd2 + 'lg', t); ctx.stroke(); }
  else { wobbleLine([hip, foot], sd2 + 'lg', t); ctx.stroke(); wobbleLine([[foot[0], foot[1]], [foot[0] + 24, G + 4]], sd2 + 'ft', t); ctx.stroke(); }
  if (e.sag) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 9; const c = [hip[0], hip[1] - 80]; ctx.beginPath(); ctx.moveTo(c[0] - 24, c[1] - 24); ctx.lineTo(c[0] + 24, c[1] + 24); ctx.moveTo(c[0] + 24, c[1] - 24); ctx.lineTo(c[0] - 24, c[1] + 24); ctx.stroke(); ctx.strokeStyle = T.line; ctx.lineWidth = 10; }
  const b = Math.floor(t * 8), r2 = rng(sd2 + b); ctx.beginPath(); ctx.ellipse(head[0] + r2() * 3, head[1], 46 + r2() * 3, 50, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  const ex = head[0] - 16; ctx.fillStyle = T.line; ctx.beginPath();
  if (e.flop && d > 1.1) { ctx.stroke(); ctx.lineWidth = 6; for (const ox of [-12, 12]) { ctx.beginPath(); ctx.moveTo(ex + ox - 7, head[1] - 15); ctx.lineTo(ex + ox + 7, head[1] - 1); ctx.moveTo(ex + ox + 7, head[1] - 15); ctx.lineTo(ex + ox - 7, head[1] - 1); ctx.stroke(); } ctx.lineWidth = 10; }
  else { ctx.arc(ex - 12, head[1] - 8, 6, 0, 7); ctx.arc(ex + 12, head[1] - 8, 6, 0, 7); ctx.fill(); }
  ctx.beginPath(); const mx = ex, my = head[1] + 18;
  if (mood === 'happy') ctx.arc(mx, my - 6, 15, .2, Math.PI - .2); else if (mood === 'strain' || e.stuck) { ctx.moveTo(mx - 17, my + 4); ctx.lineTo(mx - 6, my - 4); ctx.lineTo(mx + 6, my + 4); ctx.lineTo(mx + 17, my - 4); } else { ctx.moveTo(mx - 13, my); ctx.lineTo(mx + 13, my); }
  ctx.stroke();
  if (e.fire) { const ps = [[(sho[0] + elb[0]) / 2, (sho[1] + elb[1]) / 2], [lerp(sho[0], hip[0], .35), lerp(sho[1], hip[1], .35)]]; for (const p of ps) for (let k = 0; k < 3; k++) { const fl = (t * 3 + k / 3) % 1; ctx.strokeStyle = alphaCol(k % 2 ? '#ffb21a' : '#e0452b', 1 - fl); ctx.lineWidth = 10; const x0 = p[0] + (k - 1) * 22; ctx.beginPath(); ctx.moveTo(x0, p[1] - 20 - fl * 100); ctx.quadraticCurveTo(x0 + 16, p[1] - 50 - fl * 100, x0, p[1] - 80 - fl * 100); ctx.stroke(); } ctx.strokeStyle = T.line; }
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 40 : -55), head[1] + 30 + f * 110, 9, 14, 0, 0, 7); ctx.fill(); } }
  if (e.flop && d > 1.1) { ctx.strokeStyle = alphaCol(T.line, .6); ctx.lineWidth = 6; for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.moveTo(-60 + k * 90, G - 70); ctx.lineTo(-50 + k * 90, G - 110); ctx.stroke(); } }
  if (e.reps) { const n = n0 + Math.floor(ph + .5); font('Hand', e.rsize || 110); ctx.fillStyle = e.repColor || '#e0452b'; ctx.textAlign = 'center'; ctx.fillText('×' + n, e.rx ?? 150, e.ry ?? -230); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
const kfv = (arr, dflt, lt) => { if (arr === undefined) return dflt; if (!Array.isArray(arr)) return arr; let v = arr[0][1]; for (let i = 0; i < arr.length; i++) { const [ts, vs] = arr[i]; if (lt >= ts) { v = vs; const n = arr[i + 1]; if (n && lt < n[0]) v = typeof vs === 'number' ? lerp(vs, n[1], easeIO((lt - ts) / (n[0] - ts))) : vs; } } return v; };
function dFace(head, mood, t, sd2, face = 0) { // doodle head with eyes and mouth; mood: calm|strain|happy|shock|shut
  const b = Math.floor(t * 8), r2 = rng(sd2 + b); ctx.beginPath(); ctx.ellipse(head[0] + r2() * 3, head[1], 46 + r2() * 3, 50, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  const ex = head[0] + face * 16; ctx.fillStyle = T.line;
  if (mood === 'shut') { ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(ex - 20, head[1] - 8); ctx.lineTo(ex - 5, head[1] - 8); ctx.moveTo(ex + 5, head[1] - 8); ctx.lineTo(ex + 20, head[1] - 8); ctx.stroke(); ctx.lineWidth = 10; }
  else if (mood === 'shock') { ctx.beginPath(); ctx.arc(ex - 13, head[1] - 10, 9, 0, 7); ctx.arc(ex + 13, head[1] - 10, 9, 0, 7); ctx.fill(); }
  else { ctx.beginPath(); ctx.arc(ex - 12, head[1] - 8, 6, 0, 7); ctx.arc(ex + 12, head[1] - 8, 6, 0, 7); ctx.fill(); }
  ctx.beginPath(); const mx = ex, my = head[1] + 18;
  if (mood === 'happy') ctx.arc(mx, my - 6, 15, .2, Math.PI - .2);
  else if (mood === 'shock') { ctx.ellipse(mx, my + 2, 9, 13, 0, 0, 7); }
  else if (mood === 'strain') { ctx.moveTo(mx - 17, my + 4); ctx.lineTo(mx - 6, my - 4); ctx.lineTo(mx + 6, my + 4); ctx.lineTo(mx + 17, my - 4); }
  else { ctx.moveTo(mx - 13, my); ctx.lineTo(mx + 13, my); }
  ctx.stroke();
}
function dFlames(p, t, spread = 22) { for (let k = 0; k < 3; k++) { const fl = (t * 3 + k / 3) % 1; ctx.strokeStyle = alphaCol(k % 2 ? '#ffb21a' : '#e0452b', 1 - fl); ctx.lineWidth = 10; const x0 = p[0] + (k - 1) * spread; ctx.beginPath(); ctx.moveTo(x0, p[1] - 14 - fl * 90); ctx.quadraticCurveTo(x0 + 16, p[1] - 44 - fl * 90, x0, p[1] - 74 - fl * 90); ctx.stroke(); } ctx.strokeStyle = T.line; ctx.lineWidth = 10; }
function dCross(c, r = 28) { ctx.save(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 11; ctx.beginPath(); ctx.moveTo(c[0] - r, c[1] - r); ctx.lineTo(c[0] + r, c[1] + r); ctx.moveTo(c[0] + r, c[1] - r); ctx.lineTo(c[0] - r, c[1] + r); ctx.stroke(); ctx.restore(); }
function dCheck(c, r = 30) { ctx.save(); ctx.strokeStyle = '#18b85a'; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(c[0] - r, c[1]); ctx.lineTo(c[0] - r * .3, c[1] + r * .7); ctx.lineTo(c[0] + r, c[1] - r * .8); ctx.stroke(); ctx.restore(); }
V.jumprope = (e, lt, t) => { // doodle stick figure, front view, skipping rope. speed (rope turns/s, 1.6), mood: calm|strain|happy|shock (or [[sec, mood]]), fire (calves burn), sweat,
  // reps: true counter "xN" (n0, rx, ry, rsize), trip: true + tripAt (sec from appearance): rope catches the feet, stops, red cross;
  // mode: "oneleg" = balance test: stands on one leg, arms out, wobble (amp), eyes: "shut", timer: true counts seconds above the head (limit 10, green check at limit), fall / fallAt: foot goes down, red cross
  const sd2 = hash(e.id || 'jr'), G = 260; let mood = kfv(e.mood, 'calm', lt);
  ctx.save(); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.ground !== false) { wobbleLine([[-280, G + 8], [280, G + 8]], sd2 + 'g', t); ctx.stroke(); }
  if (e.mode === 'oneleg') {
    const fell = e.fall && lt >= (e.fallAt || 0), amp = (e.amp ?? 1) * (e.eyes === 'shut' ? 2.2 : 1), w = fell ? 0 : Math.sin(t * 2.6) * .045 * amp + Math.sin(t * 6.1) * .015 * amp;
    if (fell) mood = 'shock';
    ctx.save(); ctx.translate(-18, G); ctx.rotate(w); ctx.translate(18, -G);
    const hip = [0, 100], sho = [0, -60], head = [0, -122];
    wobbleLine([hip, [-18, G]], sd2 + 'l1', t); ctx.stroke();
    if (fell) { const k = easeOut((lt - e.fallAt) / .25); wobbleLine([hip, [lerp(50, 40, k), lerp(180, 200, k)], [lerp(10, 26, k), lerp(150, G, k)]], sd2 + 'l2', t); }
    else wobbleLine([hip, [55, 180], [12, 165]], sd2 + 'l2', t);
    ctx.stroke(); wobbleLine([[-18, G], [-52, G]], sd2 + 'f1', t); ctx.stroke();
    wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
    const arm = fell ? .9 : .05 + Math.sin(t * 3.3) * .12 * amp;
    wobbleLine([sho, [-150, -40 + arm * 60]], sd2 + 'a1', t); ctx.stroke(); wobbleLine([sho, [150, -40 - arm * 60]], sd2 + 'a2', t); ctx.stroke();
    dFace(head, e.eyes === 'shut' && !fell ? (mood === 'calm' ? 'shut' : mood) : mood, t, sd2);
    if (e.eyes === 'shut' && !fell && mood !== 'shut') { ctx.fillStyle = T.bg0; ctx.fillRect(-32, head[1] - 22, 64, 26); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-24, head[1] - 8); ctx.lineTo(-6, head[1] - 8); ctx.moveTo(6, head[1] - 8); ctx.lineTo(24, head[1] - 8); ctx.stroke(); ctx.lineWidth = 10; }
    if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 58 : -58), head[1] + f * 120, 9, 14, 0, 0, 7); ctx.fill(); } }
    ctx.restore();
    if (!fell && Math.abs(w) > .03) { ctx.strokeStyle = alphaCol(T.line, .5); ctx.lineWidth = 6; const sg = Math.sign(w); for (let k = 0; k < 2; k++) { ctx.beginPath(); ctx.moveTo(sg * (170 + k * 26), -160 + k * 40); ctx.lineTo(sg * (186 + k * 26), -120 + k * 40); ctx.stroke(); } }
    if (fell) dCross([120, 40], 34);
    if (e.timer) { const lim = e.limit ?? 10, v = Math.min(lim, fell ? (e.fallAt || 0) * (e.rate ?? 1) : lt * (e.rate ?? 1)), done = v >= lim;
      font('Hand', e.tsize || 130); ctx.textAlign = 'center'; ctx.fillStyle = fell ? '#e0452b' : done ? '#18b85a' : T.line; ctx.fillText(Math.floor(v) + ' сек', e.tx ?? 0, e.ty ?? -250);
      if (done && !fell) dCheck([(e.tx ?? 0) + 210, (e.ty ?? -250) - 40], 34); }
    ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter'; return;
  }
  const sp = e.speed ?? 1.6, tripped = e.trip && lt >= (e.tripAt || 0), tl = tripped ? (e.tripAt || 0) : lt;
  let ph = tl * sp * Math.PI * 2; if (tripped) { const n = Math.floor(ph / (Math.PI * 2)); ph = n * Math.PI * 2 + Math.PI * .92; mood = 'shock'; }
  const lift = tripped ? 0 : 46 * Math.pow(Math.max(0, -Math.cos(ph)), 1.5), land = tripped ? 0 : Math.max(0, Math.cos(ph)) * 10;
  ctx.translate(0, -lift);
  const hip = [0, 100 + land], sho = [0, -60 + land * .6], head = [0, -122 + land * .5];
  const hr = 13, hL = [-100 + Math.cos(ph) * hr, 40 + Math.sin(ph) * hr], hR = [100 - Math.cos(ph) * hr, 40 + Math.sin(ph) * hr];
  const ropeY = lerp(-250, G + 12 + lift, (1 - Math.cos(ph)) / 2) + (tripped ? 0 : 0), front = Math.sin(ph) < 0;
  const rope = (a) => { ctx.save(); ctx.strokeStyle = alphaCol(e.ropeColor || '#e0452b', a); ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(hL[0], hL[1]); const cy = 2 * ropeY - (hL[1] + hR[1]) / 2; ctx.quadraticCurveTo(0, cy, hR[0], hR[1]); ctx.stroke(); ctx.restore(); };
  if (!front && !tripped) rope(.45);
  const fx = tripped ? 6 : 26, kneeOut = 10 + land * 1.4;
  wobbleLine([hip, [-fx - kneeOut, 185], [-fx, G + lift - (tripped ? 0 : 0)]], sd2 + 'l1', t); ctx.stroke();
  wobbleLine([hip, [fx + kneeOut, 185], [fx, G + lift]], sd2 + 'l2', t); ctx.stroke();
  wobbleLine([[-fx, G + lift], [-fx - 30, G + lift]], sd2 + 'f1', t); ctx.stroke(); wobbleLine([[fx, G + lift], [fx + 30, G + lift]], sd2 + 'f2', t); ctx.stroke();
  wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
  wobbleLine([sho, [-62, 0], hL], sd2 + 'a1', t); ctx.stroke(); wobbleLine([sho, [62, 0], hR], sd2 + 'a2', t); ctx.stroke();
  ctx.fillStyle = e.ropeColor || '#e0452b'; for (const h of [hL, hR]) { rr(h[0] - 9, h[1] - 22, 18, 40, 8); ctx.fill(); }
  dFace(head, mood, t, sd2);
  if (front || tripped) rope(1);
  if (tripped) { ctx.save(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 8; for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.ellipse(0, G + 4, 60 - k * 4, 14, k * .5, 0, 7); ctx.stroke(); } ctx.restore(); dCross([150, -150], 34);
    ctx.strokeStyle = alphaCol(T.line, .6); ctx.lineWidth = 6; for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.moveTo(-70 + k * 70, -210); ctx.lineTo(-62 + k * 70, -250); ctx.stroke(); } ctx.strokeStyle = T.line; ctx.lineWidth = 10; }
  if (e.fire) { dFlames([-fx - 8, 210 + lift], t, 14); dFlames([fx + 8, 210 + lift], t, 14); }
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 58 : -58), head[1] + f * 120, 9, 14, 0, 0, 7); ctx.fill(); } }
  ctx.translate(0, lift);
  if (e.reps) { const n = (e.n0 || 0) + Math.floor(tl * sp); font('Hand', e.rsize || 110); ctx.fillStyle = e.repColor || '#e0452b'; ctx.textAlign = 'center'; ctx.fillText('×' + n, e.rx ?? 190, e.ry ?? -190); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.stairs = (e, lt, t) => { // doodle stick figure climbing an endless staircase, side view (going up to the right). speed (steps/s, 1.6), mood (or [[sec, mood]]), sweat, fire (thighs),
  // puff: true breath clouds (out of breath), stop: true stands still, floor: true sign "ЭТАЖ N" (f0, per = steps per floor, 15), timer: true M:SS above (t0, rate, limit, red),
  // mode: "lift" = closed elevator doors with a floor display counting slowly (f0, f1, dur) and a bored figure waiting (tap foot), doors open at open / open_on
  const sd2 = hash(e.id || 'st'); let mood = kfv(e.mood, 'calm', lt);
  ctx.save(); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.mode === 'lift') {
    const W = 300, H = 470, X = 30, top = -210, op = e.open !== undefined ? easeIO((lt - e.open) / .8) : 0;
    ctx.fillStyle = alphaCol(T.line, .06); rr(X - W / 2 - 30, top - 40, W + 60, H + 50, 10); ctx.fill();
    wobbleLine([[X - W / 2 - 30, top + H + 8], [X - W / 2 - 30, top - 40], [X + W / 2 + 30, top - 40], [X + W / 2 + 30, top + H + 8]], sd2 + 'fr', t); ctx.stroke();
    if (op > 0) { ctx.fillStyle = '#ffe9a8'; ctx.fillRect(X - W / 2, top, W, H); }
    const dw = W / 2 * (1 - op * .92); ctx.fillStyle = '#c9c3b8';
    for (const sgn of [-1, 1]) { const x0 = sgn < 0 ? X - W / 2 : X + W / 2 - dw; ctx.fillRect(x0, top, dw, H); ctx.strokeRect(x0, top, dw, H); }
    const f0 = e.f0 ?? 12, f1 = e.f1 ?? 1, d = e.dur ?? 10, fl = Math.round(lerp(f0, f1, clamp(lt / d)));
    ctx.fillStyle = '#1b1820'; rr(X - 80, top - 150, 160, 90, 12); ctx.fill(); font('Mono', 64, 800); ctx.textAlign = 'center'; ctx.fillStyle = '#ff5a3c'; glow('rgba(255,90,60,.7)', 18);
    ctx.fillText((f1 < f0 ? '▼' : '▲') + fl, X, top - 82); noGlow();
    const px = -250, G = top + H + 8, tap = Math.max(0, Math.sin(t * 9)) * 16;
    wobbleLine([[-330, G], [330, G]], sd2 + 'g', t); ctx.stroke();
    const hip = [px, G - 150], sho = [px + 4, G - 320], head = [px + 10, G - 380];
    wobbleLine([hip, [px - 20, G]], sd2 + 'l1', t); ctx.stroke(); wobbleLine([hip, [px + 30, G - tap]], sd2 + 'l2', t); ctx.stroke();
    wobbleLine([[px + 30, G - tap], [px + 62, G - tap]], sd2 + 'f2', t); ctx.stroke(); wobbleLine([[px - 20, G], [px + 12, G]], sd2 + 'f1', t); ctx.stroke();
    wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke(); wobbleLine([sho, [px + 60, G - 250], [px + 20, G - 200]], sd2 + 'a1', t); ctx.stroke(); wobbleLine([sho, [px - 50, G - 250], [px - 10, G - 205]], sd2 + 'a2', t); ctx.stroke();
    dFace(head, mood, t, sd2, 1);
    if (mood === 'calm' || mood === 'strain') { font('Hand', 60); ctx.fillStyle = alphaCol(T.line, .7); ctx.textAlign = 'center'; const z = (t * .8) % 1; ctx.globalAlpha *= 1 - z; ctx.fillText('…', px + 70, G - 450 - z * 40); ctx.globalAlpha /= Math.max(.01, 1 - z); }
    ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter'; return;
  }
  const SW = 92, SR = 58, sp = e.stop ? 0 : (e.speed ?? 1.6), p = lt * sp + 4;
  const cam = [p * SW, -p * SR], W2S = (q) => [q[0] - cam[0], q[1] - cam[1] + 60];
  ctx.save(); ctx.beginPath(); ctx.rect(-330, -420, 660, 760); ctx.clip();
  const i0 = Math.floor(p) - 6, pts = [];
  for (let i = i0; i <= i0 + 13; i++) { const a = W2S([i * SW - SW / 2, -i * SR]); pts.push(a, [a[0] + SW, a[1]], [a[0] + SW, a[1] - SR]); }
  ctx.fillStyle = alphaCol(T.line, .07); ctx.beginPath(); ctx.moveTo(pts[0][0], 800); pts.forEach(q => ctx.lineTo(q[0], q[1])); ctx.lineTo(pts[pts.length - 1][0], 800); ctx.fill();
  wobbleLine(pts, sd2 + 'stp', t, 2); ctx.stroke();
  ctx.lineWidth = 7; ctx.strokeStyle = alphaCol(T.line, .55); const ra = W2S([i0 * SW, -i0 * SR - 210]), rb = W2S([(i0 + 13) * SW, -(i0 + 13) * SR - 210]); ctx.beginPath(); ctx.moveTo(ra[0], ra[1]); ctx.lineTo(rb[0], rb[1]); ctx.stroke();
  for (let i = i0; i <= i0 + 13; i += 2) { const q = W2S([i * SW, -i * SR]); ctx.beginPath(); ctx.moveTo(q[0], q[1]); ctx.lineTo(q[0], q[1] - 210 + 4); ctx.stroke(); }
  ctx.strokeStyle = T.line; ctx.lineWidth = 10; ctx.restore();
  const foot = (q) => { let st = q; while (st + 2 <= p + 1.0001) st += 2; while (st > p + 1.0001) st -= 2; const k = clamp((p - (st - 1)) / .55), prev = st - 2;
    const fx = lerp(prev, st, easeIO(k)) * SW - 10, fy = -lerp(prev, st, easeIO(k)) * SR - Math.sin(Math.PI * k) * 46; return W2S([fx, fy]); };
  const bob = Math.abs(Math.sin(p * Math.PI)) * 8, hipW = [p * SW - 40, -p * SR - 150 - bob], hip = W2S(hipW);
  const lean = mood === 'strain' || e.puff ? .32 : .18, tl = 175, sho = [hip[0] + Math.sin(lean) * tl, hip[1] - Math.cos(lean) * tl], head = [sho[0] + Math.sin(lean) * 64, sho[1] - Math.cos(lean) * 64];
  const legTo = (F, id) => { const L1 = 86, L2 = 84, dx = F[0] - hip[0], dy = F[1] - hip[1], dd = Math.min(L1 + L2 - .01, Math.hypot(dx, dy)); const a0 = Math.atan2(dy, dx), a1 = Math.acos(clamp((L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd), -1, 1));
    const knee = [hip[0] + L1 * Math.cos(a0 - a1), hip[1] + L1 * Math.sin(a0 - a1)]; wobbleLine([hip, knee, F], sd2 + id, t); ctx.stroke(); wobbleLine([F, [F[0] + 38, F[1]]], sd2 + id + 'f', t); ctx.stroke(); return knee; };
  const kA = legTo(foot(0), 'la'), kB = legTo(foot(1), 'lb');
  wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
  const sw = Math.sin(p * Math.PI) * .5;
  for (const [s2, id] of [[1, 'a1'], [-1, 'a2']]) { const a = Math.PI / 2 - .1 + s2 * sw; wobbleLine([sho, [sho[0] + Math.cos(a) * 75, sho[1] + Math.sin(a) * 75], [sho[0] + Math.cos(a - .5) * 140 + 10, sho[1] + Math.sin(a - .5) * 130]], sd2 + id, t); ctx.stroke(); }
  dFace(head, mood, t, sd2, 1);
  if (e.fire) dFlames([(hip[0] + kA[0]) / 2, (hip[1] + kA[1]) / 2], t, 18);
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 52 : -54), head[1] + f * 120, 9, 14, 0, 0, 7); ctx.fill(); } }
  if (e.puff) for (let k = 0; k < 2; k++) { const f = (t * 1.6 + k * .5) % 1; ctx.fillStyle = alphaCol(T.line, .28 * (1 - f)); ctx.beginPath(); ctx.arc(head[0] + 70 + f * 90, head[1] + 20 - f * 30, 14 + f * 26, 0, 7); ctx.fill(); }
  if (e.floor) { const n = (e.f0 ?? 1) + Math.floor((p - 4) / (e.per ?? 15)); ctx.save(); ctx.translate(e.fx ?? -170, e.fy ?? -450); ctx.rotate(-.05); ctx.fillStyle = '#2f6fd6'; rr(-110, -50, 220, 100, 14); ctx.fill(); font('IDX', 56); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('ЭТАЖ ' + n, 0, 4); ctx.textBaseline = 'alphabetic'; ctx.restore(); }
  if (e.timer) { const s = Math.max(0, (e.t0 || 0) + lt * (e.rate ?? 1)), v = Math.min(s, e.limit ?? 9e9), m = Math.floor(v / 60), ss = Math.floor(v % 60);
    font('Hand', e.tsize || 120); ctx.textAlign = 'center'; ctx.fillStyle = v >= (e.red ?? 9e9) ? '#e0452b' : (e.tcolor || T.line); ctx.fillText(m + ':' + String(ss).padStart(2, '0'), e.tx ?? 150, e.ty ?? -420); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.sneaker = (e, lt, t) => { // running shoe, side view, toe right. hl: true glows the extra top eyelet (hlAt / hlAt_on), slip: true heel slides up and down in the shoe (red friction),
  // loop: 0..1 or [[sec, v]] runner's loop / heel lock (0 none, .5 loops made, 1 pulled tight = locked, green check), toe: true toe smashes into the front (red),
  // tilt (deg, downhill = positive), color, foot: false hides the sock/ankle
  const kf = (arr, dflt) => { if (arr === undefined) return dflt; if (!Array.isArray(arr)) return arr; let v = arr[0][1]; for (let i = 0; i < arr.length; i++) { const [ts, vs] = arr[i]; if (lt >= ts) { v = vs; const n = arr[i + 1]; if (n && lt < n[0]) v = lerp(vs, n[1], easeIO((lt - ts) / (n[0] - ts))); } } return v; };
  const col = e.color || '#ff5a1f', loop = kf(e.loop, 0), lock = clamp((loop - .5) * 2), tilt = (e.tilt || 0) * Math.PI / 180;
  ctx.save(); ctx.rotate(tilt); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // ankle / sock (behind the shoe)
  const slip = e.slip && lock < .9 ? Math.max(0, Math.sin(t * 7)) * 46 * (1 - lock) : 0, toeHit = e.toe ? Math.max(0, Math.sin(t * 6)) : 0;
  if (e.foot !== false) {
    ctx.save(); ctx.translate(toeHit * 22, -slip);
    ctx.fillStyle = '#f3efe6'; ctx.strokeStyle = '#2a2733'; ctx.lineWidth = 7;
    ctx.beginPath(); ctx.moveTo(-305, -40); ctx.quadraticCurveTo(-318, -200, -262, -330); ctx.lineTo(-128, -330); ctx.quadraticCurveTo(-140, -200, -100, -130); ctx.lineTo(-60, -40); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = e.sock || '#2f6fd6'; ctx.beginPath(); ctx.moveTo(-262, -330); ctx.lineTo(-128, -330); ctx.lineTo(-131, -296); ctx.lineTo(-270, -296); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore();
  }
  // sole
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#2a2733'; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(-345, 70); ctx.lineTo(300, 70); ctx.quadraticCurveTo(372, 72, 380, 130); ctx.lineTo(380, 150); ctx.lineTo(-330, 150); ctx.quadraticCurveTo(-362, 120, -345, 70); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#2a2733'; for (let x = -320; x < 370; x += 46) ctx.fillRect(x, 150, 24, 14);
  // upper
  const upper = () => { ctx.beginPath(); ctx.moveTo(-345, 72); ctx.quadraticCurveTo(-372, -60, -322, -140); ctx.quadraticCurveTo(-250, -110, -120, -150); ctx.lineTo(-70, -230); ctx.lineTo(-20, -215); ctx.quadraticCurveTo(80, -110, 220, -30); ctx.quadraticCurveTo(360, 0, 372, 72); ctx.closePath(); };
  ctx.save(); ctx.shadowColor = 'rgba(40,30,20,0.25)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 16; ctx.fillStyle = col; upper(); ctx.fill(); ctx.restore();
  ctx.save(); upper(); ctx.clip(); ctx.fillStyle = 'rgba(255,255,255,0.22)'; ctx.beginPath(); ctx.moveTo(-200, 72); ctx.quadraticCurveTo(-20, -40, 260, 72); ctx.fill();
  ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.beginPath(); ctx.ellipse(-290, -20, 70, 130, 0, 0, 7); ctx.fill(); // heel counter
  if (toeHit > .6) { ctx.fillStyle = alphaCol('#e0452b', (toeHit - .6) * 2); ctx.beginPath(); ctx.ellipse(330, 40, 70, 50, 0, 0, 7); ctx.fill(); }
  ctx.restore(); ctx.strokeStyle = '#2a2733'; ctx.lineWidth = 8; upper(); ctx.stroke();
  // tongue
  ctx.fillStyle = '#fbf7ee'; ctx.beginPath(); ctx.moveTo(-90, -200); ctx.quadraticCurveTo(-85, -290, -20, -280); ctx.quadraticCurveTo(10, -250, 0, -200); ctx.closePath(); ctx.fill(); ctx.stroke();
  // eyelets along the throat, extra one at the top back
  const ey = [[-40, -190], [0, -160], [45, -128], [92, -98], [140, -70], [190, -44]], ex = [-108, -168];
  ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 12; for (let i = 0; i < ey.length - 1; i++) { const a = ey[i], b2 = ey[i + 1]; ctx.beginPath(); ctx.moveTo(a[0] - 18, a[1] - 10); ctx.lineTo(b2[0] + 18, b2[1] + 10); ctx.stroke(); }
  for (const [x, y] of ey) { ctx.fillStyle = '#2a2733'; ctx.beginPath(); ctx.arc(x, y, 13, 0, 7); ctx.fill(); ctx.fillStyle = '#d9d2c6'; ctx.beginPath(); ctx.arc(x, y, 6, 0, 7); ctx.fill(); }
  const hk = e.hl ? clamp((lt - (e.hlAt || 0)) / .4) : 0;
  if (hk > 0 && lock < 1) { const pu = .5 + .5 * Math.sin(t * 8); glow('rgba(255,210,60,0.95)', 40 * hk); ctx.strokeStyle = alphaCol('#ffcf3a', hk); ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(ex[0], ex[1], 30 + pu * 10, 0, 7); ctx.stroke(); noGlow();
    ctx.strokeStyle = alphaCol('#ffcf3a', hk * (1 - (lt * 1.2 % 1))); ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(ex[0], ex[1], 40 + (lt * 1.2 % 1) * 60, 0, 7); ctx.stroke(); }
  ctx.fillStyle = '#2a2733'; ctx.beginPath(); ctx.arc(ex[0], ex[1], 16, 0, 7); ctx.fill(); ctx.fillStyle = hk > 0 ? '#ffcf3a' : '#d9d2c6'; ctx.beginPath(); ctx.arc(ex[0], ex[1], 7, 0, 7); ctx.fill();
  // laces from the top eyelet to the bow
  ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 12;
  const top = ey[0];
  if (loop > 0) { // loop through the extra eyelet
    const r = lerp(70, 30, lock), lp = [ex[0] + lerp(-14, 6, lock), ex[1] - lerp(74, 30, lock)];
    ctx.globalAlpha *= clamp(loop * 3); ctx.beginPath(); ctx.moveTo(top[0], top[1]); ctx.quadraticCurveTo(-60, -230, ex[0], ex[1]); ctx.stroke();
    ctx.strokeStyle = '#2a2733'; ctx.lineWidth = 20; ctx.beginPath(); ctx.ellipse(lp[0], lp[1], r * .8, r, -.4, 0, 7); ctx.stroke(); ctx.strokeStyle = loop < 1 ? '#ffcf3a' : '#ffffff'; ctx.lineWidth = 12; ctx.stroke(); ctx.strokeStyle = '#ffffff';
    if (loop > .5) { ctx.beginPath(); ctx.moveTo(lp[0] + r * .6, lp[1]); ctx.quadraticCurveTo(-30, lerp(-330, -270, lock), 10, lerp(-300, -255, lock)); ctx.stroke(); }
    ctx.globalAlpha = 1;
  }
  const bow = loop > .5 ? [10, lerp(-300, -255, lock)] : [-20, -235];
  ctx.beginPath(); ctx.moveTo(top[0], top[1]); ctx.lineTo(bow[0], bow[1]); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(bow[0] - 40, bow[1] - 10, 42, 20, -.3, 0, 7); ctx.ellipse(bow[0] + 40, bow[1] - 10, 42, 20, .3, 0, 7); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(bow[0], bow[1]); ctx.quadraticCurveTo(bow[0] - 20, bow[1] + 60, bow[0] - 50, bow[1] + 90); ctx.moveTo(bow[0], bow[1]); ctx.quadraticCurveTo(bow[0] + 30, bow[1] + 60, bow[0] + 50, bow[1] + 100); ctx.stroke();
  // heel friction marks while slipping
  if (slip > 8) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 7; for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.moveTo(-385 - k * 4, -100 + k * 40); ctx.lineTo(-425 - k * 4, -110 + k * 40); ctx.stroke(); } }
  if (lock >= 1 && e.check !== false) { const c = spring(lt - (e.lockAt || 0)); ctx.save(); ctx.translate(-300, -330); ctx.scale(c, c); ctx.fillStyle = '#18b85a'; ctx.beginPath(); ctx.arc(0, 0, 48, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(-20, 2); ctx.lineTo(-4, 18); ctx.lineTo(24, -14); ctx.stroke(); ctx.restore(); }
  if (e.toe && toeHit > .7) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 7; for (let k = 0; k < 3; k++) { const a = -.6 + k * .5; ctx.beginPath(); ctx.moveTo(400 + Math.cos(a) * 20, 60 + Math.sin(a) * 20); ctx.lineTo(400 + Math.cos(a) * 60, 60 + Math.sin(a) * 60); ctx.stroke(); } }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
const KF = (arr, dflt, lt) => { if (arr === undefined) return dflt; if (!Array.isArray(arr)) return arr; let v = arr[0][1]; for (let i = 0; i < arr.length; i++) { const [ts, vs] = arr[i]; if (lt >= ts) { v = vs; const n = arr[i + 1]; if (n && lt < n[0]) v = lerp(vs, n[1], easeIO((lt - ts) / (n[0] - ts))); } } return v; };
V.shower = (e, lt, t) => { // doodle stick figure under a shower, front view. cold 0..1 or [[sec, v]] (0 hot orange water + steam, 1 icy blue + snowflakes),
  // mood: calm|shock|happy|flex (or [[sec, mood]]), shiver, therm: true thermometer left with °C (hot, coldT), water: false = tap off, eyes: shut
  const cold = KF(e.cold, 0, lt), sd2 = hash(e.id || 'sh');
  let mood = e.mood || 'calm'; if (Array.isArray(mood)) { let m = mood[0][1]; for (const [ts, v] of mood) if (lt >= ts) m = v; mood = m; }
  const shv = (e.shiver || mood === 'shock') ? Math.sin(t * 62) * (e.shiver ? 6 : 4) : 0, G = 300;
  const wc = cold < .5 ? '#ff8a3d' : '#2f9cff', wcol = cold < .5 ? lerp(0, 1, cold * 2) : 1;
  ctx.save(); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.ground !== false) { wobbleLine([[-300, G + 8], [300, G + 8]], sd2 + 'g', t); ctx.stroke(); }
  // pipe + shower head
  wobbleLine([[250, G], [250, -470], [40, -470], [0, -440]], sd2 + 'p', t); ctx.stroke();
  ctx.fillStyle = T.panel; ctx.beginPath(); ctx.moveTo(-80, -400); ctx.lineTo(80, -400); ctx.lineTo(30, -445); ctx.lineTo(-30, -445); ctx.closePath(); ctx.fill(); ctx.stroke();
  // water
  if (e.water !== false) {
    const col = cold < .5 ? '#ff8a3d' : '#2f9cff'; const mix = clamp(cold);
    const r = Math.round(lerp(255, 47, mix)), g = Math.round(lerp(138, 156, mix)), b = Math.round(lerp(61, 255, mix));
    ctx.strokeStyle = `rgba(${r},${g},${b},0.85)`; ctx.lineWidth = 6;
    for (let k = 0; k < 22; k++) { const rr2 = rng(sd2 + k * 7); const x0 = -70 + rr2() * 140, spread = (x0) * 1.9, ph = (t * 1.6 + rr2()) % 1, y = -395 + ph * (G + 395);
      const x = x0 + spread * ph; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + spread * .06, y + 34); ctx.stroke(); }
    // splash at feet
    for (let k = 0; k < 6; k++) { const f = (t * 2.2 + k / 6) % 1; ctx.beginPath(); ctx.arc((k - 2.5) * 60, G - f * 30, 6 * (1 - f) + 2, 0, 7); ctx.stroke(); }
  }
  if (cold < .35 && e.water !== false) { ctx.strokeStyle = alphaCol('#9a8f84', .5 * (1 - cold / .35)); ctx.lineWidth = 8; for (let k = 0; k < 4; k++) { const f = (t * .5 + k / 4) % 1, x0 = -180 + k * 120; ctx.beginPath(); ctx.moveTo(x0, -60 - f * 260); ctx.quadraticCurveTo(x0 + 30, -110 - f * 260, x0, -160 - f * 260); ctx.stroke(); } }
  // body
  ctx.save(); ctx.translate(shv, 0); ctx.strokeStyle = T.line; ctx.lineWidth = 10;
  const hip = [0, 40], sho = [0, -170], head = [0, -245];
  wobbleLine([[-55, G], hip, [55, G]], sd2 + 'lg', t); ctx.stroke();
  wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
  let A; if (mood === 'shock') A = [[[-150, -270], [-120, -350]], [[150, -270], [120, -350]]];
  else if (mood === 'flex') A = [[[-130, -170], [-130, -260]], [[130, -170], [130, -260]]];
  else if (mood === 'happy') A = [[[-110, -60], [-150, 10]], [[130, -230], [110, -320]]];
  else A = [[[-60, -90], [-80, 0]], [[60, -90], [80, 0]]];
  for (const [el, hd] of A) { wobbleLine([sho, el, hd], sd2 + 'ar' + el[0], t); ctx.stroke(); }
  if (mood === 'flex') { ctx.beginPath(); ctx.arc(-110, -200, 26, Math.PI, 0); ctx.arc(110, -200, 26, Math.PI, 0); ctx.stroke(); }
  const b = Math.floor(t * 8), r2 = rng(sd2 + b); ctx.beginPath(); ctx.ellipse(head[0] + r2() * 3, head[1], 56 + r2() * 3, 60, 0, 0, 7); ctx.fillStyle = cold > .7 ? '#d9ecff' : T.bg0; ctx.fill(); ctx.stroke();
  // hair spikes when shocked
  if (mood === 'shock') { for (let k = -2; k <= 2; k++) { ctx.beginPath(); ctx.moveTo(head[0] + k * 22, head[1] - 58); ctx.lineTo(head[0] + k * 30, head[1] - 108 - Math.abs(Math.sin(t * 30 + k)) * 8); ctx.stroke(); } }
  ctx.fillStyle = T.line;
  if (mood === 'shock') { ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(head[0] - 22, head[1] - 12, 16, 0, 7); ctx.arc(head[0] + 22, head[1] - 12, 16, 0, 7); ctx.fillStyle = '#fff'; ctx.fill(); ctx.stroke(); ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(head[0] - 22, head[1] - 12, 6, 0, 7); ctx.arc(head[0] + 22, head[1] - 12, 6, 0, 7); ctx.fill();
    ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(head[0], head[1] + 28, 16, 20 + Math.sin(t * 20) * 3, 0, 0, 7); ctx.fillStyle = '#5a2620'; ctx.fill(); ctx.stroke(); }
  else { if (e.eyes === 'shut' || mood === 'happy') { ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(head[0] - 20, head[1] - 6, 10, Math.PI + .3, -.3); ctx.moveTo(head[0] + 30, head[1] - 6); ctx.arc(head[0] + 20, head[1] - 6, 10, Math.PI + .3, -.3); ctx.stroke(); }
    else { ctx.beginPath(); ctx.arc(head[0] - 20, head[1] - 10, 7, 0, 7); ctx.arc(head[0] + 20, head[1] - 10, 7, 0, 7); ctx.fill(); }
    ctx.lineWidth = 9; ctx.beginPath(); if (mood === 'happy' || mood === 'flex') ctx.arc(head[0], head[1] + 14, 20, .2, Math.PI - .2); else if (e.shiver) { ctx.moveTo(head[0] - 22, head[1] + 26); for (let k = 1; k <= 4; k++) ctx.lineTo(head[0] - 22 + k * 11, head[1] + 26 + (k % 2 ? -7 : 7)); } else { ctx.moveTo(head[0] - 15, head[1] + 26); ctx.lineTo(head[0] + 15, head[1] + 26); } ctx.stroke(); }
  if (e.shiver) { ctx.strokeStyle = alphaCol('#2f6fd6', .8); ctx.lineWidth = 6; for (const s2 of [-1, 1]) for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.moveTo(s2 * (90 + k * 4), -150 + k * 60); ctx.lineTo(s2 * (120 + k * 4), -160 + k * 60); ctx.stroke(); } }
  ctx.restore();
  // frost
  if (cold > .7) { ctx.strokeStyle = alphaCol('#2f9cff', clamp((cold - .7) / .3)); ctx.lineWidth = 5; for (let k = 0; k < 7; k++) { const rr2 = rng(sd2 + 99 + k); const x = -260 + rr2() * 520, y = -380 + rr2() * 520 + Math.sin(t * 2 + k) * 10, s = 14 + rr2() * 10; ctx.beginPath(); for (let a = 0; a < 3; a++) { const an = a * Math.PI / 3 + t * .5; ctx.moveTo(x - Math.cos(an) * s, y - Math.sin(an) * s); ctx.lineTo(x + Math.cos(an) * s, y + Math.sin(an) * s); } ctx.stroke(); } }
  // thermometer
  if (e.therm) { const hot = e.hot ?? 38, ct = e.coldT ?? 12, temp = Math.round(lerp(hot, ct, clamp(cold))), lvl = clamp((temp - 0) / 45);
    const X = e.thx ?? -300, Y0 = -120; ctx.strokeStyle = T.line; ctx.lineWidth = 8; ctx.fillStyle = T.panel; rr(X - 22, Y0 - 300, 44, 300, 22); ctx.fill(); ctx.stroke();
    const tc = temp > 25 ? '#e0452b' : '#2f6fd6'; ctx.fillStyle = tc; ctx.beginPath(); ctx.arc(X, Y0 + 30, 40, 0, 7); ctx.fill(); ctx.stroke(); rr(X - 11, Y0 - 290 * lvl, 22, 290 * lvl + 20, 11); ctx.fill();
    font('Hand', 80); ctx.textAlign = 'center'; ctx.fillStyle = tc; ctx.fillText(temp + '°', X, Y0 - 330); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.knot = (e, lt, t) => { // close-up of a shoelace bow on the shoe. loose 0..1 or [[sec,v]] (loops shrink, free ends grow), swing 0..1 or [[sec,v]] (free ends whip),
  // open 0..1 or [[sec,v]] (bow falls apart into two hanging laces), tilt deg or [[sec,v]] (granny bow twists lengthwise), stomp: true (impact jolts + lines, 1.4/s),
  // mark: 'cross'|'check' (+ markAt / markAt_on), color (shoe), lace
  const loose = KF(e.loose, 0, lt), sw = KF(e.swing, 0, lt), open = KF(e.open, 0, lt), tilt = KF(e.tilt, 0, lt) * Math.PI / 180;
  const D = '#2a2733', LC = e.lace || '#ffffff', col = e.color || '#ff5a1f';
  const sp = e.stompRate || 1.4, sph = (lt * sp) % 1, jolt = e.stomp ? Math.exp(-sph * 9) : 0;
  ctx.save(); ctx.translate(0, jolt * 26); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // shoe throat
  ctx.fillStyle = col; ctx.strokeStyle = D; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-420, 460); ctx.lineTo(-340, 80); ctx.quadraticCurveTo(0, 30, 340, 80); ctx.lineTo(420, 460); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#fbf7ee'; ctx.beginPath(); ctx.moveTo(-120, 460); ctx.lineTo(-110, 55); ctx.quadraticCurveTo(0, 20, 110, 55); ctx.lineTo(120, 460); ctx.closePath(); ctx.fill(); ctx.stroke();
  const eyes = [[-170, 150], [170, 150], [-180, 290], [180, 290]];
  const lace = (draw, w = 16) => { ctx.strokeStyle = D; ctx.lineWidth = w + 10; draw(); ctx.stroke(); ctx.strokeStyle = LC; ctx.lineWidth = w; draw(); ctx.stroke(); };
  lace(() => { ctx.beginPath(); ctx.moveTo(eyes[2][0], eyes[2][1]); ctx.lineTo(eyes[1][0], eyes[1][1]); ctx.moveTo(eyes[3][0], eyes[3][1]); ctx.lineTo(eyes[0][0], eyes[0][1]); });
  for (const [x, y] of eyes) { ctx.fillStyle = D; ctx.beginPath(); ctx.arc(x, y, 22, 0, 7); ctx.fill(); ctx.fillStyle = '#d9d2c6'; ctx.beginPath(); ctx.arc(x, y, 10, 0, 7); ctx.fill(); }
  const C = [0, -30], KS = e.ks ?? 1.45;
  if (open < 1) {
    ctx.save(); ctx.globalAlpha *= 1 - clamp(open * 1.3);
    lace(() => { ctx.beginPath(); ctx.moveTo(eyes[0][0], eyes[0][1]); ctx.quadraticCurveTo(-70, 60, C[0], C[1] + 20); ctx.moveTo(eyes[1][0], eyes[1][1]); ctx.quadraticCurveTo(70, 60, C[0], C[1] + 20); });
    ctx.translate(C[0], C[1]); ctx.rotate(tilt); ctx.scale(KS, KS);
    const L = lerp(190, 55, loose) * (1 - open), H = lerp(80, 30, loose), E = lerp(130, 330, loose);
    const w1 = Math.sin(t * 9) * sw * .55, w2 = Math.sin(t * 9 + 1.3) * sw * .55;
    lace(() => { ctx.beginPath(); ctx.ellipse(-L / 2 - 10, -20, L / 2, H / 2, -.25, 0, 7); ctx.moveTo(L + 10, -20); ctx.ellipse(L / 2 + 10, -20, L / 2, H / 2, .25, 0, 7); });
    const end = (sgn, w) => { const a = Math.PI / 2 + sgn * .35 + w; ctx.beginPath(); ctx.moveTo(0, 10); ctx.quadraticCurveTo(sgn * 40, 10 + E * .5, sgn * 20 + Math.cos(a) * E, 10 + Math.sin(a) * E); };
    lace(() => end(-1, w1)); lace(() => end(1, w2));
    for (const s2 of [-1, 1]) { const a = Math.PI / 2 + s2 * .35 + (s2 < 0 ? w1 : w2); ctx.fillStyle = D; ctx.save(); ctx.translate(s2 * 20 + Math.cos(a) * E, 10 + Math.sin(a) * E); ctx.rotate(a - Math.PI / 2); rr(-11, -6, 22, 46, 6); ctx.fill(); ctx.restore(); }
    ctx.fillStyle = LC; ctx.strokeStyle = D; ctx.lineWidth = 8; rr(-38, -46, 76, 66, 22); ctx.fill(); ctx.stroke();
    if (loose > .2) { ctx.strokeStyle = alphaCol('#e0452b', clamp((loose - .2) * 2)); ctx.lineWidth = 6; for (const s2 of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s2 * 52, -60); ctx.lineTo(s2 * 78, -84); ctx.stroke(); } }
    ctx.restore();
  }
  if (open > 0) { ctx.save(); ctx.globalAlpha *= clamp(open * 1.5);
    for (const s2 of [-1, 1]) { const ey = eyes[s2 < 0 ? 0 : 1], k = easeOut(open), len = 420;
      lace(() => { ctx.beginPath(); ctx.moveTo(ey[0], ey[1]); const x2 = ey[0] + s2 * lerp(20, 160, k), y2 = ey[1] + len * k; ctx.bezierCurveTo(ey[0] + s2 * 60, ey[1] + 120 * k + Math.sin(t * 6 + s2) * 30 * sw, x2 - s2 * 80, y2 - 100, x2, y2); }); }
    ctx.restore(); }
  if (e.stomp && jolt > .3) { ctx.strokeStyle = alphaCol(D, jolt); ctx.lineWidth = 8; for (let k = -2; k <= 2; k++) { ctx.beginPath(); ctx.moveTo(k * 140, 470); ctx.lineTo(k * 160, 520); ctx.stroke(); } }
  if (e.mark) { const c = spring(lt - (e.markAt || 0)); if (lt >= (e.markAt || 0)) { ctx.save(); ctx.translate(e.mx ?? 300, e.my ?? -200); ctx.scale(c, c);
    ctx.fillStyle = e.mark === 'check' ? '#18b85a' : '#e0452b'; ctx.beginPath(); ctx.arc(0, 0, 66, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 16; ctx.beginPath();
    if (e.mark === 'check') { ctx.moveTo(-28, 2); ctx.lineTo(-6, 24); ctx.lineTo(32, -20); } else { ctx.moveTo(-24, -24); ctx.lineTo(24, 24); ctx.moveTo(24, -24); ctx.lineTo(-24, 24); } ctx.stroke(); ctx.restore(); } }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.arrow = (e, lt, t) => { // drawn arrow from (0,0) to (dx,dy)
  const p = easeOut(lt / .5), dx = (e.dx || 300) * p, dy = (e.dy || 0) * p;
  ctx.strokeStyle = e.color || T.acc; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(dx, dy); ctx.stroke();
  const a = Math.atan2(dy, dx); ctx.beginPath(); ctx.moveTo(dx, dy); ctx.lineTo(dx - 40 * Math.cos(a - .5), dy - 40 * Math.sin(a - .5)); ctx.moveTo(dx, dy); ctx.lineTo(dx - 40 * Math.cos(a + .5), dy - 40 * Math.sin(a + .5)); ctx.stroke(); ctx.lineCap = 'butt';
};
V.note = (e) => { // sticky note / speech bubble
  font(e.font || (D.theme === 'doodle' ? 'Hand' : 'IDX'), e.size || 54); const lines = String(e.text).split('\n'); const w = Math.max(...lines.map(textW)) + 80, h = lines.length * (e.size || 54) * 1.2 + 60;
  ctx.fillStyle = e.color || (D.theme === 'doodle' ? '#ffe66d' : '#ffffff'); ctx.shadowColor = 'rgba(0,0,0,0.25)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 12;
  rr(-w / 2, -h / 2, w, h, e.bubble ? 40 : 10); ctx.fill(); noGlow(); ctx.shadowOffsetY = 0;
  if (e.bubble) { ctx.beginPath(); ctx.moveTo(-40, h / 2 - 2); ctx.lineTo(-80, h / 2 + 60); ctx.lineTo(10, h / 2 - 2); ctx.fill(); }
  ctx.fillStyle = e.ink || '#1b1b1b'; ctx.textAlign = 'center'; lines.forEach((l, i) => ctx.fillText(l, 0, -h / 2 + 30 + (i + .8) * (e.size || 54) * 1.2 - 10));
};
V.choices = (e, lt, t) => { // answer options A / B / C
  const opts = e.items, h = 120, gap = 34;
  opts.forEach((o, i) => {
    const k = spring(lt - i * (e.step || .45)); if (k <= 0) return;
    const y = (i - (opts.length - 1) / 2) * (h + gap); ctx.save(); ctx.translate((1 - k) * 600, y);
    ctx.fillStyle = D.theme === 'light' ? '#ffffff' : 'rgba(255,255,255,0.08)'; rr(-430, -h / 2, 860, h, 26); ctx.fill();
    ctx.strokeStyle = alphaCol(o.color || T.acc, .9); ctx.lineWidth = 4; ctx.stroke();
    ctx.fillStyle = o.color || T.acc; rr(-410, -h / 2 + 18, h - 36, h - 36, 18); ctx.fill();
    font('IDB', 54); ctx.fillStyle = '#0b0b0b'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(o.key || 'АБВГ'[i], -410 + (h - 36) / 2, 3);
    font('IDX', 50); ctx.fillStyle = T.fg; ctx.textAlign = 'left'; ctx.fillText(o.text, -270, 3); ctx.textBaseline = 'alphabetic'; ctx.restore();
  });
};
V.lines = (e, lt, t) => { // Asch test card: sample line on the left, options 1 2 3 on the right. mark (correct idx 1..3, markAt), wrong (idx, wrongAt), len [s, a, b, c]
  const L = e.len || [300, 230, 300, 370], pw = 880, ph = 640;
  ctx.fillStyle = D.theme === 'light' || D.theme === 'doodle' ? '#ffffff' : '#f3efe6'; glow('rgba(0,0,0,0.5)', 40); rr(-pw / 2, -ph / 2, pw, ph, 30); ctx.fill(); noGlow();
  ctx.strokeStyle = '#1b1820'; ctx.lineWidth = 6; ctx.setLineDash([14, 12]); ctx.beginPath(); ctx.moveTo(-pw / 2 + 280, -ph / 2 + 40); ctx.lineTo(-pw / 2 + 280, ph / 2 - 40); ctx.stroke(); ctx.setLineDash([]);
  const base = ph / 2 - 120, draw = (x, len, k, col) => { ctx.strokeStyle = col; ctx.lineWidth = 26; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, base); ctx.lineTo(x, base - len * easeOut(k)); ctx.stroke(); ctx.lineCap = 'butt'; };
  draw(-pw / 2 + 140, L[0], lt / .5, '#1b1820');
  font('IDX', 40); ctx.fillStyle = '#7a7480'; ctx.textAlign = 'center'; ctx.fillText('ОБРАЗЕЦ', -pw / 2 + 140, base + 80);
  for (let i = 0; i < 3; i++) {
    const x = -pw / 2 + 400 + i * 175, st = (e.step ?? .35) * i + .3, k = (lt - st) / .45; if (k <= 0) continue;
    const isMark = e.mark === i + 1 && lt >= (e.markAt ?? 99), isWrong = e.wrong === i + 1 && lt >= (e.wrongAt ?? 99);
    const col = isMark ? '#18b85a' : isWrong ? '#e2322f' : '#1b1820';
    if (isMark || isWrong) { const q = spring(lt - (isMark ? e.markAt : e.wrongAt)); ctx.fillStyle = alphaCol(col, .14); rr(x - 70, base - 420, 140, 520, 24); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 8 * q; ctx.stroke(); }
    draw(x, L[i + 1], k, col);
    font('IDB', 70); ctx.fillStyle = col; ctx.fillText(String(i + 1), x, base + 88);
  }
};
V.crowd = (e, lt, t) => { // row of n heads, bubbles with answers appear one by one (go + step*i); last head = "ВЫ". look: heads turn to you; ally: index that answers allyAns in green
  const n = e.n || 8, gap = 112, x0 = -(n - 1) * gap / 2, go = e.go ?? 0, step = e.step ?? .5;
  for (let i = 0; i < n; i++) {
    const you = i === n - 1, x = x0 + i * gap, bob = Math.sin(t * 2 + i) * 4;
    const isAlly = e.ally !== undefined && i === e.ally;
    ctx.save(); ctx.translate(x, bob);
    ctx.fillStyle = you ? T.acc : isAlly ? '#18b85a' : '#5d5566'; ctx.beginPath(); ctx.ellipse(0, 120, 52, 62, 0, Math.PI, 0); ctx.fill(); // shoulders
    ctx.fillStyle = you ? '#ffd9c2' : '#e8d5c4'; ctx.beginPath(); ctx.arc(0, 30, 42, 0, 7); ctx.fill();
    const lk = e.look && lt >= (e.lookAt ?? 0) && !you ? 7 : 0;
    ctx.fillStyle = '#1b1820'; ctx.beginPath(); ctx.arc(-14 + lk, 26, 6, 0, 7); ctx.arc(14 + lk, 26, 6, 0, 7); ctx.fill();
    if (you && e.sweat) { ctx.fillStyle = '#7fd3ff'; const yy = 10 + ((t * 60) % 40); ctx.beginPath(); ctx.arc(40, yy, 7, 0, 7); ctx.fill(); }
    // bubble
    const ans = you ? e.you : isAlly ? (e.allyAns || '2') : e.ans; const at = go + step * i, k = spring(lt - at);
    if (ans !== undefined && ans !== '' && lt >= at) {
      const col = you ? T.acc : isAlly ? '#18b85a' : '#ffffff'; ctx.save(); ctx.translate(0, -60); ctx.scale(k, k);
      ctx.fillStyle = col; rr(-46, -92, 92, 84, 22); ctx.fill(); ctx.beginPath(); ctx.moveTo(-12, -10); ctx.lineTo(0, 12); ctx.lineTo(12, -10); ctx.fill();
      font('IDB', 62); ctx.fillStyle = you || isAlly ? '#ffffff' : '#1b1820'; ctx.textAlign = 'center'; ctx.fillText(ans, 0, -28); ctx.restore();
    }
    if (you) { font('IDX', 38); ctx.fillStyle = T.acc; ctx.textAlign = 'center'; ctx.fillText('ВЫ', 0, 230); }
    ctx.restore();
  }
};
V.smokeroom = (e, lt, t) => { // waiting room fills with smoke (Latané & Darley 1968). n seated people at desks, you (index, accent, "ВЫ"),
  // smoke f0 -> f1 (0..1 of room height from ceiling) over dur from go / go_on; puff: vent spews; calm: others keep writing; stand / stand_on: you get up and walk to door (door: true)
  const n = e.n || 1, you = e.you ?? 0, W = 940, H = 720, top = -360, bot = top + H;
  const sg = e.go ?? 0, L = lerp(e.f0 ?? 0, e.f1 ?? (e.f0 ?? 0), easeIO((lt - sg) / (e.dur || 3)));
  // room: back wall, floor, skirting
  ctx.fillStyle = '#2a2730'; rr(-W / 2, top, W, H, 26); ctx.fill();
  ctx.fillStyle = '#3a3440'; ctx.fillRect(-W / 2, bot - 210, W, 210);
  ctx.fillStyle = '#4a4250'; ctx.fillRect(-W / 2, bot - 214, W, 8);
  // vent top-left
  const vx = -W / 2 + 70, vy = top + 70; ctx.fillStyle = '#9a9aa4'; rr(vx, vy, 130, 80, 10); ctx.fill();
  ctx.strokeStyle = '#55555e'; ctx.lineWidth = 6; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(vx + 14, vy + 16 + i * 16); ctx.lineTo(vx + 116, vy + 16 + i * 16); ctx.stroke(); }
  // clock on wall
  ctx.fillStyle = '#efe9e0'; ctx.beginPath(); ctx.arc(W / 2 - 120, top + 110, 50, 0, 7); ctx.fill(); ctx.strokeStyle = '#1b1820'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.moveTo(W / 2 - 120, top + 110); ctx.lineTo(W / 2 - 120 + 34 * Math.cos(t * 1.4), top + 110 + 34 * Math.sin(t * 1.4)); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(W / 2 - 120, top + 110); ctx.lineTo(W / 2 - 120, top + 84); ctx.stroke();
  // door with exit sign
  if (e.door) { const dx = W / 2 - 230, dy = bot - 470; ctx.fillStyle = '#5b4636'; rr(dx, dy, 170, 470, 8); ctx.fill(); ctx.fillStyle = '#e0b04a'; ctx.beginPath(); ctx.arc(dx + 30, dy + 250, 10, 0, 7); ctx.fill();
    glow('#18e070', 30); ctx.fillStyle = '#18b85a'; rr(dx + 10, dy - 70, 150, 50, 8); ctx.fill(); noGlow(); font('IDX', 30); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText('ВЫХОД', dx + 85, dy - 34); }
  // people at desks
  const gap = n > 1 ? 280 : 0, x0 = -(n - 1) * gap / 2 - (e.door ? 90 : 0);
  const st = e.stand !== undefined ? clamp((lt - e.stand) / .5) : 0, walk = e.stand !== undefined ? easeIO((lt - e.stand - .7) / 1.6) : 0;
  for (let i = 0; i < n; i++) {
    const me = i === you, x = x0 + i * gap, deskY = bot - 150;
    let px = x, py = deskY - 120 + Math.sin(t * 2 + i) * 3;
    if (me) { py -= 110 * st; px = lerp(x, W / 2 - 145, walk); }
    ctx.save(); ctx.translate(px, py);
    ctx.fillStyle = me ? T.acc : '#6d6578'; ctx.beginPath(); ctx.ellipse(0, 110, 62, 72, 0, Math.PI, 0); ctx.fill(); if (me && st > 0) { ctx.fillRect(-58, 108, 116, 110 * st); }
    ctx.fillStyle = me ? '#ffd9c2' : '#e8d5c4'; ctx.beginPath(); ctx.arc(0, 20, 48, 0, 7); ctx.fill();
    const worried = me && L > .25; ctx.fillStyle = '#1b1820';
    ctx.beginPath(); ctx.arc(-16, 16 - (worried ? 4 : 0), worried ? 8 : 6, 0, 7); ctx.arc(16, 16 - (worried ? 4 : 0), worried ? 8 : 6, 0, 7); ctx.fill();
    if (!me && e.calm) { ctx.strokeStyle = '#1b1820'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-12, 44); ctx.lineTo(12, 44); ctx.stroke(); }
    if (worried) { ctx.beginPath(); ctx.ellipse(0, 46, 9, 12, 0, 0, 7); ctx.fill(); ctx.fillStyle = '#7fd3ff'; const yy = -6 + ((t * 60) % 40); ctx.beginPath(); ctx.arc(46, yy, 8, 0, 7); ctx.fill(); }
    if (me) { font('IDX', 34); ctx.fillStyle = T.acc; ctx.textAlign = 'center'; ctx.fillText('ВЫ', 0, -48); }
    ctx.restore();
    // desk + paper + writing hand
    ctx.fillStyle = '#8a6a4a'; rr(x - 120, deskY, 240, 34, 6); ctx.fill(); ctx.fillStyle = '#6a4f36'; ctx.fillRect(x - 108, deskY + 34, 16, 110); ctx.fillRect(x + 92, deskY + 34, 16, 110);
    ctx.fillStyle = '#f4f1ea'; ctx.save(); ctx.translate(x, deskY - 4); ctx.rotate(-.06); ctx.fillRect(-60, -12, 120, 16); ctx.restore();
    if (!(me && st > 0)) { const hx = x + 30 + (e.calm || !me ? Math.sin(t * 9 + i) * 14 : 0); ctx.fillStyle = me ? '#ffd9c2' : '#e8d5c4'; ctx.beginPath(); ctx.arc(hx, deskY - 8, 16, 0, 7); ctx.fill(); }
  }
  // smoke: layer from ceiling down to L, wavy edge, drifting blobs
  if (L > 0.005) {
    ctx.save(); rr(-W / 2, top, W, H, 26); ctx.clip();
    const edge = top + L * H;
    const g = ctx.createLinearGradient(0, top, 0, edge + 40); g.addColorStop(0, 'rgba(200,200,206,0.92)'); g.addColorStop(1, 'rgba(170,170,178,0.62)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-W / 2, top);
    for (let x = -W / 2; x <= W / 2; x += 20) ctx.lineTo(x, edge + Math.sin(x / 70 + t * 1.3) * 22 + Math.sin(x / 31 - t * 2.1) * 10);
    ctx.lineTo(W / 2, top); ctx.closePath(); ctx.fill();
    for (let i = 0; i < 9; i++) { const r = rng(hash('sm' + i)); const bx = -W / 2 + ((r() * W + t * (20 + r() * 30)) % W), by = top + r() * L * H, br = 70 + r() * 90;
      ctx.fillStyle = 'rgba(225,225,232,0.22)'; ctx.beginPath(); ctx.arc(bx, by, br, 0, 7); ctx.fill(); }
    ctx.restore();
  }
  if (e.puff && L < .98) for (let i = 0; i < 6; i++) { const k = ((t * .8 + i / 6) % 1); ctx.fillStyle = `rgba(215,215,222,${.7 * (1 - k)})`;
    ctx.beginPath(); ctx.arc(vx + 65 + k * 160 + Math.sin(i * 3 + t) * 20, vy + 90 + k * 60, 26 + k * 70, 0, 7); ctx.fill(); }
};
V.button = (e, lt, t) => { // big glossy 3D push button: n (label on cap), color, press (sec after appear, or press_on word), pulse glow
  const c = e.color || '#ff2b2b', s = e.size || 1; ctx.scale(s, s);
  const pt = e.press !== undefined ? lt - e.press : -1;
  const down = pt >= 0 ? (pt < .12 ? pt / .12 : pt < .45 ? 1 : Math.max(0, 1 - (pt - .45) / .2)) : 0;
  // base: dark metal cylinder
  ctx.fillStyle = '#1a1a20'; ctx.beginPath(); ctx.ellipse(0, 90, 300, 95, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#2c2c34'; ctx.fillRect(-300, 20, 600, 70); ctx.beginPath(); ctx.ellipse(0, 20, 300, 95, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = '#4a4a56'; ctx.lineWidth = 6; ctx.beginPath(); ctx.ellipse(0, 20, 300, 95, 0, 0, 7); ctx.stroke();
  ctx.fillStyle = '#0c0c10'; ctx.beginPath(); ctx.ellipse(0, 10, 235, 72, 0, 0, 7); ctx.fill();
  // cap: cylinder side + dome, pushed down by `down`
  const h = 110 - 80 * down, top = 10 - h;
  const pulse = .55 + .45 * Math.sin(t * 5);
  glow(alphaCol(c, .9), 40 + 50 * pulse + 80 * down);
  const dark = alphaCol('#000000', .35);
  ctx.fillStyle = c; ctx.fillRect(-220, top, 440, h); ctx.beginPath(); ctx.ellipse(0, 10, 220, 66, 0, 0, Math.PI); ctx.fill(); noGlow();
  ctx.fillStyle = dark; ctx.fillRect(-220, top, 440, h); ctx.beginPath(); ctx.ellipse(0, 10, 220, 66, 0, 0, Math.PI); ctx.fill();
  const g = ctx.createRadialGradient(-70, top - 40, 10, 0, top, 260); g.addColorStop(0, '#ffffff'); g.addColorStop(.18, c); g.addColorStop(1, alphaCol('#000000', .0));
  ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(0, top, 220, 66, 0, 0, 7); ctx.fill();
  ctx.fillStyle = g; ctx.globalAlpha *= .55; ctx.beginPath(); ctx.ellipse(0, top, 220, 66, 0, 0, 7); ctx.fill(); ctx.globalAlpha /= .55;
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.ellipse(-80, top - 22, 70, 16, -.15, 0, 7); ctx.fill();
  if (e.n !== undefined) { ctx.save(); ctx.translate(0, top); ctx.scale(1, .32); font('IDB', 230); ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(String(e.n), 0, 10); ctx.restore(); ctx.textBaseline = 'alphabetic'; }
  // press flash: expanding ring
  if (pt >= 0 && pt < .9) { const k = pt / .9; ctx.strokeStyle = alphaCol(c, (1 - k) * .9); ctx.lineWidth = 18 * (1 - k) + 2; ctx.beginPath(); ctx.ellipse(0, 10, 240 + 260 * k, 75 + 85 * k, 0, 0, 7); ctx.stroke(); }
};
V.voltmeter = (e, lt, t) => { // shock generator dial 0..max: v0 -> v1 over dur from go (sec) / go_on (word); zones, ОПАСНО and XXX at the end
  const max = e.max || 450, go = e.go ?? 0.2, k = easeIO((lt - go) / (e.dur || 1.2));
  const v = lerp(e.v0 ?? 0, e.v1 ?? 0, clamp(k)), R = 380, cy = 60;
  const ang = (x) => Math.PI + Math.PI * clamp(x / max);
  // body
  ctx.fillStyle = '#17141b'; rr(-470, -420, 940, 640, 46); ctx.fill(); ctx.strokeStyle = '#3a3340'; ctx.lineWidth = 6; ctx.stroke();
  for (const sx of [-430, 430]) for (const sy of [-380, 180]) { ctx.fillStyle = '#4a4450'; ctx.beginPath(); ctx.arc(sx, sy, 10, 0, 7); ctx.fill(); }
  // zones
  const zones = [[0, 75, '#2fe08a'], [75, 195, '#c8e02f'], [195, 300, '#ffb21a'], [300, 375, '#ff6a1a'], [375, 435, '#ff2b2b'], [435, max, '#7a0f1a']];
  ctx.lineWidth = 46; ctx.lineCap = 'butt';
  for (const [a, b, c] of zones) { ctx.strokeStyle = c; ctx.globalAlpha *= v >= a ? 1 : .28; ctx.beginPath(); ctx.arc(0, cy, R, ang(a), ang(b)); ctx.stroke(); ctx.globalAlpha /= v >= a ? 1 : .28; }
  // ticks every 15 V
  for (let x = 0; x <= max; x += 15) {
    const a = ang(x), big = x % 75 === 0, r0 = R - 40, r1 = R - (big ? 80 : 58);
    ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = big ? 6 : 3; ctx.beginPath();
    ctx.moveTo(Math.cos(a) * r0, cy + Math.sin(a) * r0); ctx.lineTo(Math.cos(a) * r1, cy + Math.sin(a) * r1); ctx.stroke();
    if (big || x === max) { font('Mono', 30, 700); ctx.fillStyle = '#d8d0dc'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(String(x), Math.cos(a) * (R - 118), cy + Math.sin(a) * (R - 118)); }
  }
  // danger labels
  font('IDX', 34); ctx.textBaseline = 'middle';
  const lab = (x, s, c) => { const a = ang(x); ctx.save(); ctx.translate(Math.cos(a) * (R + 46), cy + Math.sin(a) * (R + 46)); ctx.rotate(a + Math.PI / 2); ctx.fillStyle = c; ctx.textAlign = 'center'; ctx.fillText(s, 0, 0); ctx.restore(); };
  lab(405, 'ОПАСНО', v >= 375 ? '#ff4a4a' : 'rgba(255,90,90,0.45)'); lab(443, 'XXX', v >= 435 ? '#ffffff' : 'rgba(255,255,255,0.4)');
  // needle (trembles while moving and at high voltage)
  const tremble = (k > 0 && k < 1 ? 1 : 0) * .02 + clamp((v - 300) / 150) * .012;
  const a = ang(v) + Math.sin(t * 47) * tremble;
  const hot = v >= 375 ? '#ff2b2b' : v >= 195 ? '#ffb21a' : '#2fe08a';
  glow(alphaCol(hot, .9), 30); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 12; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(Math.cos(a) * (R - 30), cy + Math.sin(a) * (R - 30)); ctx.stroke(); noGlow();
  ctx.fillStyle = '#2a242e'; ctx.beginPath(); ctx.arc(0, cy, 42, 0, 7); ctx.fill(); ctx.fillStyle = hot; ctx.beginPath(); ctx.arc(0, cy, 18, 0, 7); ctx.fill();
  // digital readout
  ctx.fillStyle = '#0a080c'; rr(-210, 100, 420, 100, 18); ctx.fill();
  font('IDX', 76); ctx.fillStyle = hot; ctx.textAlign = 'center'; glow(alphaCol(hot, .7), 24); ctx.fillText(Math.round(v / 15) * 15 + ' В', 0, 152); noGlow();
  ctx.textBaseline = 'alphabetic'; ctx.lineCap = 'butt';
  // spark when moving
  if (k > 0 && k < 1) { const sx = Math.cos(a) * (R - 30), sy = cy + Math.sin(a) * (R - 30); ctx.strokeStyle = '#bfe9ff'; ctx.lineWidth = 4; glow('#7fd3ff', 20);
    for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(sx, sy); const r = rng(hash('sp' + Math.floor(t * 20) + i)); ctx.lineTo(sx + (r() - .5) * 120, sy + (r() - .5) * 120); ctx.stroke(); } noGlow(); }
};
V.shiplock = (e, lt, t) => { // ship lock (шлюз), side view. Keyframes [[sec, value], ...] relative to element start:
  // level (0 low .. 1 high water in chamber), ship (x 0..1 across), gA (lower gate open 0..1), gB (upper gate open 0..1), valve (0..1 water flowing)
  const kf = (arr, d) => { if (!arr) return d; let v = arr[0][1]; for (let i = 0; i < arr.length; i++) { const [ts, vs] = arr[i]; if (lt >= ts) { v = vs; const n = arr[i + 1]; if (n && lt < n[0]) v = lerp(vs, n[1], easeIO((lt - ts) / (n[0] - ts))); } } return v; };
  const lvl = kf(e.level, 0), sx = kf(e.ship, .1), gA = kf(e.gA, 0), gB = kf(e.gB, 0), valve = kf(e.valve, 0), drain = kf(e.drain, 0);
  const Wd = 1060, x0 = -Wd / 2, lowY = 230, highY = -250, chamberL = -200, chamberR = 200, floor = 430;
  // scenery: hills, clouds, trees on the upper bank
  ctx.fillStyle = '#cfe3b8'; ctx.beginPath(); ctx.moveTo(x0, highY - 40); for (let x = x0; x <= x0 + Wd; x += 40) ctx.lineTo(x, highY - 120 - 70 * Math.sin(x * .006 + 1) - 30 * Math.sin(x * .017)); ctx.lineTo(x0 + Wd, lowY); ctx.lineTo(x0, lowY); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.85)'; for (let i = 0; i < 2; i++) { const cx = ((i * 520 + t * 18) % 1300) - 650, cyy = -620 + i * 90; for (const [dx, r] of [[-50, 40], [0, 58], [55, 42]]) { ctx.beginPath(); ctx.arc(cx + dx, cyy, r, 0, 7); ctx.fill(); } }
  const ink = '#2a2622', paper = T.panel || '#fbf7ee', water = '#5fb6ff', waterD = '#2f7fd6';
  const wob = (k) => Math.sin(t * 2.2 + k) * 4;
  // ground blocks: low riverbed left, chamber, high dam right
  ctx.fillStyle = '#d9c9a8'; ctx.fillRect(x0, floor, Wd, 360); // earth
  ctx.fillStyle = '#c7b48e'; ctx.fillRect(chamberR + 20, highY + 60, x0 + Wd - chamberR - 20, floor - highY - 60); // upper level ground under high river
  // water: low river (left), chamber (lvl), high river (right)
  const chY = lerp(lowY, highY, lvl);
  const wfill = (xa, xb, y) => { const g = ctx.createLinearGradient(0, y, 0, floor); g.addColorStop(0, water); g.addColorStop(1, waterD); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(xa, floor); ctx.lineTo(xa, y + wob(xa)); for (let x = xa; x <= xb; x += 20) ctx.lineTo(x, y + Math.sin(t * 2.4 + x * .02) * 5); ctx.lineTo(xb, floor); ctx.closePath(); ctx.fill(); };
  wfill(x0, chamberL, lowY);
  wfill(chamberL, chamberR, chY);
  ctx.save(); ctx.beginPath(); ctx.rect(chamberR + 20, -400, 400, highY + 60 + 400); ctx.clip(); wfill(chamberR + 20, x0 + Wd, highY); ctx.restore();
  ctx.fillStyle = '#c7b48e'; ctx.fillRect(chamberR + 20, highY + 60, x0 + Wd - chamberR - 20, floor - highY - 60);
  for (const [tx, ts] of [[-470, 1], [-410, .8], [460, .9]]) { const ty = tx > 0 ? highY - 20 : lowY - 10; ctx.save(); ctx.translate(tx, ty + (tx > 0 ? 0 : 0)); ctx.scale(ts, ts); ctx.fillStyle = '#7a5a3a'; ctx.fillRect(-8, -30, 16, 40); ctx.fillStyle = '#4f9a5a'; ctx.strokeStyle = ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, -150 + Math.sin(t * 1.5 + tx) * 3); ctx.lineTo(55, -25); ctx.lineTo(-55, -25); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore(); }
  // chamber walls
  ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(chamberL, floor); ctx.lineTo(chamberR + 20, floor); ctx.lineTo(chamberR + 20, highY + 60); ctx.lineTo(x0 + Wd, highY + 60); ctx.stroke();
  // valve stream (from upper river into chamber through pipe)
  if (valve > 0.01) { ctx.strokeStyle = alphaCol(water, .9); ctx.lineWidth = 26 * valve; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(chamberR + 20, highY + 110 + i * 14); ctx.quadraticCurveTo(chamberR - 30, highY + 140 + i * 10, chamberR - 60 - i * 20, chY + 10); ctx.stroke(); }
    ctx.fillStyle = 'rgba(255,255,255,0.8)'; for (let i = 0; i < 10; i++) { const r = rng(hash('bub' + i)); const yy = chY + 20 + ((t * 120 + r() * 200) % 200); ctx.beginPath(); ctx.arc(chamberR - 80 - r() * 120, yy, 4 + r() * 6, 0, 7); ctx.fill(); } }
  if (drain > 0.01) { ctx.strokeStyle = alphaCol(water, .9); ctx.lineWidth = 24 * drain; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(chamberL + 40, floor - 20 - i * 12); ctx.quadraticCurveTo(chamberL - 10, floor - 10, chamberL - 90 - i * 30, lowY + 12); ctx.stroke(); }
    ctx.fillStyle = 'rgba(255,255,255,0.8)'; for (let i = 0; i < 8; i++) { const r = rng(hash('dr' + i)); const xx = chamberL - 60 - ((t * 140 + r() * 160) % 160); ctx.beginPath(); ctx.arc(xx, lowY + 14 + r() * 30, 4 + r() * 5, 0, 7); ctx.fill(); } }
  // gates: rise up out of water when open (vertical lift gates)
  const gate = (gx, top, open, col) => { const h = floor - top + 20, lift = open * (h + 40); ctx.fillStyle = col; ctx.strokeStyle = ink; ctx.lineWidth = 6; rr(gx - 18, top - lift, 36, h, 6); ctx.fill(); ctx.stroke();
    for (let y = top - lift + 30; y < top - lift + h - 10; y += 50) { ctx.beginPath(); ctx.moveTo(gx - 18, y); ctx.lineTo(gx + 18, y); ctx.stroke(); } };
  gate(chamberL, highY - 30, gA, '#e0452b'); gate(chamberR + 20, highY - 30, gB, '#e0452b');
  // ship rides chamber water when inside, else river level
  const shipX = lerp(x0 + 60, x0 + Wd - 60, sx);
  const inCh = shipX > chamberL && shipX < chamberR + 20;
  const sy = shipX <= chamberL ? lowY : shipX >= chamberR + 20 ? highY : chY;
  ctx.save(); ctx.translate(shipX, sy + Math.sin(t * 2) * 4); ctx.rotate(Math.sin(t * 1.6) * .015); ctx.scale(1.15, 1.15); if (e.flip) ctx.scale(-1, 1);
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.moveTo(-140, -50); ctx.lineTo(150, -50); ctx.lineTo(110, 26); ctx.lineTo(-120, 26); ctx.closePath(); ctx.fill(); ctx.stroke(); // hull
  ctx.fillStyle = e.color || '#2f6fd6'; ctx.fillRect(-128, -18, 262, 14);
  ctx.fillStyle = '#ffffff'; rr(-80, -120, 130, 70, 8); ctx.fill(); ctx.stroke(); // cabin
  ctx.fillStyle = '#9fdcff'; for (let i = 0; i < 3; i++) { rr(-66 + i * 40, -104, 26, 24, 4); ctx.fill(); }
  ctx.fillStyle = '#e0452b'; rr(-10, -170, 34, 52, 6); ctx.fill(); ctx.stroke(); // funnel
  if (e.smoke !== false) { ctx.fillStyle = 'rgba(120,110,100,0.35)'; for (let i = 0; i < 4; i++) { const k = ((t * .8 + i * .25) % 1); ctx.beginPath(); ctx.arc(7 - k * 90, -190 - k * 120, 14 + k * 26, 0, 7); ctx.fill(); } }
  if (e.face) { ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(110, -20, 6, 0, 7); ctx.fill(); }
  ctx.restore();
  void inCh;
};
V.elevator = (e, lt, t) => { // lift shaft in section (doodle). Keyframes [[sec, value], ...] from element start:
  // pos (cab 0 ground .. 1 top), cw (counterweight 0 low .. 1 high, default 1-pos), cwv (counterweight visible 0..1),
  // r1 r2 r3 (rope state: 0 ok, 0.3 frayed/glowing, 1 snapped), brake (safety wedges 0..1), sparks (0..1), gov (governor tripped 0..1),
  // spd (governor speed), smoke (motor overload 0..1), mood: [[sec, "happy|scared|calm|wave"], ...] person in the cab.
  // mode: "brake" close-up of the safety wedge on the rail, "governor" close-up of the speed governor.
  const kf = (arr, d) => { if (arr === undefined) return d; if (!Array.isArray(arr)) return arr; let v = arr[0][1]; for (let i = 0; i < arr.length; i++) { const [ts, vs] = arr[i]; if (lt >= ts) { v = vs; const n = arr[i + 1]; if (n && lt < n[0] && typeof vs === 'number') v = lerp(vs, n[1], (e.linear ? clamp : easeIO)((lt - ts) / (n[0] - ts))); } } return v; };
  const ink = '#2a2622', steel = '#9aa3ad', red = '#e0452b', yel = '#f2b51c';
  const sd2 = hash(e.id || 'lift');
  const brake = kf(e.brake, 0), sparks = kf(e.sparks, 0), gov = kf(e.gov, 0), spd = kf(e.spd, 1);
  const sparkBurst = (x, y, dir, k) => { if (k <= .02) return; ctx.save(); glow('#ffcf4a', 24); ctx.lineCap = 'round';
    for (let i = 0; i < 14; i++) { const r = rng(hash('sp' + Math.floor(t * 24) + i + x)); const a = -Math.PI / 2 + dir * (.3 + r() * 1.3), L = (40 + r() * 140) * k;
      ctx.strokeStyle = r() > .5 ? '#ffe27a' : '#ff9a2b'; ctx.lineWidth = 3 + r() * 4; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * L, y - Math.sin(a) * L * -1); ctx.stroke(); }
    noGlow(); ctx.restore(); };
  if (e.mode === 'brake') { // close-up: rail in the middle, cab frame on the left, wedge rises and grips
    ctx.fillStyle = '#e9e0cc'; rr(-420, -480, 840, 960, 40); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.stroke();
    const slide = (1 - brake) * Math.sin(t * 0) ; void slide;
    const fall = kf(e.fall, 0); // rail texture scrolls while the cab falls
    ctx.save(); rr(-420, -480, 840, 960, 40); ctx.clip();
    ctx.fillStyle = steel; ctx.fillRect(40, -480, 90, 960); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.strokeRect(40, -490, 90, 980);
    ctx.strokeStyle = 'rgba(42,38,34,0.35)'; ctx.lineWidth = 4; for (let k = 0; k < 9; k++) { const y = ((k * 130 + fall * 2600) % 1170) - 585; ctx.beginPath(); ctx.moveTo(40, y); ctx.lineTo(130, y); ctx.stroke(); }
    // cab frame (left) with the wedge housing
    ctx.fillStyle = '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-400, -300, 330, 560, 18); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#ffd36b'; rr(-70, -60, 110, 260, 10); ctx.fill(); ctx.stroke(); // housing
    // wedge: slides up and right into the rail
    const wy = lerp(150, 10, brake), wx = lerp(-40, 10, brake);
    ctx.fillStyle = red; ctx.beginPath(); ctx.moveTo(wx, wy - 120); ctx.lineTo(wx + 30, wy - 120); ctx.lineTo(wx + 30, wy + 60); ctx.lineTo(wx - 30, wy + 60); ctx.closePath(); ctx.fill(); ctx.stroke();
    // lever from governor rope
    ctx.strokeStyle = ink; ctx.lineWidth = 10; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-200, 230); ctx.lineTo(wx - 10, wy + 60); ctx.stroke();
    ctx.strokeStyle = '#6b5b4a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-200, 230); ctx.lineTo(-200, 480); ctx.stroke(); ctx.lineCap = 'butt';
    ctx.restore();
    sparkBurst(40, wy - 40, 1, sparks); sparkBurst(40, wy + 20, 1, sparks * .7);
    if (brake > .95) { const q = spring(lt - (e.lockAt || 0), 12, 7); void q; }
    return;
  }
  if (e.mode === 'governor') { // close-up: wheel with flyweights; spins with spd, weights fly out, pawl catches at gov
    ctx.fillStyle = '#e9e0cc'; rr(-420, -480, 840, 960, 40); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.stroke();
    const ang = (e._ang = (t * 2.2 * spd)) * (1 - gov * .999) + gov * 0; const R = 230;
    ctx.save(); ctx.translate(0, -40);
    ctx.lineWidth = 10; ctx.strokeStyle = ink; ctx.fillStyle = gov > .5 ? '#ffd9d2' : '#ffffff'; ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fill(); ctx.stroke();
    // ratchet teeth on the rim
    for (let k = 0; k < 16; k++) { const a = ang + k * Math.PI / 8; ctx.fillStyle = ink; ctx.save(); ctx.rotate(a); ctx.beginPath(); ctx.moveTo(R - 4, -14); ctx.lineTo(R + 30, 0); ctx.lineTo(R - 4, 14); ctx.fill(); ctx.restore(); }
    // flyweights swing out with speed
    const out = clamp((spd - 1) / 3); for (const sgn of [-1, 1]) { ctx.save(); ctx.rotate(ang); const px = sgn * lerp(60, 150, out); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(px, -40 * sgn); ctx.stroke(); ctx.fillStyle = out > .7 ? red : yel; ctx.beginPath(); ctx.arc(px, -40 * sgn, 38, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore(); }
    ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(0, 0, 22, 0, 7); ctx.fill();
    // pawl (catch) on the right drops into teeth
    ctx.save(); ctx.translate(R + 70, -120); ctx.rotate(lerp(-.5, .35, gov)); ctx.fillStyle = gov > .5 ? red : '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 8;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-30, 150); ctx.lineTo(10, 150); ctx.lineTo(24, 0); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(12, 6, 10, 0, 7); ctx.fill(); ctx.restore();
    // motion lines when fast
    if (spd > 1.5 && gov < .5) { ctx.strokeStyle = 'rgba(42,38,34,0.5)'; ctx.lineWidth = 6; for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.arc(0, 0, R + 60 + k * 22, ang * 1.0 + k, ang + k + .9); ctx.stroke(); } }
    ctx.restore();
    // rope going down to the cab
    ctx.strokeStyle = '#6b5b4a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-R, -40); ctx.lineTo(-R, 470); ctx.moveTo(R, -40); ctx.lineTo(R, 470); ctx.stroke();
    if (gov > .5) sparkBurst(R + 50, -60, -1, clamp((1 - (lt - (e.tripAt || 0)) / 1.2)) * (sparks || 1));
    return;
  }
  const pos = kf(e.pos, 0), cwp = kf(e.cw, 1 - pos), cwv = kf(e.cwv, 1), smoke = kf(e.smoke, 0);
  const top = -700, mrB = -430, pit = 450, wl = -340, wr = 340, SH = 110, SX = 70, SY = -575;
  const cabW = 280, cabH = 250, cabX = SX - SH; // cab centred under the sheave's left side
  const cabB = lerp(pit - 10, mrB + 30 + cabH, pos), cabT = cabB - cabH;
  const cwX = SX + SH, cwH = 190, cwT = lerp(pit - 10 - cwH, mrB + 40, cwp);
  // building: machine room + shaft
  ctx.fillStyle = '#e9e0cc'; ctx.fillRect(wl, top, wr - wl, pit - top);
  ctx.fillStyle = '#d6c9ad'; ctx.fillRect(wl, top, wr - wl, mrB - top);
  ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.lineJoin = 'round';
  wobbleLine([[wl, top], [wr, top], [wr, pit], [wl, pit], [wl, top]], sd2 + 'box', t, 2); ctx.stroke();
  ctx.lineWidth = 6; wobbleLine([[wl, mrB], [SX - SH - 40, mrB]], sd2 + 'mf1', t, 2); ctx.stroke(); wobbleLine([[SX - SH + 40, mrB], [SX + SH - 40, mrB]], sd2 + 'mf2', t, 2); ctx.stroke(); wobbleLine([[SX + SH + 40, mrB], [wr, mrB]], sd2 + 'mf3', t, 2); ctx.stroke();
  // floors: landing marks + little doors on the left wall
  for (let k = 0; k < 4; k++) { const fy = lerp(pit - 10, mrB + 30 + cabH, k / 3); ctx.strokeStyle = 'rgba(42,38,34,0.35)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(wl, fy); ctx.lineTo(wl - 40, fy); ctx.stroke();
    ctx.fillStyle = Math.abs(pos - k / 3) < .04 ? '#7fd36b' : 'rgba(42,38,34,0.25)'; ctx.beginPath(); ctx.arc(wl - 22, fy - 40, 9, 0, 7); ctx.fill(); }
  // rails
  ctx.strokeStyle = steel; ctx.lineWidth = 10; for (const rx of [cabX - cabW / 2 - 14, cabX + cabW / 2 + 14]) { ctx.beginPath(); ctx.moveTo(rx, mrB); ctx.lineTo(rx, pit); ctx.stroke(); }
  // governor (top left) + its rope down to the pit, tied to the cab
  const GX = wl + 55, GY = top + 95, gr = 34, ga = t * (2 + 6 * clamp(spd - 1, 0, 3)) * (gov > .5 ? 0 : 1);
  ctx.strokeStyle = '#6b5b4a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(GX - gr, GY); ctx.lineTo(GX - gr, pit - 20); ctx.moveTo(GX + gr, GY); ctx.lineTo(GX + gr, cabB - 60); ctx.stroke();
  ctx.fillStyle = gov > .5 ? red : '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(GX, GY, gr, 0, 7); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(GX, GY); ctx.lineTo(GX + Math.cos(ga) * gr, GY + Math.sin(ga) * gr); ctx.moveTo(GX, GY); ctx.lineTo(GX - Math.cos(ga) * gr, GY - Math.sin(ga) * gr); ctx.stroke();
  if (gov > .5) { ctx.strokeStyle = red; ctx.lineWidth = 6; for (let k = 0; k < 3; k++) { const a = -2.4 + k * .6; ctx.beginPath(); ctx.moveTo(GX + Math.cos(a) * (gr + 10), GY + Math.sin(a) * (gr + 10)); ctx.lineTo(GX + Math.cos(a) * (gr + 30), GY + Math.sin(a) * (gr + 30)); ctx.stroke(); } }
  // motor + traction sheave
  const shk = smoke > .05 ? Math.sin(t * 50) * 4 * smoke : 0;
  ctx.save(); ctx.translate(shk, 0);
  ctx.fillStyle = smoke > .3 ? '#ffb3a6' : '#8fb7e6'; ctx.strokeStyle = ink; ctx.lineWidth = 7; rr(SX - 60, SY - 105, 120, 70, 12); ctx.fill(); ctx.stroke();
  const rot = pos * 9 + (e.spin ? t * 3 : 0);
  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(SX, SY, SH - 30, 0, 7); ctx.fill(); ctx.lineWidth = 9; ctx.stroke();
  ctx.lineWidth = 6; for (let k = 0; k < 4; k++) { const a = rot + k * Math.PI / 2; ctx.beginPath(); ctx.moveTo(SX, SY); ctx.lineTo(SX + Math.cos(a) * (SH - 34), SY + Math.sin(a) * (SH - 34)); ctx.stroke(); }
  ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(SX, SY, 16, 0, 7); ctx.fill();
  ctx.restore();
  if (smoke > .02) { for (let i = 0; i < 6; i++) { const k = ((t * .9 + i / 6) % 1); ctx.fillStyle = `rgba(90,85,80,${.45 * smoke * (1 - k)})`; ctx.beginPath(); ctx.arc(SX - 20 + Math.sin(i * 3 + t) * 30, SY - 120 - k * 160, 16 + k * 40, 0, 7); ctx.fill(); } }
  // ropes: 3 per side, over the top of the sheave
  const ropes = [kf(e.r1, 0), kf(e.r2, 0), kf(e.r3, 0)];
  ctx.lineCap = 'round';
  ropes.forEach((st, i) => {
    const dx = (i - 1) * 16, snapped = st > .5, fray = !snapped && st > .15;
    ctx.strokeStyle = fray ? (Math.sin(t * 14) > 0 ? red : '#ff9a7a') : '#4a4a52'; ctx.lineWidth = 7;
    if (fray) glow(alphaCol(red, .8), 18);
    if (!snapped) {
      ctx.beginPath(); ctx.arc(SX, SY, SH - 8 - i * 8, Math.PI, 0); ctx.stroke(); // over the sheave
      ctx.beginPath(); ctx.moveTo(SX - SH + 8 + i * 8, SY); ctx.lineTo(cabX + dx, cabT); ctx.stroke();
      if (cwv > .05) { ctx.beginPath(); ctx.moveTo(SX + SH - 8 - i * 8, SY); ctx.lineTo(cwX + dx * .6, cwT); ctx.stroke(); }
    } else { // whipping loose ends
      const k = clamp((st - .5) * 2), wv = Math.sin(t * 9 + i) * 30 * (1 - k * .5);
      ctx.beginPath(); ctx.arc(SX, SY, SH - 8 - i * 8, Math.PI, Math.PI * 1.7); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(SX - SH + 8 + i * 8, SY); ctx.quadraticCurveTo(SX - SH - 40 + wv, SY + 90, SX - SH + 10 - wv, SY + 160 + i * 20); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cabX + dx, cabT); ctx.quadraticCurveTo(cabX + dx + wv, cabT - 50, cabX + dx + 30 - wv, cabT - 100 - i * 15); ctx.stroke();
    }
    noGlow();
  });
  ctx.lineCap = 'butt';
  // counterweight
  if (cwv > .02) { ctx.save(); ctx.translate(cwX, cwT + cwH / 2); const q = cwv; ctx.scale(q, q); ctx.fillStyle = '#5a5f6a'; ctx.strokeStyle = ink; ctx.lineWidth = 7; rr(-55, -cwH / 2, 110, cwH, 10); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 4; for (let k = 1; k < 5; k++) { ctx.beginPath(); ctx.moveTo(-45, -cwH / 2 + k * cwH / 5); ctx.lineTo(45, -cwH / 2 + k * cwH / 5); ctx.stroke(); } ctx.restore(); }
  // cab
  ctx.save(); ctx.translate(cabX, cabB);
  ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = ink; ctx.lineWidth = 9; rr(-cabW / 2, -cabH, cabW, cabH, 14); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#ffd36b'; ctx.fillRect(-cabW / 2 + 8, -cabH + 8, cabW - 16, 16);
  // safety wedges at both rails (bottom corners)
  for (const sg of [-1, 1]) { const bx = sg * (cabW / 2 + 2), wy = lerp(-10, -40, brake); ctx.fillStyle = brake > .3 ? red : '#ffd36b'; ctx.strokeStyle = ink; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.moveTo(bx, wy - 46); ctx.lineTo(bx + sg * lerp(4, 14, brake), wy - 46); ctx.lineTo(bx + sg * lerp(4, 14, brake), wy + 6); ctx.lineTo(bx - sg * 10, wy + 6); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  // person
  const mood = kf(e.mood, 'calm'), scared = mood === 'scared', hap = mood === 'happy' || mood === 'wave';
  const pj = scared ? Math.sin(t * 40) * 3 : 0; ctx.translate(pj, 0);
  ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.ellipse(0, -180, 34, 37, 0, 0, 7); ctx.fillStyle = '#fbf7ee'; ctx.fill(); ctx.stroke();
  wobbleLine([[0, -143], [0, -60]], sd2 + 'pb', t, 2); ctx.stroke();
  wobbleLine([[0, -60], [-28, 0]], sd2 + 'pl', t, 2); ctx.stroke(); wobbleLine([[0, -60], [28, 0]], sd2 + 'pr', t, 2); ctx.stroke();
  const wav = mood === 'wave' ? Math.sin(t * 10) * 20 : 0;
  const arms = scared ? [[-60, -190], [60, -190]] : mood === 'wave' ? [[-40, -80], [70, -175 + wav]] : hap ? [[-55, -150], [55, -150]] : [[-38, -80], [38, -80]];
  wobbleLine([[0, -125], arms[0]], sd2 + 'pa', t, 2); ctx.stroke(); wobbleLine([[0, -125], arms[1]], sd2 + 'pc', t, 2); ctx.stroke();
  ctx.fillStyle = ink; if (scared) { ctx.beginPath(); ctx.arc(-12, -188, 8, 0, 7); ctx.arc(12, -188, 8, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(0, -164, 10, 13, 0, 0, 7); ctx.fill();
    ctx.fillStyle = '#5fb6ff'; for (let k = 0; k < 2; k++) { const yy = -205 + ((t * 80 + k * 30) % 60); ctx.beginPath(); ctx.arc(38 + k * 8, yy, 6, 0, 7); ctx.fill(); } }
  else { ctx.beginPath(); ctx.arc(-12, -186, 5, 0, 7); ctx.arc(12, -186, 5, 0, 7); ctx.fill(); ctx.beginPath(); if (hap) ctx.arc(0, -172, 13, .2, Math.PI - .2); else { ctx.moveTo(-10, -165); ctx.lineTo(10, -165); } ctx.stroke(); }
  ctx.lineCap = 'butt'; ctx.restore();
  // sparks at the rails
  sparkBurst(cabX - cabW / 2 - 14, cabB - 40, -1, sparks); sparkBurst(cabX + cabW / 2 + 14, cabB - 40, 1, sparks);
  // pit buffer springs
  ctx.strokeStyle = ink; ctx.lineWidth = 5; for (const bx of [cabX, cwX]) { ctx.beginPath(); for (let k = 0; k <= 8; k++) ctx.lineTo(bx + (k % 2 ? 18 : -18), pit - 2 - k * 6); ctx.stroke(); }
};
V.keys = (e, lt, t) => { // keyboard: layout ru|en, hl letters light up at hlAt, typing = random presses
  const rows = e.layout === 'en' ? ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM'] : ['ЙЦУКЕНГШЩЗХ', 'ФЫВАПРОЛДЖЭ', 'ЯЧСМИТЬБЮ'];
  const k = 76, g = 10, light = D.theme === 'light' || D.theme === 'doodle', hl = e.hl || '', hk = clamp((lt - (e.hlAt ?? .6)) / .4);
  const pressed = e.typing ? rng(hash('k' + Math.floor(t * 9)))() : -1;
  rows.forEach((row, r) => {
    const w = row.length * (k + g) - g, y = (r - 1) * (k + g) - k / 2;
    [...row].forEach((ch, i) => {
      const x = -w / 2 + i * (k + g) + r * 18, on = hl.includes(ch), pr = e.typing && Math.floor(pressed * 30) === r * 11 + i;
      ctx.fillStyle = light ? '#d9d2c6' : '#05060a'; rr(x, y + 6, k, k, 14); ctx.fill();
      ctx.fillStyle = on && hk > 0 ? alphaCol(e.color || T.acc, .25 + .75 * hk) : (light ? '#ffffff' : '#1d2333'); rr(x, y + (pr ? 6 : 0), k, k, 14); ctx.fill();
      font('IDX', 36); ctx.fillStyle = on && hk > .5 ? '#fff' : (light ? '#2a2733' : '#cfd6e6'); ctx.textAlign = 'center'; ctx.fillText(ch, x + k / 2, y + k / 2 + 13 + (pr ? 6 : 0));
    });
  });
};
V.battery = (e, lt, t) => { // big phone battery: pct from->to over dur, colour by level, blinks when low, charging bolt
  const k = easeOut(lt / (e.dur || 1.6)), p = clamp(lerp(e.p0 ?? 100, e.p1 ?? e.p0 ?? 100, k) / 100);
  const w = 520, h = 250, col = e.color || (p > .5 ? '#2fd36b' : p > .2 ? '#ffc21a' : '#ff3b3b');
  const blink = p <= .1 && !e.charging ? (Math.sin(t * 12) > 0 ? 1 : .25) : 1;
  ctx.fillStyle = D.theme === 'light' || D.theme === 'doodle' ? '#ffffff' : '#10131b'; rr(-w / 2, -h / 2, w, h, 48); ctx.fill();
  ctx.strokeStyle = D.theme === 'light' ? '#16151a' : '#e8ecf5'; ctx.lineWidth = 18; ctx.stroke();
  ctx.fillStyle = ctx.strokeStyle; rr(w / 2 + 6, -48, 36, 96, 14); ctx.fill();
  ctx.globalAlpha *= blink; if (D.theme !== 'light') glow(alphaCol(col, .8), 40); ctx.fillStyle = col;
  rr(-w / 2 + 24, -h / 2 + 24, Math.max(18, (w - 48) * p), h - 48, 26); ctx.fill(); noGlow(); ctx.globalAlpha /= blink;
  if (e.charging) { const pu = 1 + .08 * Math.sin(t * 8); ctx.save(); ctx.scale(.42 * pu, .42 * pu); ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#16151a'; ctx.lineWidth = 16;
    ctx.beginPath(); ctx.moveTo(40, -220); ctx.lineTo(-110, 30); ctx.lineTo(0, 30); ctx.lineTo(-40, 220); ctx.lineTo(110, -40); ctx.lineTo(0, -40); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore(); }
  if (e.pct !== false) { font('IDB', 92); ctx.textAlign = 'center'; ctx.fillStyle = col; ctx.globalAlpha *= blink; ctx.fillText(`${Math.round(p * 100)}%`, 0, h / 2 + 120); ctx.globalAlpha /= blink; }
};
V.socket = (e, lt, t) => { // wall power outlet (EU), glows softly
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#cfc6b8'; ctx.lineWidth = 6; glow('rgba(0,0,0,0.18)', 30); rr(-150, -150, 300, 300, 46); ctx.fill(); noGlow(); ctx.stroke();
  ctx.fillStyle = '#f1ece4'; ctx.beginPath(); ctx.arc(0, 0, 105, 0, 7); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#2a2733'; ctx.beginPath(); ctx.arc(-42, 0, 17, 0, 7); ctx.arc(42, 0, 17, 0, 7); ctx.fill();
  if (e.glow !== false) { ctx.strokeStyle = alphaCol(T.acc, .35 + .25 * Math.sin(t * 4)); ctx.lineWidth = 10; rr(-170, -170, 340, 340, 56); ctx.stroke(); }
};
V.plug = (e, lt, t) => { // phone bottom with port, cable plug rises from below; fit:false = bounces off (wrong connector)
  const fit = e.fit !== false, tTouch = .8;
  ctx.fillStyle = "#16151a"; rr(-150, -560, 300, 600, 56); ctx.fill(); ctx.fillStyle = "#26324d"; rr(-128, -540, 256, 540, 38); ctx.fill();
  ctx.fillStyle = '#0a0a0e'; rr(-38, 22, 76, 14, 7); ctx.fill(); // port (narrow)
  let py = lerp(560, 50, easeOut(lt / tTouch)), sh = 0;
  if (lt > tTouch) { const b = lt - tTouch; if (fit) py = lerp(50, 30, clamp(b / .15)); else { py = 50 + Math.abs(Math.sin(b * 9)) * 70 * Math.exp(-b * 3); sh = Math.sin(b * 60) * 10 * Math.exp(-b * 4); } }
  ctx.save(); ctx.translate(sh, py);
  ctx.strokeStyle = '#f4f1ec'; ctx.lineWidth = 34; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 150); ctx.bezierCurveTo(0, 360, 140, 420, 120, 800); ctx.stroke(); ctx.lineCap = 'butt';
  ctx.fillStyle = '#f4f1ec'; ctx.strokeStyle = '#bdb6aa'; ctx.lineWidth = 5; rr(-58, 20, 116, 140, 22); ctx.fill(); ctx.stroke(); // housing
  ctx.fillStyle = '#c9ccd4'; if (fit) rr(-30, -4, 60, 26, 6); else rr(-62, -14, 124, 36, 6); ctx.fill(); // connector: wide = wrong
  ctx.restore();
  if (lt > tTouch + .25) { const k = spring(lt - tTouch - .25); ctx.save(); ctx.translate(fit ? 0 : 230, fit ? -120 : 10); ctx.scale(.55 * k, .55 * k);
    ctx.strokeStyle = fit ? '#2fd36b' : '#ff3b3b'; ctx.lineWidth = 34; ctx.lineCap = 'round'; ctx.beginPath();
    if (fit) { ctx.moveTo(-130, 0); ctx.lineTo(-30, 100); ctx.lineTo(150, -110); } else { ctx.moveTo(-110, -110); ctx.lineTo(110, 110); ctx.moveTo(110, -110); ctx.lineTo(-110, 110); }
    ctx.stroke(); ctx.lineCap = 'butt'; ctx.restore(); }
};
V.wifi = (e, lt, t) => { // Wi-Fi signal: bars b0 -> b1 (0..3) over dur, colour by level, blinks + red cross at 0; card: false = no backing pill
  const d = e.dur || 1.2, k = clamp(lt / d), b = Math.round(lerp(e.b0 ?? 3, e.b1 ?? (e.b0 ?? 3), easeIO(k)));
  const col = ['#ff3b3b', '#ff8a1f', '#ffc21a', '#2fd36b'][b], blink = b === 0 && (t * 3) % 1 < .5;
  if (e.card !== false) { ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 12; rr(-170, -170, 340, 300, 70); ctx.fill(); noGlow(); ctx.shadowOffsetY = 0; }
  ctx.lineCap = 'round'; ctx.lineWidth = 30;
  for (let i = 1; i <= 3; i++) { // arcs centred at (0,70)
    ctx.strokeStyle = i <= b ? col : 'rgba(40,40,50,0.16)'; if (i <= b && b === 3) glow(alphaCol(col, .7), 26);
    ctx.beginPath(); ctx.arc(0, 75, 50 + i * 42, Math.PI * 1.25, Math.PI * 1.75); ctx.stroke(); noGlow();
  }
  ctx.fillStyle = b > 0 ? col : (blink ? '#ff3b3b' : 'rgba(40,40,50,0.3)'); ctx.beginPath(); ctx.arc(0, 75, 20, 0, 7); ctx.fill();
  if (b === 0) { ctx.strokeStyle = '#ff3b3b'; ctx.lineWidth = 22; ctx.globalAlpha *= blink ? 1 : .55; ctx.beginPath(); ctx.moveTo(60, -10); ctx.lineTo(130, 60); ctx.moveTo(130, -10); ctx.lineTo(60, 60); ctx.stroke(); }
  ctx.lineCap = 'butt';
};
V.loader = (e, lt, t) => { // buffering spinner; stuck: true = it freezes and jerks (bad internet), done_at: sec -> green check
  if (e.done_at !== undefined && lt > e.done_at) { const q = spring(lt - e.done_at, 12, 7); ctx.scale(.4 + .6 * q, .4 + .6 * q); ctx.fillStyle = '#2fd36b'; ctx.beginPath(); ctx.arc(0, 0, 120, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 26; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-55, 0); ctx.lineTo(-12, 45); ctx.lineTo(60, -40); ctx.stroke(); ctx.lineCap = 'butt'; return; }
  const sp = e.stuck ? (Math.floor(t * 2) % 3 === 0 ? 0 : 2.5) : 6, a0 = e.stuck ? Math.floor(t * 1.5) * 1.1 : t * sp;
  ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.beginPath(); ctx.arc(0, 0, 150, 0, 7); ctx.fill();
  for (let i = 0; i < 10; i++) { const a = a0 + i * Math.PI / 5; ctx.fillStyle = `rgba(255,255,255,${.15 + .85 * i / 9})`; ctx.beginPath(); ctx.arc(Math.cos(a) * 90, Math.sin(a) * 90, 6 + i * 1.6, 0, 7); ctx.fill(); }
};
V.oldphone = (e, lt, t) => { // 2000s push-button phone: full battery bars + snake game running on the LCD
  ctx.fillStyle = '#2b3448'; rr(-150, -360, 300, 720, 70); ctx.fill(); ctx.fillStyle = '#3a465f'; rr(-132, -342, 264, 684, 58); ctx.fill();
  ctx.fillStyle = '#2b3448'; rr(70, -440, 34, 110, 14); ctx.fill(); // antenna
  ctx.fillStyle = '#9fc46a'; rr(-104, -290, 208, 190, 14); ctx.fill(); ctx.fillStyle = '#2d3a1c';
  for (let b = 0; b < 4; b++) ctx.fillRect(-92 + b * 0, -276 + b * 14, 10 + b * 6, 9); // signal bars (left)
  for (let b = 0; b < 4; b++) ctx.fillRect(88 - 16, -276 + b * 14, 16, 9); // battery bars (right, full)
  const cell = 11, cols = 14, rows = 9, ox = -77, oy = -232, step = Math.floor(t * 8);
  const path = []; for (let x = 0; x < cols; x++) path.push([x, 1]); for (let y = 2; y < rows; y++) path.push([cols - 1, y]); for (let x = cols - 2; x >= 0; x--) path.push([x, rows - 1]); for (let y = rows - 2; y > 1; y--) path.push([0, y]);
  for (let i = 0; i < 7; i++) { const [x, y] = path[((step - i) % path.length + path.length) % path.length]; ctx.fillRect(ox + x * cell, oy + y * cell, cell - 2, cell - 2); }
  const [fx, fy] = path[(Math.floor(step / path.length) * 17 + 9) % path.length]; ctx.fillRect(ox + fx * cell + 2, oy + (fy === 1 ? 4 : fy) * cell + 2, cell - 5, cell - 5);
  ctx.fillStyle = '#566482'; rr(-70, -70, 140, 46, 20); ctx.fill();
  for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) { ctx.fillStyle = '#c9d2e4'; rr(-100 + c * 72, 0 + r * 72, 56, 50, 16); ctx.fill(); }
  if (e.shine !== false) { const g = ctx.createLinearGradient(-150, -360, 150, 360); g.addColorStop(0, 'rgba(255,255,255,0.18)'); g.addColorStop(.4, 'rgba(255,255,255,0)'); ctx.fillStyle = g; rr(-150, -360, 300, 720, 70); ctx.fill(); }
};
V.jeans = (e, lt, t) => { // front of blue jeans: 5 pockets, copper rivets. hl: watch|rivets (from hlAt / hlAt_on), watch: true = pocket watch rises (watchAt), tear: true = ripped pocket
  const hlOn = e.hl && lt >= (e.hlAt || 0), hk = hlOn ? clamp((lt - (e.hlAt || 0)) / .4) : 0;
  const body = () => { ctx.beginPath(); ctx.moveTo(-360, -430); ctx.lineTo(360, -430); ctx.lineTo(380, -360); ctx.quadraticCurveTo(415, 0, 400, 200); ctx.lineTo(390, 470); ctx.lineTo(30, 470); ctx.lineTo(10, 190); ctx.lineTo(0, 165); ctx.lineTo(-10, 190); ctx.lineTo(-30, 470); ctx.lineTo(-390, 470); ctx.lineTo(-400, 200); ctx.quadraticCurveTo(-415, 0, -380, -360); ctx.closePath(); };
  ctx.save(); ctx.shadowColor = 'rgba(30,40,80,0.35)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20;
  const g = ctx.createLinearGradient(0, -430, 0, 470); g.addColorStop(0, '#3a6bb8'); g.addColorStop(1, '#22457f'); ctx.fillStyle = g; body(); ctx.fill(); noGlow(); ctx.shadowOffsetY = 0;
  body(); ctx.clip(); ctx.strokeStyle = 'rgba(255,255,255,0.06)'; ctx.lineWidth = 3; ctx.beginPath(); for (let k = -900; k < 900; k += 14) { ctx.moveTo(k, -450); ctx.lineTo(k + 920, 470); } ctx.stroke();
  for (const sx of [-1, 1]) { ctx.save(); ctx.translate(sx * 215, 330); ctx.scale(.55, 1); const lg = ctx.createRadialGradient(0, 0, 0, 0, 0, 230); lg.addColorStop(0, 'rgba(200,222,255,0.22)'); lg.addColorStop(1, 'rgba(200,222,255,0)'); ctx.fillStyle = lg; ctx.beginPath(); ctx.arc(0, 0, 230, 0, 7); ctx.fill(); ctx.restore(); }
  ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(-400, -430, 800, 70); ctx.restore();
  const stitch = (fn) => { ctx.save(); ctx.setLineDash([16, 11]); ctx.strokeStyle = '#e9a93f'; ctx.lineWidth = 5; ctx.beginPath(); fn(); ctx.stroke(); ctx.restore(); };
  stitch(() => { ctx.moveTo(-372, -358); ctx.lineTo(372, -358); ctx.moveTo(-362, -418); ctx.lineTo(362, -418); ctx.moveTo(48, -355); ctx.lineTo(48, 70); ctx.quadraticCurveTo(48, 140, 4, 158); });
  for (const sx of [-1, 1]) { // front pocket openings
    ctx.fillStyle = 'rgba(10,20,50,0.28)'; ctx.beginPath(); ctx.moveTo(sx * 200, -360); ctx.quadraticCurveTo(sx * 205, -150, sx * 398, -128); ctx.lineTo(sx * 392, -150); ctx.quadraticCurveTo(sx * 225, -170, sx * 218, -360); ctx.closePath(); ctx.fill();
    stitch(() => { ctx.moveTo(sx * 190, -358); ctx.quadraticCurveTo(sx * 190, -135, sx * 396, -112); });
  }
  for (const x of [-300, -110, 110, 300]) { ctx.fillStyle = '#2d589d'; rr(x - 20, -446, 40, 96, 8); ctx.fill(); stitch(() => { ctx.moveTo(x - 10, -436); ctx.lineTo(x - 10, -360); ctx.moveTo(x + 10, -436); ctx.lineTo(x + 10, -360); }); }
  ctx.fillStyle = '#b87333'; ctx.beginPath(); ctx.arc(0, -390, 24, 0, 7); ctx.fill(); ctx.strokeStyle = '#7a4a1e'; ctx.lineWidth = 5; ctx.stroke(); ctx.fillStyle = '#e3a56a'; ctx.beginPath(); ctx.arc(-6, -396, 8, 0, 7); ctx.fill();
  if (e.watch) { // gold pocket watch rising out of the small pocket (patch is drawn over its lower half)
    const r = easeOut((lt - (e.watchAt || 0)) / .7), wy = lerp(-290, -385, r), wx = -285;
    if (r > 0) { ctx.strokeStyle = '#d9b44a'; ctx.lineWidth = 7; ctx.setLineDash([9, 5]); ctx.beginPath(); ctx.moveTo(wx, wy - 40); ctx.quadraticCurveTo(wx - 20, -470, -300, -440); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = '#e8c04f'; glow('rgba(255,210,80,0.8)', 30 * r); ctx.beginPath(); ctx.arc(wx, wy, 52, 0, 7); ctx.fill(); noGlow(); ctx.fillStyle = '#fffaf0'; ctx.beginPath(); ctx.arc(wx, wy, 38, 0, 7); ctx.fill();
      ctx.strokeStyle = '#2a2433'; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(wx, wy); ctx.lineTo(wx + Math.cos(t * 2) * 26, wy + Math.sin(t * 2) * 26); ctx.moveTo(wx, wy); ctx.lineTo(wx, wy - 18); ctx.stroke(); ctx.lineCap = 'butt'; }
  }
  // watch pocket patch (viewer's left = wearer's right)
  ctx.fillStyle = '#4174c2'; rr(-345, -350, 115, 100, 6); ctx.fill(); ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(-345, -350, 115, 6);
  stitch(() => { ctx.rect(-337, -342, 99, 84); });
  const rivets = [[-336, -342], [-239, -342], [-198, -352], [-392, -118], [198, -352], [392, -118]];
  rivets.forEach(([x, y], i) => {
    const pop = e.hl === 'rivets' && hlOn ? spring(lt - (e.hlAt || 0) - i * .12) : 0, rs = 13 + pop * 7;
    if (pop > 0) { glow('rgba(255,170,80,0.95)', 34); }
    ctx.fillStyle = '#c47a3a'; ctx.beginPath(); ctx.arc(x, y, rs, 0, 7); ctx.fill(); noGlow(); ctx.fillStyle = '#f2b77a'; ctx.beginPath(); ctx.arc(x - 3, y - 4, rs * .38, 0, 7); ctx.fill();
    if (pop > .2) { ctx.strokeStyle = alphaCol('#ffb35a', .7 * (1 - clamp((lt - (e.hlAt || 0) - i * .12) / 1.2))); ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(x, y, rs + 30 * clamp((lt - (e.hlAt || 0) - i * .12) / 1.2) + 8, 0, 7); ctx.stroke(); }
  });
  if (e.tear) { // ripped corner of the other front pocket, frayed threads
    const k = clamp(lt / .5); ctx.save(); ctx.translate(300, -150); ctx.scale(k, k); ctx.fillStyle = '#16233f'; ctx.beginPath();
    const r = rng(77); for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI * 2, rad = 70 + r() * 38; i ? ctx.lineTo(Math.cos(a) * rad * 1.3, Math.sin(a) * rad) : ctx.moveTo(Math.cos(a) * rad * 1.3, Math.sin(a) * rad); } ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#f3efe6'; ctx.lineWidth = 4; ctx.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, x = Math.cos(a) * 100, y = Math.sin(a) * 78; ctx.moveTo(x, y); ctx.lineTo(x * 1.22 + (r() - .5) * 20, y * 1.22 + (r() - .5) * 20); } ctx.stroke(); ctx.restore();
  }
  if (e.hl === 'watch' && hlOn) { // pulsing ring around the small pocket
    const pu = .5 + .5 * Math.sin((lt - (e.hlAt || 0)) * 6); ctx.strokeStyle = alphaCol(T.acc, .55 + .45 * pu); ctx.lineWidth = 12; glow(alphaCol(T.acc, .8), 30);
    rr(-345 - 26 - 10 * pu, -350 - 26 - 10 * pu, 167 + 20 * pu, 152 + 20 * pu, 30); ctx.globalAlpha *= hk; ctx.stroke(); ctx.globalAlpha /= hk || 1; noGlow();
  }
};
V.shirt = (e, lt, t) => { // back of a button-down shirt with the locker loop below the collar. cut: local y to crop the bottom (close-up: s 1.3, y .5, cut 200), hl: true + hlAt / hlAt_on (loop glows), hook: true (hangs on a wall hook by the loop, swings),
  // rip: sec (or rip_on word) the loop is torn off and flies away (hand pinches it before), noloop: true (only frayed threads), heart: true (pink heart pops on rip), color
  const col = e.color || '#9cc3ee', dk = '#6f98c8', sw = e.hook ? Math.sin(t * 1.8) * .03 : 0, LY = -330;
  const ripAt = e.rip, ripped = e.noloop || (ripAt !== undefined && lt >= ripAt), rk = ripAt !== undefined ? clamp((lt - ripAt) / .9) : 0;
  ctx.save(); ctx.lineJoin = 'round';
  if (e.cut !== undefined) { ctx.beginPath(); ctx.rect(-2000, -2000, 4000, 2000 + e.cut); ctx.clip(); } // crop the bottom (close-ups keep the caption zone clear)
  ctx.translate(0, LY); ctx.rotate(sw); ctx.translate(0, -LY);
  const body = () => { ctx.beginPath(); ctx.moveTo(-150, -410); ctx.lineTo(150, -410); ctx.lineTo(330, -350); ctx.lineTo(470, 60); ctx.lineTo(380, 100); ctx.lineTo(300, -120); ctx.lineTo(300, 470); ctx.quadraticCurveTo(0, 430, -300, 470); ctx.lineTo(-300, -120); ctx.lineTo(-380, 100); ctx.lineTo(-470, 60); ctx.lineTo(-330, -350); ctx.closePath(); };
  ctx.save(); ctx.shadowColor = 'rgba(30,40,80,0.28)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20; const g = ctx.createLinearGradient(0, -410, 0, 470); g.addColorStop(0, col); g.addColorStop(1, dk); ctx.fillStyle = g; body(); ctx.fill(); ctx.restore();
  ctx.save(); body(); ctx.clip(); ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 6; ctx.beginPath(); for (let k = -500; k < 500; k += 26) { ctx.moveTo(k, -420); ctx.lineTo(k, 480); } ctx.stroke(); ctx.restore();
  ctx.strokeStyle = 'rgba(40,60,100,0.45)'; ctx.lineWidth = 5; ctx.setLineDash([12, 9]);
  ctx.beginPath(); ctx.moveTo(-322, -300); ctx.quadraticCurveTo(0, -270, 322, -300); ctx.stroke(); // yoke seam
  ctx.beginPath(); ctx.moveTo(-300, -120); ctx.lineTo(-330, -350); ctx.moveTo(300, -120); ctx.lineTo(330, -350); ctx.stroke(); ctx.setLineDash([]);
  ctx.strokeStyle = 'rgba(40,60,100,0.35)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-26, -282); ctx.lineTo(-30, 440); ctx.moveTo(26, -282); ctx.lineTo(30, 440); ctx.stroke(); // box pleat
  ctx.fillStyle = '#8fb6e2'; ctx.beginPath(); ctx.moveTo(-160, -412); ctx.quadraticCurveTo(0, -470, 160, -412); ctx.lineTo(150, -372); ctx.quadraticCurveTo(0, -420, -150, -372); ctx.closePath(); ctx.fill(); // collar
  ctx.strokeStyle = 'rgba(40,60,100,0.5)'; ctx.lineWidth = 5; ctx.stroke();
  for (const sx of [-1, 1]) { ctx.fillStyle = '#88aedb'; rr(sx > 0 ? 372 : -470, 40, 100, 60, 10); ctx.fill(); } // cuffs
  // the loop
  const loopDraw = (k) => { ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-34, 0); ctx.quadraticCurveTo(-40, 92 * k, 0, 98 * k); ctx.quadraticCurveTo(40, 92 * k, 34, 0);
    ctx.strokeStyle = '#2f5d96'; ctx.lineWidth = 30; ctx.stroke(); ctx.strokeStyle = '#7fa8dc'; ctx.lineWidth = 20; ctx.stroke(); ctx.lineCap = 'butt'; };
  if (!ripped) { ctx.save(); ctx.translate(0, LY); let pull = 1; if (ripAt !== undefined && lt > ripAt - .7) pull = 1 + .6 * clamp((lt - ripAt + .7) / .7); loopDraw(pull); ctx.restore(); }
  else { ctx.strokeStyle = '#e9e2d6'; ctx.lineWidth = 3; const r = rng(5); ctx.beginPath(); for (let i = 0; i < 9; i++) { const x = -30 + i * 7.5; ctx.moveTo(x, LY); ctx.lineTo(x + (r() - .5) * 14, LY + 10 + r() * 16); } ctx.stroke(); }
  if (ripAt !== undefined && rk > 0 && rk < 1) { ctx.save(); ctx.translate(lerp(0, 330, easeOut(rk)), LY + lerp(0, -420, easeOut(rk)) + 240 * rk * rk); ctx.rotate(rk * 7); ctx.globalAlpha *= 1 - rk * rk; loopDraw(1.4); ctx.restore(); }
  if (e.hook) { // wall hook goes through the loop
    ctx.save(); ctx.translate(0, LY); ctx.rotate(-sw); ctx.translate(0, -LY);
    ctx.fillStyle = '#b9ab95'; ctx.strokeStyle = '#6e6352'; ctx.lineWidth = 6; rr(-80, LY - 250, 160, 56, 14); ctx.fill(); ctx.stroke();
    ctx.lineCap = 'round'; ctx.strokeStyle = '#6e6352'; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(0, LY - 200); ctx.lineTo(0, LY + 50); ctx.quadraticCurveTo(0, LY + 110, 60, LY + 60); ctx.stroke();
    ctx.strokeStyle = '#a3967f'; ctx.lineWidth = 12; ctx.stroke(); ctx.lineCap = 'butt'; ctx.restore();
    ctx.save(); ctx.translate(0, LY); ctx.beginPath(); ctx.moveTo(-34, 0); ctx.quadraticCurveTo(-40, 92, 0, 98); ctx.strokeStyle = '#2f5d96'; ctx.lineWidth = 30; ctx.lineCap = 'round'; ctx.stroke(); ctx.strokeStyle = '#7fa8dc'; ctx.lineWidth = 20; ctx.stroke(); ctx.restore(); ctx.lineCap = 'butt';
  }
  // hand pinching the loop before the rip
  if (ripAt !== undefined && lt > ripAt - 1 && rk < 1) { const hk = clamp((lt - ripAt + 1) / .3), hx = rk > 0 ? lerp(10, 330, easeOut(rk)) : 10, hy = rk > 0 ? LY + 120 + lerp(0, -420, easeOut(rk)) + 240 * rk * rk : LY + lerp(260, 110, easeOut(hk)) + (lt > ripAt - .7 ? 40 * clamp((lt - ripAt + .7) / .7) : 0);
    ctx.save(); ctx.globalAlpha *= hk * (1 - rk); ctx.translate(hx, hy); ctx.fillStyle = '#f2c4a8'; ctx.strokeStyle = '#c98f73'; ctx.lineWidth = 5; rr(-46, 0, 92, 130, 40); ctx.fill(); ctx.stroke(); rr(-62, 10, 34, 70, 17); ctx.fill(); ctx.stroke(); rr(-24, -40, 30, 70, 15); ctx.fill(); ctx.stroke(); ctx.restore(); }
  const hAt = ripAt ?? e.heartAt; if (hAt !== undefined && e.heart && lt > hAt) { const hk = spring(lt - hAt - .1), x = e.hx ?? 230, y = (e.hy ?? -500) - 40 * clamp(lt - hAt) + Math.sin(t * 3) * 8; ctx.save(); ctx.translate(x, y); ctx.scale(hk * 1.4, hk * 1.4); glow('rgba(255,90,150,0.8)', 40); ctx.fillStyle = '#ff5c93'; ctx.beginPath(); ctx.moveTo(0, 30); ctx.bezierCurveTo(-60, -10, -40, -60, 0, -32); ctx.bezierCurveTo(40, -60, 60, -10, 0, 30); ctx.fill(); noGlow(); ctx.restore(); }
  if (e.hl && !ripped && lt >= (e.hlAt || 0)) { const pu = .5 + .5 * Math.sin((lt - (e.hlAt || 0)) * 6), hk = clamp((lt - (e.hlAt || 0)) / .4); ctx.save(); ctx.globalAlpha *= hk; ctx.strokeStyle = alphaCol(T.acc, .55 + .45 * pu); ctx.lineWidth = 12; glow(alphaCol(T.acc, .8), 30); ctx.beginPath(); ctx.arc(0, LY + 48, 96 + 10 * pu, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
  ctx.restore();
};
// ---- jeans patch story (06.12): doodle horse, back of jeans with the waistband patch, two horses pulling jeans apart
const okMark = (x, y, kind, k) => { if (k <= 0) return; const s = spring(k, 12, 7); ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = kind === 'check' ? '#3aa655' : '#e0452b'; ctx.beginPath(); ctx.arc(0, 0, 62, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.beginPath();
  if (kind === 'check') { ctx.moveTo(-28, 2); ctx.lineTo(-6, 24); ctx.lineTo(30, -22); } else { ctx.moveTo(-24, -24); ctx.lineTo(24, 24); ctx.moveTo(24, -24); ctx.lineTo(-24, 24); } ctx.stroke(); ctx.restore(); };
function doodleHorse(x, y, s, dir, o = {}) { // side view horse standing on y (hooves). dir 1 = faces right. o: col, ink, lean (0..1 pulls forward), walk (phase sec), lw, flat (no fill shading)
  const col = o.col || '#b9773e', ink = o.ink || '#2a2622', lean = o.lean || 0, ph = o.walk || 0, lw = o.lw || 7;
  ctx.save(); ctx.translate(x, y); ctx.scale(s * dir, s); ctx.rotate(lean * .12); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  ctx.strokeStyle = ink; ctx.lineWidth = lw;
  const leg = (lx, a, back) => { const sw = Math.sin(ph * 7 + a) * 18 * (o.walk !== undefined ? 1 : 0), kx = lx + sw * .5 - lean * 14, fx = lx + sw - lean * 36;
    ctx.strokeStyle = back ? alphaCol('#000000', .35) : ink; ctx.lineWidth = lw * 2.2; ctx.beginPath(); ctx.moveTo(lx, -120); ctx.lineTo(kx, -62); ctx.lineTo(fx, -6); ctx.stroke();
    ctx.strokeStyle = col; ctx.lineWidth = lw * 1.2; ctx.stroke(); ctx.fillStyle = ink; rr(fx - 13, -12, 26, 14, 4); ctx.fill(); };
  leg(-60, 1.6, true); leg(60, 4.7, true);
  // tail
  ctx.strokeStyle = '#4a2e18'; ctx.lineWidth = lw * 2.4; ctx.beginPath(); ctx.moveTo(-108, -150); ctx.quadraticCurveTo(-150 - lean * 20, -120 + Math.sin(ph * 5) * 8, -140, -70); ctx.stroke();
  // body
  ctx.fillStyle = col; ctx.strokeStyle = ink; ctx.lineWidth = lw; ctx.beginPath(); ctx.ellipse(0, -150, 115, 52, 0, 0, 7); ctx.fill(); ctx.stroke();
  // neck + head
  ctx.beginPath(); ctx.moveTo(62, -180); ctx.quadraticCurveTo(95, -235, 112, -268); ctx.lineTo(150, -250); ctx.quadraticCurveTo(128, -200, 108, -140); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.save(); ctx.translate(142, -262); ctx.rotate(.55); ctx.beginPath(); ctx.ellipse(18, 0, 50, 24, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(118, -282); ctx.lineTo(112, -318); ctx.lineTo(134, -290); ctx.closePath(); ctx.fill(); ctx.stroke(); // ear
  ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(146, -262, 6, 0, 7); ctx.fill(); // eye
  ctx.strokeStyle = '#4a2e18'; ctx.lineWidth = lw * 1.6; ctx.beginPath(); for (let i = 0; i < 4; i++) { ctx.moveTo(108 - i * 12, -276 + i * 26); ctx.lineTo(90 - i * 12, -262 + i * 26); } ctx.stroke(); // mane
  leg(-60, 0, false); leg(60, 3.1, false);
  // harness strap
  ctx.strokeStyle = '#5a3a1e'; ctx.lineWidth = lw * 1.4; ctx.beginPath(); ctx.moveTo(70, -196); ctx.lineTo(70, -106); ctx.stroke();
  ctx.restore();
}
function patchArt(w, h, mat, k = {}) { // the patch itself centered at 0,0 (w x h). mat leather|paper, k.horses, k.size, k.sizeK, k.shrink, k.ink
  const leather = mat !== 'paper', sh = k.shrink || 0;
  ctx.save(); ctx.scale(1 - sh * .22, 1 - sh * .3);
  const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2);
  if (leather) { g.addColorStop(0, lerpCol('#a8693a', '#6e4526', sh)); g.addColorStop(1, lerpCol('#7a4a26', '#4f311a', sh)); } else { g.addColorStop(0, '#e3c595'); g.addColorStop(1, '#c9a46e'); }
  ctx.fillStyle = g; ctx.strokeStyle = leather ? '#3e2512' : '#8a6a3e'; ctx.lineWidth = 6; rr(-w / 2, -h / 2, w, h, 14); ctx.fill(); ctx.stroke();
  ctx.save(); ctx.setLineDash([12, 9]); ctx.strokeStyle = leather ? '#e8b56a' : '#7a5a30'; ctx.lineWidth = 4; rr(-w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 8); ctx.stroke(); ctx.restore();
  const art = leather ? alphaCol('#2e1a0c', .75) : '#7a3b1a';
  if (k.horses !== false) { // tiny emblem: two horses pulling jeans apart
    const ey = k.size ? -h * .2 : 0; ctx.save(); ctx.translate(0, ey); ctx.strokeStyle = art; ctx.fillStyle = art; ctx.lineWidth = 5;
    ctx.save(); ctx.translate(0, 18); ctx.beginPath(); ctx.moveTo(-26, -34); ctx.lineTo(26, -34); ctx.lineTo(30, 8); ctx.lineTo(4, 10); ctx.lineTo(0, -6); ctx.lineTo(-4, 10); ctx.lineTo(-30, 8); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.beginPath(); ctx.moveTo(-30, 20); ctx.lineTo(-w * .22, 14); ctx.moveTo(30, 20); ctx.lineTo(w * .22, 14); ctx.stroke();
    const hs = Math.min(w, h * 1.6) / 1500; doodleHorse(-w * .32, 52, hs, -1, { col: art, ink: art, lw: 9, lean: .4 }); doodleHorse(w * .32, 52, hs, 1, { col: art, ink: art, lw: 9, lean: .4 });
    ctx.restore();
  }
  if (k.size) { const sk = k.sizeK ?? 1; ctx.save(); ctx.globalAlpha *= sk; ctx.fillStyle = leather ? '#f3d9a8' : '#5a2a10'; ctx.font = `900 ${Math.round(h * .2)}px "Montserrat", sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(k.size, 0, h * .32); ctx.restore(); }
  if (sh > .05) { // cracks + wrinkles
    ctx.save(); ctx.globalAlpha *= clamp(sh * 1.4); ctx.strokeStyle = '#1e1008'; ctx.lineWidth = 4; const r = rng(31); ctx.beginPath();
    for (let i = 0; i < 9; i++) { let x = (r() - .5) * w * .9, y = (r() - .5) * h * .9; ctx.moveTo(x, y); for (let j = 0; j < 3; j++) { x += (r() - .5) * 60; y += (r() - .5) * 40; ctx.lineTo(x, y); } } ctx.stroke(); ctx.restore();
  }
  ctx.restore();
}
function lerpCol(a, b, k) { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const c = (s) => Math.round(lerp((pa >> s) & 255, (pb >> s) & 255, k)); return `rgb(${c(16)},${c(8)},${c(0)})`; }
V.jeansback = (e, lt, t) => { // back of jeans (waist + back pockets) with the leather patch on the waistband (viewer's right).
  // mat: leather|paper (or [[sec, v]]), hl + hlAt / hlAt_on (patch glows), size: "W32 L32" + sizeAt / sizeAt_on (size printed on the patch), shrink 0..1 or [[sec, v]] (patch shrinks and cracks),
  // zoom 0..1 or [[sec, v]] (camera pushes into the patch), steam: true (hot water steam over it), mark: cross|check + markAt, mx/my, hand: true + handAt (finger points at the patch)
  const zoom = kfv(e.zoom, 0, lt), mat = kfv(e.mat, 'leather', lt), sh = kfv(e.shrink, 0, lt);
  const PX = 205, PY = -322, PW = 210, PH = 130;
  ctx.save(); ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.rect(-2000, -2000, 4000, 2000 + (e.cut ?? 440)); ctx.clip(); // keep the caption zone clear
  const z = 1 + zoom * 2.2; ctx.translate(lerp(PX, 0, zoom) - PX * z, lerp(PY, 170, zoom) - PY * z); ctx.scale(z, z);
  const body = () => { ctx.beginPath(); ctx.moveTo(-390, -420); ctx.lineTo(390, -420); ctx.quadraticCurveTo(420, -150, 430, 100); ctx.lineTo(440, 470); ctx.lineTo(40, 470); ctx.lineTo(0, 150); ctx.lineTo(-40, 470); ctx.lineTo(-440, 470); ctx.lineTo(-430, 100); ctx.quadraticCurveTo(-420, -150, -390, -420); ctx.closePath(); };
  ctx.save(); ctx.shadowColor = 'rgba(30,40,80,0.35)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20;
  const g = ctx.createLinearGradient(0, -430, 0, 470); g.addColorStop(0, '#3a6bb8'); g.addColorStop(1, '#22457f'); ctx.fillStyle = g; body(); ctx.fill(); ctx.restore();
  ctx.save(); body(); ctx.clip(); ctx.strokeStyle = 'rgba(255,255,255,0.06)'; ctx.lineWidth = 3; ctx.beginPath(); for (let k = -900; k < 900; k += 14) { ctx.moveTo(k, -450); ctx.lineTo(k + 920, 470); } ctx.stroke();
  ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(-440, -420, 880, 70); ctx.restore();
  const stitch = (fn) => { ctx.save(); ctx.setLineDash([16, 11]); ctx.strokeStyle = '#e9a93f'; ctx.lineWidth = 5; ctx.beginPath(); fn(); ctx.stroke(); ctx.restore(); };
  stitch(() => { ctx.moveTo(-385, -352); ctx.lineTo(385, -352); ctx.moveTo(-380, -410); ctx.lineTo(380, -410);
    ctx.moveTo(-405, -230); ctx.quadraticCurveTo(-200, -200, -10, -140); ctx.moveTo(405, -230); ctx.quadraticCurveTo(200, -200, 10, -140); ctx.moveTo(0, -350); ctx.lineTo(0, 140); }); // yoke + center seam
  for (const sx of [-1, 1]) { // back pockets with arcuate stitching
    ctx.save(); ctx.translate(sx * 205, 40); ctx.fillStyle = '#3367b0'; ctx.beginPath(); ctx.moveTo(-125, -130); ctx.lineTo(125, -130); ctx.lineTo(115, 90); ctx.lineTo(0, 150); ctx.lineTo(-115, 90); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 4; ctx.stroke(); stitch(() => { ctx.moveTo(-110, -116); ctx.lineTo(110, -116); });
    stitch(() => { ctx.moveTo(-100, -40); ctx.quadraticCurveTo(-50, 40, 0, -10); ctx.quadraticCurveTo(50, 40, 100, -40); });
    for (const rx of [-118, 118]) { ctx.fillStyle = '#c47a3a'; ctx.beginPath(); ctx.arc(rx, -122, 10, 0, 7); ctx.fill(); }
    ctx.restore(); }
  for (const x of [-330, -110, 110, 330]) { if (Math.abs(x - PX) < 140) continue; ctx.fillStyle = '#2d589d'; rr(x - 20, -436, 40, 96, 8); ctx.fill(); stitch(() => { ctx.moveTo(x - 10, -426); ctx.lineTo(x - 10, -350); ctx.moveTo(x + 10, -426); ctx.lineTo(x + 10, -350); }); }
  // patch
  const sAt = e.sizeAt ?? 0, sizeK = e.size ? easeOut((lt - sAt) / .5) : 0;
  ctx.save(); ctx.translate(PX, PY + 4); patchArt(PW, PH, mat, { size: e.size && lt >= sAt ? e.size : null, sizeK, shrink: sh }); ctx.restore();
  if (e.steam) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 10; ctx.lineCap = 'round'; for (let i = 0; i < 4; i++) { const ph = (t * .6 + i * .25) % 1, x = PX - 90 + i * 60; ctx.globalAlpha = Math.sin(ph * Math.PI) * .8; ctx.beginPath(); ctx.moveTo(x, PY - 60 - ph * 160); ctx.bezierCurveTo(x + 30, PY - 100 - ph * 160, x - 30, PY - 140 - ph * 160, x, PY - 180 - ph * 160); ctx.stroke(); } ctx.restore(); }
  if (e.hl && lt >= (e.hlAt || 0)) { const pu = .5 + .5 * Math.sin((lt - (e.hlAt || 0)) * 6), hk = clamp((lt - (e.hlAt || 0)) / .4); ctx.save(); ctx.globalAlpha *= hk; ctx.strokeStyle = alphaCol(T.acc, .55 + .45 * pu); ctx.lineWidth = 12 / z; glow(alphaCol(T.acc, .8), 30); rr(PX - PW / 2 - 24 - 8 * pu, PY - PH / 2 - 20 - 8 * pu, PW + 48 + 16 * pu, PH + 48 + 16 * pu, 30); ctx.stroke(); noGlow(); ctx.restore(); }
  if (e.hand && lt >= (e.handAt || 0)) { const hk = easeOut((lt - (e.handAt || 0)) / .5), bob = Math.sin(t * 5) * 8; ctx.save(); ctx.translate(PX + 20 + bob, PY + 95 + (1 - hk) * 260); ctx.rotate(-.3); ctx.scale(.8, .8); ctx.globalAlpha *= hk; ctx.fillStyle = '#f2c4a8'; ctx.strokeStyle = '#c98f73'; ctx.lineWidth = 5; rr(-50, 40, 100, 150, 40); ctx.fill(); ctx.stroke(); rr(-16, -40, 32, 100, 16); ctx.fill(); ctx.stroke(); ctx.restore(); }
  ctx.restore();
  const ma = e.markAt ?? 0; if (e.mark && lt > ma) okMark(e.mx ?? 330, e.my ?? -470, e.mark, lt - ma);
};
V.horsepull = (e, lt, t) => { // two doodle horses pull a pair of jeans apart by ropes tied to the leg cuffs (the old patch emblem, animated). Ground line at local y 230.
  // pull 0..1 or [[sec, v]] (horses lean and walk in place, ropes taut, legs splay and shake), dust (default on), sweat: true, mark: check|cross + markAt, mx/my, rip: true + ripAt (jeans tear in half: a weak copy)
  const pull = kfv(e.pull, 0, lt), ink = '#2a2622', walk = pull > .05 ? t : undefined, rip = e.rip && lt >= (e.ripAt ?? 0), rk = rip ? easeOut((lt - (e.ripAt ?? 0)) / .6) : 0;
  const GY = 230, HS = .78;
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  ctx.fillStyle = '#e9dcc2'; rr(-560, GY, 1120, 60, 20); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-560, GY); ctx.lineTo(560, GY); ctx.stroke();
  const jit = pull > .3 && !rip ? Math.sin(t * 50) * 4 * pull : 0, spl = .18 + pull * .32;
  const hx = 300 + pull * 25 + rk * 120; // horse rump x (abs)
  // jeans: waist at y -260, two legs from hips, each leg rotated outward by spl (+rk)
  const legs = [-1, 1].map((sx) => { const a = sx * (spl + rk * .5), hipX = sx * 52 + sx * rk * 60, hipY = -150, L = 300;
    return { sx, a, hipX, hipY, L, cx: hipX + Math.sin(a) * L, cy: hipY + Math.cos(a) * L }; });
  // ropes from cuffs to horse harness
  ctx.strokeStyle = '#8a6a3a'; ctx.lineWidth = 9; ctx.beginPath();
  for (const g of legs) { const tx = g.sx * (hx + 30), ty = GY - 140 * HS; ctx.moveTo(g.cx + jit, g.cy); ctx.quadraticCurveTo((g.cx + tx) / 2, Math.max(g.cy, ty) + (1 - pull) * 50, tx, ty); } ctx.stroke();
  const gr = ctx.createLinearGradient(0, -280, 0, 160); gr.addColorStop(0, '#3a6bb8'); gr.addColorStop(1, '#22457f');
  ctx.save(); ctx.translate(jit, 0);
  for (const g of legs) { ctx.save(); ctx.translate(g.hipX, g.hipY); ctx.rotate(-g.a); ctx.fillStyle = gr; ctx.strokeStyle = ink; ctx.lineWidth = 7;
    ctx.beginPath(); ctx.moveTo(-58, -10); ctx.lineTo(58, -10); ctx.lineTo(48, g.L); ctx.lineTo(-48, g.L); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.setLineDash([12, 9]); ctx.strokeStyle = '#e9a93f'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-g.sx * 40, 0); ctx.lineTo(-g.sx * 34, g.L - 10); ctx.moveTo(-46, g.L - 22); ctx.lineTo(46, g.L - 22); ctx.stroke(); ctx.restore();
    ctx.fillStyle = '#8a6a3a'; rr(-52, g.L - 18, 104, 18, 6); ctx.fill(); ctx.restore(); }
  if (!rip) { ctx.fillStyle = gr; ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(-112, -280); ctx.lineTo(112, -280); ctx.lineTo(118, -140); ctx.lineTo(-118, -140); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#2d589d'; rr(-116, -292, 232, 40, 8); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.setLineDash([12, 9]); ctx.strokeStyle = '#e9a93f'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, -250); ctx.lineTo(0, -150); ctx.moveTo(-100, -230); ctx.quadraticCurveTo(-60, -190, -110, -170); ctx.moveTo(100, -230); ctx.quadraticCurveTo(60, -190, 110, -170); ctx.stroke(); ctx.restore();
    ctx.fillStyle = '#c47a3a'; ctx.beginPath(); ctx.arc(0, -272, 11, 0, 7); ctx.fill();
    for (const [x, y] of [[-96, -228], [96, -228]]) { const gl = .5 + .5 * Math.sin(t * 6 + x); glow('rgba(255,170,80,0.9)', 22 * gl); ctx.fillStyle = '#d08a45'; ctx.beginPath(); ctx.arc(x, y, 11, 0, 7); ctx.fill(); noGlow(); } }
  else { for (const sx of [-1, 1]) { ctx.save(); ctx.translate(sx * rk * 70, 0); ctx.rotate(sx * rk * .25); ctx.fillStyle = gr; ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(sx * 112, -280); ctx.lineTo(0, -280); ctx.lineTo(0, -140); ctx.lineTo(sx * 118, -140); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = '#f3efe6'; ctx.lineWidth = 4; const r = rng(9); ctx.beginPath(); for (let i = 0; i < 10; i++) { const y = -275 + i * 14; ctx.moveTo(0, y); ctx.lineTo(-sx * (12 + r() * 18), y + (r() - .5) * 10); } ctx.stroke(); ctx.restore(); } }
  ctx.restore();
  doodleHorse(-hx - 120 * HS, GY, HS, -1, { lean: pull, walk, col: '#b9773e' });
  doodleHorse(hx + 120 * HS, GY, HS, 1, { lean: pull, walk, col: '#8d5a33' });
  if (e.dust !== false && pull > .2) { for (const dir of [-1, 1]) for (let i = 0; i < 4; i++) { const ph = (t * 1.4 + i * .25) % 1, bx = dir * (hx + 40); ctx.fillStyle = `rgba(190,170,130,${.55 * (1 - ph)})`; ctx.beginPath(); ctx.arc(bx + dir * ph * 40 + i * 8, GY - 10 - ph * 50, 16 + ph * 22, 0, 7); ctx.fill(); } }
  if (e.sweat) { ctx.fillStyle = '#6fc3ff'; for (const dir of [-1, 1]) for (let i = 0; i < 3; i++) { const ph = (t * 1.2 + i * .33) % 1; ctx.globalAlpha = 1 - ph; ctx.beginPath(); ctx.ellipse(dir * (hx + 120 * HS + 125 * HS) + (i - 1) * 22, GY - 290 * HS - 30 + ph * 60, 8, 12, 0, 0, 7); ctx.fill(); } ctx.globalAlpha = 1; }
  ctx.restore();
  const ma = e.markAt ?? 0; if (e.mark && lt > ma) okMark(e.mx ?? 0, e.my ?? -380, e.mark, lt - ma);
};
V.cuff = (e, lt, t) => { // close-up of a shirt sleeve end (side view) with a two-button cuff, hand coming out to the right. All values number or keyframes [[sec, v]].
  // tight 0 loose .. 1 tight (cuff height), wrist (forearm thickness, 1 normal, .7 thin, 1.15 thick; loose cuff on thin wrist dangles), fasten: near|far (or [[sec, v]]; near = tight button),
  // hl: near|far|both + hlAt (buttons glow), watch: true (wristwatch just outside the cuff), cover 0..1 (cuff slides over the watch; stuck and shaking if tight > .5),
  // gauntlet: true (sleeve slit with a small button), gHl + gHlAt (it glows), gap 0..1 (slit opens, skin shows), mark: cross|check + markAt, mx/my, color
  const ink = '#2a2622', col = e.color || '#9cc3ee', dk = '#6f98c8';
  const tight = kfv(e.tight, .5, lt), wr = kfv(e.wrist, 1, lt), cov = kfv(e.cover, 0, lt), gap = kfv(e.gap, 0, lt);
  const fasten = kfv(e.fasten, tight > .5 ? 'near' : 'far', lt);
  const stuck = e.watch && tight > .5 && cov > .05;
  const covEff = stuck ? Math.min(cov, .22) : cov;
  const jit = stuck && cov > .2 ? Math.sin(t * 45) * 6 : 0;
  const wH = 190 * wr, cH = lerp(360, 250, tight), dangle = Math.max(0, cH - wH - 40), dy = dangle > 0 ? Math.sin(t * 3) * Math.min(18, dangle * .25) + dangle * .35 : 0;
  const cx = 40 + covEff * 150 + jit; // cuff left edge
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // forearm + hand (skin)
  const skin = '#f2c4a8', skinD = '#c98f73';
  ctx.fillStyle = skin; ctx.strokeStyle = skinD; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.moveTo(-200, -wH / 2); ctx.lineTo(380, -wH / 2 + 6); ctx.quadraticCurveTo(430, -wH / 2 - 10, 470, -wH / 2 - 4); ctx.lineTo(560, -wH / 2 + 10);
  ctx.quadraticCurveTo(620, 0, 560, wH / 2 - 6); ctx.lineTo(470, wH / 2); ctx.lineTo(380, wH / 2 - 4); ctx.lineTo(-200, wH / 2); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(470, -wH / 2 - 10, 60, 26, -.5, 0, 7); ctx.fill(); ctx.stroke(); // thumb
  ctx.strokeStyle = alphaCol('#c98f73', .7); ctx.lineWidth = 4; for (const k of [-.2, .1, .4]) { ctx.beginPath(); ctx.moveTo(560, k * wH); ctx.lineTo(600, k * wH + 6); ctx.stroke(); }
  // watch on the wrist
  if (e.watch) { const wx = 300; ctx.fillStyle = '#3a3330'; rr(wx - 34, -wH / 2 - 8, 68, wH + 16, 14); ctx.fill();
    ctx.save(); ctx.translate(wx, -wH / 2 - 26); glow('rgba(255,200,60,.5)', 20); ctx.fillStyle = '#d9b44a'; ctx.beginPath(); ctx.arc(0, 0, 62, 0, 7); ctx.fill(); noGlow();
    ctx.fillStyle = '#fffaf0'; ctx.beginPath(); ctx.arc(0, 0, 48, 0, 7); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -32); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(t) * 26, Math.sin(t) * 26); ctx.stroke();
    ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, 0); const a = Math.floor(t) * Math.PI / 30; ctx.lineTo(Math.sin(a) * 40, -Math.cos(a) * 40); ctx.stroke(); ctx.restore(); }
  // sleeve (from the left edge) + cuff
  const sH = Math.max(cH + 50, 400);
  const g = ctx.createLinearGradient(0, -sH / 2, 0, sH / 2); g.addColorStop(0, col); g.addColorStop(1, dk);
  ctx.save(); ctx.shadowColor = 'rgba(30,40,80,0.25)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 16; ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(-700, -sH / 2 - 20); ctx.lineTo(cx - 10, -cH / 2 - 10 + dy); ctx.lineTo(cx - 10, cH / 2 + 10 + dy); ctx.lineTo(-700, sH / 2 + 20); ctx.closePath(); ctx.fill(); ctx.restore();
  ctx.strokeStyle = 'rgba(40,60,100,0.35)'; ctx.lineWidth = 5; for (const k of [-.25, .15]) { ctx.beginPath(); ctx.moveTo(-700, k * sH); ctx.quadraticCurveTo(cx - 200, k * sH + 30, cx - 20, k * cH * .9 + dy); ctx.stroke(); } // folds
  // gauntlet slit with the small button
  if (e.gauntlet) { const gx0 = cx - 330, gx1 = cx - 20, gy = -cH / 2 + 40 + dy;
    if (gap > 0) { ctx.fillStyle = skin; ctx.beginPath(); ctx.moveTo(gx0, gy); ctx.quadraticCurveTo((gx0 + gx1) / 2, gy + 70 * gap, gx1, gy + 10); ctx.lineTo(gx1, gy - 10); ctx.quadraticCurveTo((gx0 + gx1) / 2, gy - 20 * gap, gx0, gy); ctx.fill(); }
    ctx.fillStyle = '#b5d3f2'; ctx.strokeStyle = 'rgba(40,60,100,0.5)'; ctx.lineWidth = 4; rr(gx0, gy - 26 - 20 * gap, gx1 - gx0, 34, 10); ctx.fill(); ctx.stroke();
    const bx = gx0 + (gx1 - gx0) * .45, by = gy - 9 - 20 * gap; ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = '#8a8478'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(bx, by, 16, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#8a8478'; for (const [ox, oy] of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) { ctx.beginPath(); ctx.arc(bx + ox, by + oy, 2.6, 0, 7); ctx.fill(); }
    const ga = e.gHlAt ?? 99; if (e.gHl && lt >= ga) { const pu = .5 + .5 * Math.sin((lt - ga) * 6), hk = clamp((lt - ga) / .4); ctx.save(); ctx.globalAlpha *= hk; ctx.strokeStyle = alphaCol(T.acc, .55 + .45 * pu); ctx.lineWidth = 10; glow(alphaCol(T.acc, .8), 30); ctx.beginPath(); ctx.arc(bx, by, 44 + 8 * pu, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
  }
  // cuff band
  const cw = 230; ctx.save(); ctx.translate(0, dy);
  ctx.fillStyle = '#88aedb'; ctx.strokeStyle = 'rgba(40,60,100,0.55)'; ctx.lineWidth = 6; rr(cx - 14, -cH / 2, cw, cH, 26); ctx.fill(); ctx.stroke();
  ctx.setLineDash([12, 9]); ctx.lineWidth = 4; rr(cx + 4, -cH / 2 + 18, cw - 36, cH - 36, 18); ctx.stroke(); ctx.setLineDash([]);
  // overlap tab + two buttons along the cuff (near = closer to the hand side = tight)
  const by = -cH / 2 + 74, bNear = cx + cw - 70, bFar = cx + 60, bF = fasten === 'near' ? bNear : bFar;
  const btn = (x, sewn) => { ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = '#8a8478'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(x, by, 26, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#8a8478'; for (const [ox, oy] of [[-8, -8], [8, -8], [-8, 8], [8, 8]]) { ctx.beginPath(); ctx.arc(x + ox, by + oy, 4, 0, 7); ctx.fill(); }
    if (sewn) { ctx.strokeStyle = '#2f5d96'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x - 8, by - 8); ctx.lineTo(x + 8, by + 8); ctx.moveTo(x + 8, by - 8); ctx.lineTo(x - 8, by + 8); ctx.stroke(); } };
  // tab with buttonhole around the fastened button
  ctx.fillStyle = '#7da3d2'; ctx.strokeStyle = 'rgba(40,60,100,0.6)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(bF - 60, -cH / 2 - 6); ctx.lineTo(bF + 54, -cH / 2 - 6); ctx.lineTo(bF + 54, by + 44); ctx.quadraticCurveTo(bF, by + 64, bF - 60, by + 44); ctx.closePath(); ctx.fill(); ctx.stroke();
  btn(bNear, fasten === 'near'); btn(bFar, fasten === 'far');
  const ha = e.hlAt ?? 0, hlv = kfv(e.hl, null, lt); if (hlv && lt >= ha) { const pu = .5 + .5 * Math.sin((lt - ha) * 6), hk = clamp((lt - ha) / .4); ctx.save(); ctx.globalAlpha *= hk; ctx.strokeStyle = alphaCol(T.acc, .55 + .45 * pu); ctx.lineWidth = 10; glow(alphaCol(T.acc, .8), 30);
    for (const [nm, x] of [['near', bNear], ['far', bFar]]) if (hlv === nm || hlv === 'both') { ctx.beginPath(); ctx.arc(x, by, 46 + 8 * pu, 0, 7); ctx.stroke(); } noGlow(); ctx.restore(); }
  ctx.restore();
  // tight: red squeeze marks on the skin next to the cuff
  if (wr > 1.05 && tight > .5) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 7; for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const x = cx + cw + 20 + k * 22; ctx.beginPath(); ctx.moveTo(x, s * (wH / 2 - 10)); ctx.lineTo(x + 12, s * (wH / 2 - 40)); ctx.stroke(); } }
  // stuck on the watch: red strokes at the contact
  if (stuck && cov > .2) { ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 7; for (let k = 0; k < 3; k++) { const y = -30 + k * 30; ctx.beginPath(); ctx.moveTo(cx + cw + 6, y); ctx.lineTo(cx + cw + 30, y - 12); ctx.stroke(); } }
  const ma = e.markAt ?? 0; if (e.mark && lt >= ma) { const c = spring(lt - ma); ctx.save(); ctx.translate(e.mx ?? 300, e.my ?? -320); ctx.scale(c, c);
    ctx.fillStyle = e.mark === 'check' ? '#18b85a' : '#e0452b'; ctx.beginPath(); ctx.arc(0, 0, 66, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 16; ctx.beginPath();
    if (e.mark === 'check') { ctx.moveTo(-28, 2); ctx.lineTo(-6, 24); ctx.lineTo(32, -20); } else { ctx.moveTo(-24, -24); ctx.lineTo(24, 24); ctx.moveTo(24, -24); ctx.lineTo(-24, 24); } ctx.stroke(); ctx.restore(); }
  ctx.restore();
};
function hexMix(a, b, k) { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const c = (sh) => Math.round(lerp((pa >> sh) & 255, (pb >> sh) & 255, k)); return '#' + ((1 << 24) + (c(16) << 16) + (c(8) << 8) + c(0)).toString(16).slice(1); }
function pompomBall(x, y, r, col, sq, t, seed) { // fluffy yarn ball made of short strands; sq 0..1 squash (flattened against something above)
  if (r <= 1) return; ctx.save(); ctx.translate(x, y); ctx.scale(1 + .55 * sq, 1 - .45 * sq);
  const rg = rng(seed), dk = hexMix(col, '#5a4a3a', .18), lt2 = hexMix(col, '#ffffff', .6);
  ctx.fillStyle = col; ctx.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 2, rj = r * (1 + .06 * Math.sin(i * 2.7 + seed)); ctx.lineTo(Math.cos(a) * rj, Math.sin(a) * rj); } ctx.closePath(); ctx.fill();
  ctx.lineCap = 'round';
  for (let k = 0; k < 150; k++) { const a = rg() * 7, d = r * Math.sqrt(rg()) * .95, len = r * (.12 + .14 * rg()), da = a + (rg() - .5) * .8, sway = Math.sin(t * 2.5 + k) * .05;
    const px = Math.cos(a) * d, py = Math.sin(a) * d, shade = py / r; // lighter on top, darker at the bottom
    ctx.strokeStyle = shade < -.2 ? alphaCol(lt2, .9) : shade > .45 ? alphaCol(dk, .4) : alphaCol(rg() < .5 ? lt2 : dk, .25);
    ctx.lineWidth = Math.max(2, r * .045); ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px + Math.cos(da + sway) * len, py + Math.sin(da + sway) * len); ctx.stroke(); }
  ctx.strokeStyle = alphaCol(dk, .35); ctx.lineWidth = Math.max(2, r * .03); for (let k = 0; k < 36; k++) { const a = k / 36 * Math.PI * 2 + rg() * .1; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r * .93, Math.sin(a) * r * .93); ctx.lineTo(Math.cos(a) * r * 1.1, Math.sin(a) * r * 1.1); ctx.stroke(); }
  ctx.restore();
}
function beanieShape(w, h, col, t, opts = {}) { // knitted hat centered with brim bottom at y=0, crown top at y=-h
  const ink = INKC(), dk = hexMix(col, '#000000', .25), rib = opts.rib ?? h * .26;
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  ctx.fillStyle = col; ctx.strokeStyle = ink; ctx.lineWidth = Math.max(4, w * .018);
  ctx.beginPath(); ctx.moveTo(-w / 2, -rib); ctx.bezierCurveTo(-w / 2, -h * 1.05, w / 2, -h * 1.05, w / 2, -rib); ctx.closePath(); ctx.fill(); ctx.stroke();
  // knit V stitches
  ctx.save(); ctx.beginPath(); ctx.moveTo(-w / 2, -rib); ctx.bezierCurveTo(-w / 2, -h * 1.05, w / 2, -h * 1.05, w / 2, -rib); ctx.closePath(); ctx.clip();
  ctx.strokeStyle = alphaCol(dk, .55); ctx.lineWidth = Math.max(2, w * .008); const st = w / 11;
  for (let y = -rib - st * .3; y > -h * 1.05; y -= st * .8) for (let x = -w / 2; x < w / 2; x += st) { ctx.beginPath(); ctx.moveTo(x, y - st * .3); ctx.lineTo(x + st / 2, y); ctx.lineTo(x + st, y - st * .3); ctx.stroke(); }
  ctx.restore();
  // ribbed brim
  ctx.fillStyle = hexMix(col, '#000000', .1); ctx.strokeStyle = ink; ctx.lineWidth = Math.max(4, w * .018); rr(-w / 2 - w * .03, -rib, w * 1.06, rib, rib * .3); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = alphaCol(dk, .7); ctx.lineWidth = Math.max(2, w * .01); for (let x = -w / 2 + w * .04; x < w / 2; x += w / 16) { ctx.beginPath(); ctx.moveTo(x, -rib + 6); ctx.lineTo(x, -6); ctx.stroke(); }
  ctx.restore();
}
V.beanie = (e, lt, t) => { // knitted winter hat with a pompom, close-up. Values number or [[sec, v]]:
  // pom 0..1 (pompom size; 0 = none), knot 0..1 (ugly yarn knot on the crown), hit 0..1 (pompom squashed by something above, «ПУФ»), red 0..1 (pompom turns from pomCol to red),
  // bounce (wobble amp, .6), head: true (cartoon face under the hat), mood happy|shock|calm, hl + hlAt (glow ring on the pompom), color (hat), pomCol, ceiling: true (plank above that the pompom hits), mark
  const col = e.color || '#e2553f', pomCol = e.pomCol || '#f6f1e6', ink = INKC();
  const pom = kfv(e.pom, 1, lt), knot = kfv(e.knot, 0, lt), hit = kfv(e.hit, 0, lt), red = kfv(e.red, 0, lt), bounce = e.bounce ?? .6;
  const W = 560, H = 430, by = e.head ? 40 : 200;
  ctx.save();
  if (e.head) { const hy = by + 150; ctx.fillStyle = '#f2c4a8'; ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(0, hy, 250, 230, 0, 0, 7); ctx.fill(); ctx.stroke();
    const mood = kfv(e.mood, 'happy', lt), bl = (t % 3.7) < .12; ctx.fillStyle = ink;
    if (mood === 'shock') { ctx.beginPath(); ctx.arc(-85, hy + 40, 26, 0, 7); ctx.arc(85, hy + 40, 26, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(0, hy + 140, 30, 40, 0, 0, 7); ctx.fill(); }
    else { if (bl) { ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-105, hy + 40); ctx.lineTo(-65, hy + 40); ctx.moveTo(65, hy + 40); ctx.lineTo(105, hy + 40); ctx.stroke(); } else { ctx.beginPath(); ctx.arc(-85, hy + 40, 20, 0, 7); ctx.arc(85, hy + 40, 20, 0, 7); ctx.fill(); }
      ctx.lineWidth = 9; ctx.beginPath(); if (mood === 'happy') ctx.arc(0, hy + 100, 60, .25, Math.PI - .25); else { ctx.moveTo(-40, hy + 130); ctx.lineTo(40, hy + 130); } ctx.stroke(); }
    ctx.fillStyle = 'rgba(240,120,110,.35)'; ctx.beginPath(); ctx.arc(-150, hy + 100, 34, 0, 7); ctx.arc(150, hy + 100, 34, 0, 7); ctx.fill(); }
  ctx.translate(0, by); beanieShape(W, H, col, t);
  // crown knot (gathered yarn)
  const topY = -H * .82;
  if (knot > 0) { ctx.save(); ctx.globalAlpha *= clamp(knot); const rg = rng(hash('knot')); ctx.strokeStyle = lerpCol(col, '#000000', .35); ctx.lineWidth = 7;
    for (let k = 0; k < 14; k++) { ctx.beginPath(); const a0 = rg() * 7; ctx.ellipse((rg() - .5) * 110, topY - 20 + (rg() - .5) * 60, 40 + rg() * 50, 18 + rg() * 26, a0, 0, 5 + rg() * 2); ctx.stroke(); }
    ctx.lineWidth = 8; for (let k = 0; k < 7; k++) { const a = -Math.PI / 2 + (rg() - .5) * 2.4; ctx.beginPath(); ctx.moveTo(0, topY - 20); ctx.quadraticCurveTo(Math.cos(a) * 110, topY - 20 + Math.sin(a) * 110 + 30, Math.cos(a) * 170, topY + Math.sin(a) * 150); ctx.stroke(); } ctx.restore(); }
  // ceiling plank
  const r = 150 * pom, wob = Math.sin(t * 5.2) * bounce * 10 * (1 - hit);
  if (e.ceiling) { const cy = topY - 2 * 150 + 10; ctx.fillStyle = '#a8703f'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-W * .9, cy - 120, W * 1.8, 120, 10); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = 'rgba(60,30,10,.35)'; ctx.lineWidth = 5; for (const yy of [cy - 80, cy - 40]) { ctx.beginPath(); ctx.moveTo(-W * .85, yy); ctx.lineTo(W * .85, yy + 6); ctx.stroke(); } }
  const pc = hexMix(pomCol, '#d81e2c', clamp(red));
  pompomBall(wob * .6, topY - r * .78 + wob + hit * r * .4, r, pc, clamp(hit), t, hash('pom'));
  if (hit > .5) { const k = clamp((hit - .5) * 2); ctx.save(); ctx.globalAlpha *= k; font('IDB', 84); ctx.fillStyle = '#18b85a'; ctx.textAlign = 'center'; ctx.fillText('ПУФ', W * .55, topY - 150); ctx.restore(); }
  const ha = e.hlAt ?? 0; if (e.hl && lt >= ha && r > 5) { const pu = .5 + .5 * Math.sin((lt - ha) * 6), hk = clamp((lt - ha) / .4); ctx.save(); ctx.globalAlpha *= hk; ctx.strokeStyle = alphaCol(T.acc, .55 + .45 * pu); ctx.lineWidth = 12; glow(alphaCol(T.acc, .8), 30); ctx.beginPath(); ctx.arc(wob * .6, topY - r * .78 + wob, r + 34 + 10 * pu, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
  ctx.restore();
  markBadge(e, lt, 330, -300);
};
V.deck = (e, lt, t) => { // below deck of an old wooden ship (cross-section): low ceiling beam, porthole with sea, swinging lantern; stick sailor in a knitted hat.
  // up 0 bent .. 1 standing straight (number or [[sec, v]]), pom: true (hat has a pompom), hitAt (sec: ship lurches, head/pompom meets the beam), rock (tilt amp, 1), mark + markAt
  const ink = INKC(), sd2 = hash(e.id || 'deck'), rockA = (e.rock ?? 1) * .035;
  const hitAt = e.hitAt ?? 99, dh = lt - hitAt, lurch = dh > 0 && dh < .5 ? Math.sin(dh * Math.PI * 2) * .05 : 0;
  ctx.save(); ctx.rotate(Math.sin(t * 1.3) * rockA + lurch); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // hull wall
  ctx.fillStyle = '#e7c79a'; rr(-520, -420, 1040, 780, 30); ctx.fill();
  ctx.strokeStyle = 'rgba(120,70,30,.28)'; ctx.lineWidth = 5; for (let y = -380; y < 340; y += 70) { ctx.beginPath(); ctx.moveTo(-510, y); ctx.lineTo(510, y + 4); ctx.stroke(); }
  // porthole
  ctx.save(); ctx.beginPath(); ctx.arc(-330, -60, 82, 0, 7); ctx.clip(); ctx.fillStyle = '#9fd3f2'; ctx.fillRect(-420, -150, 180, 180); ctx.fillStyle = '#2f7fc0';
  const sea = Math.sin(t * 1.3) * 30; ctx.beginPath(); ctx.moveTo(-420, -40 + sea); for (let x = -420; x <= -240; x += 10) ctx.lineTo(x, -40 + sea + Math.sin(x * .08 + t * 3) * 6); ctx.lineTo(-240, 40); ctx.lineTo(-420, 40); ctx.fill(); ctx.restore();
  ctx.strokeStyle = '#b8892f'; ctx.lineWidth = 16; ctx.beginPath(); ctx.arc(-330, -60, 86, 0, 7); ctx.stroke(); ctx.strokeStyle = ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(-330, -60, 95, 0, 7); ctx.stroke();
  // floor
  ctx.fillStyle = '#9a6234'; ctx.fillRect(-520, 300, 1040, 60); ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(-520, 300); ctx.lineTo(520, 300); ctx.stroke();
  // ceiling beam (low)
  const beamY = -300; ctx.fillStyle = '#8a5428'; ctx.fillRect(-520, -420, 1040, 70); ctx.fillStyle = '#7a4520'; rr(-140, -360, 380, 64, 8); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.stroke();
  ctx.strokeStyle = 'rgba(30,15,5,.35)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-120, -335); ctx.lineTo(220, -330); ctx.stroke();
  // lantern
  const la = Math.sin(t * 1.3 + .6) * .35 + lurch * 4; ctx.save(); ctx.translate(380, -350); ctx.rotate(la); ctx.strokeStyle = ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 90); ctx.stroke();
  glow('rgba(255,190,60,.8)', 50); ctx.fillStyle = '#ffd36b'; rr(-34, 90, 68, 90, 12); ctx.fill(); noGlow(); ctx.stroke(); ctx.fillStyle = '#5a3a20'; rr(-40, 80, 80, 16, 6); ctx.fill(); rr(-40, 176, 80, 14, 6); ctx.fill(); ctx.restore();
  // sailor (stick, side-ish), feet at floor, head rises with `up`
  const up = kfv(e.up, 1, lt), hx = 50, headR = 52, footY = 296, neck = lerp(-10, -150, up), headY = neck - headR - 6;
  const hitK = dh > 0 ? Math.max(0, 1 - dh / .7) : 0, wob = dh > 0 && !e.pom ? Math.sin(dh * 18) * 8 * Math.max(0, 1 - dh / 1.6) : 0;
  ctx.save(); ctx.translate(wob, 0); ctx.strokeStyle = ink; ctx.lineWidth = 10;
  const hip = [hx, lerp(120, 90, up)]; wobbleLine([[hx - 40, footY], [hip[0] - 8, lerp(210, 200, up)], hip], sd2 + 'l1', t); ctx.stroke(); wobbleLine([[hx + 50, footY], [hip[0] + 12, lerp(210, 200, up)], hip], sd2 + 'l2', t); ctx.stroke();
  wobbleLine([hip, [hx + lerp(80, 0, up), neck]], sd2 + 'b', t); ctx.stroke();
  const sh = [hx + lerp(72, 0, up), neck + 30], armUp = dh > 0 && !e.pom && dh < 1.8;
  wobbleLine([sh, armUp ? [hx + 60, headY - 40] : [hx - 70, lerp(60, 40, up)]], sd2 + 'a1', t); ctx.stroke(); wobbleLine([sh, [hx + 90, lerp(70, 50, up)]], sd2 + 'a2', t); ctx.stroke();
  const mood = dh > 0 ? (e.pom ? 'happy' : 'strain') : 'calm';
  ctx.fillStyle = '#fffaf0'; ctx.beginPath(); ctx.arc(hx + lerp(95, 0, up), headY, headR, 0, 7); ctx.fill(); ctx.stroke();
  ctx.save(); ctx.translate(hx + lerp(95, 0, up), headY); ctx.fillStyle = ink;
  if (mood === 'strain') { ctx.lineWidth = 6; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * 20 - 8, -14); ctx.lineTo(s * 20 + 8, -2); ctx.moveTo(s * 20 + 8, -14); ctx.lineTo(s * 20 - 8, -2); ctx.stroke(); } ctx.beginPath(); ctx.ellipse(0, 24, 10, 13, 0, 0, 7); ctx.fill(); }
  else { ctx.beginPath(); ctx.arc(-18, -8, 6, 0, 7); ctx.arc(18, -8, 6, 0, 7); ctx.fill(); ctx.lineWidth = 6; ctx.beginPath(); if (mood === 'happy') ctx.arc(0, 12, 16, .2, Math.PI - .2); else { ctx.moveTo(-12, 22); ctx.lineTo(12, 22); } ctx.stroke(); }
  // hat on the head
  ctx.translate(0, -headR * .45); beanieShape(122, 92, e.color || '#2f4f8f', t, { rib: 26 });
  if (e.pom) { const sq = hitK > 0 ? hitK : 0; pompomBall(0, -88 + sq * 14, 34, '#d81e2c', sq, t, hash('dpom')); }
  ctx.restore(); ctx.restore();
  // impact
  if (dh > 0 && dh < 1.4) { const k = clamp(dh / .15), fade = 1 - clamp((dh - 1) / .4), cx = hx + 10, cy = beamY + 4; ctx.save(); ctx.globalAlpha *= fade; ctx.textAlign = 'center';
    if (e.pom) { ctx.fillStyle = '#18b85a'; font('IDB', 96); ctx.fillText('ПУФ', cx + 250, cy + 70); }
    else { ctx.translate(cx, cy + 10); ctx.scale(k * 1.5, k * 1.5); ctx.fillStyle = '#ffd23f'; ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2, rr4 = i % 2 ? 50 : 120; ctx.lineTo(Math.cos(a) * rr4 * 1.3, Math.sin(a) * rr4 * .7); } ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#e0452b'; font('IDB', 70); ctx.fillText('БАХ!', 0, 24);
      for (let i = 0; i < 3; i++) { const a = t * 4 + i * 2.1; ctx.fillStyle = '#ffd23f'; ctx.beginPath(); ctx.arc(Math.cos(a) * 110, 110 + Math.sin(a) * 30, 14, 0, 7); ctx.fill(); } }
    ctx.restore(); }
  ctx.restore();
  markBadge(e, lt, 330, 150);
};
V.bed = (e, lt, t) => { // doodle bed, side view: stick figure sleeps under a blanket, nightstand with a digital alarm clock.
  // clock: "04:00" text, mood: sleep|tired|happy|wake (or [[sec, mood]]), ring: true (alarm rings, clock shakes) + ringAt, zzz: false, night: true (moon in a window), bags (dark circles)
  const sd2 = hash(e.id || 'bed'); let mood = e.mood || 'sleep'; if (Array.isArray(mood)) { let m = mood[0][1]; for (const [ts, v] of mood) if (lt >= ts) m = v; mood = m; }
  const ringing = e.ring && lt >= (e.ringAt || 0);
  ctx.save(); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.night) { ctx.fillStyle = '#2b3550'; rr(-120, -460, 260, 220, 14); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#f5e7a8'; ctx.beginPath(); ctx.arc(30, -370, 44, 0, 7); ctx.fill(); ctx.fillStyle = '#2b3550'; ctx.beginPath(); ctx.arc(52, -386, 40, 0, 7); ctx.fill();
    ctx.fillStyle = '#f5e7a8'; for (const [x, y] of [[-70, -420], [-40, -300], [100, -290]]) { ctx.beginPath(); ctx.arc(x, y, 5, 0, 7); ctx.fill(); } ctx.beginPath(); ctx.moveTo(10, -460); ctx.lineTo(10, -240); ctx.moveTo(-120, -350); ctx.lineTo(140, -350); ctx.stroke(); }
  // floor
  wobbleLine([[-480, 150], [480, 150]], sd2 + 'fl', t); ctx.stroke();
  // bed frame: headboard left, footboard right
  ctx.fillStyle = '#c98e5a'; ctx.beginPath(); ctx.rect(-430, -170, 40, 320); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.rect(250, -40, 34, 190); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#ddb07f'; ctx.beginPath(); ctx.rect(-390, 40, 640, 50); ctx.fill(); ctx.stroke();
  ctx.fillStyle = T.panel; ctx.beginPath(); ctx.rect(-390, -10, 640, 50); ctx.fill(); ctx.stroke(); // mattress
  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(-300, -42, 85, 36, 0, 0, 7); ctx.fill(); ctx.stroke(); // pillow
  // head
  const sh = mood === 'wake' ? Math.sin(t * 40) * 4 : 0, hx = -285 + sh, hy = -112, br = mood === 'sleep' ? Math.sin(t * 1.6) * 6 : 0;
  const b = Math.floor(t * 8), r2 = rng(sd2 + b); ctx.beginPath(); ctx.ellipse(hx + r2() * 3, hy, 52 + r2() * 3, 56, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  ctx.fillStyle = T.line; ctx.lineWidth = 7;
  if (mood === 'sleep') { ctx.beginPath(); ctx.arc(hx - 2, hy - 6, 12, .3, Math.PI - .3); ctx.moveTo(hx + 40, hy - 6); ctx.arc(hx + 28, hy - 6, 12, .3, Math.PI - .3); ctx.stroke(); ctx.beginPath(); ctx.arc(hx + 14, hy + 24, 9, 0, 7); ctx.stroke(); }
  else if (mood === 'tired') { ctx.beginPath(); ctx.moveTo(hx - 16, hy - 8); ctx.lineTo(hx + 10, hy - 8); ctx.moveTo(hx + 18, hy - 8); ctx.lineTo(hx + 44, hy - 8); ctx.stroke(); ctx.beginPath(); ctx.arc(hx - 3, hy - 4, 6, 0, Math.PI); ctx.arc(hx + 31, hy - 4, 6, 0, Math.PI); ctx.fill(); ctx.beginPath(); ctx.moveTo(hx, hy + 26); ctx.lineTo(hx + 30, hy + 22); ctx.stroke(); }
  else if (mood === 'wake') { ctx.lineWidth = 5; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(hx - 2, hy - 10, 15, 0, 7); ctx.arc(hx + 32, hy - 10, 15, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(hx - 2, hy - 10, 6, 0, 7); ctx.arc(hx + 32, hy - 10, 6, 0, 7); ctx.fill(); ctx.lineWidth = 7; ctx.beginPath(); ctx.ellipse(hx + 15, hy + 28, 12, 15, 0, 0, 7); ctx.fillStyle = '#5a2620'; ctx.fill(); ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(hx - 2, hy - 8, 7, 0, 7); ctx.arc(hx + 32, hy - 8, 7, 0, 7); ctx.fill(); ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(hx + 15, hy + 12, 20, .25, Math.PI - .25); ctx.stroke(); }
  if (e.bags || mood === 'tired') { ctx.strokeStyle = alphaCol('#6b4aa0', .7); ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(hx - 3, hy + 4, 14, .3, Math.PI - .3); ctx.moveTo(hx + 45, hy + 4); ctx.arc(hx + 31, hy + 4, 14, .3, Math.PI - .3); ctx.stroke(); ctx.strokeStyle = T.line; }
  // blanket with breathing
  ctx.lineWidth = 10; ctx.fillStyle = e.blanket || '#e0452b'; ctx.beginPath(); ctx.moveTo(-235, -10); ctx.lineTo(-235, -70 - br); ctx.quadraticCurveTo(-60, -110 - br, 100, -70); ctx.quadraticCurveTo(200, -60, 210, -100); ctx.quadraticCurveTo(240, -110, 250, -60); ctx.lineTo(250, 20); ctx.lineTo(-235, 20); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.lineWidth = 6; ctx.beginPath(); for (const x of [-140, -20, 100]) { ctx.moveTo(x, -80 - br * .6); ctx.lineTo(x + 20, 10); } ctx.stroke(); ctx.strokeStyle = T.line; ctx.lineWidth = 10;
  // nightstand + alarm clock
  ctx.fillStyle = '#c98e5a'; ctx.beginPath(); ctx.rect(310, -20, 150, 170); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(310, 60); ctx.lineTo(460, 60); ctx.stroke(); ctx.beginPath(); ctx.arc(385, 20, 7, 0, 7); ctx.arc(385, 105, 7, 0, 7); ctx.fillStyle = T.line; ctx.fill();
  const cs = ringing ? Math.sin(t * 70) * 7 : 0; ctx.save(); ctx.translate(385 + cs, -75); ctx.rotate(ringing ? Math.sin(t * 50) * .06 : 0);
  ctx.fillStyle = '#2a2622'; rr(-80, -50, 160, 100, 18); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#140f0c'; rr(-64, -34, 128, 62, 8); ctx.fill();
  const blink = ringing && Math.floor(t * 4) % 2; font('Mono', 44, 800); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = blink ? '#ff9a8a' : '#ff3b2f'; glow('rgba(255,60,40,0.8)', 18); ctx.fillText(e.clock || '07:00', 0, -2); noGlow(); ctx.textBaseline = 'alphabetic';
  if (ringing) { ctx.strokeStyle = T.acc; ctx.lineWidth = 7; for (const s2 of [-1, 1]) for (let k = 0; k < 3; k++) { const a = -.5 + k * .5; ctx.beginPath(); ctx.moveTo(s2 * (100 + 10 * Math.sin(t * 20)) * Math.cos(a), -60 + 70 * Math.sin(a)); ctx.lineTo(s2 * (135 + 10 * Math.sin(t * 20)) * Math.cos(a), -60 + 95 * Math.sin(a)); ctx.stroke(); } }
  ctx.restore();
  if (mood === 'sleep' && e.zzz !== false) { font('Hand', 110); ctx.fillStyle = T.acc2; ctx.textAlign = 'center'; for (let k = 0; k < 3; k++) { const f = (t * .45 + k / 3) % 1; ctx.globalAlpha *= 1; ctx.save(); ctx.globalAlpha *= Math.sin(f * Math.PI); ctx.fillText('z', hx + 70 + f * 130 + k * 6, hy - 70 - f * 230); ctx.restore(); } }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.pocketwatch = (e, lt, t) => { // big golden pocket watch, open, ticking second hand, chain
  ctx.translate(0, Math.sin(t * 1.6) * 8); ctx.rotate(Math.sin(t * 1.3) * .05);
  ctx.strokeStyle = '#d9b44a'; ctx.lineWidth = 12; ctx.setLineDash([18, 8]); ctx.beginPath(); ctx.moveTo(0, -270); ctx.quadraticCurveTo(160, -420, 320, -330); ctx.stroke(); ctx.setLineDash([]);
  ctx.fillStyle = '#c9982e'; ctx.beginPath(); ctx.arc(0, -262, 34, 0, 7); ctx.fill(); ctx.fillStyle = '#c9982e'; rr(-26, -250, 52, 40, 10); ctx.fill();
  const g = ctx.createRadialGradient(-60, -60, 20, 0, 0, 240); g.addColorStop(0, '#fff1a8'); g.addColorStop(.5, '#e8c04f'); g.addColorStop(1, '#a87a1c');
  glow('rgba(255,200,60,0.6)', 60); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 230, 0, 7); ctx.fill(); noGlow();
  ctx.fillStyle = '#fffaf0'; ctx.beginPath(); ctx.arc(0, 0, 185, 0, 7); ctx.fill(); ctx.strokeStyle = '#8a6418'; ctx.lineWidth = 6; ctx.stroke();
  ctx.strokeStyle = '#2a2433'; for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, big = i % 5 === 0; ctx.lineWidth = big ? 8 : 3; ctx.beginPath(); ctx.moveTo(Math.cos(a) * (big ? 140 : 158), Math.sin(a) * (big ? 140 : 158)); ctx.lineTo(Math.cos(a) * 170, Math.sin(a) * 170); ctx.stroke(); }
  const sp = e.speed || 1, sec = Math.floor(t * 2) / 2 * sp; ctx.lineCap = 'round';
  const hand = (a, len, w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(a) * len, -Math.cos(a) * len); ctx.stroke(); };
  hand(1.9 + t * .02 * sp, 90, 16, '#2a2433'); hand(.6 + t * .2 * sp, 135, 10, '#2a2433'); hand(sec / 60 * Math.PI * 2 * 6, 150, 4, '#e0452b'); ctx.lineCap = 'butt';
  ctx.fillStyle = '#2a2433'; ctx.beginPath(); ctx.arc(0, 0, 14, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.ellipse(-70, -80, 70, 34, -.7, 0, 7); ctx.fill();
};
V.plane = (e, lt, t) => { // airliner (doodle). All values: number or keyframes [[sec, value], ...] from element start.
  // mode "cabin" (default): cabin wall with the door on the right. man/kid: [[sec, "pull|sit|scared|mask|happy|calm"]], sweat, arrows (pressure 0..1),
  //   hole (door blown out 0..1), fog 0..1, masks 0..1 (drop from ceiling), wind 0..1, fly (objects fly out 0..1), seat: true (man sits)
  // mode "tug": tug of war: man pulls the door inward, two elephants on a cloud pull it outward. elx (elephants pull 0..1), win: "elephants|man"
  // mode "plug": section of the door in the wall (top = outside, bottom = cabin). move (-1 inward .. 0 seated .. 0.15 pushed out), swing 0..1 (rotates out
  //   through the hole after moving in), arrows 0..1, mark: cross|check + markAt
  // mode "sky": plane in profile over clouds. alt 0..1 (1 = 11 000 m), pitch (deg, nose down < 0), gear 0..1, hole 0..1, alti: true altimeter, speed
  const kf = (arr, d) => { if (arr === undefined) return d; if (!Array.isArray(arr)) return arr; let v = arr[0][1]; for (let i = 0; i < arr.length; i++) { const [ts, vs] = arr[i]; if (lt >= ts) { v = vs; const n = arr[i + 1]; if (n && lt < n[0] && typeof vs === 'number') v = lerp(vs, n[1], easeIO((lt - ts) / (n[0] - ts))); } } return v; };
  const ink = '#2a2622', red = '#e0452b', yel = '#f2b51c', sky = '#bfe0f5', cream = '#fbf7ee', blue = '#2f6fd6';
  const sd2 = hash(e.id || 'plane');
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const panel = (fill) => { ctx.fillStyle = fill; rr(-430, -480, 860, 960, 40); ctx.fill(); };
  const frame = () => { ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-430, -480, 860, 960, 40); ctx.stroke(); };
  const cloud = (x, y, s, a = 1) => { ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = '#ffffff'; ctx.strokeStyle = 'rgba(42,38,34,0.25)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(x, y, 40 * s, Math.PI * .9, Math.PI * 1.95); ctx.arc(x + 50 * s, y - 20 * s, 50 * s, Math.PI * 1.1, Math.PI * 1.95); ctx.arc(x + 105 * s, y, 38 * s, Math.PI * 1.2, Math.PI * .1); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore(); };
  const arrow = (x, y, a, L, col, w = 9) => { ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(-L / 2, 0); ctx.lineTo(L / 2 - 14, 0); ctx.stroke(); ctx.beginPath(); ctx.moveTo(L / 2 + 6, 0); ctx.lineTo(L / 2 - 22, -16); ctx.lineTo(L / 2 - 22, 16); ctx.closePath(); ctx.fill(); ctx.restore(); };
  const mark = (x, y, kind, k) => { if (k <= 0) return; const s = spring(k, 12, 7) * 1.0; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = kind === 'check' ? '#3aa655' : red; ctx.beginPath(); ctx.arc(0, 0, 62, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 16; ctx.beginPath();
    if (kind === 'check') { ctx.moveTo(-28, 2); ctx.lineTo(-6, 24); ctx.lineTo(30, -22); } else { ctx.moveTo(-24, -24); ctx.lineTo(24, 24); ctx.moveTo(24, -24); ctx.lineTo(-24, 24); } ctx.stroke(); ctx.restore(); };
  // doodle person. pose: pull|sit|scared|mask|happy|calm; sc scale; dir 1 = faces right
  const person = (x, y, sc, pose, opt = {}) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.strokeStyle = ink; ctx.lineWidth = 9; const id = sd2 + (opt.id || 'p');
    const shake = pose === 'scared' || pose === 'pull' ? Math.sin(t * 40) * 3 : 0; ctx.translate(shake, 0);
    const sit = pose === 'sit' || opt.sit, lean = pose === 'pull' ? -.28 : 0;
    const hip = [0, sit ? 40 : 60], sho = [hip[0] + Math.sin(lean) * 175, hip[1] - Math.cos(lean) * 175], head = [sho[0] + Math.sin(lean) * 60, sho[1] - Math.cos(lean) * 60];
    if (sit) { wobbleLine([hip, [70, hip[1]], [70, 190]], id + 'lg1', t); ctx.stroke(); wobbleLine([hip, [55, hip[1] + 8], [55, 190]], id + 'lg2', t); ctx.stroke(); }
    else { wobbleLine([hip, [-40 + (pose === 'pull' ? -40 : 0), 190]], id + 'l1', t); ctx.stroke(); wobbleLine([hip, [40 + (pose === 'pull' ? 10 : 0), 190]], id + 'l2', t); ctx.stroke(); }
    wobbleLine([hip, sho], id + 'b', t); ctx.stroke();
    let A = [[sho[0] - 60, sho[1] + 110], [sho[0] + 60, sho[1] + 110]];
    if (pose === 'pull') A = [[opt.hx ?? 230, opt.hy ?? -60], [(opt.hx ?? 230) - 10, (opt.hy ?? -60) + 14]];
    if (pose === 'scared') A = [[sho[0] - 90, sho[1] - 110], [sho[0] + 90, sho[1] - 110]];
    if (pose === 'happy') A = [[sho[0] - 80, sho[1] + 90], [sho[0] + 100, sho[1] - 100 + Math.sin(t * 9) * 20]];
    if (pose === 'mask') A = [[sho[0] + 20, sho[1] - 50], [sho[0] + 40, sho[1] - 40]];
    if (opt.armTo) A[1] = opt.armTo;
    wobbleLine([sho, A[0]], id + 'a1', t); ctx.stroke(); wobbleLine([sho, A[1]], id + 'a2', t); ctx.stroke();
    const b = Math.floor(t * 8), r2 = rng(hash(id) + b); ctx.beginPath(); ctx.ellipse(head[0] + r2() * 3, head[1], 46 + r2() * 3, 50, 0, 0, 7); ctx.fillStyle = cream; ctx.fill(); ctx.stroke();
    if (opt.hair) { ctx.fillStyle = opt.hair; ctx.beginPath(); ctx.ellipse(head[0], head[1] - 34, 46, 22, 0, Math.PI, 0); ctx.fill(); }
    const big = pose === 'scared'; ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(head[0] - 16, head[1] - 8, big ? 9 : 6, 0, 7); ctx.arc(head[0] + 16, head[1] - 8, big ? 9 : 6, 0, 7); ctx.fill();
    ctx.beginPath(); const mx = head[0], my = head[1] + 20;
    if (pose === 'happy' || pose === 'calm') ctx.arc(mx, my - 8, 16, .2, Math.PI - .2); else if (pose === 'scared') ctx.ellipse(mx, my, 10, 14, 0, 0, 7); else if (pose === 'pull') { ctx.moveTo(mx - 18, my + 2); ctx.lineTo(mx - 6, my - 6); ctx.lineTo(mx + 6, my + 2); ctx.lineTo(mx + 18, my - 6); } else { ctx.moveTo(mx - 12, my); ctx.lineTo(mx + 12, my); }
    ctx.stroke();
    if (pose === 'mask') { ctx.fillStyle = yel; ctx.lineWidth = 6; ctx.beginPath(); ctx.ellipse(mx, my - 2, 26, 22, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.strokeStyle = '#7a7064'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(mx, my - 24); ctx.quadraticCurveTo(mx + 30, my - 160, mx + 10, -2000); ctx.stroke(); }
    if (opt.sweat || pose === 'pull') { ctx.fillStyle = blue; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 58 : -54), head[1] + f * 120, 8, 13, 0, 0, 7); ctx.fill(); } }
    ctx.restore();
  };
  const elephant = (x, y, sc, pull) => { // side view, facing left, leaning back when pulling to the right
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.rotate(pull * .12); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.fillStyle = '#b9b3c4'; const id = sd2 + 'el' + x;
    const st = Math.sin(t * 6 + x) * 6 * pull;
    for (const lx of [-70, -20, 50, 95]) { ctx.beginPath(); rr(lx - 20, 40, 40, 90 + (lx % 2 ? st : -st), 10); ctx.fill(); ctx.stroke(); }
    ctx.beginPath(); ctx.ellipse(10, 0, 130, 85, 0, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(-120, -40, 62, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#d7d1e0'; ctx.beginPath(); ctx.ellipse(-90, -30, 38, 52, -.2, 0, 7); ctx.fill(); ctx.stroke(); // ear
    ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(-145, -55, 7, 0, 7); ctx.fill();
    ctx.lineWidth = 22; ctx.strokeStyle = '#b9b3c4'; ctx.beginPath(); ctx.moveTo(-170, -20); ctx.quadraticCurveTo(-215, 30, -235, -10); ctx.stroke(); // trunk holds the rope
    ctx.lineWidth = 8; ctx.strokeStyle = ink; wobbleLine([[-170, -32], [-222, 18], [-245, -10]], id + 'tr', t, 2); ctx.stroke();
    ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.moveTo(-160, -10); ctx.lineTo(-185, 15); ctx.lineTo(-165, 5); ctx.fill(); // tusk
    ctx.beginPath(); ctx.moveTo(140, -10); ctx.quadraticCurveTo(170, 20, 160, 50); ctx.stroke(); // tail
    ctx.restore();
  };
  const mode = e.mode || 'cabin';
  if (mode === 'sky') {
    const alt = kf(e.alt, 1), pitch = kf(e.pitch, 0), gear = kf(e.gear, 0), hole = kf(e.hole, 0), sp = e.speed ?? 1;
    ctx.save(); rr(-430, -480, 860, 960, 40); ctx.clip();
    const g = ctx.createLinearGradient(0, -480, 0, 480); g.addColorStop(0, alt > .6 ? '#7fb6e8' : '#a9d3f2'); g.addColorStop(1, '#e6f3fb'); ctx.fillStyle = g; ctx.fillRect(-430, -480, 860, 960);
    // ground rises as the plane descends
    const gy = lerp(470, 330, clamp(1 - alt * 3)) + alt * 600;
    if (gy < 480) { ctx.fillStyle = '#9ccf7a'; ctx.fillRect(-430, gy, 860, 600); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-430, gy); ctx.lineTo(430, gy); ctx.stroke();
      ctx.fillStyle = '#8a8378'; ctx.fillRect(-430, gy + 20, 860, 34); ctx.fillStyle = '#fff'; for (let k = 0; k < 9; k++) { const x = ((k * 140 - t * 260 * sp) % 1260 + 1260) % 1260 - 630; ctx.fillRect(x, gy + 33, 70, 8); } }
    // clouds scroll left, layer depends on altitude
    for (let k = 0; k < 6; k++) { const r = rng(hash('cl' + k)); const x = ((r() * 1300 - t * (120 + r() * 160) * sp) % 1300 + 1300) % 1300 - 650; const y = lerp(-380, 380, r()) + (alt - .5) * 500 * (r() > .5 ? 1 : -.4); cloud(x, y, .7 + r() * .8, .9); }
    // plane
    const py = lerp(Math.min(gy - 116, 260), -60, clamp(alt * 1.6)) + Math.sin(t * 1.6) * 8 * clamp(alt * 5);
    ctx.save(); ctx.translate(-10, py); ctx.rotate(-pitch * Math.PI / 180);
    ctx.strokeStyle = ink; ctx.lineWidth = 8;
    ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.moveTo(-260, -40); ctx.lineTo(-330, -150); ctx.lineTo(-270, -150); ctx.lineTo(-170, -40); ctx.closePath(); ctx.fill(); ctx.stroke(); // tail fin
    ctx.fillStyle = red; ctx.beginPath(); ctx.moveTo(-300, -120); ctx.lineTo(-322, -148); ctx.lineTo(-272, -148); ctx.lineTo(-250, -120); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.moveTo(-300, -50); ctx.lineTo(250, -50); ctx.quadraticCurveTo(340, -45, 345, 10); ctx.quadraticCurveTo(330, 48, 250, 50); ctx.lineTo(-250, 50); ctx.quadraticCurveTo(-310, 40, -300, -50); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = blue; ctx.fillRect(-250, 18, 500, 10);
    ctx.fillStyle = '#5a8fc9'; for (let k = 0; k < 11; k++) { ctx.beginPath(); ctx.arc(-200 + k * 38, -14, 9, 0, 7); ctx.fill(); }
    ctx.fillStyle = '#5a8fc9'; ctx.beginPath(); ctx.moveTo(268, -30); ctx.lineTo(310, -30); ctx.lineTo(322, -8); ctx.lineTo(268, -8); ctx.closePath(); ctx.fill();
    if (hole > .02) { ctx.fillStyle = ink; rr(-120, -38, 34, 60, 8); ctx.fill(); for (let k = 0; k < 5; k++) { const f = (t * 2 + k / 5) % 1; ctx.fillStyle = `rgba(255,255,255,${.8 * (1 - f) * hole})`; ctx.beginPath(); ctx.arc(-110 - f * 260, -10 + Math.sin(k * 3) * 20, 14 + f * 30, 0, 7); ctx.fill(); } }
    ctx.fillStyle = '#e9e0cc'; ctx.beginPath(); ctx.moveTo(-60, 20); ctx.lineTo(70, 20); ctx.lineTo(-40, 140); ctx.lineTo(-110, 140); ctx.closePath(); ctx.fill(); ctx.stroke(); // wing
    ctx.fillStyle = '#ffffff'; rr(-30, 50, 110, 46, 22); ctx.fill(); ctx.stroke(); // engine
    if (gear > .05) { ctx.lineWidth = 7; for (const gx of [-30, 230]) { ctx.beginPath(); ctx.moveTo(gx, 50); ctx.lineTo(gx, 50 + 50 * gear); ctx.stroke(); ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(gx, 58 + 50 * gear, 14 * gear, 0, 7); ctx.fill(); } }
    // speed lines
    ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 5; for (let k = 0; k < 5; k++) { const x = ((-t * 900 * sp + k * 260) % 1300 + 1300) % 1300 - 650; ctx.beginPath(); ctx.moveTo(x - 450, -90 + k * 45); ctx.lineTo(x - 330, -90 + k * 45); ctx.stroke(); }
    ctx.restore();
    ctx.restore();
    if (e.alti !== false) { // altimeter on the left
      const ax = -360, top = -400, bot = 380; ctx.fillStyle = 'rgba(255,255,255,0.85)'; rr(ax - 40, top - 20, 80, bot - top + 40, 30); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.stroke();
      const my = lerp(bot, top, clamp(alt)); ctx.fillStyle = alt > .4 ? red : '#3aa655'; ctx.beginPath(); rr(ax - 26, my, 52, bot - my, 18); ctx.fill();
      const m = Math.round(alt * 110) * 100; font('Mono', 52, 800); ctx.textAlign = 'left'; ctx.fillStyle = ink; ctx.fillText((m >= 1000 ? Math.floor(m / 1000) + ' ' + String(m % 1000).padStart(3, '0') : String(m)) + ' м', ax + 60, Math.max(top + 50, my + 18));
    }
    frame(); return;
  }
  if (mode === 'plug') {
    const move = kf(e.move, 0), swing = kf(e.swing, 0), ar = kf(e.arrows, 0);
    ctx.save(); rr(-430, -480, 860, 960, 40); ctx.clip();
    ctx.fillStyle = sky; ctx.fillRect(-430, -480, 860, 420); cloud(-330, -360, .8); cloud(120, -300, .6); // outside
    ctx.fillStyle = '#efe4cf'; ctx.fillRect(-430, -60, 860, 540); // cabin
    for (const sx of [-300, 300]) { ctx.fillStyle = '#5b7fb8'; rr(sx - 50, 260, 100, 90, 16); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.stroke(); ctx.fillStyle = cream; ctx.beginPath(); ctx.arc(sx, 225, 34, 0, 7); ctx.fill(); ctx.stroke(); }
    // wall with a tapered opening: narrow outside (top), wide inside (bottom)
    const wy0 = -110, wy1 = -10, o0 = 150, o1 = 200; ctx.fillStyle = '#c9ccd3'; ctx.strokeStyle = ink; ctx.lineWidth = 8;
    for (const sg of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sg * 440, wy0); ctx.lineTo(sg * o0, wy0); ctx.lineTo(sg * o1, wy1); ctx.lineTo(sg * 440, wy1); ctx.closePath(); ctx.fill(); ctx.stroke(); }
    // door: same taper, sits in the opening; moves along y (down = inward), then rotates out
    ctx.save(); ctx.translate(0, -move * 260 * (move < 0 ? 1 : .25));
    if (swing > 0) { ctx.translate(lerp(0, 0, swing), lerp(0, 120, swing)); ctx.rotate(swing * Math.PI / 2); ctx.translate(0, -lerp(0, 120, swing)); }
    ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.moveTo(-o0 + 6, wy0 + 4); ctx.lineTo(o0 - 6, wy0 + 4); ctx.lineTo(o1 - 8, wy1 - 2); ctx.lineTo(-o1 + 8, wy1 - 2); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = red; rr(-40, wy1 - 2, 80, 26, 10); ctx.fill(); ctx.stroke();
    ctx.restore();
    if (ar > .02) { const pulse = .5 + .5 * Math.sin(t * 8); for (let k = 0; k < 5; k++) { const x = -160 + k * 80; ctx.globalAlpha *= 1; arrow(x, 120 - 20 * pulse, -Math.PI / 2, 110 * ar, alphaCol(red, .85 * ar)); } }
    ctx.restore();
    const ma = e.markAt ?? 99; if (e.mark && lt > ma) mark(260, 160, e.mark, lt - ma);
    frame(); return;
  }
  if (mode === 'tug') {
    const elx = kf(e.elx, 1), slide = kf(e.slide, 0);
    ctx.save(); rr(-430, -480, 860, 960, 40); ctx.clip();
    ctx.fillStyle = sky; ctx.fillRect(-430, -480, 860, 960);
    ctx.fillStyle = '#efe4cf'; ctx.fillRect(-430, -480, 330, 960); // cabin part on the left
    ctx.fillStyle = '#c9ccd3'; ctx.fillRect(-110, -480, 40, 960); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.strokeRect(-110, -490, 40, 980);
    // door in the wall (pulled by both)
    const dx = slide * 30 + Math.sin(t * 30) * 3; ctx.fillStyle = '#ffffff'; rr(-118 + dx, -170, 56, 300, 14); ctx.fill(); ctx.stroke();
    // rope
    ctx.strokeStyle = '#8a6a3a'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-260, -10); ctx.lineTo(-90 + dx, -10); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-62 + dx, -10); ctx.quadraticCurveTo(0, 40, 30, 110); ctx.stroke();
    // cloud with two elephants
    cloud(60, 300, 2.6); cloud(-20, 340, 1.6);
    elephant(370 + slide * 20, 170, .8, elx); elephant(245 + slide * 20, 150, .9, elx);
    ctx.restore();
    person(-300, 40, .95, 'pull', { hx: 50, hy: -50, id: 'tm' });
    const ma = e.markAt ?? 99; if (e.mark && lt > ma) mark(-300, -300, e.mark, lt - ma);
    frame(); return;
  }
  // ---- cabin
  const ar = kf(e.arrows, 0), hole = kf(e.hole, 0), fog = kf(e.fog, 0), masks = kf(e.masks, 0), wind = kf(e.wind, 0), fly = kf(e.fly, 0);
  const man = kf(e.man, 'calm'), kid = kf(e.kid, null);
  ctx.save(); rr(-430, -480, 860, 960, 40); ctx.clip();
  ctx.fillStyle = '#efe4cf'; ctx.fillRect(-430, -480, 860, 960);
  ctx.fillStyle = '#e3d6bd'; ctx.beginPath(); ctx.moveTo(-430, -480); ctx.lineTo(430, -480); ctx.lineTo(430, -340); ctx.quadraticCurveTo(0, -300, -430, -340); ctx.closePath(); ctx.fill(); // ceiling
  ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-430, -340); ctx.quadraticCurveTo(0, -300, 430, -340); ctx.stroke();
  ctx.fillStyle = '#b8a98c'; ctx.fillRect(-430, 300, 860, 200); ctx.beginPath(); ctx.moveTo(-430, 300); ctx.lineTo(430, 300); ctx.stroke(); // floor
  // windows on the back wall
  for (const wx of [-330, -150]) { ctx.fillStyle = sky; rr(wx - 40, -210, 80, 110, 36); ctx.fill(); ctx.stroke(); cloud(wx - 30 - ((t * 60) % 80), -150, .3, .9); }
  // door on the right (or hole)
  const DX = 300, DT = -280, DB = 290;
  if (hole < .5) {
    ctx.fillStyle = '#ffffff'; rr(DX - 90, DT, 180, DB - DT, 40); ctx.fill(); ctx.stroke();
    ctx.fillStyle = sky; rr(DX - 30, DT + 60, 60, 80, 28); ctx.fill(); ctx.stroke();
    ctx.fillStyle = red; rr(DX - 70, -40, 34, 90, 12); ctx.fill(); ctx.stroke(); // handle
  } else { // hole to the sky, door gone
    ctx.fillStyle = '#7fb6e8'; rr(DX - 90, DT, 180, DB - DT, 40); ctx.fill(); ctx.stroke();
    for (let k = 0; k < 4; k++) { const y = ((t * 900 + k * 160) % 640) + DT; ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(DX - 70, y); ctx.lineTo(DX + 70, y - 40); ctx.stroke(); }
  }
  // seats
  for (const sx of [-250, -60]) { ctx.fillStyle = '#5b7fb8'; ctx.strokeStyle = ink; ctx.lineWidth = 7; rr(sx - 70, 60, 40, 200, 14); ctx.fill(); ctx.stroke(); rr(sx - 70, 190, 150, 50, 14); ctx.fill(); ctx.stroke(); }
  // people
  const seat = e.seat;
  if (man === 'pull') person(110, 110, .95, 'pull', { hx: 160, hy: -130, id: 'm' });
  else { const reach = kf(e.reach, 0); const mxp = seat ? -250 : 130, myp = seat ? 50 : 110;
  person(mxp, myp, .95, man, { id: 'm', sit: seat, armTo: e.helpKid && kid ? [-210, -30] : (reach > .01 ? [lerp(60, (DX - 50 - mxp) / .95, reach), lerp(-20, (-10 - myp) / .95, reach)] : undefined) }); }
  if (kid) person(-110, 150, .62, kid, { id: 'k', sit: true, hair: '#c8732e' });
  // pressure arrows pushing out on the walls and the door
  if (ar > .02) { const pulse = .5 + .5 * Math.sin(t * 8); for (let k = 0; k < 4; k++) arrow(DX - 150 + 14 * pulse, -180 + k * 120, 0, 120 * ar, alphaCol(red, .8 * ar)); arrow(0, -250 - 14 * pulse, -Math.PI / 2, 100 * ar, alphaCol(red, .6 * ar)); arrow(-300, -10 + 14 * pulse, Math.PI, 100 * ar, alphaCol(red, .6 * ar)); }
  // wind streaks toward the hole + flying objects
  if (wind > .02) { ctx.strokeStyle = `rgba(255,255,255,${.9 * wind})`; ctx.lineWidth = 6; for (let k = 0; k < 8; k++) { const r = rng(hash('wd' + k)); const f = (t * 2.4 + r()) % 1; const x = lerp(-420, DX, f), y = -260 + r() * 500 + Math.sin(t * 5 + k) * 10; ctx.beginPath(); ctx.moveTo(x - 90, y); ctx.lineTo(x, y); ctx.stroke(); } }
  if (fly > .02) { const items = [['#ffffff', 'cup'], ['#2a2622', 'phone'], ['#f6e27a', 'paper'], ['#e0452b', 'cap']]; items.forEach(([c, kind], k) => { const f = clamp(fly * 1.3 - k * .1); if (f <= 0 || f >= 1) return; const x = lerp(-200 + k * 60, DX + 60, easeIO(f)), y = lerp(180 - k * 70, -40 + k * 30, f) + Math.sin(f * 9) * 20; ctx.save(); ctx.translate(x, y); ctx.rotate(f * 12); ctx.fillStyle = c; ctx.strokeStyle = ink; ctx.lineWidth = 4; if (kind === 'cup') { ctx.beginPath(); ctx.moveTo(-14, -18); ctx.lineTo(14, -18); ctx.lineTo(10, 18); ctx.lineTo(-10, 18); ctx.closePath(); } else if (kind === 'phone') rr(-12, -22, 24, 44, 5); else if (kind === 'paper') ctx.rect(-20, -26, 40, 52); else { ctx.beginPath(); ctx.arc(0, 0, 20, Math.PI, 0); ctx.closePath(); } ctx.fill(); ctx.stroke(); ctx.restore(); }); }
  // oxygen masks drop from the ceiling
  if (masks > .02) for (const mxp of [-200, -95, 140]) { const L = 260 * easeOut(masks), sw = Math.sin(t * 3 + mxp) * 14 * masks; ctx.strokeStyle = '#7a7064'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(mxp, -330); ctx.lineTo(mxp + sw, -330 + L); ctx.stroke(); ctx.fillStyle = yel; ctx.strokeStyle = ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(mxp + sw, -330 + L + 18, 26, 22, 0, 0, 7); ctx.fill(); ctx.stroke(); }
  if (fog > .01) { ctx.fillStyle = `rgba(245,248,252,${.85 * fog})`; ctx.fillRect(-430, -480, 860, 960); for (let k = 0; k < 6; k++) { ctx.fillStyle = `rgba(255,255,255,${.5 * fog})`; ctx.beginPath(); ctx.arc(-300 + k * 130 + Math.sin(t + k) * 30, -100 + Math.cos(t * .7 + k) * 160, 120, 0, 7); ctx.fill(); } }
  ctx.restore();
  const ma = e.markAt ?? 99; if (e.mark && lt > ma) mark(e.mx ?? 300, e.my ?? -360, e.mark, lt - ma);
  frame();
};
V.metro = (e, lt, t) => { // metro station (doodle). All values: number or keyframes [[sec, v]] from element start.
  // mode "side" (default): side view along the track. Platform at the back (top y 70), track bed in front, tunnel on the left, black-white board on the right.
  //   px, py (person position; on platform py 70, on the track bed py 300, lying in the trough py 318), pose: phone|stand|fall|sit|climb|reach|zap|lie|run|happy|wave|scared|back
  //   train (front x of the train: -900 hidden in the tunnel .. 330 stops at the board), lights (headlight glow in the tunnel 0..1), brk (brake sparks 0..1),
  //   spark (third rail sparks 0..1), helper (staff in red cap on the platform 0..1, hx), line: true yellow safety line glows, board: false, mark: cross|check + markAt, mx/my
  // mode "cross": front view across the track (close-up): platform left, two rails, trough between them, yellow third rail right.
  //   lie (person lying face down in the trough 0..1), train (0 none .. 1 train over the trough), gap (clearance arrow 0..1), spark, mark
  // mode "rail": close-up of the yellow third rail with its cover: reach (hand comes down 0..1), zap (arc 0..1), mark
  const kf = (arr, d) => { if (arr === undefined) return d; if (!Array.isArray(arr)) return arr; let v = arr[0][1]; for (let i = 0; i < arr.length; i++) { const [ts, vs] = arr[i]; if (lt >= ts) { v = vs; const n = arr[i + 1]; if (n && lt < n[0] && typeof vs === 'number') v = lerp(vs, n[1], (e.linear ? clamp : easeIO)((lt - ts) / (n[0] - ts))); } } return v; };
  const ink = '#2a2622', red = '#e0452b', yel = '#f2c21c', cream = '#fbf7ee', steel = '#8c96a3', blue = '#3a6fc9';
  const sd2 = hash(e.id || 'metro');
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const mark = (x, y, kind, k) => { if (k <= 0) return; const s = spring(k, 12, 7); ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = kind === 'check' ? '#3aa655' : red; ctx.beginPath(); ctx.arc(0, 0, 62, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 16; ctx.beginPath();
    if (kind === 'check') { ctx.moveTo(-28, 2); ctx.lineTo(-6, 24); ctx.lineTo(30, -22); } else { ctx.moveTo(-24, -24); ctx.lineTo(24, 24); ctx.moveTo(24, -24); ctx.lineTo(-24, 24); } ctx.stroke(); ctx.restore(); };
  const sparks = (x, y, k, n = 12, col1 = '#fff27a', col2 = '#7ad8ff') => { if (k <= .02) return; ctx.save(); glow(col2, 26); for (let i = 0; i < n; i++) { const r = rng(hash('ms' + Math.floor(t * 20) + i + x)); const a = r() * Math.PI * 2, L = (30 + r() * 110) * k; ctx.strokeStyle = r() > .5 ? col1 : col2; ctx.lineWidth = 3 + r() * 4; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * L, y + Math.sin(a) * L * .7 - L * .3); ctx.stroke(); } noGlow(); ctx.restore(); };
  const bolt = (x1, y1, x2, y2, k) => { if (k <= .02) return; ctx.save(); glow('#7ad8ff', 30); ctx.strokeStyle = '#eaf8ff'; ctx.lineWidth = 7 * k; ctx.beginPath(); ctx.moveTo(x1, y1); const r = rng(hash('bo' + Math.floor(t * 24))); for (let i = 1; i < 7; i++) { const f = i / 7; ctx.lineTo(lerp(x1, x2, f) + (r() - .5) * 50, lerp(y1, y2, f) + (r() - .5) * 30); } ctx.lineTo(x2, y2); ctx.stroke(); noGlow(); ctx.restore(); };
  const panelClip = () => { rr(-430, -480, 860, 960, 40); ctx.clip(); };
  const frame = () => { ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-430, -480, 860, 960, 40); ctx.stroke(); };
  // doodle person (feet at 0,0). pose names in the header
  const person = (x, y, sc, pose, opt = {}) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(sc * (opt.flip ? -1 : 1), sc); ctx.strokeStyle = ink; ctx.lineWidth = 9; const id = sd2 + (opt.id || 'p');
    if (pose === 'climb') ctx.translate(0, -Math.abs(Math.sin(t * 6)) * 22);
    const shake = pose === 'zap' ? Math.sin(t * 70) * 6 : (pose === 'scared' ? Math.sin(t * 40) * 3 : 0); ctx.translate(shake, 0);
    if (pose === 'lie') { // face down, head to the left (towards the train)
      const br = Math.sin(t * 3) * 2; wobbleLine([[-120, -18 + br], [90, -14]], id + 'b', t); ctx.stroke();
      wobbleLine([[90, -14], [190, -8]], id + 'l1', t); ctx.stroke(); wobbleLine([[90, -14], [180, -2]], id + 'l2', t); ctx.stroke();
      wobbleLine([[-90, -16], [-150, -4]], id + 'a1', t); ctx.stroke(); wobbleLine([[-80, -14], [-40, 0]], id + 'a2', t); ctx.stroke();
      ctx.fillStyle = cream; ctx.beginPath(); ctx.ellipse(-168, -26, 38, 34, 0, 0, 7); ctx.fill(); ctx.stroke();
      if (opt.bag) { ctx.fillStyle = opt.bag; rr(-60, -54, 90, 36, 12); ctx.fill(); ctx.stroke(); }
      ctx.restore(); return;
    }
    if (pose === 'fall') ctx.rotate(-1.1 + Math.sin(t * 5) * .1);
    const sit = pose === 'sit', climb = pose === 'climb', reach = pose === 'reach', run = pose === 'run';
    const ph = (t * 9) % (Math.PI * 2), lean = reach ? .55 : (run ? .18 : 0);
    const hip = [0, sit ? -40 : -110], sho = [hip[0] + Math.sin(lean) * 150, hip[1] - Math.cos(lean) * 150], head = [sho[0] + Math.sin(lean) * 55, sho[1] - Math.cos(lean) * 55];
    if (sit) { wobbleLine([hip, [90, -36], [110, 0]], id + 'lg1', t); ctx.stroke(); wobbleLine([hip, [70, -30], [80, 0]], id + 'lg2', t); ctx.stroke(); }
    else if (run) { wobbleLine([hip, [Math.sin(ph) * 70, 0]], id + 'l1', t); ctx.stroke(); wobbleLine([hip, [-Math.sin(ph) * 70, -Math.max(0, Math.cos(ph)) * 30]], id + 'l2', t); ctx.stroke(); }
    else if (climb) { const k = Math.sin(t * 10) * 20; wobbleLine([hip, [-30 + k, 20]], id + 'l1', t); ctx.stroke(); wobbleLine([hip, [30 - k, 30]], id + 'l2', t); ctx.stroke(); }
    else { wobbleLine([hip, [-40, 0]], id + 'l1', t); ctx.stroke(); wobbleLine([hip, [40, 0]], id + 'l2', t); ctx.stroke(); }
    wobbleLine([hip, sho], id + 'b', t); ctx.stroke();
    let A = [[sho[0] - 55, sho[1] + 100], [sho[0] + 55, sho[1] + 100]];
    if (pose === 'phone') A = [[sho[0] + 40, sho[1] + 50], [sho[0] + 60, sho[1] + 40]];
    if (pose === 'scared' || pose === 'zap') A = [[sho[0] - 90, sho[1] - 100], [sho[0] + 90, sho[1] - 100]];
    if (pose === 'happy') A = [[sho[0] - 90, sho[1] - 100 + Math.sin(t * 9) * 15], [sho[0] + 90, sho[1] - 100 - Math.sin(t * 9) * 15]];
    if (pose === 'wave') A = [[sho[0] - 55, sho[1] + 100], [sho[0] + 90, sho[1] - 100 + Math.sin(t * 10) * 25]];
    if (climb) A = [[sho[0] - 40, (opt.edge ?? -300) + Math.sin(t * 10) * 8], [sho[0] + 50, (opt.edge ?? -300) - Math.sin(t * 10) * 8]];
    if (reach) A = [[sho[0] + 40, sho[1] + 140], [sho[0] + 120, sho[1] + 150]];
    if (run) A = [[sho[0] - Math.sin(ph) * 70, sho[1] + 80], [sho[0] + Math.sin(ph) * 70, sho[1] + 80]];
    if (pose === 'fall') A = [[sho[0] - 100, sho[1] - 60], [sho[0] + 100, sho[1] - 80]];
    if (pose === 'help') A = [[sho[0] + 110, sho[1] + 120], [sho[0] + 100, sho[1] + 130]];
    if (opt.armTo) A[1] = opt.armTo;
    wobbleLine([sho, A[0]], id + 'a1', t); ctx.stroke(); wobbleLine([sho, A[1]], id + 'a2', t); ctx.stroke();
    if (pose === 'phone') { ctx.save(); ctx.translate(A[1][0] + 4, A[1][1] - 10); ctx.rotate(-.4); ctx.fillStyle = '#2a2622'; rr(-14, -24, 28, 48, 6); ctx.fill(); ctx.fillStyle = '#8fd0ff'; rr(-10, -19, 20, 36, 4); ctx.fill(); ctx.restore(); }
    const b = Math.floor(t * 8), r2 = rng(hash(id) + b); ctx.fillStyle = cream; ctx.beginPath(); ctx.ellipse(head[0] + r2() * 3, head[1], 44 + r2() * 3, 48, 0, 0, 7); ctx.fill(); ctx.stroke();
    if (pose === 'zap') { ctx.strokeStyle = ink; ctx.lineWidth = 6; for (let k = -2; k <= 2; k++) { ctx.beginPath(); ctx.moveTo(head[0] + k * 14, head[1] - 46); ctx.lineTo(head[0] + k * 22 + Math.sin(t * 60 + k) * 4, head[1] - 90); ctx.stroke(); } ctx.lineWidth = 9; }
    if (opt.cap) { ctx.fillStyle = opt.cap; ctx.beginPath(); ctx.ellipse(head[0], head[1] - 30, 46, 20, 0, Math.PI, 0); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(head[0], head[1] - 30); ctx.lineTo(head[0] + 62, head[1] - 26); ctx.stroke(); }
    const dz = pose === 'sit' && opt.dizzy; const big = pose === 'scared' || pose === 'zap' || pose === 'fall';
    const lk = pose === 'phone' ? 14 : (pose === 'help' ? 12 : 0), ly = pose === 'phone' || pose === 'help' ? 10 : 0;
    ctx.fillStyle = ink;
    if (dz) { ctx.lineWidth = 5; for (const sx of [-16, 16]) { ctx.beginPath(); ctx.arc(head[0] + sx, head[1] - 8, 8, 0, 5.5); ctx.stroke(); } ctx.lineWidth = 9; }
    else { ctx.beginPath(); ctx.arc(head[0] - 16 + lk, head[1] - 8 + ly, big ? 9 : 6, 0, 7); ctx.arc(head[0] + 16 + lk, head[1] - 8 + ly, big ? 9 : 6, 0, 7); ctx.fill(); }
    ctx.beginPath(); const mx = head[0] + lk * .6, my = head[1] + 20;
    if (pose === 'happy' || pose === 'wave' || pose === 'back' || pose === 'help') ctx.arc(mx, my - 8, 16, .2, Math.PI - .2); else if (big || pose === 'climb') ctx.ellipse(mx, my, 10, 14, 0, 0, 7); else { ctx.moveTo(mx - 12, my); ctx.lineTo(mx + 12, my); }
    ctx.stroke();
    if (dz) { for (let k = 0; k < 3; k++) { const a = t * 4 + k * 2.1; ctx.fillStyle = yel; ctx.beginPath(); ctx.arc(head[0] + Math.cos(a) * 60, head[1] - 60 + Math.sin(a) * 14, 10, 0, 7); ctx.fill(); } }
    if (pose === 'climb' || pose === 'scared') { ctx.fillStyle = '#2f6fd6'; for (let k = 0; k < 2; k++) { const f = (t * 1.3 + k * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (k ? 56 : -52), head[1] + f * 100, 7, 12, 0, 0, 7); ctx.fill(); } }
    ctx.restore();
  };
  const mode = e.mode || 'side';
  if (mode === 'rail') {
    const reach = kf(e.reach, 0), zap = kf(e.zap, 0);
    ctx.save(); panelClip();
    ctx.fillStyle = '#d8cdb5'; ctx.fillRect(-430, -480, 860, 960);
    ctx.fillStyle = '#b4a78c'; for (let k = 0; k < 40; k++) { const r = rng(hash('bl' + k)); ctx.beginPath(); ctx.arc(-430 + r() * 860, 120 + r() * 360, 10 + r() * 16, 0, 7); ctx.fill(); }
    // brackets + rail + cover
    ctx.strokeStyle = ink; ctx.lineWidth = 8;
    for (const bx of [-260, 260]) { ctx.fillStyle = '#6b6f78'; rr(bx - 30, 40, 60, 200, 10); ctx.fill(); ctx.stroke(); }
    ctx.fillStyle = steel; rr(-440, 70, 880, 80, 12); ctx.fill(); ctx.stroke();
    ctx.fillStyle = yel; ctx.beginPath(); ctx.moveTo(-440, 50); ctx.lineTo(440, 50); ctx.lineTo(440, -10); ctx.quadraticCurveTo(0, -60, -440, -10); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = ink; for (let k = 0; k < 5; k++) { const x = -360 + k * 180; ctx.save(); ctx.translate(x, 12); ctx.beginPath(); ctx.moveTo(-14, -26); ctx.lineTo(6, -26); ctx.lineTo(-4, -4); ctx.lineTo(12, -4); ctx.lineTo(-10, 26); ctx.lineTo(-2, 4); ctx.lineTo(-16, 4); ctx.closePath(); ctx.fill(); ctx.restore(); }
    // hum glow
    const hum = .5 + .5 * Math.sin(t * 30); ctx.fillStyle = `rgba(122,216,255,${.12 + .1 * hum + zap * .3})`; ctx.fillRect(-440, -40, 880, 200);
    // hand from top
    if (reach > .01) { const hy = lerp(-560, -150, reach), sh = zap > .2 ? Math.sin(t * 70) * 8 : 0; ctx.save(); ctx.translate(40 + sh, hy);
      ctx.fillStyle = cream; ctx.strokeStyle = ink; ctx.lineWidth = 9; rr(-50, -400, 100, 400, 40); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(0, 20, 72, 64, 0, 0, 7); ctx.fill(); ctx.stroke();
      for (let k = -1; k <= 2; k++) { ctx.beginPath(); rr(-58 + k * 30 + 16, 50, 26, 70, 13); ctx.fill(); ctx.stroke(); }
      ctx.restore();
      bolt(40, hy + 120, 40 + Math.sin(t * 13) * 40, -20, zap); bolt(10, hy + 110, -80, 0, zap * .8); sparks(40, -20, zap, 16); }
    ctx.restore();
    const ma = e.markAt ?? 99; if (e.mark && lt > ma) mark(e.mx ?? 270, e.my ?? -330, e.mark, lt - ma);
    if (zap > .3) { ctx.fillStyle = `rgba(234,248,255,${.35 * Math.max(0, Math.sin(t * 25))})`; rr(-430, -480, 860, 960, 40); ctx.fill(); }
    frame(); ctx.lineCap = 'butt'; return;
  }
  if (mode === 'cross') {
    const lie = kf(e.lie, 1), tr = kf(e.train, 0), gap = kf(e.gap, 0), spark = kf(e.spark, 0);
    ctx.save(); panelClip();
    ctx.fillStyle = '#3b3f4a'; ctx.fillRect(-430, -480, 860, 960); // tunnel dark
    ctx.fillStyle = '#e9e0cc'; ctx.fillRect(-430, -480, 260, 560); // platform side wall (left)
    ctx.fillStyle = '#d6c9ad'; ctx.fillRect(-430, 60, 260, 40); ctx.fillStyle = yel; ctx.fillRect(-200, 60, 30, 16);
    ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-170, -480); ctx.lineTo(-170, 330); ctx.stroke();
    // track bed + trough
    ctx.fillStyle = '#b4a78c'; ctx.fillRect(-170, 300, 600, 200); ctx.fillStyle = '#8b7f68'; ctx.fillRect(-120, 300, 330, 120);
    ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.strokeRect(-120, 300, 330, 120);
    // rails (T profile)
    for (const rx of [-150, 240]) { ctx.fillStyle = steel; ctx.beginPath(); ctx.moveTo(rx - 24, 300); ctx.lineTo(rx + 24, 300); ctx.lineTo(rx + 8, 270); ctx.lineTo(rx + 8, 240); ctx.lineTo(rx + 20, 240); ctx.lineTo(rx + 20, 222); ctx.lineTo(rx - 20, 222); ctx.lineTo(rx - 20, 240); ctx.lineTo(rx - 8, 240); ctx.lineTo(rx - 8, 270); ctx.closePath(); ctx.fill(); ctx.stroke(); }
    // third rail with cover on the right
    ctx.fillStyle = '#6b6f78'; rr(330, 230, 40, 70, 6); ctx.fill(); ctx.stroke(); ctx.fillStyle = yel; rr(300, 190, 110, 50, 12); ctx.fill(); ctx.stroke();
    sparks(355, 245, spark, 14);
    // person lying in the trough, seen from the head (head towards the viewer = towards the train)
    if (lie > .02) { ctx.save(); ctx.translate(45, 390); const s = lie; ctx.scale(s, s); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.fillStyle = '#e0452b'; ctx.beginPath(); ctx.ellipse(0, -14, 120, 40, 0, Math.PI, 0); ctx.fill(); ctx.stroke(); // back/shoulders
      ctx.fillStyle = cream; ctx.beginPath(); ctx.ellipse(0, 0, 50, 40, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#5a3d2b'; ctx.beginPath(); ctx.ellipse(0, -12, 48, 26, 0, Math.PI, 0); ctx.fill(); // top of head
      ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-100, -10); ctx.lineTo(-60, 16); ctx.moveTo(100, -10); ctx.lineTo(60, 16); ctx.stroke(); // arms over the head
      ctx.restore(); }
    // train front, sliding in from the top
    if (tr > .01) { const ty = lerp(-1100, 0, easeOut(tr)), sh = tr > .9 ? Math.sin(t * 50) * 5 : 0; ctx.save(); ctx.translate(sh, ty);
      ctx.fillStyle = '#2b3550'; ctx.fillRect(-170, 150, 600, 70); // underframe
      ctx.fillStyle = blue; ctx.strokeStyle = ink; ctx.lineWidth = 9; rr(-180, -460, 620, 620, 30); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#9fd4ff'; rr(-120, -380, 500, 210, 20); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#ffffff'; for (const hx of [-90, 330]) { glow('#fff6c8', 40); ctx.beginPath(); ctx.arc(hx, 40, 34, 0, 7); ctx.fill(); noGlow(); ctx.stroke(); }
      ctx.fillStyle = '#e9e0cc'; rr(60, -120, 140, 60, 10); ctx.fill(); ctx.stroke();
      for (const rx of [-150, 240]) { ctx.fillStyle = '#4a4e57'; ctx.beginPath(); ctx.ellipse(rx, 205, 28, 22, 0, 0, 7); ctx.fill(); ctx.stroke(); }
      ctx.restore();
      if (tr > .9) { ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 6; for (let k = 0; k < 6; k++) { const y = ((t * 1400 + k * 170) % 1000) - 480; ctx.beginPath(); ctx.moveTo(-420, y); ctx.lineTo(-330, y + 30); ctx.moveTo(420, y); ctx.lineTo(330, y + 30); ctx.stroke(); } } }
    // clearance arrow between the underframe and the person
    if (gap > .02) { ctx.save(); ctx.globalAlpha *= gap; ctx.strokeStyle = '#3aa655'; ctx.fillStyle = '#3aa655'; ctx.lineWidth = 9; const x = 250 - 10; void x;
      ctx.beginPath(); ctx.moveTo(110, 232); ctx.lineTo(110, 340); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(110, 226); ctx.lineTo(92, 254); ctx.lineTo(128, 254); ctx.closePath(); ctx.fill(); ctx.beginPath(); ctx.moveTo(110, 346); ctx.lineTo(92, 318); ctx.lineTo(128, 318); ctx.closePath(); ctx.fill(); ctx.restore(); }
    ctx.restore();
    const ma = e.markAt ?? 99; if (e.mark && lt > ma) mark(e.mx ?? 300, e.my ?? -360, e.mark, lt - ma);
    frame(); ctx.lineCap = 'butt'; return;
  }
  // ---------------- side view
  const px = kf(e.px, 0), py = kf(e.py, 70), pose = kf(e.pose, 'stand'), trx = kf(e.train, -1600), lights = kf(e.lights, 0), brk = kf(e.brk, 0), spark = kf(e.spark, 0), helper = kf(e.helper, 0);
  const PT = e.pt ?? 30, RAIL = 270, BED = 300;
  ctx.save(); panelClip();
  // station wall with tiles + lamps
  ctx.fillStyle = '#efe6d2'; ctx.fillRect(-430, -480, 860, 960);
  ctx.strokeStyle = 'rgba(42,38,34,0.10)'; ctx.lineWidth = 3; for (let y = -440; y < PT; y += 60) { ctx.beginPath(); ctx.moveTo(-430, y); ctx.lineTo(430, y); ctx.stroke(); }
  ctx.fillStyle = '#fff6c8'; for (const lx of [-200, 60, 320]) { glow('#fff1a8', 30); rr(lx - 50, -450, 100, 20, 8); ctx.fill(); noGlow(); }
  // tunnel portal on the left
  ctx.fillStyle = '#2f323b'; ctx.beginPath(); ctx.moveTo(-430, BED + 40); ctx.lineTo(-430, -260); ctx.lineTo(-330, -260); ctx.quadraticCurveTo(-290, -260, -290, -200); ctx.lineTo(-290, BED + 40); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.stroke();
  if (lights > .02) { const fl = .85 + .15 * Math.sin(t * 20); ctx.save(); glow('#fff6c8', 60 * lights); ctx.fillStyle = `rgba(255,246,200,${lights * fl})`; for (const ly of [130, 200]) { ctx.beginPath(); ctx.arc(-330, ly, 16 + 14 * lights, 0, 7); ctx.fill(); } noGlow();
    const g = ctx.createLinearGradient(-330, 0, 200, 0); g.addColorStop(0, `rgba(255,246,200,${.45 * lights})`); g.addColorStop(1, 'rgba(255,246,200,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-330, 110); ctx.lineTo(300, 40); ctx.lineTo(300, 300); ctx.lineTo(-330, 220); ctx.closePath(); ctx.fill(); ctx.restore(); }
  // black-white board on the right wall (where the first car stops)
  if (e.board !== false) { ctx.save(); ctx.translate(360, -330); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, -150); ctx.lineTo(0, -30); ctx.stroke();
    for (let k = 0; k < 6; k++) { ctx.fillStyle = k % 2 ? '#ffffff' : ink; ctx.fillRect(-18, -30 + k * 40, 36, 40); } ctx.strokeRect(-18, -30, 36, 240);
    if (e.boardHl) { const p = .5 + .5 * Math.sin(t * 8); ctx.strokeStyle = `rgba(58,166,85,${.5 + .5 * p})`; ctx.lineWidth = 10; ctx.strokeRect(-34, -46, 68, 272); } ctx.restore(); }
  // platform (back): top surface + front face
  ctx.fillStyle = '#d6c9ad'; ctx.fillRect(-290, PT - 30, 720, 30); ctx.fillStyle = '#a99a78'; ctx.fillRect(-290, PT, 720, RAIL - PT - 10); ctx.strokeStyle = 'rgba(42,38,34,0.18)'; ctx.lineWidth = 4; for (let x = -250; x < 430; x += 90) { ctx.beginPath(); ctx.moveTo(x, PT + 30); ctx.lineTo(x, RAIL - 12); ctx.stroke(); }
  ctx.strokeStyle = ink; ctx.lineWidth = 8; wobbleLine([[-290, PT], [430, PT]], sd2 + 'pt', t, 2); ctx.stroke(); wobbleLine([[-290, PT - 30], [-290, RAIL]], sd2 + 'pe', t, 2); ctx.stroke();
  // niche under the platform edge (overhang shadow)
  ctx.fillStyle = 'rgba(42,38,34,0.25)'; ctx.fillRect(-290, PT, 720, 26);
  // yellow safety line
  const lg = e.line ? .5 + .5 * Math.sin(t * 8) : 0; ctx.fillStyle = yel; for (let k = 0; k < 12; k++) ctx.fillRect(-270 + k * 62, PT - 22, 40, 10); if (lg) { ctx.save(); glow(yel, 30 * lg); ctx.fillRect(-280, PT - 24, 720, 14); noGlow(); ctx.restore(); }
  // helper (staff in a red cap) on the platform
  if (helper > .02) { ctx.save(); ctx.globalAlpha *= clamp(helper * 2); person(e.hx ?? 150, PT, .95, kf(e.hpose, 'help'), { id: 'h', cap: red, flip: e.hflip }); ctx.restore(); }
  // the person: behind the train when on the track? draw before the train (train passes in front at the trough only when lying)
  const P = () => person(px, py, .95, pose, { id: 'me', dizzy: e.dizzy, bag: '#2f6fd6', edge: (PT - py) / .95 });
  if (py < 200) P();
  // track bed: sleepers, trough, rails
  ctx.fillStyle = '#b4a78c'; ctx.fillRect(-430, BED - 10, 860, 200);
  ctx.fillStyle = '#8b7f68'; ctx.fillRect(-430, BED + 2, 860, 26); // trough (between the rails, below rail level)
  ctx.fillStyle = '#6b5b4a'; for (let k = 0; k < 10; k++) { const x = -430 + k * 96; ctx.fillRect(x, BED + 28, 60, 16); }
  if (py >= 200 && pose === 'lie') P();
  ctx.strokeStyle = steel; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(-430, RAIL + 6); ctx.lineTo(430, RAIL + 6); ctx.stroke(); ctx.strokeStyle = ink; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-430, RAIL - 2); ctx.lineTo(430, RAIL - 2); ctx.stroke();
  if (py >= 200 && pose !== 'lie') P();
  // train
  if (trx > -1500) { const L = 1500, top = -170, bot = RAIL - 34; ctx.save(); ctx.translate(trx, 0);
    ctx.fillStyle = blue; ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(-L, top); ctx.lineTo(-40, top); ctx.quadraticCurveTo(0, top, 0, top + 60); ctx.lineTo(0, bot); ctx.lineTo(-L, bot); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#2b3550'; ctx.fillRect(-L, bot - 30, L - 6, 30); ctx.fillStyle = '#ffffff'; ctx.fillRect(-L, top + 160, L - 6, 12);
    ctx.fillStyle = '#9fd4ff'; ctx.strokeStyle = ink; ctx.lineWidth = 6; rr(-120, top + 30, 100, 110, 14); ctx.fill(); ctx.stroke(); // cab window
    for (let k = 0; k < 6; k++) { rr(-260 - k * 190, top + 40, 120, 90, 10); ctx.fill(); ctx.stroke(); }
    // driver
    ctx.fillStyle = cream; ctx.beginPath(); ctx.arc(-70, top + 100, 26, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = ink; const surprised = brk > .2; ctx.beginPath(); ctx.arc(-60, top + 94, surprised ? 6 : 4, 0, 7); ctx.arc(-78, top + 94, surprised ? 6 : 4, 0, 7); ctx.fill();
    ctx.fillStyle = '#fff6c8'; glow('#fff6c8', 40); ctx.beginPath(); ctx.arc(-14, bot - 60, 14, 0, 7); ctx.fill(); noGlow();
    for (let k = 0; k < 8; k++) { const wx = -90 - k * 180; ctx.fillStyle = '#4a4e57'; ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(wx, RAIL - 18, 22, 0, 7); ctx.fill(); ctx.stroke(); if (brk > .05) sparks(wx + 12, RAIL - 2, brk, 8, '#ffe27a', '#ff9a2b'); }
    ctx.restore();
    if (e.wind !== false && brk < .5 && trx > -600 && trx < 600) { ctx.strokeStyle = 'rgba(42,38,34,0.3)'; ctx.lineWidth = 6; for (let k = 0; k < 4; k++) { const y = -120 + k * 80; ctx.beginPath(); ctx.moveTo(trx + 30, y); ctx.lineTo(trx + 140 + k * 10, y); ctx.stroke(); } } }
  // third rail (front, yellow cover) + sparks
  ctx.fillStyle = '#6b6f78'; for (let k = 0; k < 5; k++) ctx.fillRect(-400 + k * 200, 380, 24, 40); ctx.fillStyle = yel; ctx.strokeStyle = ink; ctx.lineWidth = 6; rr(-440, 360, 880, 30, 8); ctx.fill(); ctx.stroke();
  if (spark > .02) { for (const sx of [-140, 60, 210]) sparks(sx, 370, spark, 10); ctx.fillStyle = `rgba(122,216,255,${.15 * spark})`; ctx.fillRect(-430, 330, 860, 90); }
  ctx.restore();
  const ma = e.markAt ?? 99; if (e.mark && lt > ma) mark(e.mx ?? 300, e.my ?? -360, e.mark, lt - ma);
  frame(); ctx.lineCap = 'butt';
};
V.progress = (e, lt) => {
  const w = e.w || 760, p = lerp(e.from || 0, e.to ?? 1, easeOut(lt / (e.dur || 1.5)));
  ctx.fillStyle = alphaCol(T.fg, .12); rr(-w / 2, -22, w, 44, 22); ctx.fill(); ctx.fillStyle = e.color || T.acc; rr(-w / 2, -22, Math.max(44, w * p), 44, 22); ctx.fill();
  font('Mono', 36, 800); ctx.fillStyle = T.fg; ctx.textAlign = 'center'; ctx.fillText(`${Math.round(p * 100)}%`, 0, -50); if (e.label) { font('IDS', 34); ctx.fillText(e.label, 0, 80); }
};

// limb with an elbow/knee bent towards side sgn (+1/-1), lengths l1/l2; returns middle joint
function dJoint(a, b, l1, l2, sgn) { const dx = b[0] - a[0], dy = b[1] - a[1], dd = Math.min(l1 + l2 - .01, Math.hypot(dx, dy)), a0 = Math.atan2(dy, dx), a1 = Math.acos(clamp((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1)) * sgn; return [a[0] + l1 * Math.cos(a0 + a1), a[1] + l1 * Math.sin(a0 + a1)]; }
const lerpP = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
V.sitrise = (e, lt, t) => { // sitting-rising test (Araujo): doodle stick figure, side view facing right, cross-legged on the floor -> stands up.
  // p: 0 sitting .. .5 crouched over crossed feet .. 1 standing (number or [[sec, v]]), hand: true (pushes on the floor: red ring + "-1"), knee: true (rises via a knee),
  // wobble: true (loses balance, "-0,5"), mood (or keyframes), score: number or [[sec, v]] big "N/10" (sx, sy, ssize), arms: "front" (default) | "up" (celebrate)
  const sd2 = hash(e.id || 'sr'), G = 200, p = clamp(kfv(e.p, 1, lt), 0, 1), mood = kfv(e.mood, 'calm', lt);
  const wob = e.wobble ? Math.sin(t * 7) * .09 * Math.sin(clamp(p * Math.PI)) + Math.sin(t * 3.1) * .04 : 0;
  ctx.save(); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.ground !== false) { wobbleLine([[-290, G + 8], [290, G + 8]], sd2 + 'g', t); ctx.stroke(); }
  const P = { // key poses
    sit: { hip: [-50, G - 20], k1: [70, G - 34], f1: [-30, G - 6], k2: [85, G - 20], f2: [-10, G - 4], lean: .08 },
    mid: { hip: [-35, G - 92], k1: [70, G - 70], f1: [5, G], k2: [82, G - 58], f2: [20, G], lean: .95 },
    std: { hip: [5, G - 150], k1: [12, G - 76], f1: [5, G], k2: [20, G - 76], f2: [22, G], lean: .04 } };
  if (e.knee) Object.assign(P.mid, { hip: [-40, G - 120], k1: [45, G - 2], f1: [-70, G - 6], k2: [75, G - 70], f2: [70, G], lean: .55 });
  const A = p < .5 ? P.sit : P.mid, B = p < .5 ? P.mid : P.std, k = easeIO(p < .5 ? p * 2 : (p - .5) * 2);
  const hip = lerpP(A.hip, B.hip, k), lean = lerp(A.lean, B.lean, k) + wob;
  const k1 = lerpP(A.k1, B.k1, k), f1 = lerpP(A.f1, B.f1, k), k2 = lerpP(A.k2, B.k2, k), f2 = lerpP(A.f2, B.f2, k);
  const sho = [hip[0] + Math.sin(lean) * 180, hip[1] - Math.cos(lean) * 180], head = [sho[0] + Math.sin(lean) * 64, sho[1] - Math.cos(lean) * 64];
  ctx.save(); ctx.globalAlpha *= .55; wobbleLine([hip, k2, f2], sd2 + 'l2', t); ctx.stroke(); ctx.restore();
  wobbleLine([hip, k1, f1], sd2 + 'l1', t); ctx.stroke();
  if (p > .45) { wobbleLine([[f1[0], G], [f1[0] + 40, G]], sd2 + 'ft', t); ctx.stroke(); }
  wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
  // arms
  const touch = e.hand && p > .08 && p < .8, hk = e.hand ? clamp(Math.sin(clamp((p - .05) / .8) * Math.PI) * 1.6) : 0;
  let hand;
  if (e.arms === 'up') hand = [sho[0] + 40, sho[1] - 150 + Math.sin(t * 6) * 8];
  else { const fr = [sho[0] + Math.cos(.15 - lean * .3) * 150, sho[1] + Math.sin(.25) * 150 * (p < .3 ? 1.6 : .6)]; hand = lerpP(fr, [hip[0] - 70, G], hk); }
  const elb = dJoint(sho, hand, 78, 76, e.arms === 'up' ? -1 : 1);
  wobbleLine([sho, elb, hand], sd2 + 'ar', t); ctx.stroke();
  dFace(head, mood, t, sd2, 1);
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let q = 0; q < 2; q++) { const f = (t * 1.3 + q * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (q ? 58 : -52), head[1] + f * 120, 9, 14, 0, 0, 7); ctx.fill(); } }
  const minus = (c, s2) => { ctx.save(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(c[0], c[1], 40 + Math.sin(t * 10) * 4, 0, 7); ctx.stroke(); font('Hand', 84); ctx.fillStyle = '#e0452b'; ctx.textAlign = 'center'; ctx.fillText(s2, c[0] - 20, c[1] - 62); ctx.restore(); };
  if (touch && hk > .9) minus([hip[0] - 70, G], '−1');
  if (e.knee && p > .3 && p < .7) minus([k1[0], G], '−1');
  if (e.wobble && p > .3 && p < .95) { ctx.save(); ctx.strokeStyle = alphaCol(T.line, .7); ctx.lineWidth = 6; for (const s2 of [-1, 1]) { ctx.beginPath(); ctx.arc(head[0], head[1], 80 + (t * 60 % 20), s2 > 0 ? -.6 : Math.PI - .6, s2 > 0 ? .6 : Math.PI + .6); ctx.stroke(); } font('Hand', 76); ctx.fillStyle = '#e0452b'; ctx.textAlign = 'center'; ctx.fillText('−0,5', head[0] - 150, head[1] - 40); ctx.restore(); }
  if (e.score !== undefined) { const v = kfv(e.score, 10, lt), s2 = typeof v === 'number' ? (Math.round(v * 2) / 2).toString().replace('.', ',') : String(v);
    const col = typeof v !== 'number' ? T.line : v >= 8 ? '#18b85a' : v >= 5 ? '#f08c1a' : '#e0452b';
    font('Hand', e.ssize || 150); ctx.textAlign = 'right'; ctx.fillStyle = col; ctx.fillText(s2, (e.sx ?? 250), (e.sy ?? -230)); font('Hand', (e.ssize || 150) * .45); ctx.textAlign = 'left'; ctx.fillStyle = T.line; ctx.fillText('/10', (e.sx ?? 250) + 6, (e.sy ?? -230)); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.reach = (e, lt, t) => { // sit-and-reach test, doodle side view facing right: sits with straight legs, feet against a box with a ruler, leans to reach.
  // r: 0 upright .. 1 full reach (number or [[sec, v]]), to: fingertip offset from the toes in px at full reach (-150 short .. +80 beyond), cm: true shows "+5 см" label at reach,
  // mood (or keyframes), pull: true red tension strokes behind the knees, mark: cross|check + markAt
  const sd2 = hash(e.id || 'rc'), G = 150, r = clamp(kfv(e.r, 1, lt), 0, 1), to = e.to ?? 0, mood = kfv(e.mood, 'calm', lt), toe = 150;
  ctx.save(); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.ground !== false) { wobbleLine([[-330, G + 8], [330, G + 8]], sd2 + 'g', t); ctx.stroke(); }
  // box + ruler
  ctx.fillStyle = '#f2c46d'; ctx.beginPath(); ctx.rect(toe, G - 150, 160, 158); ctx.fill(); wobbleLine([[toe, G + 8], [toe, G - 150], [toe + 160, G - 150], [toe + 160, G + 8]], sd2 + 'bx', t); ctx.stroke();
  const RY = G - 156; ctx.fillStyle = '#fffbe9'; ctx.beginPath(); ctx.rect(toe - 160, RY - 26, 320, 26); ctx.fill(); ctx.lineWidth = 5; ctx.strokeRect(toe - 160, RY - 26, 320, 26);
  for (let i = -8; i <= 8; i++) { const x = toe + i * 20; ctx.beginPath(); ctx.moveTo(x, RY); ctx.lineTo(x, RY - (i % 5 === 0 ? 22 : 11)); ctx.stroke(); }
  ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(toe, RY - 40); ctx.lineTo(toe, RY + 4); ctx.stroke(); ctx.strokeStyle = T.line; ctx.lineWidth = 10;
  const hip = [-230, G - 18], foot = [toe - 6, G - 10];
  wobbleLine([hip, [toe - 20, G - 18]], sd2 + 'lg', t); ctx.stroke(); wobbleLine([[toe - 8, G - 2], [toe - 8, G - 58]], sd2 + 'ft', t); ctx.stroke();
  const reach = clamp((to + 160) / 240), aMax = .3 + .62 * reach, a = lerp(.06, aMax, easeIO(r)) + Math.sin(t * 2.2) * .02;
  const sho = [hip[0] + Math.sin(a) * 178, hip[1] - Math.cos(a) * 178], head = [sho[0] + Math.sin(a + .25) * 64, sho[1] - Math.cos(a + .25) * 64];
  wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
  const handT = [toe + to, RY - 34], hand = lerpP([sho[0] + 110, sho[1] + 100], handT, easeIO(r));
  const elb = dJoint(sho, hand, 82, 82, 1); wobbleLine([sho, elb, hand], sd2 + 'ar', t); ctx.stroke();
  dFace(head, mood, t, sd2, 1);
  if (e.pull && r > .6) { ctx.save(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 6; for (let q = 0; q < 3; q++) { const x = -80 + q * 50, w = Math.sin(t * 30 + q) * 4; ctx.beginPath(); ctx.moveTo(x, G + 22 + w); ctx.lineTo(x + 26, G + 34 - w); ctx.stroke(); } ctx.restore(); }
  if (e.cm && r > .92) { const v = Math.round(to / 8), s2 = (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v) + ' см'; font('Hand', 92); ctx.textAlign = 'center'; ctx.fillStyle = v >= 0 ? '#18b85a' : '#e0452b'; ctx.fillText(s2, toe + 60, RY - 150); }
  if (e.mark && lt >= (e.markAt || 0)) (e.mark === 'check' ? dCheck : dCross)([e.mx ?? 250, e.my ?? -200], 40);
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.artery = (e, lt, t) => { // blood vessel, side cut: pulse waves travel left -> right. stiff: 0 soft (pink wall bulges, slow wave) .. 1 stiff (grey thick wall, barely bulges, wave races)
  // (number or [[sec, v]]), w (width 760), label: true shows "МЯГКАЯ"/"ЖЁСТКАЯ", speedo: true small speed readout "м/с"
  const st = clamp(kfv(e.stiff, 0, lt)), w = e.w || 760, R = 70, sd2 = hash(e.id || 'ar');
  const spd = lerp(380, 1150, st), period = 1.0, amp = lerp(34, 6, st);
  const bulge = (x) => { let s2 = 0; for (let q = -1; q < 3; q++) { const cx = -w / 2 - 200 + ((lt / period - Math.floor(lt / period)) + q) * spd * period; const d = (x - cx) / lerp(120, 200, st); s2 += Math.exp(-d * d); } return s2 * amp; };
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // blood
  ctx.fillStyle = '#f7c8c0'; ctx.beginPath(); for (let x = -w / 2; x <= w / 2; x += 10) ctx.lineTo(x, -R - bulge(x)); for (let x = w / 2; x >= -w / 2; x -= 10) ctx.lineTo(x, R + bulge(x)); ctx.closePath(); ctx.fill();
  const r2 = rng(sd2); ctx.fillStyle = '#d93a2b';
  for (let q = 0; q < 16; q++) { const yy = (r2() - .5) * R * 1.4, x = ((r2() * w + lt * lerp(260, 420, st) * (.8 + r2() * .4)) % w) - w / 2; ctx.beginPath(); ctx.ellipse(x, yy + bulge(x) * 0 , 18, 11, r2() * 3, 0, 7); ctx.fill(); }
  // walls
  const wc = st > .5 ? '#8a8f98' : '#e0452b', lw = lerp(14, 26, st);
  ctx.strokeStyle = wc; ctx.lineWidth = lw; for (const sg of [-1, 1]) { ctx.beginPath(); for (let x = -w / 2; x <= w / 2; x += 10) ctx.lineTo(x, sg * (R + lw / 2 + bulge(x))); ctx.stroke(); }
  if (st > .5) { ctx.strokeStyle = alphaCol('#5a5f68', (st - .5) * 1.6); ctx.lineWidth = 4; for (let q = 0; q < 9; q++) { const x = -w / 2 + 50 + q * 80; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.moveTo(x, sg * (R + 4)); ctx.lineTo(x + 18, sg * (R + lw)); ctx.stroke(); } } }
  if (e.label) { font('Hand', 80); ctx.textAlign = 'center'; ctx.fillStyle = wc; ctx.fillText(st > .5 ? 'ЖЁСТКАЯ' : 'МЯГКАЯ', 0, -R - 90); }
  if (e.speedo) { font('Hand', 70); ctx.textAlign = 'center'; ctx.fillStyle = T.line; ctx.fillText('пульс ' + (lerp(6, 14, st)).toFixed(0) + ' м/с', 0, R + 120); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};

V.zipper = (e, lt, t) => { // "zipper" / back scratch test, doodle BACK view (waist up): one hand over the shoulder down the spine, the other up from below.
  // r: 0 hands relaxed .. 1 full reach (number or [[sec, v]]), gap: cm between the middle fingertips at full reach (12 = do not touch, 0 = touch, -4 = overlap; number or keyframes),
  // flip: true mirrors (other side on top), ruler: true vertical ruler + "12 см" label when r > .9, strain: red tension marks at the shoulders, zip: dress zipper on the spine (pull 0 bottom .. 1 top, number or keyframes),
  // shirt (colour), skin, mark: check|cross + markAt (mx, my), wave: hands wiggle trying to reach, towel: true towel between the hands sliding up and down (towelColor)
  const sd2 = hash(e.id || 'zp'), r = clamp(kfv(e.r, 1, lt), 0, 1), gcm = kfv(e.gap, 8, lt), k = easeIO(r), PX = 9;
  ctx.save(); if (e.flip) ctx.scale(-1, 1); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  const shL = [-150, -170], shR = [150, -170], mid = -70;
  // back / shirt
  ctx.fillStyle = e.shirt || '#8fc3f2'; ctx.beginPath(); ctx.moveTo(-60, -230); ctx.quadraticCurveTo(-150, -215, -175, -150); ctx.lineTo(-135, 260); ctx.lineTo(135, 260); ctx.lineTo(175, -150); ctx.quadraticCurveTo(150, -215, 60, -230); ctx.closePath(); ctx.fill();
  wobbleLine([[-60, -230], [-125, -215], [-175, -150], [-155, 50], [-135, 260]], sd2 + 'bl', t); ctx.stroke();
  wobbleLine([[60, -230], [125, -215], [175, -150], [155, 50], [135, 260]], sd2 + 'br', t); ctx.stroke();
  ctx.save(); ctx.strokeStyle = alphaCol(T.line, .35); ctx.lineWidth = 5; wobbleLine([[0, -200], [0, 250]], sd2 + 'sp', t); ctx.stroke(); ctx.restore();
  if (e.zip !== undefined) { const zp = clamp(kfv(e.zip, 0, lt)), zy = lerp(240, -190, zp); ctx.save(); ctx.lineWidth = 4; ctx.strokeStyle = '#7a6a58';
    for (let y = 240; y > zy; y -= 16) { ctx.beginPath(); ctx.moveTo(-8, y); ctx.lineTo(8, y - 8); ctx.stroke(); }
    ctx.strokeStyle = T.line; for (let y = zy; y > -200; y -= 16) { ctx.beginPath(); ctx.moveTo(-14 - (zy - y) * .06, y); ctx.lineTo(-4, y - 6); ctx.moveTo(14 + (zy - y) * .06, y); ctx.lineTo(4, y - 6); ctx.stroke(); }
    ctx.fillStyle = '#c9a227'; ctx.beginPath(); ctx.rect(-14, zy - 6, 28, 34); ctx.fill(); ctx.lineWidth = 5; ctx.strokeRect(-14, zy - 6, 28, 34); ctx.restore(); }
  // head from behind: hair cap
  const hb = Math.floor(t * 8), r3 = rng(sd2 + hb); ctx.beginPath(); ctx.ellipse(r3() * 3, -300, 62, 70, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#3a2f2a'; ctx.beginPath(); ctx.ellipse(0, -318, 60, 52, 0, Math.PI, 0); ctx.lineTo(60, -300); ctx.quadraticCurveTo(0, -270, -60, -300); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.ellipse(-64, -296, 10, 18, 0, 0, 7); ctx.moveTo(74, -296); ctx.ellipse(64, -296, 10, 18, 0, 0, 7); ctx.fillStyle = T.bg0; ctx.fill(); ctx.stroke();
  wobbleLine([[-20, -232], [-20, -205]], sd2 + 'n1', t); ctx.stroke(); wobbleLine([[20, -232], [20, -205]], sd2 + 'n2', t); ctx.stroke();
  // fingertip targets
  const g = gcm * PX, wv = e.wave ? Math.sin(t * 9) * 6 : 0;
  const tipT = lerpP([105, -330], [6, mid - g / 2 + wv], k), tipB = lerpP([-150, 170], [-6, mid + g / 2 - wv], k);
  // top arm: shoulder R -> elbow high -> hand down the spine
  const elbT = lerpP([230, -40], [125, -360], k), elbB = lerpP([-215, 40], [-220, 70], k);
  const tube = (pts, id) => { ctx.save(); ctx.lineWidth = 40; wobbleLine(pts, sd2 + id, t); ctx.stroke(); ctx.strokeStyle = e.skin || '#f6d2b0'; ctx.lineWidth = 24; wobbleLine(pts, sd2 + id, t); ctx.stroke(); ctx.restore(); };
  if (e.towel) { const ty = Math.sin(t * 2.4) * 40; ctx.save(); ctx.lineWidth = 46; wobbleLine([[tipT[0], tipT[1] - 40 + ty], [tipB[0], tipB[1] + 40 + ty]], sd2 + 'tw', t); ctx.stroke(); ctx.strokeStyle = e.towelColor || '#ffffff'; ctx.lineWidth = 32; wobbleLine([[tipT[0], tipT[1] - 40 + ty], [tipB[0], tipB[1] + 40 + ty]], sd2 + 'tw', t); ctx.stroke();
    ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 5; for (const f of [.2, .8]) { const y = lerp(tipT[1] - 40, tipB[1] + 40, f) + ty, x = lerp(tipT[0], tipB[0], f); ctx.beginPath(); ctx.moveTo(x - 15, y); ctx.lineTo(x + 15, y); ctx.stroke(); } ctx.restore(); }
  tube([shL, elbB, tipB], 'ab'); tube([shR, elbT, tipT], 'at');
  ctx.fillStyle = e.skin || '#f6d2b0'; for (const p of [tipT, tipB]) { ctx.beginPath(); ctx.arc(p[0], p[1], 19, 0, 7); ctx.fill(); ctx.lineWidth = 7; ctx.stroke(); } ctx.lineWidth = 10;
  if (e.strain && r > .5) { ctx.save(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 6; for (const s of [shL, shR]) for (let q = 0; q < 3; q++) { const a = -2.2 + q * .5 + (s[0] > 0 ? 1.3 : 0), w = Math.sin(t * 30 + q) * 4; ctx.beginPath(); ctx.moveTo(s[0] + Math.cos(a) * 50, s[1] + Math.sin(a) * 50 + w); ctx.lineTo(s[0] + Math.cos(a) * 80, s[1] + Math.sin(a) * 80 - w); ctx.stroke(); } ctx.restore(); }
  if (e.ruler && r > .9) {
    const a = Math.min(tipT[1], tipB[1]), b = Math.max(tipT[1], tipB[1]), ok = gcm <= 0.5, col = ok ? '#18b85a' : '#e0452b', x = 70;
    ctx.save(); ctx.lineWidth = 6; ctx.strokeStyle = col; if (b - a > 8) { ctx.beginPath(); ctx.moveTo(x, a); ctx.lineTo(x, b); ctx.moveTo(x - 16, a); ctx.lineTo(x + 16, a); ctx.moveTo(x - 16, b); ctx.lineTo(x + 16, b); ctx.stroke(); }
    if (e.flip) ctx.scale(-1, 1); font('Hand', 96); ctx.textAlign = 'center'; ctx.fillStyle = col; const v = Math.round(Math.abs(gcm));
    const s2 = Math.abs(gcm) <= 0.5 ? 'касаются!' : (gcm > 0 ? v + ' см' : 'заходят на ' + v + ' см'); ctx.fillText(s2, (e.flip ? -1 : 1) * (e.lx ?? 0), e.ly ?? -450); ctx.restore(); }
  if (e.mark && lt >= (e.markAt || 0)) { ctx.save(); if (e.flip) ctx.scale(-1, 1); (e.mark === 'check' ? dCheck : dCross)([e.mx ?? 230, e.my ?? -330], 44); ctx.restore(); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.chair = (e, lt, t) => { // 30-second chair stand test, doodle side view facing right: arms crossed on the chest, stands up and sits down.
  // speed (reps/s; 0 = hold p), p: 0 sitting .. 1 standing (number or [[sec, v]], used when speed is 0), reps: true "×N" counter (n0, rx, ry, rsize),
  // timer: true big seconds "0:12" (t0, limit 30, tx, ty, tsize; red in the last 5 s), mood (or keyframes), sweat, fire (thighs burn), shake,
  // half: true (cheats: rises only halfway, red cross + "?"), chairColor
  const sd2 = hash(e.id || 'ch'), G = 200, sp = e.speed ?? 0, mood = kfv(e.mood, 'calm', lt);
  const half = !!e.half, top = half ? .45 : 1;
  const p = sp > 0 ? top * (1 - Math.cos(lt * sp * 2 * Math.PI)) / 2 : clamp(kfv(e.p, 0, lt), 0, 1);
  const sh = e.shake ? Math.sin(t * 55) * 4 : 0;
  ctx.save(); ctx.translate(sh, 0); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  if (e.ground !== false) { wobbleLine([[-300, G + 8], [300, G + 8]], sd2 + 'g', t); ctx.stroke(); }
  // chair (seat top at G-112), seen from the side, back on the left
  const SY = G - 112, cx0 = -190, cx1 = -20;
  ctx.fillStyle = e.chairColor || '#f2c46d'; ctx.beginPath(); ctx.rect(cx0, SY, cx1 - cx0, 22); ctx.fill();
  ctx.beginPath(); ctx.rect(cx0 - 6, SY - 210, 24, 210); ctx.fill();
  wobbleLine([[cx0, SY], [cx1, SY], [cx1, SY + 22], [cx0, SY + 22], [cx0, SY]], sd2 + 'seat', t); ctx.stroke();
  wobbleLine([[cx0 - 6, SY + 22], [cx0 - 6, SY - 210], [cx0 + 18, SY - 210], [cx0 + 18, SY]], sd2 + 'back', t); ctx.stroke();
  wobbleLine([[cx0 + 4, SY + 22], [cx0 + 4, G + 8]], sd2 + 'l1', t); ctx.stroke(); wobbleLine([[cx1 - 4, SY + 22], [cx1 - 4, G + 8]], sd2 + 'l2', t); ctx.stroke();
  // body
  const k = easeIO(p), foot = [70, G], hip = lerpP([-70, SY - 14], [55, G - 196], k);
  const lean = .08 + .75 * Math.sin(Math.min(1, p / Math.max(top, .01)) * Math.PI) * (1 - .2 * k) + (half && p > .3 ? .35 : 0);
  const knee = dJoint(hip, foot, 102, 100, -1);
  const sho = [hip[0] + Math.sin(lean) * 175, hip[1] - Math.cos(lean) * 175], head = [sho[0] + Math.sin(lean) * 64, sho[1] - Math.cos(lean) * 64];
  ctx.save(); ctx.globalAlpha *= .55; wobbleLine([hip, [knee[0] - 14, knee[1] + 6], [foot[0] - 16, G]], sd2 + 'lb', t); ctx.stroke(); ctx.restore();
  wobbleLine([hip, knee, foot], sd2 + 'lf', t); ctx.stroke(); wobbleLine([[foot[0], G], [foot[0] + 42, G]], sd2 + 'ft', t); ctx.stroke();
  wobbleLine([hip, sho], sd2 + 'tr', t); ctx.stroke();
  // arms crossed on the chest
  const fw = [Math.cos(lean), Math.sin(lean)], ch = lerpP(hip, sho, .62);
  const el = [ch[0] + fw[0] * 62, ch[1] + fw[1] * 62], h1 = lerpP(sho, hip, .1), h1b = [h1[0] + fw[0] * 18, h1[1] + fw[1] * 18];
  wobbleLine([sho, el, h1b], sd2 + 'a1', t); ctx.stroke();
  const el2 = [ch[0] + fw[0] * 52 + 6, ch[1] + fw[1] * 52 + 26]; wobbleLine([[sho[0] + 4, sho[1] + 10], el2, [sho[0] + fw[0] * 22, sho[1] + fw[1] * 22 + 4]], sd2 + 'a2', t); ctx.stroke();
  dFace(head, mood, t, sd2, 1);
  if (e.fire) { for (let q = 0; q < 3; q++) { const fl = (t * 3 + q / 3) % 1, b = lerpP(hip, knee, .3 + q * .25); ctx.strokeStyle = alphaCol(q % 2 ? '#ffb21a' : '#e0452b', 1 - fl); ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(b[0], b[1] - 10 - fl * 90); ctx.quadraticCurveTo(b[0] + 16, b[1] - 40 - fl * 90, b[0], b[1] - 70 - fl * 90); ctx.stroke(); } ctx.strokeStyle = T.line; }
  if (e.sweat) { ctx.fillStyle = '#2f6fd6'; for (let q = 0; q < 2; q++) { const f = (t * 1.3 + q * .5) % 1; ctx.beginPath(); ctx.ellipse(head[0] + (q ? 60 : -54), head[1] + f * 110, 9, 14, 0, 0, 7); ctx.fill(); } }
  if (half && p > .3) { dCross([head[0] + 120, head[1] - 40], 34); font('Hand', 120); ctx.fillStyle = '#e0452b'; ctx.textAlign = 'center'; ctx.fillText('?', head[0] - 110, head[1] - 20); }
  if (e.reps) { const n = (e.n0 || 0) + (sp > 0 ? Math.floor(lt * sp + .5) : 0); font('Hand', e.rsize || 130); ctx.textAlign = 'left'; ctx.fillStyle = T.line; ctx.fillText('×' + n, e.rx ?? 120, e.ry ?? -250); }
  if (e.timer) { const lim = e.limit ?? 30, s2 = Math.min(lim, (e.t0 || 0) + lt), sec = Math.floor(s2), red = s2 >= lim - 5;
    font('Hand', e.tsize || 150); ctx.textAlign = 'center'; ctx.fillStyle = red ? '#e0452b' : T.line; ctx.fillText('0:' + String(sec).padStart(2, '0'), e.tx ?? -110, e.ty ?? -330); }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
V.pulse = (e, lt, t) => { // find your pulse (neon line art). mode: "wrist" (forearm palm up, two fingers press under the thumb) | "neck" (head profile, two fingers under the jaw).
  // bpm (72), fingers: false, ring: true countdown ring above (len 10 s, ringAt sec from appearance, rx, ry, rr radius), done: shows "СТОП" when the ring ends
  const c = e.color || T.acc, hot = e.hot || '#ff2b55', bpm = e.bpm || 72, ph = (t * bpm / 60) % 1, beat = Math.pow(Math.max(0, 1 - ph * 4), 2);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = c; ctx.lineWidth = 9; glow(alphaCol(c, .9), 28);
  let spot;
  if ((e.mode || 'wrist') === 'wrist') {
    ctx.beginPath(); ctx.moveTo(-480, -70); ctx.lineTo(40, -60); ctx.quadraticCurveTo(110, -70, 150, -95); ctx.lineTo(250, -160); ctx.quadraticCurveTo(285, -180, 290, -145); ctx.lineTo(200, -55); // thumb
    ctx.lineTo(330, -50); ctx.quadraticCurveTo(360, -20, 330, 0); ctx.lineTo(210, 5); ctx.lineTo(340, 15); ctx.quadraticCurveTo(365, 40, 335, 58); ctx.lineTo(205, 58); ctx.lineTo(320, 72); ctx.quadraticCurveTo(340, 98, 310, 108); ctx.lineTo(160, 104); ctx.quadraticCurveTo(80, 100, 40, 90); ctx.lineTo(-480, 95); ctx.stroke();
    ctx.lineWidth = 4; ctx.globalAlpha *= .5; ctx.beginPath(); ctx.moveTo(-10, -55); ctx.quadraticCurveTo(-4, 15, -10, 85); ctx.stroke(); ctx.globalAlpha /= .5; // wrist crease
    spot = [-40, -32];
  } else {
    ctx.beginPath(); ctx.arc(-40, -230, 150, Math.PI * .95, Math.PI * 2.2); ctx.stroke(); // skull
    ctx.beginPath(); ctx.moveTo(95, -170); ctx.lineTo(140, -95); ctx.lineTo(110, -80); ctx.quadraticCurveTo(125, -30, 80, -20); ctx.quadraticCurveTo(40, -20, 30, -60); ctx.stroke(); // nose, lips, chin
    ctx.beginPath(); ctx.moveTo(30, -60); ctx.quadraticCurveTo(-20, -40, -70, -100); ctx.stroke(); // jaw
    ctx.beginPath(); ctx.moveTo(0, -40); ctx.quadraticCurveTo(20, 120, 60, 260); ctx.moveTo(-190, -170); ctx.quadraticCurveTo(-170, 80, -200, 260); ctx.stroke(); // neck
    ctx.beginPath(); ctx.arc(60, -200, 10, 0, 7); ctx.fillStyle = c; ctx.fill(); // eye
    spot = [-15, 20];
  }
  noGlow();
  // pulse spot: ripples on each beat
  for (let q = 0; q < 2; q++) { const f = (ph + q * .5) % 1; ctx.strokeStyle = alphaCol(hot, (1 - f) * .9); ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(spot[0], spot[1], 20 + f * 120, 0, 7); ctx.stroke(); }
  glow(alphaCol(hot, .95), 40 + beat * 50); ctx.fillStyle = hot; ctx.beginPath(); ctx.arc(spot[0], spot[1], 22 + beat * 14, 0, 7); ctx.fill(); noGlow();
  if (e.fingers !== false) { // two fingertips pressing on the spot, from the upper right
    const press = 6 * beat; ctx.save(); ctx.translate(spot[0] + 20, spot[1] - 26 - press); ctx.rotate(-.75);
    ctx.strokeStyle = e.fcolor || T.acc2; ctx.lineWidth = 8; glow(alphaCol(e.fcolor || T.acc2, .9), 24);
    for (const dy of [0, 64]) { ctx.beginPath(); ctx.roundRect(0, dy - 26, 330, 52, 26); ctx.stroke(); ctx.beginPath(); ctx.moveTo(22, dy - 14); ctx.quadraticCurveTo(10, dy, 22, dy + 14); ctx.stroke(); }
    noGlow(); ctx.restore();
  }
  if (e.ring) { const at = e.ringAt || 0, len = e.len || 10, el = lt - at, R = e.rr || 150, rx = e.rx ?? 0, ry = e.ry ?? -470;
    if (el > -0.01) { const left = Math.max(0, len - el), fr = left / len, done = left <= 0;
      ctx.strokeStyle = alphaCol(c, .18); ctx.lineWidth = 22; ctx.beginPath(); ctx.arc(rx, ry, R, 0, 7); ctx.stroke();
      ctx.strokeStyle = done ? hot : c; glow(alphaCol(done ? hot : c, .9), 30); ctx.beginPath(); ctx.arc(rx, ry, R, -Math.PI / 2, -Math.PI / 2 + fr * Math.PI * 2); ctx.stroke(); noGlow();
      font('Unb', done ? 76 : 140, 800); ctx.textAlign = 'center'; ctx.fillStyle = done ? hot : '#ffffff'; ctx.fillText(done ? 'СТОП' : String(Math.ceil(left - 1e-6)), rx, ry + (done ? 28 : 50)); } }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
// ---------------------------------------------------------------- sets (scene backdrops with depth)
V.breath = (e, lt, t) => { // breath-hold test, doodle FRONT view (head + chest). All fields number or [[sec, v]] from the element start.
  // hold 0..1 (cheeks puff, chest inflates), red 0..1 (face turns red), mood calm|strain|shock|happy|shut (eyes), pinch: true (fingers pinch the nose),
  // lungs: true (two lungs in the chest, fill with hold), co2: true (grey "CO₂" bubbles rise inside the lungs, more with red), jerk: true (diaphragm twitches: body jumps every 1.4 s + red marks at the belly),
  // exhale: sec from start (mouth opens, "ФУХ" cloud, cheeks deflate), timer: true global stopwatch M:SS (tFrom = scene index where it starts at 0:00, tTo = scene index where it freezes + tStop sec; tx, ty, tsize; red after tRed sec)
  const sd2 = hash(e.id || 'br'), hold = clamp(kfv(e.hold, 1, lt), 0, 1), red = clamp(kfv(e.red, 0, lt), 0, 1), mood = kfv(e.mood, 'calm', lt);
  const ex = e.exhale !== undefined && lt >= e.exhale ? clamp((lt - e.exhale) / .5) : 0, h = hold * (1 - ex);
  const jt = e.jerk ? (t * .72) % 1 : 1, jk = e.jerk && jt < .12 ? Math.sin(jt / .12 * Math.PI) : 0;
  if (!e.timerOnly) {
  ctx.save(); ctx.translate(0, -jk * 18); ctx.strokeStyle = T.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 10;
  // torso (shirt), chest grows with hold
  const cw = 170 + h * 22;
  ctx.fillStyle = e.shirt || '#8fc3f2'; ctx.beginPath(); ctx.moveTo(-55, -70); ctx.quadraticCurveTo(-cw, -55, -cw - 20, 40); ctx.lineTo(-cw + 5, 330); ctx.lineTo(cw - 5, 330); ctx.lineTo(cw + 20, 40); ctx.quadraticCurveTo(cw, -55, 55, -70); ctx.closePath(); ctx.fill();
  wobbleLine([[-55, -70], [-cw + 30, -55], [-cw - 20, 40], [-cw + 5, 330]], sd2 + 'tl', t); ctx.stroke();
  wobbleLine([[55, -70], [cw - 30, -55], [cw + 20, 40], [cw - 5, 330]], sd2 + 'tr', t); ctx.stroke();
  if (e.lungs) { const ls = .8 + h * .3; for (const sg of [-1, 1]) { ctx.save(); ctx.translate(sg * 68, 110); ctx.scale(sg * ls, ls);
      ctx.beginPath(); ctx.moveTo(-12, -110); ctx.quadraticCurveTo(-95, -80, -88, 40); ctx.quadraticCurveTo(-80, 110, -10, 95); ctx.quadraticCurveTo(10, 0, -12, -110); ctx.closePath();
      ctx.fillStyle = lerpCol('#f59aa8', '#b9a7b0', red * .8); ctx.fill(); ctx.lineWidth = 8; ctx.stroke(); ctx.restore(); }
    ctx.lineWidth = 8; wobbleLine([[0, -60], [0, 0]], sd2 + 'tc', t); ctx.stroke(); wobbleLine([[0, 0], [-30, 30]], sd2 + 'b1', t); ctx.stroke(); wobbleLine([[0, 0], [30, 30]], sd2 + 'b2', t); ctx.stroke(); ctx.lineWidth = 10;
    if (e.co2) { const n = Math.round(3 + red * 7); for (let q = 0; q < n; q++) { const r0 = rng(sd2 + 'c' + q), sg = q % 2 ? 1 : -1, f = (t * (.25 + r0() * .2) + r0()) % 1;
        const x = sg * (40 + r0() * 70), y = 190 - f * 200; ctx.globalAlpha = Math.min(1, (1 - f) * 2.5); ctx.fillStyle = '#7d7a86'; ctx.beginPath(); ctx.arc(x, y, 20, 0, 7); ctx.fill();
        font('Hand', 20); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText('CO₂', x, y + 7); ctx.globalAlpha = 1; } } }
  if (e.jerk && jk > .05) { ctx.save(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 7; for (const sg of [-1, 1]) for (let q = 0; q < 3; q++) { const y = 230 + q * 26; ctx.beginPath(); ctx.moveTo(sg * (cw + 30), y); ctx.lineTo(sg * (cw + 75), y - 12); ctx.stroke(); } ctx.restore(); }
  // neck + head
  ctx.fillStyle = e.skin || '#f6d2b0'; ctx.beginPath(); ctx.rect(-30, -110, 60, 50); ctx.fill(); wobbleLine([[-30, -110], [-30, -62]], sd2 + 'n1', t); ctx.stroke(); wobbleLine([[30, -110], [30, -62]], sd2 + 'n2', t); ctx.stroke();
  const hx = 0, hy = -230, b = Math.floor(t * 8), r2 = rng(sd2 + b), hw = 112 + h * 16;
  ctx.beginPath(); ctx.ellipse(hx + r2() * 3, hy, hw, 125, 0, 0, 7); ctx.fillStyle = lerpCol(e.skin || '#f6d2b0', '#ef6b5a', red * .85); ctx.fill(); ctx.stroke();
  ctx.fillStyle = e.hair || '#3a2f2a'; ctx.beginPath(); ctx.ellipse(hx, hy - 70, 112, 62, 0, Math.PI, 0); ctx.quadraticCurveTo(40, hy - 95, -112, hy - 70); ctx.fill();
  // cheeks
  if (h > .15) { ctx.save(); ctx.fillStyle = alphaCol('#e0452b', .25 + red * .4); for (const sg of [-1, 1]) { ctx.beginPath(); ctx.ellipse(hx + sg * (62 + h * 14), hy + 40, 30 + h * 16, 24 + h * 12, 0, 0, 7); ctx.fill(); } ctx.restore();
    ctx.lineWidth = 6; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + sg * (66 + h * 16), hy + 40, 36 + h * 14, sg > 0 ? -1 : Math.PI - .2, sg > 0 ? .2 : Math.PI + 1); ctx.stroke(); } ctx.lineWidth = 10; }
  // eyes
  const ey = hy - 18; ctx.fillStyle = T.line;
  if (mood === 'shut' || mood === 'strain') { ctx.lineWidth = 7; for (const sg of [-1, 1]) { ctx.beginPath(); if (mood === 'shut') { ctx.moveTo(hx + sg * 25, ey); ctx.lineTo(hx + sg * 55, ey); } else { ctx.moveTo(hx + sg * 22, ey - 10); ctx.lineTo(hx + sg * 52, ey); ctx.lineTo(hx + sg * 22, ey + 10); } ctx.stroke(); } ctx.lineWidth = 10; }
  else if (mood === 'shock') { for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + sg * 40, ey, 20, 0, 7); ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = 6; ctx.stroke(); ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(hx + sg * 40, ey, 9, 0, 7); ctx.fill(); } ctx.lineWidth = 10; }
  else { for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + sg * 38, ey, 9, 0, 7); ctx.fill(); } if (mood === 'happy') { ctx.lineWidth = 6; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(hx + sg * 38, ey - 2, 16, Math.PI + .4, -.4); ctx.stroke(); } ctx.lineWidth = 10; } }
  if (red > .5) { ctx.save(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(hx - 70, hy - 75); ctx.lineTo(hx - 50, hy - 60); ctx.lineTo(hx - 70, hy - 50); ctx.stroke(); ctx.restore(); }
  // mouth
  ctx.beginPath(); const my = hy + 62;
  if (ex > 0) { ctx.ellipse(hx, my, 20, 26 * ex + 4, 0, 0, 7); ctx.fillStyle = '#6b1d1d'; ctx.fill(); ctx.stroke(); }
  else if (mood === 'happy') { ctx.arc(hx, my - 10, 22, .2, Math.PI - .2); ctx.stroke(); }
  else { ctx.ellipse(hx, my, 10 - h * 3, 7, 0, 0, 7); ctx.stroke(); }
  if (e.pinch) { ctx.save(); ctx.fillStyle = e.skin || '#f6d2b0'; const px = hx + 4, py = hy + 22;
    ctx.lineWidth = 34; ctx.strokeStyle = T.line; wobbleLine([[cw - 10, 20], [120, -30], [px + 22, py + 8]], sd2 + 'ar', t); ctx.stroke(); ctx.lineWidth = 20; ctx.strokeStyle = e.skin || '#f6d2b0'; wobbleLine([[cw - 10, 20], [120, -30], [px + 22, py + 8]], sd2 + 'ar', t); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(px + 14, py, 26, 20, -.4, 0, 7); ctx.fill(); ctx.strokeStyle = T.line; ctx.lineWidth = 7; ctx.stroke(); ctx.restore(); }
  if (ex > 0) { const f = clamp((lt - e.exhale) / 1.4); ctx.save(); ctx.globalAlpha *= 1 - Math.max(0, f - .6) / .4; ctx.fillStyle = '#ffffff'; ctx.lineWidth = 7;
    const cx = hx + 175 + f * 60, cy = my - 10 - f * 40, R = 46 + f * 30; ctx.beginPath(); for (let q = 0; q < 5; q++) ctx.arc(cx + Math.cos(q * 1.26) * R * .6, cy + Math.sin(q * 1.26) * R * .45, R * .5, 0, 7); ctx.fill();
    font('Hand', 64); ctx.fillStyle = T.line; ctx.textAlign = 'center'; ctx.fillText('ФУХ!', cx, cy + 20); ctx.restore(); }
  ctx.restore(); }
  if (e.timer) { const s0 = e.tFrom !== undefined && SC[e.tFrom] ? SC[e.tFrom].t0 : t - lt, s1 = e.tTo !== undefined && SC[e.tTo] ? SC[e.tTo].t0 + (e.tStop || 0) : 1e9;
    const sec = Math.max(0, Math.min(t, s1) - s0), m = Math.floor(sec / 60), ss = Math.floor(sec % 60), on = t >= s0;
    font('Hand', e.tsize || 170); ctx.textAlign = 'center'; ctx.fillStyle = sec >= (e.tRed ?? 1e9) ? '#e0452b' : T.line;
    ctx.fillText(on ? m + ':' + String(ss).padStart(2, '0') : '0:00', e.tx ?? 0, e.ty ?? -440);
    if (on && t < s1) { ctx.save(); ctx.fillStyle = '#e0452b'; ctx.globalAlpha = .5 + .5 * Math.sin(t * 6); ctx.beginPath(); ctx.arc((e.tx ?? 0) - (e.tsize || 170) * 1.25, (e.ty ?? -440) - (e.tsize || 170) * .32, 16, 0, 7); ctx.fill(); ctx.restore(); } }
};
V.balance = (e, lt, t) => { // doodle balance test: stands on one leg (reuses jumprope oneleg). amp (sway, number or [[sec, v]]), eyes: open|shut (or [[sec, v]]), mood, sweat, fall + fallAt,
  // wall: true (wall on the left to lean on), sensors: true three balance sensors around the figure: eye (ГЛАЗА), ear (УХО, inner ear with fluid), foot (СТОПЫ, pressure dots);
  // off: ["eye"] (or [[sec, [...]]]) sensor greyed with red cross, hi: "ear" (or [[sec, name]]) sensor glows; ghost: true faint copies of the sway (how far the body drifts)
  const amp = kfv(e.amp, 1, lt), eyes = kfv(e.eyes, 'open', lt), G = 260, sd2 = hash(e.id || 'bal');
  if (e.wall) { ctx.save(); ctx.strokeStyle = T.line; ctx.lineWidth = 10; ctx.lineCap = 'round'; wobbleLine([[-290, -360], [-290, G + 8]], sd2 + 'w', t); ctx.stroke(); ctx.lineWidth = 5; ctx.strokeStyle = alphaCol(T.line, .45);
    for (let r = 0; r < 9; r++) { const y = -340 + r * 66; ctx.beginPath(); ctx.moveTo(-290, y); ctx.lineTo(-360, y); ctx.stroke(); const x = -290 - (r % 2 ? 22 : 50); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 66); ctx.stroke(); } ctx.restore(); }
  if (e.ghost) { ctx.save(); for (let k = 1; k <= 2; k++) { ctx.globalAlpha *= .22; const tt = t - k * .35; V.jumprope({ ...e, id: e.id, mode: 'oneleg', amp, eyes, timer: false, ground: false, sweat: false }, lt, tt); } ctx.restore(); }
  V.jumprope({ ...e, mode: 'oneleg', amp, eyes, timer: false }, lt, t);
  if (!e.sensors) return;
  const off = kfv(e.off, [], lt) || [], hi = kfv(e.hi, '', lt);
  const S = [{ k: 'eye', p: [-250, -330], to: [-14, -130], l: 'ГЛАЗА' }, { k: 'ear', p: [250, -330], to: [44, -122], l: 'УХО' }, { k: 'foot', p: [255, 120], to: [-30, 252], l: 'СТОПЫ' }];
  ctx.save(); ctx.lineCap = 'round';
  for (const s of S) {
    const isOff = off.includes(s.k), isHi = hi === s.k, pop = clamp((lt - (S.indexOf(s) * .25)) / .3); if (pop <= 0) continue;
    ctx.setLineDash([10, 14]); ctx.strokeStyle = alphaCol(T.line, isOff ? .25 : .6); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(s.p[0] + (s.to[0] - s.p[0]) * .3, s.p[1] + (s.to[1] - s.p[1]) * .3); ctx.lineTo(s.to[0], s.to[1]); ctx.stroke(); ctx.setLineDash([]);
    ctx.save(); ctx.translate(s.p[0], s.p[1]); const sc = easeOut(pop) * (isHi ? 1.12 + .05 * Math.sin(t * 7) : 1); ctx.scale(sc, sc);
    if (isHi) { ctx.fillStyle = alphaCol('#ffb21a', .35 + .2 * Math.sin(t * 7)); ctx.beginPath(); ctx.arc(0, 0, 98, 0, 7); ctx.fill(); }
    ctx.fillStyle = '#ffffff'; ctx.strokeStyle = T.line; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(0, 0, 76, 0, 7); ctx.fill(); ctx.stroke();
    ctx.lineWidth = 7;
    if (s.k === 'eye') { ctx.beginPath(); ctx.moveTo(-48, 0); ctx.quadraticCurveTo(0, -42, 48, 0); ctx.quadraticCurveTo(0, 42, -48, 0); ctx.closePath(); ctx.fillStyle = '#fff'; ctx.fill(); ctx.stroke();
      if (isOff) { ctx.beginPath(); ctx.moveTo(-48, 0); ctx.quadraticCurveTo(0, 30, 48, 0); ctx.stroke(); }
      else { const lx = Math.sin(t * 1.7) * 8; ctx.fillStyle = '#2f6fd6'; ctx.beginPath(); ctx.arc(lx, 0, 18, 0, 7); ctx.fill(); ctx.fillStyle = T.line; ctx.beginPath(); ctx.arc(lx, 0, 8, 0, 7); ctx.fill(); } }
    else if (s.k === 'ear') { ctx.beginPath(); ctx.arc(4, -6, 38, Math.PI * .85, Math.PI * 2.35); ctx.quadraticCurveTo(30, 40, 6, 46); ctx.stroke(); ctx.beginPath(); ctx.arc(6, -6, 18, Math.PI, Math.PI * 2.2); ctx.stroke();
      const lvl = Math.sin(t * 2.6) * 8 * amp; ctx.fillStyle = alphaCol('#2f6fd6', .8); ctx.beginPath(); ctx.ellipse(-8, 22 + lvl * .3, 12, 7, lvl * .04, 0, 7); ctx.fill(); }
    else { ctx.save(); ctx.rotate(-.25); ctx.beginPath(); ctx.ellipse(0, 10, 26, 48, 0, 0, 7); ctx.fillStyle = '#f6d2b0'; ctx.fill(); ctx.stroke(); for (let q = 0; q < 5; q++) { ctx.beginPath(); ctx.arc(-20 + q * 10, -46 + Math.abs(q - 1) * 3, 6 - Math.abs(q - 1) * .6, 0, 7); ctx.fill(); ctx.stroke(); }
      if (!isOff) for (let q = 0; q < 4; q++) { const a = .4 + .6 * Math.abs(Math.sin(t * 4 + q * 1.3)); ctx.fillStyle = alphaCol('#e0452b', a); ctx.beginPath(); ctx.arc(q % 2 ? 9 : -9, -12 + q * 16, 7, 0, 7); ctx.fill(); } ctx.restore(); }
    if (isOff) { ctx.fillStyle = alphaCol('#7d7a86', .45); ctx.beginPath(); ctx.arc(0, 0, 72, 0, 7); ctx.fill(); dCross([0, 0], 42); }
    font('Hand', 44); ctx.textAlign = 'center'; ctx.fillStyle = isOff ? alphaCol(T.line, .45) : isHi ? '#e0452b' : T.line; ctx.fillText(s.l, 0, 128);
    ctx.restore();
  }
  ctx.restore();
};
// ---------------------------------------------------------------- knuckles + pen (10.12.2026)
function markBadge(e, lt, dx = 300, dy = -220) { // shared green check / red cross badge: e.mark + e.markAt
  if (!e.mark || lt < (e.markAt || 0)) return; const c = spring(lt - (e.markAt || 0)); ctx.save(); ctx.translate(e.mx ?? dx, e.my ?? dy); ctx.scale(c, c);
  ctx.fillStyle = e.mark === 'check' ? '#18b85a' : '#e0452b'; ctx.beginPath(); ctx.arc(0, 0, 66, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.beginPath();
  if (e.mark === 'check') { ctx.moveTo(-28, 2); ctx.lineTo(-6, 24); ctx.lineTo(32, -20); } else { ctx.moveTo(-24, -24); ctx.lineTo(24, 24); ctx.moveTo(24, -24); ctx.lineTo(-24, 24); } ctx.stroke(); ctx.restore();
}
function crackState(list, lt) { // list: [sec, ...] or [[sec, finger, 'fail'], ...] -> {b: bend per finger, burst: [{k, f, fail}]}
  const b = [0, 0, 0, 0], bursts = [];
  for (const it of list || []) {
    const [c, f, kind] = Array.isArray(it) ? it : [it, 2, '']; const d = lt - c; if (d < -.2) continue;
    const v = d < 0 ? easeOut((d + .2) / .2) : d < .12 ? 1 : 1 - easeOut((d - .12) / .3);
    b[f ?? 2] = Math.max(b[f ?? 2], kind === 'fail' ? v * .7 : v);
    if (d >= 0 && d < .9) bursts.push({ k: d, f: f ?? 2, fail: kind === 'fail' });
  }
  return { b, bursts };
}
const HAND_F = [[-112, 230], [-38, 272], [38, 256], [112, 204]]; // finger base x, length (back of the right hand, fingers up, thumb on the left)
function doodleHand(o) { // o: {b: [4 bend 0..1], col, ink, xray, seed, t, swell}
  const ink = o.ink || T.line, col = o.col || '#ffd9b8', X = o.xray || 0, t = o.t || 0;
  const fill = X > 0 ? `rgb(${lerp(255, 29, X) | 0},${lerp(217, 43, X) | 0},${lerp(184, 74, X) | 0})` : col;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.fillStyle = fill;
  // thumb
  ctx.save(); ctx.translate(-138, 150); ctx.rotate(2.45); rr(-34, -10, 68, 190, 34); ctx.fill(); ctx.stroke(); ctx.restore();
  // fingers
  HAND_F.forEach(([x, L], i) => {
    const b = (o.b || [])[i] || 0, len = L * (1 - .42 * b), sw = (o.swell || 0) * 10;
    ctx.save(); ctx.translate(x, 10); ctx.rotate((i - 1.5) * .05);
    rr(-31 - sw, -len, 62 + 2 * sw, len + 40, 31 + sw); ctx.fill(); ctx.stroke();
    if (X < .5) { ctx.lineWidth = 5; for (const k of [.38, .7]) { ctx.beginPath(); ctx.moveTo(-14, -len * k); ctx.quadraticCurveTo(0, -len * k - 8, 14, -len * k); ctx.stroke(); }
      ctx.fillStyle = alphaCol('#ffffff', .6); rr(-17, -len + 10, 34, 34, 12); ctx.fill(); ctx.strokeStyle = alphaCol(ink, .5); ctx.lineWidth = 4; ctx.stroke(); }
    if (b > .05) { ctx.fillStyle = alphaCol('#e0452b', .35 * b); ctx.beginPath(); ctx.arc(0, 8, 40, 0, 7); ctx.fill(); }
    ctx.restore(); ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.fillStyle = fill;
  });
  // palm + wrist
  rr(-158, -10, 316, 290, 80); ctx.fill(); ctx.stroke(); ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(-110, 270); ctx.lineTo(-106, 350); ctx.moveTo(110, 270); ctx.lineTo(106, 350); ctx.stroke();
  ctx.fillStyle = fill; ctx.fillRect(-100, 262, 200, 90);
  if (X < .5) { ctx.lineWidth = 5; HAND_F.forEach(([x]) => { ctx.beginPath(); ctx.arc(x, 22, 16, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); }); }
  // x-ray bones
  if (X > 0) { ctx.save(); ctx.globalAlpha *= X; ctx.strokeStyle = '#eaf4ff'; ctx.lineWidth = 16;
    HAND_F.forEach(([x, L], i) => { const len = L * (1 - .42 * ((o.b || [])[i] || 0)); ctx.save(); ctx.translate(x, 10); ctx.rotate((i - 1.5) * .05);
      for (const [a, z] of [[.02, .36], [.42, .66], [.72, .9]]) { ctx.beginPath(); ctx.moveTo(0, -len * a); ctx.lineTo(0, -len * z); ctx.stroke(); }
      ctx.beginPath(); ctx.moveTo(x * .1, 230); ctx.lineTo(0, 40); ctx.stroke(); ctx.restore();
      ctx.fillStyle = alphaCol('#7fd3ff', .5 + .3 * Math.sin(t * 3 + i)); ctx.beginPath(); ctx.arc(x, 24, 16, 0, 7); ctx.fill(); });
    ctx.restore(); }
  ctx.restore();
}
function crackBursts(bursts, t) { // "ХРУСТ!" pops at the knuckle; fail -> grey "?"
  for (const { k, f, fail } of bursts) {
    const [x, L] = HAND_F[f], a = 1 - clamp((k - .45) / .45), s = spring(k, 16, 7);
    ctx.save(); ctx.translate(x, 10 - L * .55); ctx.globalAlpha *= a;
    if (fail) { font('Hand', 120); ctx.fillStyle = '#8a8378'; ctx.textAlign = 'center'; ctx.scale(s, s); ctx.fillText('?', 0, -L * .5); ctx.restore(); continue; }
    ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 9; ctx.lineCap = 'round';
    for (let r = 0; r < 8; r++) { const an = r / 8 * Math.PI * 2 + .2, r0 = 60 + 40 * k, r1 = r0 + 50 * s; ctx.beginPath(); ctx.moveTo(Math.cos(an) * r0, L * .55 + Math.sin(an) * r0); ctx.lineTo(Math.cos(an) * r1, L * .55 + Math.sin(an) * r1); ctx.stroke(); }
    ctx.translate(f < 2 ? -40 : 40, -L * .55 - 40); ctx.rotate(f < 2 ? -.15 : .15); ctx.scale(s, s);
    font('Hand', 110); ctx.textAlign = 'center'; ctx.lineWidth = 16; ctx.strokeStyle = '#fbf7ee'; ctx.strokeText('ХРУСТ!', 0, 0); ctx.fillStyle = '#e0452b'; ctx.fillText('ХРУСТ!', 0, 0);
    ctx.restore();
  }
}
V.knuckle = (e, lt, t) => { // doodle knuckle cracking. mode hand (default): back of a hand, crack: [sec | [sec, finger 0..3, 'fail']], every: sec (crack automatically, cycling fingers), swell 0..1;
  // mode pair: two hands, left cracks (every / crack), right never; labels la / lb, xray 0..1 (or [[sec, v]]) bones, checks: true + checkAt (green checks on both);
  // mode joint: finger joint in section: pull 0..1 (bones apart, arrows), bubble 0..1 (gas cavity), flashAt (white flash when it pops), clock: true + clockAt (bubble dissolves, "20 МИН")
  const mode = e.mode || 'hand', ink = T.line;
  const crackList = (extra) => { const l = [...(Array.isArray(e.crack) ? e.crack : e.crack !== undefined ? [e.crack] : []), ...(extra || [])];
    if (e.every) for (let c = e.start ?? .2, n = 0; c < 40; c += e.every, n++) l.push([c, [2, 1, 3, 0][n % 4]]); return l; };
  if (mode === 'hand') {
    const st = crackState(crackList(), lt); doodleHand({ b: st.b, swell: kfv(e.swell, 0, lt), t }); crackBursts(st.bursts, t); markBadge(e, lt, 280, -330); return;
  }
  if (mode === 'pair') {
    const X = kfv(e.xray, 0, lt), st = crackState(crackList(), lt);
    for (const side of [-1, 1]) { ctx.save(); ctx.translate(side * 240, 0); ctx.scale(.66, .66);
      if (side > 0) ctx.scale(-1, 1);
      doodleHand({ b: side < 0 && X < .5 ? st.b : [0, 0, 0, 0], xray: X, t }); if (side < 0 && X < .5) crackBursts(st.bursts, t);
      ctx.restore();
      font('Hand', 58); ctx.fillStyle = side < 0 ? '#e0452b' : ink; ctx.textAlign = 'center'; ctx.fillText(side < 0 ? (e.la || 'ХРУСТЕЛ') : (e.lb || 'НЕ ХРУСТЕЛ'), side * 240, 300);
      if (e.checks && lt >= (e.checkAt || 0)) { const c = spring(lt - (e.checkAt || 0) - (side > 0 ? .35 : 0)); if (c > 0) { ctx.save(); ctx.translate(side * 240, -290); ctx.scale(c, c);
        ctx.fillStyle = '#18b85a'; ctx.beginPath(); ctx.arc(0, 0, 58, 0, 7); ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 14; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-24, 2); ctx.lineTo(-5, 21); ctx.lineTo(27, -17); ctx.stroke(); ctx.restore(); } }
    }
    return;
  }
  // joint section
  const pull = kfv(e.pull, 0, lt), bub = kfv(e.bubble, 0, lt), g = lerp(26, 120, pull), jit = pull > .02 ? Math.sin(t * 40) * 2 * pull : 0;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const cw = g / 2 + 230; // capsule with joint fluid
  ctx.fillStyle = alphaCol('#7fd3ff', .45); ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-cw, -175, cw * 2, 350, 120); ctx.fill();
  for (const sd of [-1, 1]) { // bones
    const hx = sd * (g / 2 + 112) + sd * jit; ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = ink; ctx.lineWidth = 9;
    ctx.beginPath(); ctx.moveTo(sd * 560, -78); ctx.lineTo(hx, -78); ctx.arc(hx, 0, 112, -Math.PI / 2, Math.PI / 2, sd > 0); ctx.lineTo(sd * 560, 78); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = '#59b7ff'; ctx.lineWidth = 16; ctx.beginPath(); ctx.arc(hx, 0, 104, sd < 0 ? -1.1 : Math.PI - 1.1 + 0, sd < 0 ? 1.1 : Math.PI + 1.1); ctx.stroke();
    ctx.fillStyle = alphaCol(ink, .12); for (let q = 0; q < 6; q++) { ctx.beginPath(); ctx.arc(sd * (300 + q * 37), -30 + (q % 3) * 28, 7, 0, 7); ctx.fill(); }
    if (pull > .1) { ctx.save(); ctx.globalAlpha *= clamp((pull - .1) * 3); ctx.strokeStyle = T.acc; ctx.lineWidth = 14; const ax = sd * 470 + sd * Math.sin(t * 8) * 6;
      ctx.beginPath(); ctx.moveTo(sd * 360, -150); ctx.lineTo(ax, -150); ctx.moveTo(ax, -150); ctx.lineTo(ax - sd * 34, -180); ctx.moveTo(ax, -150); ctx.lineTo(ax - sd * 34, -120); ctx.stroke(); ctx.restore(); }
  }
  ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.setLineDash([22, 14]); rr(-cw, -175, cw * 2, 350, 120); ctx.stroke(); ctx.setLineDash([]);
  if (bub > .01) { const r = 70 * bub; ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#2f6fd6'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(0, Math.sin(t * 2) * 4, r, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = alphaCol('#2f6fd6', .25); ctx.beginPath(); ctx.arc(-r * .35, -r * .35, r * .25, 0, 7); ctx.fill();
    if (bub > .45 && e.gas !== false) { font('Hand', 66); ctx.fillStyle = '#2f6fd6'; ctx.textAlign = 'center'; ctx.fillText('ГАЗ', 0, -205); ctx.strokeStyle = '#2f6fd6'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, -192); ctx.lineTo(0, -r - 8); ctx.stroke(); } }
  if (e.flashAt !== undefined && lt >= e.flashAt) { const k = lt - e.flashAt; if (k < .6) { const a = 1 - k / .6; ctx.fillStyle = alphaCol('#ffffff', .85 * a); ctx.beginPath(); ctx.arc(0, 0, 120 + 400 * k, 0, 7); ctx.fill();
    ctx.strokeStyle = alphaCol('#e0452b', a); ctx.lineWidth = 10; for (let r = 0; r < 10; r++) { const an = r / 10 * 6.283; ctx.beginPath(); ctx.moveTo(Math.cos(an) * (150 + 200 * k), Math.sin(an) * (150 + 200 * k)); ctx.lineTo(Math.cos(an) * (210 + 260 * k), Math.sin(an) * (210 + 260 * k)); ctx.stroke(); } } }
  if (e.clock) { const ca = e.clockAt || 0, p = clamp((lt - ca) / (e.clockDur || 3)), c = spring(lt - ca); if (lt >= ca) { ctx.save(); ctx.translate(0, -330); ctx.scale(c, c);
    ctx.fillStyle = '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(0, 0, 80, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = alphaCol('#2f6fd6', .35); ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 72, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2 * .333); ctx.closePath(); ctx.fill();
    ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(-Math.PI / 2 + p * 2.094) * 58, Math.sin(-Math.PI / 2 + p * 2.094) * 58); ctx.stroke();
    font('Hand', 64); ctx.fillStyle = ink; ctx.textAlign = 'left'; ctx.fillText((Math.round(p * 20)) + ' мин', 100, 22); ctx.restore(); } }
  markBadge(e, lt, 330, -280);
  ctx.restore();
};
function penCap(holeHl, t, lt, e) { // cap drawn pointing left, closed end at x=-235, open end at x=0, local
  const C = e.capColor || '#2f6fd6', D2 = '#2a2733';
  ctx.fillStyle = C; ctx.strokeStyle = D2; ctx.lineWidth = 7;
  ctx.beginPath(); ctx.moveTo(0, -44); ctx.lineTo(-200, -40); ctx.quadraticCurveTo(-240, -38, -240, 0); ctx.quadraticCurveTo(-240, 38, -200, 40); ctx.lineTo(0, 44); ctx.closePath(); ctx.fill(); ctx.stroke();
  rr(-205, -66, 190, 20, 9); ctx.fill(); ctx.stroke(); // pocket clip
  ctx.fillStyle = alphaCol('#ffffff', .35); rr(-190, -30, 170, 12, 6); ctx.fill();
  ctx.fillStyle = D2; rr(-246, -9, 14, 18, 5); ctx.fill(); // vent hole in the closed end
  if (holeHl) { const p = .5 + .5 * Math.sin(t * 7); ctx.strokeStyle = alphaCol('#ff5a1f', .6 + .4 * p); ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(-240, 0, 34 + 8 * p, 0, 7); ctx.stroke(); }
}
V.pen = (e, lt, t) => { // ballpoint pen (light theme). mode pen (default): horizontal, tip left. cap 0 on .. 1 off (or [[sec, v]]), capHl / capHlAt (hole in the cap glows),
  // bodyHl / bodyHlAt (hole in the barrel glows), capColor. mode airway: windpipe section with a cap stuck in it: drop 0..1 (cap falls in), hole: true|false, flow 0..1 (air dots), mark + markAt.
  // mode pressure: barrel close-up: flow 0..1 (air in through the hole, ink slides to the ball), block: true (tape over the hole, ink stuck), mark
  const mode = e.mode || 'pen', D2 = '#2a2733';
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (mode === 'pen') {
    const capK = kfv(e.cap, 0, lt);
    // barrel (clear hexagonal), tip on the left
    ctx.fillStyle = '#e9eef5'; ctx.strokeStyle = D2; ctx.lineWidth = 7; rr(-300, -38, 640, 76, 14); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = alphaCol(D2, .15); ctx.lineWidth = 4; for (const y of [-14, 14]) { ctx.beginPath(); ctx.moveTo(-290, y); ctx.lineTo(330, y); ctx.stroke(); }
    ctx.fillStyle = '#ffffff'; rr(-260, -9, 560, 18, 9); ctx.fill(); ctx.fillStyle = e.capColor || '#2f6fd6'; rr(-260, -7, 430, 14, 7); ctx.fill(); // ink tube
    ctx.fillStyle = e.capColor || '#2f6fd6'; ctx.strokeStyle = D2; ctx.lineWidth = 7; rr(330, -32, 60, 64, 12); ctx.fill(); ctx.stroke(); // end plug
    ctx.fillStyle = '#f4efe6'; ctx.beginPath(); ctx.moveTo(-300, -36); ctx.lineTo(-400, -10); ctx.lineTo(-400, 10); ctx.lineTo(-300, 36); ctx.closePath(); ctx.fill(); ctx.stroke(); // cone
    ctx.fillStyle = '#c9a24a'; ctx.beginPath(); ctx.moveTo(-400, -10); ctx.lineTo(-436, -4); ctx.lineTo(-436, 4); ctx.lineTo(-400, 10); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#5d5866'; ctx.beginPath(); ctx.arc(-440, 0, 7, 0, 7); ctx.fill();
    ctx.fillStyle = D2; ctx.beginPath(); ctx.arc(60, -24, 7, 0, 7); ctx.fill(); // barrel hole
    const bh = e.bodyHl && lt >= (e.bodyHlAt || 0); if (bh) { const p = .5 + .5 * Math.sin(t * 7); ctx.strokeStyle = alphaCol('#ff5a1f', .6 + .4 * p); ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(60, -24, 30 + 8 * p, 0, 7); ctx.stroke();
      ctx.strokeStyle = '#ff5a1f'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(60, -70); ctx.lineTo(60, -150); ctx.moveTo(60, -70); ctx.lineTo(40, -95); ctx.moveTo(60, -70); ctx.lineTo(80, -95); ctx.stroke(); }
    ctx.save(); ctx.translate(-250 - capK * 120, -capK * 190); ctx.rotate(-capK * .25); penCap(e.capHl && lt >= (e.capHlAt || 0), t, lt, e); ctx.restore();
    markBadge(e, lt, 300, -200); ctx.restore(); return;
  }
  if (mode === 'airway') {
    const drop = kfv(e.drop, 1, lt), flow = kfv(e.flow, 0, lt), hole = e.hole !== false;
    // windpipe: tube with cartilage rings
    ctx.fillStyle = '#ffd6cc'; ctx.strokeStyle = D2; ctx.lineWidth = 8; rr(-120, -460, 240, 920, 40); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = alphaCol('#c0504d', .5); ctx.lineWidth = 10; for (let y = -420; y <= 420; y += 70) { ctx.beginPath(); ctx.moveTo(-112, y); ctx.quadraticCurveTo(0, y + 22, 112, y); ctx.stroke(); }
    font('Hand', 50); ctx.fillStyle = '#8a8378'; ctx.textAlign = 'center'; ctx.fillText('ЛЁГКИЕ ↓', 0, 530);
    // air dots going up from the lungs
    const cy = lerp(-700, 40, easeOut(drop)), r = rng(5);
    for (let i = 0; i < 40; i++) { const sp = 160 + r() * 80, ph = r(), x0 = (r() - .5) * 170; let y = 440 - ((t * sp + ph * 900) % 900);
      const passing = hole && flow > 0; if (!passing && y < cy + 70) y = cy + 70 + ((ph * 300) % 120); const x = passing && Math.abs(y - cy) < 110 ? x0 * .12 : x0;
      if (r() > flow + .05) continue; ctx.fillStyle = alphaCol(passing ? '#59b7ff' : '#e0452b', .85); ctx.beginPath(); ctx.arc(x, y, 9, 0, 7); ctx.fill(); }
    ctx.save(); ctx.translate(0, cy); ctx.rotate(Math.PI / 2); ctx.scale(.82, .82); ctx.translate(120, 0); if (!hole) { ctx.fillStyle = D2; } penCap(false, t, lt, { ...e, capColor: e.capColor }); if (!hole) { ctx.fillStyle = e.capColor || '#2f6fd6'; ctx.fillRect(-250, -12, 22, 24); } ctx.restore();
    markBadge(e, lt, 260, -160); ctx.restore(); return;
  }
  // pressure close-up
  const flow = kfv(e.flow, 0, lt), block = e.block;
  ctx.fillStyle = '#e9eef5'; ctx.strokeStyle = D2; ctx.lineWidth = 9; rr(-460, -130, 920, 260, 40); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#ffffff'; rr(-420, -40, 840, 80, 40); ctx.fill(); ctx.strokeStyle = alphaCol(D2, .4); ctx.lineWidth = 5; ctx.stroke();
  const xL = block ? -200 + Math.sin(t * 6) * 4 : lerp(-200, -420, easeIO(flow)); ctx.fillStyle = e.capColor || '#2f6fd6'; rr(xL, -34, 420 - xL, 68, 34); ctx.fill(); // ink column slides to the ball
  ctx.fillStyle = '#c9a24a'; ctx.beginPath(); ctx.arc(-470, 0, 26, 0, 7); ctx.fill(); ctx.strokeStyle = D2; ctx.lineWidth = 6; ctx.stroke();
  if (!block && flow > 0) { const r = rng(9); for (let i = 0; i < 14; i++) { const k = ((t * .9 + r()) % 1); ctx.fillStyle = alphaCol('#59b7ff', .9 * (1 - k)); ctx.beginPath(); ctx.arc(200 + (r() - .5) * 60, -230 + k * 200, 10, 0, 7); ctx.fill(); }
    ctx.strokeStyle = '#18b85a'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-150, 90); ctx.lineTo(-330, 90); ctx.lineTo(-300, 66); ctx.moveTo(-330, 90); ctx.lineTo(-300, 114); ctx.stroke(); }
  ctx.fillStyle = D2; ctx.beginPath(); ctx.arc(200, -130, 14, 0, 7); ctx.fill(); // the hole
  if (block) { ctx.fillStyle = '#f2d16b'; ctx.save(); ctx.translate(200, -130); ctx.rotate(.12); rr(-80, -32, 160, 64, 8); ctx.fill(); ctx.strokeStyle = alphaCol(D2, .4); ctx.lineWidth = 4; ctx.stroke(); ctx.restore(); }
  font('IDX', 44); ctx.fillStyle = '#8a8378'; ctx.textAlign = 'center'; ctx.fillText(block ? 'ДЫРКА ЗАКЛЕЕНА' : 'ВОЗДУХ', 200, -300);
  markBadge(e, lt, 330, -260); ctx.restore();
};
V.lungs = (e, lt, t) => { // neon lungs that breathe. bpm (breaths/min, 14; number or [[sec, v]]), pace: [inSec, outSec] fixed rhythm instead of bpm (e.g. [5, 5]) + paceLabel: true (ВДОХ / ВЫДОХ under the lungs with a seconds count),
  // count: true counter "×N" of finished breaths (n0, cx, cy, csize), ring: true countdown ring (ringAt, len 30, rx, ry, rr) with "СТОП" at the end, ticks shown as dots on the ring,
  // air: true (particles flow in on inhale, out on exhale), fast: true (red tint, jittery), color, hot. Put at y 0.47, s 1.15 (with ring y 0.55, ry -330, rr 115).
  const c = e.color || T.acc, c2 = e.color2 || T.acc2, hot = e.hot || '#ff2b55', sd = hash(e.id || 'lg');
  let ph, bIdx; // ph 0..1 inside one breath: 0..ri inhale, ri..1 exhale
  let ri = .42;
  if (e.pace) { const [pi, po] = e.pace, per = pi + po; ri = pi / per; const tt = Math.max(0, lt - (e.paceAt || 0)); ph = (tt % per) / per; bIdx = Math.floor(tt / per); }
  else { const bpm = kfv(e.bpm, 14, lt), per = 60 / bpm; const tt = Math.max(0, lt - (e.countAt || 0)); ph = (tt % per) / per; bIdx = Math.floor(tt / per); }
  const inh = ph < ri ? easeIO(ph / ri) : 1 - easeIO((ph - ri) / (1 - ri)); // 0 empty .. 1 full
  const fast = e.fast ? 1 : 0, lc = fast ? hot : c;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (e.fast) ctx.translate(Math.sin(t * 47) * 3, Math.cos(t * 39) * 3);
  // trachea + bronchi
  ctx.strokeStyle = c2; ctx.lineWidth = 12; glow(alphaCol(c2, .9), 26);
  ctx.beginPath(); ctx.moveTo(0, -330); ctx.lineTo(0, -110); ctx.moveTo(0, -110); ctx.quadraticCurveTo(-30, -80, -95, -60); ctx.moveTo(0, -110); ctx.quadraticCurveTo(30, -80, 95, -60); ctx.stroke();
  ctx.lineWidth = 5; for (let k = 0; k < 6; k++) { ctx.beginPath(); ctx.moveTo(-16, -310 + k * 34); ctx.lineTo(16, -310 + k * 34); ctx.stroke(); }
  noGlow();
  // lungs
  const s = .86 + .2 * inh;
  for (const sg of [-1, 1]) {
    ctx.save(); ctx.translate(sg * 40, -90); ctx.scale(sg * s, s);
    ctx.beginPath(); ctx.moveTo(30, -20); ctx.bezierCurveTo(60, -170, 210, -150, 245, 40); ctx.bezierCurveTo(275, 200, 260, 330, 170, 350); ctx.bezierCurveTo(90, 365, 40, 330, 45, 250);
    ctx.bezierCurveTo(70, 200, 20, 170, 40, 120); ctx.closePath();
    const g = ctx.createLinearGradient(0, 360, 0, -150); g.addColorStop(0, alphaCol(lc, .15 + .45 * inh)); g.addColorStop(clamp(inh * .95 + .02), alphaCol(lc, .08 + .3 * inh)); g.addColorStop(1, alphaCol(lc, .03));
    ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = lc; ctx.lineWidth = 9; glow(alphaCol(lc, .9), 30 + 30 * inh); ctx.stroke(); noGlow();
    ctx.strokeStyle = alphaCol(c2, .55); ctx.lineWidth = 4; // inner branches
    for (const [a, b, d] of [[55, -40, [[110, 60], [170, 30]]], [55, -40, [[120, 150], [190, 170]]], [55, -40, [[100, 240], [150, 300]]]]) { ctx.beginPath(); ctx.moveTo(a, b); for (const p of d) ctx.lineTo(p[0], p[1]); ctx.stroke(); }
    ctx.restore();
  }
  // air particles
  if (e.air !== false) { const goingIn = ph < ri; for (let q = 0; q < 10; q++) { const r0 = rng(sd + 'a' + q), f = ((ph < ri ? ph / ri : (ph - ri) / (1 - ri)) + r0()) % 1;
      const y = goingIn ? -460 + f * 330 : -130 - f * 330, x = (r0() - .5) * 60; ctx.globalAlpha = Math.sin(f * Math.PI) * .9;
      ctx.fillStyle = goingIn ? c : '#b9b4d6'; glow(alphaCol(goingIn ? c : '#ffffff', .8), 14); ctx.beginPath(); ctx.arc(x, y, 7 + r0() * 5, 0, 7); ctx.fill(); noGlow(); ctx.globalAlpha = 1; } }
  if (e.pace && e.paceLabel !== false) { const [pi, po] = e.pace, per = pi + po, inPh = ph < ri, secIn = inPh ? ph * per : ph * per - pi, left = Math.ceil((inPh ? pi : po) - secIn - 1e-6);
    font('Unb', 74, 800); ctx.textAlign = 'center'; ctx.fillStyle = inPh ? c : c2; glow(alphaCol(inPh ? c : c2, .8), 30); ctx.fillText((inPh ? 'ВДОХ ' : 'ВЫДОХ ') + left, 0, e.ly ?? 380); noGlow(); }
  if (e.count) { const n = (e.n0 || 0) + Math.max(0, bIdx); font('Unb', e.csize || 120, 800); ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff'; glow(alphaCol(c, .8), 30); ctx.fillText('×' + n, e.cx ?? 330, e.cy ?? -330); noGlow(); }
  if (e.ring) { const at = e.ringAt || 0, len = e.len || 30, el = lt - at, R = e.rr || 120, rx = e.rx ?? 0, ry = e.ry ?? -470;
    if (el > -0.01) { const left = Math.max(0, len - el), fr = left / len, done = left <= 0;
      ctx.strokeStyle = alphaCol(c, .18); ctx.lineWidth = 22; ctx.beginPath(); ctx.arc(rx, ry, R, 0, 7); ctx.stroke();
      ctx.strokeStyle = done ? hot : left <= 5 ? '#ffb21a' : c; glow(alphaCol(done ? hot : c, .9), 30); ctx.beginPath(); ctx.arc(rx, ry, R, -Math.PI / 2, -Math.PI / 2 + fr * Math.PI * 2); ctx.stroke(); noGlow();
      font('Unb', done ? 70 : 120, 800); ctx.textAlign = 'center'; ctx.fillStyle = done ? hot : '#ffffff'; ctx.fillText(done ? 'СТОП' : String(Math.ceil(left - 1e-6)), rx, ry + (done ? 26 : 43)); } }
  ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
function walnutShell(r, sd, t, open) { // whole walnut (or one half when open) centered 0,0, radius r
  ctx.save(); ctx.fillStyle = '#c99a5b'; ctx.strokeStyle = T.line; ctx.lineWidth = 9;
  ctx.beginPath(); ctx.ellipse(0, 0, r * .92, r, 0, 0, 7); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = alphaCol('#6b4520', .75); ctx.lineWidth = 5; const R = rng(sd);
  for (let k = 0; k < 9; k++) { const a = R() * 6.28, rr0 = r * (.25 + R() * .5); ctx.beginPath(); ctx.moveTo(Math.cos(a) * rr0, Math.sin(a) * rr0);
    for (let j = 1; j < 4; j++) ctx.lineTo(Math.cos(a + j * .35) * rr0 * (1 + (R() - .5) * .3), Math.sin(a + j * .35) * rr0 * (1 + (R() - .5) * .3)); ctx.stroke(); }
  if (!open) { ctx.strokeStyle = T.line; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(0, -r); ctx.quadraticCurveTo(r * .1, 0, 0, r); ctx.stroke(); }
  ctx.restore();
}
function walnutKernel(r, sd, t) { // brain-like kernel half, centered
  ctx.save(); ctx.fillStyle = '#e8c48a'; ctx.strokeStyle = T.line; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.ellipse(0, 0, r * .8, r * .88, 0, 0, 7); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#9a6a35'; ctx.lineWidth = 6; ctx.lineCap = 'round'; const R = rng(sd);
  ctx.beginPath(); ctx.moveTo(0, -r * .85); ctx.lineTo(0, r * .85); ctx.stroke();
  for (const sg of [-1, 1]) for (let k = 0; k < 5; k++) { const y = -r * .62 + k * r * .3; ctx.beginPath(); ctx.moveTo(sg * r * .1, y);
    ctx.bezierCurveTo(sg * r * .3, y - r * .14 * (R() + .4), sg * r * .45, y + r * .14 * (R() + .4), sg * r * .68 * (1 - Math.abs(k - 2) * .12), y - r * .05); ctx.stroke(); }
  ctx.restore();
}
V.walnut = (e, lt, t) => { // doodle walnut. mode "nut" (default): crack 0..1 or [[sec, v]] (shell splits, halves fly apart, brain-like kernel shows; crackAt sec → "КРАК!" burst + jump),
  // brain: 0..1 or [[sec, v]] (pink doodle brain appears on the right with "≈"), r (radius 170). mode "pile": a palm with nuts falling one by one: n (or [[sec, n]]), every (sec between nuts 0.35, start sec),
  // count: true "×N" counter (cx, cy), too: true (pile overflows, plate turns red), kcal: "185 ккал" label under the palm (kcalAt / kcalAt_on). mark + markAt (shared badge). Put nut at y 0.42, s 1.15; pile at y 0.45, s 1.0.
  const sd = hash(e.id || 'wn'), r = e.r || 170;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if ((e.mode || 'nut') === 'nut') {
    const cr = clamp(kfv(e.crack, 0, lt)), br = clamp(kfv(e.brain, 0, lt));
    const bk = br > 0 ? easeIO(br) : 0, shiftX = -230 * bk; ctx.translate(shiftX, 0); ctx.scale(1 - .3 * bk, 1 - .3 * bk);
    const jump = e.crackAt !== undefined && lt > e.crackAt && lt < e.crackAt + .35 ? Math.sin((lt - e.crackAt) / .35 * Math.PI) * 30 : 0;
    ctx.translate(0, -jump);
    if (cr < .05) { ctx.save(); ctx.rotate(Math.sin(t * 2) * .04); walnutShell(r, sd, t, false); ctx.restore(); }
    else { const sp = easeOut(cr) * r * 1.15;
      ctx.save(); ctx.translate(-sp, 30 * cr); ctx.rotate(-.5 * cr); walnutShell(r, sd + 1, t, true); ctx.translate(0, 0); ctx.scale(.86, .86); walnutKernel(r, sd + 3, t); ctx.restore();
      ctx.save(); ctx.translate(sp, 30 * cr); ctx.rotate(.5 * cr); walnutShell(r, sd + 2, t, true); ctx.scale(.86, .86); walnutKernel(r, sd + 4, t); ctx.restore(); }
    if (e.crackAt !== undefined && lt > e.crackAt && lt < e.crackAt + .9) { const k = (lt - e.crackAt) / .9; ctx.save(); ctx.globalAlpha = 1 - k; ctx.translate(0, -r - 80 - k * 60); ctx.rotate(-.12); ctx.scale(.8 + k * .4, .8 + k * .4);
      font('Hand', 110); ctx.textAlign = 'center'; ctx.fillStyle = '#e0452b'; ctx.fillText('КРАК!', 0, 0); ctx.restore();
      ctx.save(); ctx.strokeStyle = alphaCol('#e0452b', 1 - k); ctx.lineWidth = 8; for (let q = 0; q < 8; q++) { const a = q / 8 * 6.28; ctx.beginPath(); ctx.moveTo(Math.cos(a) * (r + 20 + k * 40), Math.sin(a) * (r + 20 + k * 40)); ctx.lineTo(Math.cos(a) * (r + 60 + k * 60), Math.sin(a) * (r + 60 + k * 60)); ctx.stroke(); } ctx.restore(); }
    if (br > 0) { ctx.save(); ctx.setTransform(ctx.getTransform().scale(1 / (1 - .3 * bk), 1 / (1 - .3 * bk))); ctx.translate(-shiftX + 140, 0); ctx.globalAlpha = clamp(br * 2); const bs = .3 + .7 * spring(br * 1.2);
      font('Hand', 120); ctx.textAlign = 'center'; ctx.fillStyle = T.line; ctx.fillText('≈', -95 - shiftX * 0, 40);
      ctx.translate(90, 0); ctx.scale(bs * .85, bs * .85); ctx.fillStyle = '#f7a8c0'; ctx.strokeStyle = T.line; ctx.lineWidth = 9;
      ctx.beginPath(); ctx.ellipse(0, -10, 150, 120, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.ellipse(30, 115, 45, 30, .3, 0, 7); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = '#c45a7c'; ctx.lineWidth = 6; const R = rng(sd + 'b'); ctx.beginPath(); ctx.moveTo(-10, -125); ctx.quadraticCurveTo(10, -10, -10, 100); ctx.stroke();
      for (let k = 0; k < 7; k++) { const x = -120 + R() * 240, y = -80 + R() * 130; ctx.beginPath(); ctx.moveTo(x, y); ctx.bezierCurveTo(x + 20, y - 30, x + 40, y + 30, x + 60, y); ctx.stroke(); }
      ctx.restore(); }
  } else { // pile on a palm
    const every = e.every || .35, start = e.start || 0, nMax = typeof e.n === 'number' ? e.n : kfv(e.n, 7, lt), too = e.too ? 1 : 0;
    const shown = Math.min(nMax, Math.max(0, Math.floor((lt - start) / every) + 1));
    // palm (open hand from below)
    ctx.save(); ctx.fillStyle = '#ffd9b8'; ctx.strokeStyle = T.line; ctx.lineWidth = 10;
    ctx.beginPath(); ctx.moveTo(-300, 60); ctx.quadraticCurveTo(-320, 220, -150, 260); ctx.lineTo(150, 260); ctx.quadraticCurveTo(320, 220, 300, 60); ctx.quadraticCurveTo(0, 130, -300, 60); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-120, 260); ctx.lineTo(-110, 420); ctx.moveTo(120, 260); ctx.lineTo(110, 420); ctx.stroke(); ctx.restore();
    const R = rng(sd + 'p'); const pos = []; for (let q = 0; q < 40; q++) { const row = q < 4 ? 0 : q < 7 ? 1 : q < 9 ? 2 : 3 + Math.floor((q - 9) / 4); const inRow = q < 4 ? q : q < 7 ? q - 4 : q < 9 ? q - 7 : (q - 9) % 4;
      const cnt = row === 0 ? 4 : row === 1 ? 3 : row === 2 ? 2 : 4; pos.push([(inRow - (cnt - 1) / 2) * 120 + (R() - .5) * 20, 40 - row * 85 + (R() - .5) * 10, (R() - .5) * 1.2]); }
    for (let q = 0; q < shown; q++) { const d = lt - start - q * every, fall = clamp(d / .3), p = pos[q % pos.length];
      ctx.save(); ctx.translate(p[0], p[1] - (1 - easeOut(fall)) * 700 - (q >= 40 ? 0 : 0)); ctx.rotate(p[2]); walnutShell(62, sd + q, t, false); ctx.restore(); }
    if (e.count) { font('Hand', e.csize || 130); ctx.textAlign = 'center'; ctx.fillStyle = too ? '#e0452b' : T.line; ctx.fillText('×' + shown, e.cx ?? 0, e.cy ?? -440); }
    if (e.kcal && lt >= (e.kcalAt || 0)) { const k = spring(lt - (e.kcalAt || 0)); ctx.save(); ctx.translate(0, e.ky ?? 340); ctx.scale(k, k); font('Hand', 76); const w = textW(e.kcal) + 60;
      ctx.fillStyle = too ? '#e0452b' : '#ffffff'; ctx.strokeStyle = T.line; ctx.lineWidth = 7; rr(-w / 2, -60, w, 92, 20); ctx.fill(); ctx.stroke(); ctx.fillStyle = too ? '#ffffff' : T.line; ctx.textAlign = 'center'; ctx.fillText(e.kcal, 0, 10); ctx.restore(); }
  }
  markBadge(e, lt, 300, -300); ctx.restore(); ctx.lineCap = 'butt'; ctx.lineJoin = 'miter';
};
// ---------------------------------------------------------------- 12.12: eye age test + toothpaste eye mark
const INKC = () => (D.theme === 'light' ? '#1d1a22' : T.line);
V.eyechart = (e, lt, t) => { // doodle eye-test card the viewer reads on THEIR screen: rows of letters shrinking.
  // blur 0..1 or [[sec, v]] (letters go soft; only for demo scenes, never during the real test), rows (7), w (820), h (760),
  // timer: true ring countdown above the card (t0 = seconds already elapsed at scene start, limit 20, last 5 sec red; ty, tr),
  // done: true (ring full green «СТОП»). Put y 0.44, s 1.0.
  const w = e.w || 820, h = e.h || 760, rows = e.rows || 7, blur = clamp(kfv(e.blur, 0, lt));
  const sizes = [118, 86, 64, 48, 36, 27, 20, 15].slice(0, rows);
  const R = rng(hash(e.seed || 'eyechart')), AB = 'ШБМНКЫВХАРОСЕД';
  ctx.save(); ctx.lineJoin = 'round';
  ctx.fillStyle = 'rgba(0,0,0,0.10)'; rr(-w / 2 + 12, -h / 2 + 16, w, h, 34); ctx.fill();
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = INKC(); ctx.lineWidth = 8; rr(-w / 2, -h / 2, w, h, 34); ctx.fill(); ctx.stroke();
  if (blur > 0) ctx.filter = `blur(${(blur * 9).toFixed(1)}px)`;
  let y = -h / 2 + 40; ctx.fillStyle = '#16130f'; ctx.textAlign = 'center';
  for (let r = 0; r < rows; r++) { const sz = sizes[r], n = Math.min(9, 3 + r); let s = ''; for (let k = 0; k < n; k++) s += AB[Math.floor(R() * AB.length)] + (k < n - 1 ? ' ' : '');
    y += sz * 1.22 + (r ? 18 : 0); font('IDB', sz); ctx.fillText(s, 0, y); }
  ctx.filter = 'none';
  if (e.timer) { const lim = e.limit || 20, el = (e.t0 || 0) + lt, rem = Math.max(0, lim - el), done = e.done || rem <= 0;
    const ty = e.ty ?? (-h / 2 - 150), tr = e.tr || 110, red = !done && rem <= 5;
    ctx.save(); ctx.translate(0, ty); ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = INKC(); ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(0, 0, tr, 0, 7); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = done ? '#18b85a' : red ? '#e0452b' : '#2f6fd6'; ctx.lineWidth = 20; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(0, 0, tr - 22, -Math.PI / 2, -Math.PI / 2 + 6.283 * (done ? 1 : rem / lim)); ctx.stroke();
    const pulse = red ? 1 + .08 * Math.max(0, Math.sin((rem % 1) * Math.PI)) : 1; ctx.scale(pulse, pulse);
    ctx.fillStyle = done ? '#18b85a' : red ? '#e0452b' : INKC(); ctx.textAlign = 'center';
    if (done) { font('Hand', 72, 700); ctx.fillText('СТОП', 0, 24); } else { font('IDB', 96); ctx.fillText(String(Math.ceil(rem)), 0, 34); }
    ctx.restore(); }
  ctx.restore();
};
function eyeHead(mood) { // doodle head in profile facing right, eye at (40, -20)
  ctx.fillStyle = '#ffd9b8'; ctx.strokeStyle = INKC(); ctx.lineWidth = 9;
  ctx.beginPath(); ctx.moveTo(-110, 120); ctx.bezierCurveTo(-150, 40, -150, -120, -40, -150); ctx.bezierCurveTo(60, -170, 110, -100, 100, -40);
  ctx.lineTo(132, 10); ctx.lineTo(102, 22); ctx.quadraticCurveTo(110, 60, 90, 80); ctx.quadraticCurveTo(60, 110, 20, 105); ctx.lineTo(10, 150); ctx.lineTo(-90, 150); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = INKC(); ctx.beginPath(); ctx.moveTo(-40, -150); ctx.bezierCurveTo(-150, -130, -150, 0, -112, 40); ctx.quadraticCurveTo(-60, -60, 40, -120); ctx.closePath(); ctx.fill();
  if (mood === 'squint') { ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(25, -22); ctx.lineTo(62, -18); ctx.stroke(); ctx.beginPath(); ctx.moveTo(22, -48); ctx.lineTo(60, -40); ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(45, -22, 11, 0, 7); ctx.fill(); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(25, -52); ctx.lineTo(62, -46); ctx.stroke(); }
  ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(60, 70); ctx.quadraticCurveTo(75, 76, 88, 68); ctx.stroke();
}
V.eyedist = (e, lt, t) => { // doodle side view: head (left) + phone held at distance d cm (number or [[sec, cm]]), arm from below.
  // np: near point cm (letters on the phone blur when d < np, bubble shows sharp/blurry «АБВ»), ruler: true (cm ruler + «N см»),
  // palms: N or [[sec, N]] (palm icons laid between eye and phone, 1 palm = 10 cm, label «≈ N ладони»), mood: squint. px per cm: k (11). Put y 0.42, s 1.0.
  const k = e.k || 10, d = kfv(e.d, 30, lt), hx = -280, ex = hx + 45, px = ex + d * k, py = -22;
  const dmax = Array.isArray(e.d) ? Math.max(...e.d.map(q => q[1])) : (e.d ?? 30), pmax = Array.isArray(e.palms) ? Math.max(...e.palms.map(q => q[1])) : (e.palms || 0);
  const span = Math.max(dmax, pmax * 10, e.ruler ? dmax + 8 : 0);
  ctx.save(); ctx.translate(-((hx - 150) + (ex + span * k + 60)) / 2, 0); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.save(); ctx.translate(hx, 0); eyeHead(e.mood || (e.np && d < e.np ? 'squint' : '')); ctx.restore();
  // arm from shoulder to phone
  ctx.strokeStyle = INKC(); ctx.lineWidth = 34; ctx.beginPath(); ctx.moveTo(hx - 40, 170); ctx.quadraticCurveTo((hx + px) / 2, 260, px - 10, py + 90); ctx.stroke();
  ctx.strokeStyle = '#ffd9b8'; ctx.lineWidth = 22; ctx.stroke();
  // phone side view
  ctx.fillStyle = '#2a2622'; rr(px - 14, py - 120, 28, 240, 10); ctx.fill(); ctx.fillStyle = '#6fd0ff'; rr(px - 18, py - 110, 6, 220, 3); ctx.fill();
  ctx.fillStyle = '#ffd9b8'; ctx.strokeStyle = INKC(); ctx.lineWidth = 6; ctx.beginPath(); ctx.ellipse(px + 4, py + 80, 30, 40, 0, 0, 7); ctx.fill(); ctx.stroke();
  // sight line
  ctx.setLineDash([14, 14]); ctx.strokeStyle = alphaCol('#2f6fd6', .7); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(ex + 20, py); ctx.lineTo(px - 22, py); ctx.stroke(); ctx.setLineDash([]);
  // bubble with letters (sharp or blurry)
  if (e.np) { const bl = clamp((e.np - d) / 4); ctx.save(); ctx.translate(Math.min(px, 210), -260); ctx.fillStyle = '#fff'; ctx.strokeStyle = INKC(); ctx.lineWidth = 7; rr(-140, -70, 280, 120, 26); ctx.fill(); ctx.stroke();
    if (bl > 0) ctx.filter = `blur(${(bl * 7).toFixed(1)}px)`; font('IDB', 74); ctx.textAlign = 'center'; ctx.fillStyle = INKC(); ctx.fillText('АБВ', 0, 18); ctx.filter = 'none';
    ctx.fillStyle = bl > .5 ? '#e0452b' : '#18b85a'; ctx.beginPath(); ctx.arc(130, -60, 26, 0, 7); ctx.fill(); ctx.restore(); }
  if (e.ruler) { const ry = 440; ctx.fillStyle = '#ffe07a'; ctx.strokeStyle = INKC(); ctx.lineWidth = 6; rr(ex - 10, ry - 34, Math.max(60, d * k + 20), 68, 10); ctx.fill(); ctx.stroke();
    ctx.lineWidth = 4; for (let c = 0; c <= d; c += 1) { const x = ex + c * k, L = c % 10 === 0 ? 30 : c % 5 === 0 ? 20 : 10; ctx.beginPath(); ctx.moveTo(x, ry - 34); ctx.lineTo(x, ry - 34 + L); ctx.stroke(); }
    font('Hand', 76, 700); ctx.textAlign = 'center'; ctx.fillStyle = INKC(); ctx.fillText(Math.round(d) + ' см', ex + d * k / 2 + (d < 15 ? 90 : 0), ry + 100); }
  const pv = kfv(e.palms, 0, lt);
  if (pv > 0) { const full = Math.floor(pv + 1e-6), frac = pv - full, pw = 10 * k;
    for (let q = 0; q < Math.ceil(pv - 1e-6); q++) { const part = q < full ? 1 : frac; ctx.save(); ctx.translate(ex + q * pw + pw / 2, py + 170); ctx.beginPath(); ctx.rect(-pw / 2, -200, pw * part, 400); ctx.clip();
      ctx.fillStyle = q % 2 ? '#ffc79c' : '#ffd9b8'; ctx.strokeStyle = INKC(); ctx.lineWidth = 6; rr(-pw / 2 + 4, -70, pw - 8, 140, 30); ctx.fill(); ctx.stroke();
      for (let f = 0; f < 3; f++) { ctx.beginPath(); ctx.moveTo(-pw / 2 + 18, -36 + f * 36); ctx.lineTo(pw / 2 - 18, -36 + f * 36); ctx.stroke(); } ctx.restore(); }
    const lbl = pv <= 1.01 ? '1 ладонь' : pv < 1.9 ? '1,5 ладони' : pv < 4.5 ? '≈ ' + (Math.round(pv * 2) / 2).toString().replace('.', ',') + ' ладони' : 'вытянутая рука';
    font('Hand', 80, 700); ctx.textAlign = 'center'; ctx.fillStyle = '#e0452b'; ctx.fillText(e.label || lbl, Math.max(-200, ex + pv * pw / 2), py + 310); }
  markBadge(e, lt, 300, -300); ctx.restore();
};
V.eyelens = (e, lt, t) => { // doodle eye cross-section: lens (thick 0..1 or [[sec, v]]: 1 round young lens, 0 flat old lens),
  // rays from a near object on the left focus: on the retina when focus 1 (green dot), behind it when 0 (red smear). age: label under («20 лет»). Put y 0.42, s 1.0.
  const th = clamp(kfv(e.thick, 1, lt)), fo = clamp(kfv(e.focus, th, lt)), R0 = 260;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = INKC(); ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(60, 0, R0, 0, 7); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(60, 0, R0 - 12, -1.1, 1.1); ctx.stroke(); // retina
  ctx.fillStyle = '#7fb3e8'; ctx.beginPath(); ctx.ellipse(-190, 0, 40, 120, 0, 0, 7); ctx.fill(); // cornera bulge
  ctx.strokeStyle = INKC(); ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(-190, 0, 40, 120, 0, Math.PI * .5, Math.PI * 1.5); ctx.stroke();
  const lw = 28 + 52 * th, wob = Math.sin(t * 3) * 3 * th;
  ctx.fillStyle = th > .5 ? '#bfe6ff' : '#e8d7a0'; ctx.strokeStyle = INKC(); ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(-110, 0, lw + wob, 130, 0, 0, 7); ctx.fill(); ctx.stroke();
  // object and rays
  const ox = -470; ctx.fillStyle = '#2a2622'; rr(ox - 12, -90, 24, 180, 8); ctx.fill();
  const fx = 60 + R0 - 14 + (1 - fo) * 170, col = fo > .8 ? '#18b85a' : '#e0452b';
  ctx.strokeStyle = alphaCol('#e8a317', .95); ctx.lineWidth = 6;
  for (const yy of [-80, -40, 40, 80]) { ctx.beginPath(); ctx.moveTo(ox + 14, 0); ctx.lineTo(-110, yy); ctx.lineTo(fx, 0); ctx.stroke(); }
  ctx.save(); ctx.beginPath(); ctx.arc(60, 0, R0 - 6, 0, 7); ctx.clip(); ctx.restore();
  ctx.fillStyle = col; if (fo > .8) { ctx.beginPath(); ctx.arc(60 + R0 - 14, 0, 18, 0, 7); ctx.fill(); } else { ctx.globalAlpha = .7; ctx.beginPath(); ctx.ellipse(60 + R0 - 14, 0, 16, 40 + 60 * (1 - fo), 0, 0, 7); ctx.fill(); ctx.globalAlpha = 1; }
  if (e.age) { font('Hand', 84, 700); ctx.textAlign = 'center'; ctx.fillStyle = INKC(); ctx.fillText(typeof e.age === 'string' ? e.age : kfv(e.age, '', lt), 60, R0 + 120); }
  markBadge(e, lt, 300, -300); ctx.restore();
};
function pasteTube(len, col, mark, opts = {}) { // horizontal toothpaste tube centered at 0,0: cap on the left, crimped end on the right, mark square near crimp
  const L = len, hh = 120; ctx.save(); ctx.lineJoin = 'round';
  ctx.fillStyle = '#f2f2f2'; ctx.strokeStyle = INKC(); ctx.lineWidth = 8; rr(-L / 2 - 90, -60, 100, 120, 18); ctx.fill(); ctx.stroke(); // cap
  ctx.beginPath(); ctx.moveTo(-L / 2, -hh * .62); ctx.quadraticCurveTo(-L / 2 + 60, -hh, -L / 2 + 140, -hh); ctx.lineTo(L / 2 - 40, -hh * .9); ctx.lineTo(L / 2 - 40, hh * .9); ctx.lineTo(-L / 2 + 140, hh); ctx.quadraticCurveTo(-L / 2 + 60, hh, -L / 2, hh * .62); ctx.closePath();
  const g = ctx.createLinearGradient(0, -hh, 0, hh); g.addColorStop(0, col.body2 || '#ffffff'); g.addColorStop(.5, col.body || '#f4f7fb'); g.addColorStop(1, col.body3 || '#c9d3df'); ctx.fillStyle = g; ctx.fill(); ctx.stroke();
  ctx.fillStyle = col.stripe || '#2f6fd6'; ctx.beginPath(); ctx.moveTo(-L / 2 + 150, -40); ctx.lineTo(L / 2 - 120, -40); ctx.lineTo(L / 2 - 120, 40); ctx.lineTo(-L / 2 + 150, 40); ctx.closePath(); ctx.fill();
  font('IDB', 54); ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff'; ctx.fillText(col.brand || 'ПАСТА', -40, 19);
  ctx.fillStyle = col.crimp || '#e8edf3'; ctx.strokeStyle = INKC(); ctx.lineWidth = 8; rr(L / 2 - 50, -hh * .95, 100, hh * 1.9, 6); ctx.fill(); ctx.stroke(); // crimp
  ctx.lineWidth = 4; for (let q = 0; q < 6; q++) { const x = L / 2 - 30 + q * 14; ctx.beginPath(); ctx.moveTo(x, -hh * .95); ctx.lineTo(x, hh * .95); ctx.stroke(); }
  if (mark) { ctx.fillStyle = mark; ctx.fillRect(L / 2 - 108, hh * .5, 46, 46); }
  if (opts.text) { ctx.fillStyle = alphaCol('#2a2622', .55); for (let q = 0; q < 4; q++) { ctx.fillRect(-L / 2 + 160, 58 + q * 14, 380 - q * 40, 6); } }
  ctx.restore(); return { mx: L / 2 - 85, my: hh * .5 + 23 };
}
V.tube = (e, lt, t) => { // light/doodle toothpaste tube lying horizontally. sq: color of the square (or [[sec, color]] cycling), len (760),
  // hl: true + hlAt (pulsing ring around the square), zoom 0..1 or [[sec, v]] (camera pushes into the square), dark: true (dark tube, light mark),
  // text: true (small ingredient lines on the tube), lens: true + lensAt (magnifier over the ingredient lines «СОСТАВ»), mark2 + markAt (badge). Put y 0.42, s 1.0.
  const mk = kfv(e.sq, '#16130f', lt), z = clamp(kfv(e.zoom, 0, lt)), L = e.len || 760;
  const col = e.dark ? { body: '#2b3a55', body2: '#43577c', body3: '#18233a', stripe: '#ffcc33', brand: 'ПАСТА', crimp: '#c7cfda' } : {};
  ctx.save(); const ez = easeIO(z), mx = L / 2 - 85, my = 83; const Sz = 1 + 1.6 * ez; ctx.translate(-mx * ez * Sz, -my * ez * Sz); ctx.scale(Sz, Sz);
  ctx.rotate(-.05 + Math.sin(t * .8) * .01);
  pasteTube(L, col, mk, { text: e.text });
  if (e.hl && lt >= (e.hlAt || 0)) { const q = (lt - (e.hlAt || 0)), pr = 50 + 12 * Math.sin(q * 6); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(mx, my, pr, 0, 7); ctx.stroke(); }
  if (e.lens && lt >= (e.lensAt || 0)) { const q = spring(lt - (e.lensAt || 0)); ctx.save(); ctx.translate(-L / 2 + 300, 110); ctx.scale(q, q);
    ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.strokeStyle = INKC(); ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(0, 0, 130, 0, 7); ctx.fill(); ctx.stroke();
    ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(92, 92); ctx.lineTo(190, 190); ctx.stroke(); font('IDB', 40); ctx.textAlign = 'center'; ctx.fillStyle = INKC(); ctx.fillText('СОСТАВ:', 0, -40);
    ctx.fillStyle = alphaCol('#2a2622', .6); for (let r = 0; r < 4; r++) ctx.fillRect(-90, -10 + r * 28, 180 - (r % 2) * 40, 10); ctx.restore(); }
  ctx.restore(); markBadge(e, lt, 300, -260);
};
V.legend = (e, lt) => { // myth legend: rows [{c: color, t: text}], rowAt: [sec, ...] when each row appears, strike + strikeAt: red line through all rows. Put y 0.40.
  const rows = e.rows || [], w = e.w || 860, rh = 150; const h = rows.length * rh + 60;
  ctx.save(); ctx.fillStyle = '#ffffff'; ctx.strokeStyle = INKC(); ctx.lineWidth = 7; rr(-w / 2, -h / 2, w, h, 30); ctx.fill(); ctx.stroke();
  rows.forEach((r, i) => { const a = (e.rowAt || [])[i] ?? 0; if (lt < a) return; const k = spring(lt - a); const y = -h / 2 + 30 + i * rh + rh / 2;
    ctx.save(); ctx.translate(-w / 2 + 110, y); ctx.scale(k, k); ctx.fillStyle = r.c; ctx.strokeStyle = INKC(); ctx.lineWidth = 5; rr(-48, -48, 96, 96, 10); ctx.fill(); ctx.stroke(); ctx.restore();
    ctx.globalAlpha = clamp((lt - a) * 4); font('IDX', 62); ctx.textAlign = 'left'; ctx.fillStyle = INKC(); ctx.fillText(r.t, -w / 2 + 200, y + 20); ctx.globalAlpha = 1; });
  if (e.strike && lt >= (e.strikeAt || 0)) { const k = easeOut((lt - e.strikeAt) / .35); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 22; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-w / 2 + 30, -h / 2 + 30); ctx.lineTo(-w / 2 + 30 + (w - 60) * k, -h / 2 + 30 + (h - 60) * k); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(w / 2 - 30, -h / 2 + 30); ctx.lineTo(w / 2 - 30 - (w - 60) * k, -h / 2 + 30 + (h - 60) * k); ctx.stroke(); }
  ctx.restore();
};
function standTube(h, fill, mark, cut) { // vertical tube on the line: cap at the bottom, open (or sealed) end on top. fill 0..1 paste level
  ctx.save(); ctx.lineJoin = 'round'; const w = 120;
  ctx.fillStyle = '#f2f2f2'; ctx.strokeStyle = INKC(); ctx.lineWidth = 7; rr(-46, h / 2 - 10, 92, 70, 12); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-w / 2, -h / 2); ctx.lineTo(w / 2, -h / 2); ctx.lineTo(w / 2, h / 2 - 40); ctx.quadraticCurveTo(w / 2, h / 2, 46, h / 2 - 6); ctx.lineTo(-46, h / 2 - 6); ctx.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - 40); ctx.closePath();
  ctx.fillStyle = '#f4f7fb'; ctx.fill(); ctx.save(); ctx.clip();
  if (fill > 0) { ctx.fillStyle = 'rgba(120,200,255,0.55)'; ctx.fillRect(-w / 2, h / 2 - (h - 30) * fill, w, h); }
  ctx.fillStyle = '#2f6fd6'; ctx.fillRect(-w / 2, -40, w, 80);
  ctx.restore(); ctx.strokeStyle = INKC(); ctx.lineWidth = 7; ctx.stroke();
  if (mark) { ctx.fillStyle = mark; ctx.fillRect(-20, -h / 2 + 34, 40, 40); }
  if (cut) { ctx.fillStyle = '#e8edf3'; rr(-w / 2 - 4, -h / 2 - 6, w + 8, 34, 4); ctx.fill(); ctx.stroke(); ctx.lineWidth = 3; for (let q = 0; q < 7; q++) { ctx.beginPath(); ctx.moveTo(-w / 2 + 8 + q * 17, -h / 2 - 6); ctx.lineTo(-w / 2 + 8 + q * 17, -h / 2 + 28); ctx.stroke(); } }
  else { ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.ellipse(0, -h / 2, w / 2, 10, 0, 0, 7); ctx.fill(); }
  ctx.restore();
}
V.factory = (e, lt, t) => { // light factory line. mode "fill": belt with standing tubes moving right-to-left (speed px/s, 160), nozzle drops paste into the centre tube;
  // mode "seal": one big tube spins (mark slides across, phase) until the sensor beam finds the mark at foundAt (beam green, «МЕТКА!»),
  // clampAt (jaws close on the top end, heat glow), cutAt (knife cuts the strip, crimp appears). Put y 0.42, s 1.0.
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const beltY = 230; ctx.fillStyle = '#5b6472'; rr(-560, beltY, 1120, 60, 30); ctx.fill(); ctx.strokeStyle = INKC(); ctx.lineWidth = 7; ctx.stroke();
  const sp = e.speed ?? 160, off = (e.mode === 'seal' ? 0 : lt * sp) % 60; ctx.strokeStyle = '#9aa3b0'; ctx.lineWidth = 5;
  for (let x = -540 - off + 60; x < 540; x += 60) { ctx.beginPath(); ctx.moveTo(x, beltY + 10); ctx.lineTo(x - 18, beltY + 50); ctx.stroke(); }
  if ((e.mode || 'fill') === 'fill') {
    const gap = 260, shift = (lt * sp) % gap; const th = 380;
    for (let q = -3; q <= 3; q++) { const x = q * gap - shift + gap / 2; const dc = Math.abs(x); const fl = x < 0 ? 1 : dc < 60 ? 1 - dc / 60 : 0;
      ctx.save(); ctx.translate(x, beltY - th / 2 + 10); standTube(th, Math.min(1, x < -30 ? .85 : fl * .85), null, false); ctx.restore(); }
    ctx.fillStyle = '#c9d0da'; ctx.strokeStyle = INKC(); ctx.lineWidth = 8; rr(-90, -480, 180, 150, 18); ctx.fill(); ctx.stroke(); rr(-30, -335, 60, 90, 8); ctx.fill(); ctx.stroke();
    ctx.fillStyle = 'rgba(120,200,255,0.8)'; const drip = (lt * 3) % 1; rr(-14, -240, 28, 60 + 40 * Math.sin(drip * Math.PI), 14); ctx.fill();
  } else {
    const th = 520, fa = e.foundAt ?? 2, ca = e.clampAt ?? 3, cu = e.cutAt ?? 4;
    const spinEnd = fa; const ph = lt < spinEnd ? (lt * 1.3) % 1 : 1; const found = lt >= fa;
    ctx.save(); ctx.translate(0, beltY - th / 2 + 10);
    standTube(th, .85, null, lt >= cu);
    // mark slides across the face while the tube spins; stops centred when found
    if (lt < cu) { const mxp = found ? 0 : (ph - .5) * 160; const vis = found ? 1 : Math.cos((ph - .5) * Math.PI); ctx.globalAlpha = clamp(vis); ctx.fillStyle = e.sq || '#16130f'; ctx.fillRect(mxp - 22 * vis, -th / 2 + 40, 44 * vis, 44); ctx.globalAlpha = 1; }
    // spin arrows
    if (!found) { ctx.strokeStyle = '#2f6fd6'; ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(0, th / 2 - 40, 110, 26, 0, .3, 2.8); ctx.stroke(); }
    ctx.restore();
    // sensor on the left with beam to the mark height
    const sy = beltY - th + 10 + 62; ctx.fillStyle = '#3a4150'; ctx.strokeStyle = INKC(); ctx.lineWidth = 7; rr(-470, sy - 60, 150, 120, 16); ctx.fill(); ctx.stroke();
    ctx.fillStyle = found ? '#18b85a' : '#ff3b30'; ctx.beginPath(); ctx.arc(-330, sy, 18, 0, 7); ctx.fill();
    const blink = found ? 1 : .55 + .45 * Math.sin(t * 20); ctx.strokeStyle = alphaCol(found ? '#18b85a' : '#ff3b30', .8 * blink); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-320, sy); ctx.lineTo(-22, sy); ctx.stroke();
    font('IDX', 34); ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.fillText('ДАТЧИК', -395, sy + 12);
    if (found && lt < fa + 1.4) { const k = spring(lt - fa); ctx.save(); ctx.translate(180, sy - 120); ctx.scale(k, k); font('Hand', 96, 700); ctx.fillStyle = '#18b85a'; ctx.fillText('МЕТКА!', 0, 0); ctx.restore(); }
    // jaws
    const jk = lt < ca ? 0 : lt < cu + .6 ? easeOut((lt - ca) / .25) : 1 - easeOut((lt - cu - .6) / .4); const jy = beltY - th + 10 - 10;
    ctx.fillStyle = '#8a94a4'; ctx.strokeStyle = INKC(); ctx.lineWidth = 7; rr(-300 + 230 * jk, jy - 30, 220, 60, 10); ctx.fill(); ctx.stroke(); rr(80 - 230 * jk + 0, jy - 30, 220, 60, 10); ctx.fill(); ctx.stroke();
    if (jk > .9 && lt < cu) { ctx.fillStyle = alphaCol('#ff8a1a', .5 + .3 * Math.sin(t * 25)); ctx.beginPath(); ctx.ellipse(0, jy, 120, 50, 0, 0, 7); ctx.fill(); }
    if (lt >= cu) { const fk = clamp((lt - cu) / .8); ctx.save(); ctx.translate(140 + 120 * fk, jy - 60 + 500 * fk * fk); ctx.rotate(fk * 2); ctx.fillStyle = '#e8edf3'; ctx.strokeStyle = INKC(); ctx.lineWidth = 5; rr(-60, -10, 120, 20, 4); ctx.fill(); ctx.stroke(); ctx.restore();
      if (lt < cu + .25) { ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(-200, jy - 44); ctx.lineTo(200, jy - 44); ctx.stroke(); } }
  }
  markBadge(e, lt, 300, -300); ctx.restore();
};
function drawSet(s, t) {
  const k = s.set; if (!k) return; const light = D.theme === 'light' || D.theme === 'doodle';
  if (k === 'space') {
    const r = rng(hash('stars' + (s.t0 | 0)));
    for (let i = 0; i < 140; i++) { const x = r() * W, y = r() * H * .8, a = .3 + .7 * Math.abs(Math.sin(t * (.5 + r() * 2) + i)); ctx.fillStyle = `rgba(255,255,255,${a * .8})`; ctx.beginPath(); ctx.arc(x, y, r() * 2.4 + .4, 0, 7); ctx.fill(); }
  }
  if (k === 'shelf' || k === 'table') { // surface objects stand on, at y = s.setY (default .56)
    const y = (s.setY || .56) * H, g = ctx.createLinearGradient(0, y, 0, y + 60);
    g.addColorStop(0, light ? '#e8dccb' : '#3a2a1e'); g.addColorStop(1, light ? '#cdbda6' : '#1c130c');
    ctx.fillStyle = g; ctx.fillRect(-20, y, W + 40, k === 'shelf' ? 46 : H - y);
    ctx.fillStyle = light ? 'rgba(255,255,255,0.6)' : 'rgba(255,200,140,0.18)'; ctx.fillRect(-20, y, W + 40, 4);
    if (k === 'shelf') { ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(-20, y + 46, W + 40, 30); }
  }
  if (k === 'room') { // wall + floor with window light
    const y = (s.setY || .6) * H; ctx.fillStyle = light ? 'rgba(0,0,0,0.04)' : 'rgba(255,255,255,0.03)'; ctx.fillRect(0, y, W, H - y);
    ctx.strokeStyle = light ? 'rgba(0,0,0,0.08)' : 'rgba(255,255,255,0.06)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    const lg = ctx.createLinearGradient(0, 0, W, H); lg.addColorStop(0, alphaCol(s.tint || T.acc2, .18)); lg.addColorStop(.6, 'rgba(0,0,0,0)'); ctx.fillStyle = lg;
    ctx.beginPath(); ctx.moveTo(120, 0); ctx.lineTo(420, 0); ctx.lineTo(820, y); ctx.lineTo(320, y); ctx.closePath(); ctx.fill();
  }
  if (k === 'rays') { // light shafts from above
    for (let i = 0; i < 5; i++) { const x = W * (.15 + i * .18) + Math.sin(t * .3 + i) * 30; const g = ctx.createLinearGradient(x, 0, x + 160, H * .7); g.addColorStop(0, alphaCol(s.tint || '#ffffff', .10)); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 70, 0); ctx.lineTo(x + 260, H * .7); ctx.lineTo(x + 120, H * .7); ctx.closePath(); ctx.fill(); }
  }
}
function contactShadow(e, sc) { // soft ellipse under grounded objects
  const gy = e.groundY ?? 0; ctx.save(); ctx.translate(0, gy); ctx.scale(1, .22);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 220); g.addColorStop(0, `rgba(0,0,0,${D.theme === 'light' ? .18 : .45})`); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 220, 0, 7); ctx.fill(); ctx.restore();
}

// ---------------------------------------------------------------- scene
function drawScene(t, i) {
  const s = SC[i], next = SC[i + 1];
  const outK = next ? (s.exit === 'cut' ? (t >= next.t0 ? 1 : 0) : clamp((t - (next.t0 - .14)) / .26)) : 0; if (outK >= 1) return;
  const sd = s.t1 - s.t0, p = clamp((t - s.t0) / Math.max(1, sd));
  ctx.save();
  // camera: slow push, exit = zoom-through or whip
  const cz = 1 + (s.cam === 'still' ? 0 : s.cam === 'out' ? .06 * (1 - p) : .045 * p) + .25 * easeIO(outK) * (s.exit === 'whip' ? 0 : 1);
  const wx = s.exit === 'whip' ? -W * 1.1 * easeIO(outK) : 0;
  const sway = D.sway === false ? 0 : 1;
  ctx.translate(W / 2 + wx + sway * noise1(t * .25, 'cx') * 10, 900 + sway * noise1(t * .2, 'cy') * 8); ctx.rotate(sway * noise1(t * .15, 'cr') * .004); ctx.scale(cz, cz); ctx.translate(-W / 2, -900);
  ctx.globalAlpha = 1 - (s.exit === 'whip' ? 0 : easeOut(outK));
  drawSet(s, t);
  for (const e of s.els || []) {
    const at = s.t0 + (e._at ?? e.at ?? 0); let lt = t - at;
    if (lt < 0) { if (i === 0 && (e._at ?? e.at ?? 0) <= 0 && e.from === 'none') lt = 0; else continue; }
    let ex = 1;
    if (e.until !== undefined && t > s.t0 + e.until) { ex = 1 - easeOut((t - s.t0 - e.until) / .28); if (ex <= 0) continue; }
    const o = enter(e, lt); o.sc *= e.until !== undefined && ex < 1 ? (e.exit === 'grow' ? 2 - ex : ex) : 1; o.a *= ex;
    ctx.save();
    if (e.mode === 'full') { ctx.globalAlpha *= o.a; V[e.v](e, lt, t, sd); ctx.restore(); continue; }
    const x = (e.x ?? .5) * W + o.dx + (e.float ? Math.sin(t * 1.3 + (e.y || 0) * 7) * 8 : 0);
    const y = (e.y ?? .42) * H + o.dy + (e.float ? Math.cos(t * 1.1 + (e.x || 0) * 5) * 12 : 0);
    ctx.translate(x, y); ctx.rotate(o.rot + (e.rot && e.from !== 'slam' ? e.rot * Math.PI / 180 : 0));
    const sc = (e.s || 1) * o.sc; ctx.scale(sc, sc); ctx.globalAlpha *= o.a;
    if (e.shake) { const k = Math.max(0, 1 - lt / .5); ctx.translate(Math.sin(t * 60) * 16 * k, Math.cos(t * 47) * 10 * k); }
    if (e.ground) contactShadow(e);
    if (V[e.v]) V[e.v](e, lt, t, sd, e);
    ctx.restore();
  }
  ctx.restore();
}

// ---------------------------------------------------------------- captions
const CH = []; (function chunk() {
  let cur = [];
  const flush = () => { if (cur.length) CH.push(cur); cur = []; };
  for (const w of WORDS) {
    const len = cur.reduce((a, x) => a + x.w.length + 1, 0);
    if (cur.length && (cur.length >= 3 || len + w.w.length > 17 || w.si !== cur[0].si)) flush();
    cur.push(w); if (/[.!?…]$/.test(w.w)) flush();
  }
  flush();
})();
function captions(t) {
  if (!CH.length || D.captions === false || D.captions === 'none' || D.captions === 'off') return;
  const cs = SC[sceneAt(t)]; if ((cs.els || []).some((e) => e.v === 'text' && !e.keepCaps && t >= cs.t0 + (e._at ?? e.at ?? 0))) return;
  let ci = -1; for (let k = 0; k < CH.length; k++) if (t >= CH[k][0].t0 - .06) ci = k;
  if (ci < 0) return; const c = CH[ci], end = Math.min(CH[ci + 1] ? CH[ci + 1][0].t0 - .06 : 1e9, c[c.length - 1].t1 + (CH[ci + 1] ? 1.2 : .6)); // long pauses (tests) hide the caption
  if (t > end) return;
  const lt = t - c[0].t0 + .06, k = spring(lt, 16, 9), sc = .7 + .3 * k;
  const y = (SC[sceneAt(t)].capY || T.capY);
  font(T.cap, T.capSize, D.theme === 'neon' ? 900 : (D.theme === 'doodle' ? 700 : ''));
  const toks = c.map((w) => (T.upper ? w.w.toUpperCase() : w.w).replace(/[«»"]/g, ''));
  const sp = T.capSize * .28, widths = toks.map(textW), total = widths.reduce((a, b) => a + b, 0) + sp * (toks.length - 1);
  const lines = total > 900 ? [[0, Math.ceil(toks.length / 2)], [Math.ceil(toks.length / 2), toks.length]] : [[0, toks.length]];
  ctx.save(); ctx.translate(W / 2, y); ctx.scale(sc, sc); ctx.globalAlpha = clamp(lt / .08);
  lines.forEach(([a, b], li) => {
    const lw = widths.slice(a, b).reduce((x, y) => x + y, 0) + sp * (b - a - 1); let x = -lw / 2;
    const ly = (li - (lines.length - 1) / 2) * T.capSize * 1.08;
    for (let i = a; i < b; i++) {
      const w = c[i], active = t >= w.t0 - .04 && t < w.t1 + .05, accent = w.hl || active;
      ctx.textAlign = 'left';
      if (D.theme !== 'light' && D.theme !== 'doodle') { ctx.lineWidth = T.capSize * .16; ctx.strokeStyle = 'rgba(0,0,0,0.85)'; ctx.lineJoin = 'round'; ctx.strokeText(toks[i], x, ly); }
      ctx.fillStyle = w.hl ? T.acc : active ? (D.theme === 'light' || D.theme === 'doodle' ? T.acc : '#ffffff') : (D.theme === 'light' || D.theme === 'doodle' ? T.fg : (D.dimInactive ? '#d8d8d8' : '#ffffff'));
      if (active && !w.hl && D.theme !== 'light' && D.theme !== 'doodle') ctx.fillStyle = T.capActive || '#ffffff';
      if (w.hl && D.theme !== 'light' && D.theme !== 'doodle') glow(alphaCol(T.acc, .5), 26);
      ctx.fillText(toks[i], x, ly); noGlow(); x += widths[i] + sp;
    }
  });
  ctx.restore();
}

// ---------------------------------------------------------------- fist + placket (15.12.2026)
function fistHand(c, o) { // doodle back of a right hand, fingers up; c 0 open palm .. 1 tight fist. o: {ball, numb, t, col}
  const ink = INKC(), col = o.col || '#ffd9b8', t = o.t || 0;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.fillStyle = col;
  if (o.ball) { const sq = .35 * c; ctx.save(); ctx.translate(0, -40); ctx.scale(1 + sq * .5, 1 - sq); ctx.fillStyle = '#e0452b'; ctx.beginPath(); ctx.arc(0, 0, 120, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = alphaCol('#ffffff', .35); ctx.beginPath(); ctx.arc(-40, -45, 32, 0, 7); ctx.fill(); ctx.restore(); ctx.fillStyle = col; }
  // fingers: shorten into a curled row of knuckles
  HAND_F.forEach(([x, L], i) => {
    const len = L * (1 - .8 * c) + 18 * c, wob = o.numb ? Math.sin(t * 9 + i * 1.7) * 7 : 0;
    ctx.save(); ctx.translate(x + wob, 10); ctx.rotate((i - 1.5) * .05 * (1 - c));
    rr(-31, -len, 62, len + 40, 31); ctx.fill(); ctx.stroke();
    if (c < .55) { ctx.save(); ctx.globalAlpha *= 1 - c / .55; ctx.lineWidth = 5; for (const k of [.38, .7]) { ctx.beginPath(); ctx.moveTo(-14, -len * k); ctx.quadraticCurveTo(0, -len * k - 8, 14, -len * k); ctx.stroke(); }
      ctx.fillStyle = alphaCol('#ffffff', .6); rr(-17, -len + 10, 34, 34, 12); ctx.fill(); ctx.restore(); }
    else { ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-22, -len + 34); ctx.quadraticCurveTo(0, -len + 48, 22, -len + 34); ctx.stroke(); }
    ctx.restore(); ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.fillStyle = col;
  });
  // palm + wrist
  rr(-158, -10, 316, 290, 80); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-110, 270); ctx.lineTo(-106, 350); ctx.moveTo(110, 270); ctx.lineTo(106, 350); ctx.stroke();
  ctx.fillRect(-100, 262, 200, 90);
  ctx.lineWidth = 5; HAND_F.forEach(([x]) => { ctx.beginPath(); ctx.arc(x, 22, 16, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); });
  // thumb: sticks out to the left when open, folds across the fingers when closed
  ctx.lineWidth = 9; ctx.save(); ctx.translate(-130, 120 - 70 * c); ctx.rotate(lerp(2.45, 4.45, c)); rr(-34, -10, 68, lerp(190, 170, c), 34); ctx.fill(); ctx.stroke(); ctx.restore();
  if (o.numb) { ctx.strokeStyle = '#2f6fd6'; ctx.lineWidth = 6; for (let i = 0; i < 4; i++) { const [x, L] = HAND_F[i]; const y = -L * (1 - .8 * c) - 40, a = .5 + .5 * Math.sin(t * 6 + i);
      ctx.globalAlpha = .4 + .6 * a; ctx.beginPath(); ctx.moveTo(x - 24, y); for (let k = 1; k <= 4; k++) ctx.lineTo(x - 24 + k * 12, y + (k % 2 ? -14 : 0)); ctx.stroke(); } ctx.globalAlpha = 1; }
  ctx.restore();
}
function ringTimer(rem, lim, done, tr) { // countdown ring at the current origin
  const red = !done && rem <= 3; ctx.save(); ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = INKC(); ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(0, 0, tr, 0, 7); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = done ? '#18b85a' : red ? '#e0452b' : '#2f6fd6'; ctx.lineWidth = 20; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.arc(0, 0, tr - 22, -Math.PI / 2, -Math.PI / 2 + 6.283 * (done ? 1 : rem / lim)); ctx.stroke();
  const pulse = red ? 1 + .08 * Math.max(0, Math.sin((rem % 1) * Math.PI)) : 1; ctx.scale(pulse, pulse);
  ctx.fillStyle = done ? '#18b85a' : red ? '#e0452b' : INKC(); ctx.textAlign = 'center';
  if (done) { font('Hand', 64, 700); ctx.fillText('СТОП', 0, 22); } else { font('IDB', 92); ctx.fillText(String(Math.ceil(rem)), 0, 32); }
  ctx.restore();
}
V.fist = (e, lt, t) => { // doodle grip-and-release test. mode hand (default): back of the right hand, c 0 open .. 1 fist (number or [[sec, v]]),
  // speed (fist cycles per sec; overrides c, starts open), reps: true «×N» counter of closed fists (n0, rx, ry, rsize), timer: true ring countdown (t0 elapsed, limit 10, tx, ty, tr), done: true (green СТОП),
  // flip: true (left hand), numb: true (blue tingle zigzags, fingers wobble), ball: true (red soft ball squeezed), mark + markAt.
  // mode neck: profile head + cervical spine, cord in yellow; pinch 0..1 (or [[sec, v]]): red squeeze between vertebrae and a dashed nerve line flashing down to the hand.
  if ((e.mode || 'hand') === 'neck') { const p = kfv(e.pinch, 0, lt), ink = INKC();
    ctx.save(); ctx.translate(-60, -250); eyeHead(); ctx.restore();
    ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (let i = 0; i < 7; i++) { const y = -90 + i * 62, sq = i === 3 ? p * 10 : 0; ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = ink; ctx.lineWidth = 7; rr(-200 + sq, y, 150 - sq * 2, 44, 14); ctx.fill(); ctx.stroke(); }
    const pu = .5 + .5 * Math.sin(t * 6);
    ctx.strokeStyle = '#f2c230'; ctx.lineWidth = 22; ctx.beginPath(); ctx.moveTo(-30, -100); ctx.lineTo(-30, 350); ctx.stroke();
    if (p > .02) { ctx.strokeStyle = alphaCol('#e0452b', p * (.6 + .4 * pu)); ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(-40, 108, 60 + 10 * pu, 0, 7); ctx.stroke();
      ctx.fillStyle = alphaCol('#e0452b', p); ctx.beginPath(); ctx.moveTo(-10, 90); ctx.lineTo(30, 108); ctx.lineTo(-10, 126); ctx.fill();
      ctx.setLineDash([18, 14]); ctx.lineDashOffset = -t * 60; ctx.strokeStyle = alphaCol('#e0452b', p); ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-10, 120); ctx.bezierCurveTo(150, 160, 220, 260, 250, 380); ctx.stroke(); ctx.setLineDash([]);
      ctx.save(); ctx.translate(270, 470); ctx.scale(.42, .42); fistHand(.35, { numb: true, t }); ctx.restore(); }
    ctx.restore(); markBadge(e, lt, 300, -300); return; }
  let c = kfv(e.c, 0, lt), n = e.n0 || 0;
  if (e.speed) { const ph = lt * e.speed; c = .5 - .5 * Math.cos(ph * 2 * Math.PI); c = clamp((c - .1) / .8); n += Math.floor(ph + .5); }
  ctx.save(); if (e.flip) ctx.scale(-1, 1); fistHand(c, { ball: e.ball, numb: e.numb, t }); ctx.restore();
  if (e.reps) { const k = e.speed ? spring(((lt * e.speed + .5) % 1) / e.speed, 18, 8) : 1; ctx.save(); ctx.translate(e.rx ?? 290, e.ry ?? -120); ctx.scale(.85 + .15 * k, .85 + .15 * k);
    font('Hand', e.rsize || 120, 700); ctx.textAlign = 'center'; ctx.lineWidth = 14; ctx.strokeStyle = '#fbf7ee'; ctx.strokeText('×' + n, 0, 0); ctx.fillStyle = '#e0452b'; ctx.fillText('×' + n, 0, 0); ctx.restore(); }
  if (e.timer) { const lim = e.limit || 10, rem = Math.max(0, lim - (e.t0 || 0) - lt); ctx.save(); ctx.translate(e.tx ?? -300, e.ty ?? -330); ringTimer(rem, lim, e.done || rem <= 0, e.tr || 100); ctx.restore(); }
  markBadge(e, lt, 300, -330);
};
function shirtFront(o, lt, t) { // o: {side 'm'|'w', fasten 0..1, color, hl, hlAt, hand, handX, handUnder, wind}; drawn around (0,0), ~640 x 800
  const ink = '#2a2622', col = o.color || (o.side === 'w' ? '#f3b3c2' : '#9cc3ee'), dk = o.side === 'w' ? '#d98ea2' : '#6f98c8';
  const f = clamp(o.fasten ?? 1), edge = lerp(110, -55, f), top = -380, bot = 400;
  ctx.save(); if (o.side === 'w') ctx.scale(-1, 1); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  const body = () => { ctx.beginPath(); ctx.moveTo(-130, top); ctx.lineTo(-300, top + 50); ctx.lineTo(-420, top + 330); ctx.lineTo(-330, top + 380); ctx.lineTo(-270, top + 250); ctx.lineTo(-270, bot); ctx.lineTo(270, bot); ctx.lineTo(270, top + 250); ctx.lineTo(330, top + 380); ctx.lineTo(420, top + 330); ctx.lineTo(300, top + 50); ctx.lineTo(130, top); ctx.closePath(); };
  // under panel (buttons side) = whole body
  ctx.save(); ctx.shadowColor = 'rgba(30,40,80,0.25)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 18; ctx.fillStyle = dk; body(); ctx.fill(); ctx.restore();
  ctx.fillStyle = col; body(); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.stroke();
  if (f < .98) { ctx.fillStyle = '#ffd9b8'; ctx.beginPath(); ctx.moveTo(-20, top + 40); ctx.lineTo(edge, top + 40); ctx.lineTo(edge, bot - 2); ctx.lineTo(-20, bot - 2); ctx.fill(); } // skin in the gap
  // hand slipping under the flap
  const hand = () => { if (!o.hand) return; const hx = lerp(-700, -90, clamp(o.handX ?? 1)), hy = 60;
    ctx.save(); ctx.translate(hx, hy); ctx.fillStyle = '#7d8aa0'; ctx.strokeStyle = ink; ctx.lineWidth = 7; rr(-520, -70, 420, 140, 30); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#f2c4a8'; ctx.beginPath(); ctx.moveTo(-110, -60); ctx.lineTo(60, -56); ctx.quadraticCurveTo(110, -40, 110, 0); ctx.quadraticCurveTo(110, 40, 60, 56); ctx.lineTo(-110, 60); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(-20, -70, 50, 22, -.3, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore(); };
  if (o.handUnder) hand();
  // flap panel: from the right side out to the free edge, with a placket strip and buttonholes
  ctx.save(); ctx.shadowColor = 'rgba(30,40,80,0.3)'; ctx.shadowBlur = 24; ctx.shadowOffsetX = -10; ctx.fillStyle = col;
  ctx.beginPath(); ctx.moveTo(edge, top + 30); ctx.lineTo(130, top); ctx.lineTo(300, top + 50); ctx.lineTo(420, top + 330); ctx.lineTo(330, top + 380); ctx.lineTo(270, top + 250); ctx.lineTo(270, bot); ctx.lineTo(edge, bot); ctx.closePath(); ctx.fill(); ctx.restore();
  ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(edge, top + 30); ctx.lineTo(edge, bot); ctx.stroke();
  ctx.strokeStyle = alphaCol(ink, .35); ctx.lineWidth = 4; ctx.setLineDash([12, 10]); ctx.beginPath(); ctx.moveTo(edge + 64, top + 40); ctx.lineTo(edge + 64, bot - 10); ctx.stroke(); ctx.setLineDash([]);
  const ys = [top + 110, top + 230, top + 350, top + 470, top + 590, top + 710];
  // collar
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(-140, top - 10); ctx.lineTo(-10, top + 90); ctx.lineTo(-60, top + 120); ctx.lineTo(-170, top + 40); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(140, top - 10); ctx.lineTo(10, top + 90); ctx.lineTo(60, top + 120); ctx.lineTo(170, top + 40); ctx.closePath(); ctx.fill(); ctx.stroke();
  if (!o.handUnder) hand();
  // buttons (sewn on the under panel at x -30) and holes on the flap at edge+32
  ys.forEach((y) => { ctx.strokeStyle = alphaCol(ink, .7); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(edge + 18, y); ctx.lineTo(edge + 48, y); ctx.stroke(); });
  const hk = o.hl && lt >= (o.hlAt || 0) ? clamp((lt - (o.hlAt || 0)) / .4) : 0, pu = .5 + .5 * Math.sin(t * 6);
  ys.forEach((y, i) => { const bx = -30; ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = '#6d675c'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(bx, y, 20, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#6d675c'; for (const [ox, oy] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) { ctx.beginPath(); ctx.arc(bx + ox, y + oy, 3, 0, 7); ctx.fill(); }
    if (hk > 0) { ctx.save(); ctx.globalAlpha *= hk; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 8; glow('rgba(255,90,31,.8)', 24); ctx.beginPath(); ctx.arc(bx, y, 38 + 5 * pu, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); } });
  if (o.wind) { ctx.strokeStyle = alphaCol('#2f6fd6', .8); ctx.lineWidth = 9; for (let i = 0; i < 4; i++) { const y = top + 180 + i * 140, ph = ((t * .9 + i * .27) % 1);
      const x0 = lerp(700, -500, ph); ctx.globalAlpha = Math.sin(ph * Math.PI); ctx.beginPath(); ctx.moveTo(x0, y); ctx.quadraticCurveTo(x0 - 90, y - 30, x0 - 180, y); ctx.stroke(); } ctx.globalAlpha = 1; }
  ctx.restore();
}
V.placket = (e, lt, t) => { // shirt front (light theme): side m (buttons on the wearer's right, viewer's left) | w (mirrored); all values number or [[sec, v]].
  // fasten 0 open (skin in the gap) .. 1 closed, hl + hlAt / hlAt_on (buttons glow), color, hand: true + handX 0..1 (hand from the side, 1 at the edge), handUnder: true (slides under the flap),
  // wind: true (wind lines slide over the flap edge), pair: true (two small shirts МУЖСКАЯ / ЖЕНСКАЯ side by side), label: text under a single shirt. Put y 0.44, s 0.9 (pair s 1.0).
  const side = kfv(e.side, 'm', lt), o = { side, fasten: kfv(e.fasten, 1, lt), color: e.color, hl: e.hl, hlAt: e.hlAt, hand: e.hand, handX: kfv(e.handX, 1, lt), handUnder: e.handUnder, wind: e.wind };
  if (e.pair) { for (const [sd, x, lab] of [['m', -252, e.la || 'МУЖСКАЯ'], ['w', 252, e.lb || 'ЖЕНСКАЯ']]) { ctx.save(); ctx.translate(x, -60); ctx.scale(.57, .57); shirtFront({ ...o, side: sd, color: undefined }, lt, t); ctx.restore();
      font('IDB', 50); ctx.fillStyle = '#1d1a22'; ctx.textAlign = 'center'; ctx.fillText(lab, x, 310); } return; }
  shirtFront(o, lt, t);
  if (e.label) { font('IDB', 56); ctx.fillStyle = '#1d1a22'; ctx.textAlign = 'center'; ctx.fillText(e.label, 0, 480); }
  markBadge(e, lt, 330, -330);
};


// ---------------------------------------------------------------- hoodie (16.12.2026)
V.hoodie = (e, lt, t) => { // hooded sweatshirt on a doodle guy, front view (light theme). All values number or [[sec, v]]:
  // hood 0 down (lies behind the neck) .. 1 up (frames the face), hands 0 hanging .. 1 both hands in the kangaroo pocket, cold 0..1 (blue face, shiver, snowflakes),
  // sew 0 no hood .. 1 hood sewn on (drops in from above with a dashed stitch line), hl: 'hood'|'pocket'|'strings' + hlAt / hlAt_on (glow ring), color (#e0452b), mood happy|calm|cold|shock (or [[sec, mood]]), noface: true (empty hoodie on a hanger), mark + markAt.
  const ink = INKC(), col = e.color || '#e0452b', dk = alphaCol('#000000', .18);
  const hood = clamp(kfv(e.hood, 0, lt)), hands = clamp(kfv(e.hands, 0, lt)), cold = clamp(kfv(e.cold, 0, lt)), mood = kfv(e.mood, cold > .5 ? 'cold' : 'happy', lt);
  const top = -200, bot = 420, pu = .5 + .5 * Math.sin(t * 6), shiv = cold > .3 && hood < .5 && hands < .5 ? Math.sin(t * 55) * 6 * cold : 0;
  const hk = e.hl && lt >= (e.hlAt || 0) ? clamp((lt - (e.hlAt || 0)) / .4) : 0;
  const ring = (draw) => { if (hk <= 0) return; ctx.save(); ctx.globalAlpha *= hk; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 10; glow('rgba(255,90,31,.8)', 26); draw(); ctx.stroke(); noGlow(); ctx.restore(); };
  ctx.save(); ctx.translate(shiv, 0); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // snow
  if (cold > .05) { ctx.fillStyle = alphaCol('#9cc3ee', cold); for (let i = 0; i < 26; i++) { const x = ((i * 157) % 1000) - 500, y = (((t * (60 + i % 5 * 18) + i * 97) % 1250)) - 650;
      ctx.beginPath(); ctx.arc(x + Math.sin(t * 2 + i) * 18, y, 7 + (i % 3) * 3, 0, 7); ctx.fill(); } }
  const hy = lerp(top + 10, top - 190, hood), hs = lerp(.78, 1, hood); // hood centre and scale
  // hood back (behind the head)
  const sew = clamp(kfv(e.sew, 1, lt));
  if (sew > 0) { ctx.save(); ctx.globalAlpha *= clamp(sew * 2); ctx.translate(0, hy - (1 - sew) * 260); ctx.scale(hs * (.6 + .4 * sew), hs * (.6 + .4 * sew)); ctx.fillStyle = col; ctx.strokeStyle = ink; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.ellipse(0, -10, 190, 205, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = dk; ctx.beginPath(); ctx.ellipse(0, -10, 150, 165, 0, 0, 7); ctx.fill();
  if (sew < 1) { ctx.strokeStyle = alphaCol(ink, .7); ctx.lineWidth = 6; ctx.setLineDash([16, 12]); ctx.beginPath(); ctx.ellipse(0, -10, 205, 220, 0, 0, 7); ctx.stroke(); ctx.setLineDash([]); }
  ctx.restore(); }
  // body
  const body = () => { ctx.beginPath(); ctx.moveTo(-120, top); ctx.quadraticCurveTo(-260, top + 10, -300, top + 90); ctx.lineTo(-300, bot); ctx.lineTo(300, bot); ctx.lineTo(300, top + 90); ctx.quadraticCurveTo(260, top + 10, 120, top); ctx.closePath(); };
  ctx.save(); ctx.shadowColor = 'rgba(30,40,80,0.25)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 18; ctx.fillStyle = col; body(); ctx.fill(); ctx.restore();
  ctx.fillStyle = col; body(); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.stroke();
  ctx.fillStyle = dk; rr(-300, bot - 60, 600, 60, 0); ctx.fill(); ctx.strokeStyle = alphaCol(ink, .35); ctx.lineWidth = 4; for (let x = -280; x < 300; x += 26) { ctx.beginPath(); ctx.moveTo(x, bot - 56); ctx.lineTo(x, bot - 4); ctx.stroke(); }
  // sleeves: shoulder -> elbow -> cuff; hands pull the cuffs into the pocket
  for (const sg of [-1, 1]) { const sx = 285 * sg, sy = top + 90, ex = lerp(345, 300, hands) * sg, ey = lerp(130, 120, hands), cx = lerp(330, 150, hands) * sg, cy = lerp(360, 250, hands);
    ctx.strokeStyle = ink; ctx.lineWidth = 112; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.quadraticCurveTo(ex, ey, cx, cy); ctx.stroke();
    ctx.strokeStyle = col; ctx.lineWidth = 96; ctx.stroke();
    if (hands < .7) { ctx.save(); ctx.globalAlpha *= 1 - hands / .7; ctx.fillStyle = cold > .5 ? '#c9d8f0' : '#ffd9b8'; ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(cx, cy + 62, 40, 0, 7); ctx.fill(); ctx.stroke();
      ctx.fillStyle = dk; rr(cx - 50, cy + 2, 100, 30, 10); ctx.fill(); ctx.restore(); } }
  // kangaroo pocket (drawn over the cuffs)
  const pk = () => { ctx.beginPath(); ctx.moveTo(-170, 170); ctx.lineTo(170, 170); ctx.lineTo(225, 320); ctx.lineTo(-225, 320); ctx.closePath(); };
  ctx.fillStyle = col; pk(); ctx.fill(); ctx.fillStyle = alphaCol('#000000', .08); pk(); ctx.fill(); ctx.strokeStyle = ink; ctx.lineWidth = 7; pk(); ctx.stroke();
  ctx.strokeStyle = alphaCol(ink, .45); ctx.lineWidth = 4; ctx.setLineDash([12, 10]); ctx.beginPath(); ctx.moveTo(-150, 186); ctx.lineTo(150, 186); ctx.stroke(); ctx.setLineDash([]);
  ctx.fillStyle = alphaCol('#000000', .35); for (const sg of [-1, 1]) { ctx.beginPath(); ctx.moveTo(170 * sg, 172); ctx.quadraticCurveTo(178 * sg, 250, 223 * sg, 316); ctx.lineTo(205 * sg, 316); ctx.quadraticCurveTo(160 * sg, 250, 158 * sg, 176); ctx.fill(); }
  if (hands > .7) { ctx.fillStyle = alphaCol('#000000', .1); ctx.beginPath(); ctx.ellipse(0, 250, 150, 40, 0, 0, 7); ctx.fill(); } // bulge of hands
  if (e.hl === 'pocket') ring(() => { pk(); });
  // head
  if (!e.noface) { ctx.save(); ctx.translate(0, top - 170); const skin = mood === 'cold' ? '#c9d8f0' : '#ffd9b8';
    ctx.fillStyle = skin; ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.fillRect(-45, 70, 90, 110); ctx.beginPath(); ctx.ellipse(0, 0, 118, 132, 0, 0, 7); ctx.fill(); ctx.stroke();
    if (hood < .6) { ctx.fillStyle = '#e8b04a'; ctx.beginPath(); ctx.ellipse(0, -78, 122, 66, 0, Math.PI, 0); ctx.fill(); ctx.stroke(); }
    ctx.fillStyle = ink; const eo = mood === 'shock' ? 18 : 13;
    if (mood === 'calm') { ctx.lineWidth = 7; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(42 * sg, -6, 16, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); } }
    else for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(42 * sg, -8, eo, 0, 7); ctx.fill(); }
    ctx.lineWidth = 7; ctx.beginPath();
    if (mood === 'cold') { for (let k = 0; k <= 6; k++) ctx.lineTo(-40 + k * 13, 58 + (k % 2 ? -8 : 6)); ctx.stroke();
      ctx.strokeStyle = '#2f6fd6'; ctx.lineWidth = 6; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.moveTo(150 * sg, -30); ctx.lineTo(175 * sg, -10); ctx.moveTo(152 * sg, 20); ctx.lineTo(180 * sg, 30); ctx.stroke(); } }
    else if (mood === 'shock') { ctx.ellipse(0, 60, 22, 30, 0, 0, 7); ctx.stroke(); }
    else { ctx.arc(0, 32, 42, .2 * Math.PI, .8 * Math.PI); ctx.stroke(); }
    ctx.fillStyle = alphaCol('#ff6b6b', mood === 'cold' ? .0 : .35); for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(72 * sg, 30, 20, 0, 7); ctx.fill(); }
    ctx.restore(); }
  // hood rim in front of the head when up
  if (hood > .4) { ctx.save(); ctx.globalAlpha *= clamp((hood - .4) / .3); ctx.translate(0, hy); ctx.scale(hs, hs); ctx.strokeStyle = col; ctx.lineWidth = 46; ctx.beginPath(); ctx.ellipse(0, 10, 150, 165, 0, 0, 7); ctx.stroke();
    ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.ellipse(0, 10, 127, 142, 0, 0, 7); ctx.stroke(); ctx.restore(); }
  if (e.hl === 'hood') ring(() => { ctx.beginPath(); ctx.ellipse(0, hy - 10 * hs, 215 * hs, 230 * hs, 0, 0, 7); });
  // drawstrings
  for (const sg of [-1, 1]) { const x0 = 40 * sg, y0 = lerp(top + 20, top - 40, hood), sw = Math.sin(t * 3 + sg) * 10, x1 = x0 + sw + 6 * sg, y1 = y0 + 230;
    ctx.strokeStyle = '#fbf7ee'; ctx.lineWidth = 11; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(x0 + sw * .4, y0 + 120, x1, y1); ctx.stroke();
    ctx.strokeStyle = ink; ctx.lineWidth = 3; ctx.stroke(); ctx.fillStyle = '#6d675c'; rr(x1 - 9, y1 - 4, 18, 34, 6); ctx.fill(); }
  if (e.hl === 'strings') ring(() => { ctx.beginPath(); ctx.ellipse(0, lerp(top + 130, top + 80, hood), 110, 150, 0, 0, 7); });
  ctx.restore();
  markBadge(e, lt, 330, -360);
};


// ---------------------------------------------------------------- blink + jacket (17.12.2026)
V.blink = (e, lt, t) => { // neon eye for the «не моргайте» test. All values number or [[sec, v]]:
  // lid 0 open .. 1 closed, blinks: [sec, ...] quick blinks (0.25 s each), dry 0..1 (red veins + tear film breaks into dark spots + sparkle stops), look: [x, y] pupil shift -1..1,
  // timer: true count-up seconds above the eye (t0 start offset in sec, stop: freeze at sec, goal 10: number turns green from goal), film: true (blue tear-film sheen, spread by each blink),
  // phone: true (phone glowing under the eye, eye reflects it). Put y 0.45, s 1.0 (eye ~760 wide).
  const c = e.color || T.acc, hot = '#ff2b55', dry = clamp(kfv(e.dry, 0, lt)), sd = hash(e.id || 'eye');
  let lid = clamp(kfv(e.lid, 0, lt)); (e.blinks || []).forEach((b) => { const k = (lt - b) / .25; if (k >= 0 && k <= 1) lid = Math.max(lid, Math.sin(k * Math.PI)); });
  const lk = e.look === undefined ? [0, 0] : Array.isArray(e.look[0]) ? kfv(e.look, [0, 0], lt) : e.look, W2 = 380, H2 = 190;
  const eyePath = (op) => { ctx.beginPath(); ctx.moveTo(-W2, 0); ctx.bezierCurveTo(-W2 * .45, -H2 * 1.35 * op, W2 * .45, -H2 * 1.35 * op, W2, 0); ctx.bezierCurveTo(W2 * .45, H2 * 1.35, -W2 * .45, H2 * 1.35, -W2, 0); ctx.closePath(); };
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  if (e.phone) { ctx.save(); ctx.translate(0, 470); glow(alphaCol(c, .8), 50); ctx.fillStyle = '#0d0a1e'; ctx.strokeStyle = c; ctx.lineWidth = 8; rr(-120, -60, 240, 400, 34); ctx.fill(); ctx.stroke(); noGlow();
    const g = ctx.createLinearGradient(0, -40, 0, 330); g.addColorStop(0, alphaCol(c, .55)); g.addColorStop(1, alphaCol(T.acc2, .45)); ctx.fillStyle = g; rr(-100, -36, 200, 350, 22); ctx.fill();
    ctx.strokeStyle = alphaCol(c, .25); ctx.lineWidth = 6; ctx.setLineDash([14, 18]); ctx.lineDashOffset = -t * 80; ctx.beginPath(); ctx.moveTo(0, -70); ctx.lineTo(0, -230); ctx.stroke(); ctx.setLineDash([]); ctx.restore(); }
  const op = 1 - lid;
  // white of the eye
  ctx.save(); eyePath(Math.max(op, .02)); ctx.clip();
  ctx.fillStyle = lerpCol('#f4f6ff', '#ffd6dc', dry * .8); ctx.fillRect(-W2, -H2 * 1.5, W2 * 2, H2 * 3);
  if (dry > .02) { const r = rng(sd); ctx.strokeStyle = alphaCol(hot, .25 + .6 * dry); ctx.lineWidth = 4; for (let k = 0; k < 14; k++) { const side = k % 2 ? 1 : -1, y0 = (r() - .5) * H2 * 1.4; let x = side * W2, y = y0; ctx.beginPath(); ctx.moveTo(x, y); const len = (.25 + .5 * r()) * dry; for (let j = 0; j < 6; j++) { x -= side * W2 * len / 6 * (1.2 + r()); y += (r() - .5) * 40; ctx.lineTo(x, y); } ctx.stroke(); } }
  // iris + pupil
  const ix = lk[0] * 90, iy = lk[1] * 50; glow(alphaCol(c, .9), 40);
  const gi = ctx.createRadialGradient(ix, iy, 20, ix, iy, 150); gi.addColorStop(0, '#0a2a5a'); gi.addColorStop(.55, c); gi.addColorStop(1, '#07214a'); ctx.fillStyle = gi; ctx.beginPath(); ctx.arc(ix, iy, 150, 0, 7); ctx.fill(); noGlow();
  ctx.fillStyle = '#05030c'; ctx.beginPath(); ctx.arc(ix, iy, 62 + 6 * Math.sin(t * 2), 0, 7); ctx.fill();
  if (e.phone) { ctx.fillStyle = alphaCol(c, .55); rr(ix + 10, iy + 30, 26, 40, 6); ctx.fill(); }
  // tear film: sheen, breaks into dark dry spots
  if (e.film || dry > 0) { const r = rng(sd + 7); ctx.fillStyle = alphaCol('#9fe8ff', .16 * (1 - dry)); ctx.fillRect(-W2, -H2 * 1.5, W2 * 2, H2 * 3);
    for (let k = 0; k < 22; k++) { const x = (r() - .5) * W2 * 1.6, y = (r() - .5) * H2 * 1.4, on = clamp((dry - k / 30) * 3); if (on <= 0) continue; ctx.fillStyle = alphaCol('#3a0612', .55 * on); ctx.beginPath(); ctx.ellipse(x, y, 16 + 22 * on, 10 + 14 * on, r() * 3, 0, 7); ctx.fill(); } }
  if (dry < .6) { ctx.fillStyle = alphaCol('#ffffff', .9 * (1 - dry)); ctx.beginPath(); ctx.ellipse(ix - 50, iy - 55, 30, 20, -.5, 0, 7); ctx.fill(); ctx.beginPath(); ctx.arc(ix + 45, iy + 40, 10, 0, 7); ctx.fill(); }
  ctx.restore();
  // lids
  glow(alphaCol(dry > .5 ? hot : c, .9), 30); ctx.strokeStyle = dry > .5 ? lerpCol(c, hot, (dry - .5) * 2) : c; ctx.lineWidth = 12;
  eyePath(Math.max(op, .02)); ctx.stroke();
  if (lid > .05) { ctx.fillStyle = '#1a1238'; ctx.beginPath(); ctx.moveTo(-W2, 0); ctx.bezierCurveTo(-W2 * .45, -H2 * 1.35, W2 * .45, -H2 * 1.35, W2, 0); ctx.bezierCurveTo(W2 * .45, -H2 * 1.35 * op, -W2 * .45, -H2 * 1.35 * op, -W2, 0); ctx.fill(); ctx.stroke(); }
  // lashes
  noGlow(); ctx.strokeStyle = alphaCol(c, .9); ctx.lineWidth = 9; for (let k = 0; k < 7; k++) { const u = .2 + k * .1, x = lerp(-W2, W2, u), yl = -H2 * 1.35 * Math.max(op, .02) * 4 * u * (1 - u) * .75; ctx.beginPath(); ctx.moveTo(x, yl); ctx.lineTo(x + (u - .5) * 60, yl - 50 - 10 * Math.sin(u * 3)); ctx.stroke(); }
  if (dry > .4) { ctx.fillStyle = alphaCol(hot, (dry - .4) * 1.5); font('Unb', 46, 800); ctx.textAlign = 'center'; const j = Math.sin(t * 40) * 3 * dry; ctx.fillText('ЖЖЁТ', -W2 + 40 + j, -H2 - 40); ctx.fillText('ЩИПЛЕТ', W2 - 60 - j, H2 + 90); }
  ctx.restore();
  if (e.timer) { const goal = e.goal ?? 10; let sec = Math.max(0, lt - (e.t0 || 0)); if (e.stop !== undefined) sec = Math.min(sec, e.stop); const n = Math.floor(sec), ok = n >= goal;
    const kk = spring((sec % 1), 20, 9); ctx.save(); ctx.translate(e.tx ?? 0, e.ty ?? -430); ctx.scale(.9 + .1 * kk, .9 + .1 * kk); const col = ok ? '#2bff88' : '#ffffff';
    glow(alphaCol(ok ? '#2bff88' : c, .9), 50); font('Unb', e.tsize || 190, 800); ctx.textAlign = 'center'; ctx.fillStyle = col; ctx.fillText(String(n), 0, 60); noGlow();
    font('Unb', 40, 800); ctx.fillStyle = alphaCol(col, .8); ctx.fillText('СЕКУНД', 0, 120);
    ctx.strokeStyle = alphaCol(c, .25); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-260, 160); ctx.lineTo(260, 160); ctx.stroke();
    const top = e.max || 20, px = lerp(-260, 260, clamp(sec / top)); ctx.strokeStyle = col; glow(col, 20); ctx.beginPath(); ctx.moveTo(-260, 160); ctx.lineTo(px, 160); ctx.stroke(); noGlow();
    const gx = lerp(-260, 260, goal / top); ctx.fillStyle = '#2bff88'; ctx.fillRect(gx - 4, 140, 8, 40); ctx.restore(); }
  markBadge(e, lt, 320, -300);
};

V.jacket = (e, lt, t) => { // suit jacket front (light theme). n 2|3 buttons; fasten: [b0, b1, (b2)] each 0..1 or [[sec, [..]]] (top first); belly 0..1 (number or [[sec, v]]) widens the waist;
  // pull 0..1 strain wrinkles around the lowest fastened button; hl: index of a button to ring (hlAt); pop: sec when the lowest button bursts off (flies away); color (navy), sit: true (hem flares up).
  // labels: [text per button] shown right of each button from labAt[i] seconds (or all at 0). Put y 0.45, s 0.95 (~760 x 900).
  const ink = '#1d1a22', col = e.color || '#2f4a7a', dk = hexMix(col, '#000000', .25), n = e.n || 2;
  const ys = n === 3 ? [-40, 90, 220] : [60, 210];
  const fz = (e.fasten === undefined ? (n === 3 ? [1, 1, 0] : [1, 0]) : Array.isArray(e.fasten[0]) ? kfv(e.fasten, null, lt) : e.fasten).slice().map((v) => clamp(v)), belly = clamp(kfv(e.belly, 0, lt)), pull = clamp(kfv(e.pull, 0, lt));
  const popK = e.pop !== undefined ? clamp((lt - e.pop) / .7) : 0; if (popK > 0) fz[n - 1] = 0;
  let lastF = -1; fz.forEach((v, i) => { if (v > .5) lastF = i; });
  const splitY = lastF >= 0 ? ys[lastF] : ys[0] - 120, top = -400, hem = 430 - (e.sit ? 40 : 0);
  const bw = (y) => 280 + (y > -60 ? belly * 120 * Math.sin(clamp((y + 60) / 520) * Math.PI) : 0);
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // trousers + shirt behind
  if (e.legs) { ctx.fillStyle = '#3a3f4a'; ctx.fillRect(-200, hem - 60, 400, 140); ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.strokeRect(-200, hem - 60, 400, 140); }
  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.moveTo(-150, top); ctx.lineTo(150, top); ctx.lineTo(160, hem); ctx.lineTo(-160, hem); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#ffffff'; ctx.strokeStyle = ink; ctx.beginPath(); ctx.moveTo(-70, top - 10); ctx.lineTo(0, top + 60); ctx.lineTo(70, top - 10); ctx.stroke();
  ctx.fillStyle = '#c23a3a'; ctx.beginPath(); ctx.moveTo(-26, top + 40); ctx.lineTo(26, top + 40); ctx.lineTo(36, splitY - 40); ctx.lineTo(0, splitY); ctx.lineTo(-36, splitY - 40); ctx.closePath(); ctx.fill(); ctx.stroke();
  // two front panels (left panel of the wearer = viewer right overlaps)
  const flare = e.sit ? 70 : 0;
  for (const sg of [-1, 1]) { ctx.save(); ctx.shadowColor = 'rgba(20,30,60,0.28)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 14; ctx.fillStyle = col;
    ctx.beginPath(); ctx.moveTo(sg * 150, top - 10); ctx.lineTo(sg * 360, top + 40); ctx.lineTo(sg * 440, top + 360); ctx.lineTo(sg * 360, top + 390);
    for (let y = top + 200; y <= hem; y += 40) ctx.lineTo(sg * bw(y), y);
    const sx = sg * (lastF >= 0 ? 34 : 60), hx = sg * (62 + 40 * (1 - Math.min(1, lastF + 1)) + flare);
    ctx.lineTo(sg * (bw(hem) - 10), hem + (e.sit ? -flare * .6 : 0)); ctx.quadraticCurveTo(hx * 1.2, hem + 10, hx, hem - 20); ctx.quadraticCurveTo(sx, splitY + 120, sx * .4, splitY);
    ctx.lineTo(sg * 20, top + 40); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.stroke();
    // lapel
    ctx.fillStyle = dk; ctx.beginPath(); ctx.moveTo(sg * 150, top - 10); ctx.lineTo(sg * 240, top + 80); ctx.lineTo(sg * 190, top + 140); ctx.lineTo(sg * 30, splitY - (lastF >= 0 ? 30 : -40)); ctx.lineTo(sg * 70, top + 20); ctx.closePath(); ctx.fill(); ctx.stroke();
    // pocket
    ctx.strokeStyle = alphaCol(ink, .6); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(sg * (bw(250) - 190), 250); ctx.lineTo(sg * (bw(250) - 50), 244); ctx.stroke(); }
  // strain wrinkles
  if (pull > .02 && lastF >= 0) { const y = ys[lastF], jit = Math.sin(t * 30) * 3 * pull; ctx.strokeStyle = alphaCol(ink, .7 * pull); ctx.lineWidth = 6;
    for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { for (let k = 0; k < 2; k++) { ctx.beginPath(); ctx.moveTo(dx * (30 + k * 16), y + dy * 18); ctx.quadraticCurveTo(dx * (110 + k * 30) + jit, y + dy * (40 + k * 30), dx * (190 + k * 40), y + dy * (90 + k * 50)); ctx.stroke(); } } }
  // buttons
  const hk = e.hl !== undefined && lt >= (e.hlAt || 0) ? clamp((lt - (e.hlAt || 0)) / .4) : 0, pu = .5 + .5 * Math.sin(t * 6);
  ys.forEach((y, i) => { const f = fz[i], open = f < .5; let bx = open ? -72 : 0, by = y, rot = 0, al = 1;
    if (i === n - 1 && popK > 0) { bx = -72 - popK * 420; by = y - Math.sin(popK * Math.PI) * 260 + popK * 200; rot = popK * 12; al = 1 - Math.max(0, popK - .8) * 5; }
    if (open) { ctx.strokeStyle = alphaCol(ink, .8); ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(30, y); ctx.lineTo(70, y); ctx.stroke(); }
    ctx.save(); ctx.globalAlpha = al; ctx.translate(bx, by); ctx.rotate(rot); ctx.fillStyle = '#20202a'; ctx.strokeStyle = ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(0, 0, 24, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#5a5a6a'; for (const [a, b] of [[-7, -7], [7, -7], [-7, 7], [7, 7]]) { ctx.beginPath(); ctx.arc(a, b, 3.5, 0, 7); ctx.fill(); } ctx.restore();
    if (hk > 0 && e.hl === i) { ctx.strokeStyle = alphaCol('#e0452b', hk * (.6 + .4 * pu)); ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(bx, y, 54 + 8 * pu, 0, 7); ctx.stroke(); }
    if (e.labels && e.labels[i]) { const la = (e.labAt || [])[i] ?? 0; if (lt >= la) { const k = spring(lt - la); ctx.save(); ctx.translate(250, y); ctx.scale(k, k);
      const txt = e.labels[i], red = /НИКОГДА/.test(txt), grn = /ВСЕГДА/.test(txt); font('IDB', 50); const w = textW(txt) + 50; ctx.fillStyle = red ? '#e0452b' : grn ? '#18b85a' : '#f08c1a'; rr(-30, -40, w, 80, 40); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.textAlign = 'left'; ctx.fillText(txt, -5, 18); ctx.strokeStyle = alphaCol(ink, .5); ctx.lineWidth = 5; ctx.setLineDash([10, 10]); ctx.beginPath(); ctx.moveTo(-30, 0); ctx.lineTo(-200, 0); ctx.stroke(); ctx.setLineDash([]); ctx.restore(); } } });
  ctx.restore();
  markBadge(e, lt, 330, -340);
};

// ---------------------------------------------------------------- pinch + parka (18.12.2026)
V.pinch = (e, lt, t) => { // doodle skin pinch test on the back of a hand (fingers up). All values number or [[sec, v]]:
  // tent 0 flat .. 1 skin fold standing up (a «домик»), grip 0 .. 1 thumb + index of the other hand come down and pinch the fold,
  // timer: 'down' ring countdown (limit 5, t0, tx, ty, tr) | 'up' stopwatch «1,4 с» (t0 start, stop freeze sec, tx, ty, tsize), done: true (ring shows СТОП),
  // fibers 0..1 zoom circle above the hand with skin springs (collagen/elastin), age 0 young tight springs .. 1 loose sagging and broken, fx/fy circle centre,
  // hl: true glow ring around the fold (hlAt / hlAt_on), mark + markAt. Hand lies flat (fingers left, wrist right, ~950 wide), fold at the centre. Put y 0.5, s 1.0.
  const ink = INKC(), tent = clamp(kfv(e.tent, 0, lt)), grip = clamp(kfv(e.grip, 0, lt)), fib = clamp(kfv(e.fibers, 0, lt)), age = clamp(kfv(e.age, 0, lt)), pu = .5 + .5 * Math.sin(t * 6);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.save(); ctx.translate(-135, 0); ctx.rotate(-Math.PI / 2); fistHand(0, { t }); ctx.restore(); // hand lies flat: fingers left, wrist right, back of the hand centred at (0, 0)
  // skin fold
  const fy = 40, h = 130 * tent, wob = tent > .05 && grip < .3 ? Math.sin(t * 9) * 2 * tent : 0;
  if (tent > .01) { ctx.fillStyle = alphaCol('#000000', .12 * tent); ctx.beginPath(); ctx.ellipse(0, fy + 8, 120, 16, 0, 0, 7); ctx.fill();
    ctx.fillStyle = '#ffcfa8'; ctx.strokeStyle = ink; ctx.lineWidth = 8;
    ctx.beginPath(); ctx.moveTo(-125, fy); ctx.quadraticCurveTo(-70, fy - h * .15, -38 + wob, fy - h); ctx.quadraticCurveTo(0, fy - h - 14 * tent, 38 + wob, fy - h); ctx.quadraticCurveTo(70, fy - h * .15, 125, fy); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = alphaCol(ink, .45); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-60, fy - 6); ctx.quadraticCurveTo(-24, fy - h * .55, 0, fy - h * .8); ctx.moveTo(60, fy - 6); ctx.quadraticCurveTo(24, fy - h * .55, 0, fy - h * .8); ctx.stroke(); }
  // the other hand pinching from above: thumb on the left of the fold, index on the right
  if (grip > .01) { const dy = (1 - grip) * -560, gx = lerp(95, 46, grip), gy = fy - h + 20 + dy; ctx.save(); ctx.globalAlpha *= clamp(grip * 3);
    ctx.fillStyle = '#7d8aa0'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-70, gy - 900, 140, 520, 40); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#f2c4a8'; rr(-95, gy - 420, 190, 250, 60); ctx.fill(); ctx.stroke();
    for (const sg of [-1, 1]) { ctx.save(); ctx.translate(sg * gx, gy); ctx.rotate(sg * .22); rr(-27, -200, 54, 210, 27); ctx.fill(); ctx.stroke();
      ctx.fillStyle = alphaCol('#ffffff', .6); rr(-15, -20, 30, 24, 10); ctx.fill(); ctx.fillStyle = '#f2c4a8'; ctx.restore(); }
    ctx.restore(); }
  if (e.hl && lt >= (e.hlAt || 0)) { const k = clamp((lt - (e.hlAt || 0)) / .4); ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 10; glow('rgba(255,90,31,.8)', 26);
    ctx.beginPath(); ctx.ellipse(0, fy - h * .45, 175, 70 + h * .55, 0, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
  // zoom circle with springs
  if (fib > .01) { const cx = e.fx ?? 0, cy = e.fy ?? -470, R = 250 * spring(fib, 10, 7), sd = hash(e.id || 'pinch'); ctx.save();
    ctx.strokeStyle = alphaCol(ink, .5); ctx.lineWidth = 6; ctx.setLineDash([14, 12]); ctx.beginPath(); ctx.moveTo(0, fy - h); ctx.lineTo(cx, cy + R); ctx.stroke(); ctx.setLineDash([]);
    ctx.beginPath(); ctx.arc(cx, cy, Math.max(1, R), 0, 7); ctx.fillStyle = '#ffe3d3'; ctx.fill(); ctx.save(); ctx.clip();
    const r = rng(sd); for (let i = 0; i < 6; i++) { const y = cy - 190 + i * 76, broken = age > .25 && i % 2 === 1 && i / 6 < age * 1.1, col = i % 2 ? '#e0452b' : '#2f6fd6';
      const amp = lerp(26, 8, age) + Math.sin(t * 7 + i) * lerp(5, 1, age), sag = 70 * age, ncoil = Math.round(lerp(11, 6, age)); ctx.strokeStyle = col; ctx.lineWidth = 9; ctx.beginPath();
      for (let k = 0; k <= ncoil * 4; k++) { const u = k / (ncoil * 4), x = cx - 300 + u * 600; if (broken && u > .45 && u < .58) { ctx.stroke(); ctx.beginPath(); continue; }
        const yy = y + Math.sin(u * Math.PI) * sag + (k % 4 === 1 ? -amp : k % 4 === 3 ? amp : 0) + (r() - .5) * 3 * age; if (k === 0 || (broken && Math.abs(u - .58) < .013)) ctx.moveTo(x, yy); else ctx.lineTo(x, yy); } ctx.stroke(); }
    ctx.restore(); ctx.strokeStyle = ink; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(cx, cy, Math.max(1, R), 0, 7); ctx.stroke(); ctx.restore(); }
  ctx.restore();
  if (e.timer === 'down') { const lim = e.limit || 5, rem = Math.max(0, lim - (e.t0 || 0) - lt); ctx.save(); ctx.translate(e.tx ?? -300, e.ty ?? -330); ringTimer(rem, lim, e.done || rem <= 0, e.tr || 100); ctx.restore(); }
  if (e.timer === 'up') { let sec = Math.max(0, lt - (e.t0 || 0)); if (e.stop !== undefined) sec = Math.min(sec, e.stop); const str = sec.toFixed(1).replace('.', ',') + ' с', red = sec >= (e.warn ?? 3);
    ctx.save(); ctx.translate(e.tx ?? 0, e.ty ?? -380); font('Hand', e.tsize || 170, 700); ctx.textAlign = 'center'; ctx.lineWidth = 16; ctx.strokeStyle = '#fbf7ee'; ctx.strokeText(str, 0, 0); ctx.fillStyle = red ? '#e0452b' : '#2f6fd6'; ctx.fillText(str, 0, 0); ctx.restore(); }
  markBadge(e, lt, 300, -200);
};

function parkaHead(o, lt, t) { // o: {ruff 'sun'|'flat'|'none', fur 0..1, layers, frost, cold, breath, warm, mood, mannequin, color, wind, swirl}
  const ink = INKC(), col = o.color || '#2f6fd6', cold = clamp(o.cold || 0), frost = clamp(o.frost || 0), fur = clamp(o.fur ?? 1), ruff = o.ruff || 'sun';
  const shiv = cold > .4 ? Math.sin(t * 50) * 5 * cold : 0; ctx.save(); ctx.translate(shiv, 0); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // body / stand
  if (o.mannequin) { ctx.fillStyle = '#8a8478'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-26, 230, 52, 330, 10); ctx.fill(); ctx.stroke(); rr(-150, 540, 300, 40, 14); ctx.fill(); ctx.stroke(); }
  else { ctx.fillStyle = col; ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-200, 220); ctx.quadraticCurveTo(-400, 260, -420, 620); ctx.lineTo(420, 620); ctx.quadraticCurveTo(400, 260, 200, 220); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = alphaCol(ink, .6); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, 270); ctx.lineTo(0, 620); ctx.stroke(); ctx.setLineDash([10, 10]); ctx.beginPath(); ctx.moveTo(-14, 280); ctx.lineTo(-14, 610); ctx.moveTo(14, 280); ctx.lineTo(14, 610); ctx.stroke(); ctx.setLineDash([]); }
  // hood
  ctx.fillStyle = col; ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.beginPath(); ctx.ellipse(0, -10, 270, 300, 0, 0, 7); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#2a2530'; ctx.beginPath(); ctx.ellipse(0, 10, 185, 215, 0, 0, 7); ctx.fill();
  // warm pocket
  const warm = clamp(o.warm || 0); if (warm > .01) { const g = ctx.createRadialGradient(0, 20, 30, 0, 20, 230); g.addColorStop(0, alphaCol('#ff8a2b', .55 * warm)); g.addColorStop(1, alphaCol('#ff8a2b', 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, 10, 185, 215, 0, 0, 7); ctx.fill(); }
  // face
  const skin = o.mannequin ? '#d9d3c7' : lerpCol('#ffd9b8', '#c9d8f0', cold);
  ctx.fillStyle = skin; ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(0, 30, 125, 150, 0, 0, 7); ctx.fill(); ctx.stroke();
  if (!o.mannequin) { const mood = o.mood || (cold > .5 ? 'cold' : 'happy'); ctx.fillStyle = ink;
    if (mood === 'calm') { ctx.lineWidth = 7; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(45 * sg, 10, 16, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); } }
    else for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(45 * sg, 8, mood === 'shock' ? 18 : 13, 0, 7); ctx.fill(); }
    ctx.lineWidth = 7; ctx.beginPath();
    if (mood === 'cold') { for (let k = 0; k <= 6; k++) ctx.lineTo(-40 + k * 13, 88 + (k % 2 ? -8 : 6)); ctx.stroke(); }
    else if (mood === 'shock') { ctx.ellipse(0, 90, 22, 30, 0, 0, 7); ctx.stroke(); } else { ctx.arc(0, 62, 42, .2 * Math.PI, .8 * Math.PI); ctx.stroke(); }
    ctx.fillStyle = alphaCol(cold > .5 ? '#7fb0ff' : '#ff6b6b', .4); for (const sg of [-1, 1]) { ctx.beginPath(); ctx.arc(75 * sg, 60, 22, 0, 7); ctx.fill(); }
    ctx.fillStyle = cold > .5 ? '#ff8a8a' : '#f0b48e'; ctx.beginPath(); ctx.ellipse(0, 40, 16, 12, 0, 0, 7); ctx.fill(); }
  // ruff
  const sd = 777; let r = rng(sd); const wv = (o.wind || 0);
  if (ruff === 'sun' && fur > .01) { const L = 150 * fur, n = 110;
    for (let pass = 0; pass < 2; pass++) { r = rng(sd); for (let i = 0; i < n; i++) { const a = i / n * 6.283 + (r() - .5) * .04, len = L * (.7 + .5 * r()), sway = Math.sin(t * 4 + i) * .05 * (1 + 2 * wv) - wv * .12 * Math.cos(a);
        const x0 = Math.cos(a) * 190, y0 = 10 + Math.sin(a) * 220, x1 = Math.cos(a + sway) * (190 + len), y1 = 10 + Math.sin(a + sway) * (220 + len * 1.05);
        ctx.strokeStyle = pass === 0 ? (o.layers ? '#5d5a57' : '#6f6a62') : alphaCol(o.layers ? '#d8d4cc' : '#efe6d6', .9); ctx.lineWidth = pass === 0 ? 14 : 6;
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(pass === 0 ? x1 : lerp(x0, x1, .55) , pass === 0 ? y1 : lerp(y0, y1, .55)); if (pass === 1) { ctx.moveTo(lerp(x0, x1, .7), lerp(y0, y1, .7)); ctx.lineTo(x1, y1); } ctx.stroke(); } } }
  if (ruff === 'flat' && fur > .01) { ctx.strokeStyle = '#e9dcc6'; ctx.lineWidth = 34 * fur; ctx.beginPath(); ctx.ellipse(0, 10, 200, 230, 0, 0, 7); ctx.stroke();
    ctx.strokeStyle = alphaCol('#b8a688', .8); ctx.lineWidth = 4; for (let i = 0; i < 70; i++) { const a = i / 70 * 6.283; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 188, 10 + Math.sin(a) * 218); ctx.lineTo(Math.cos(a) * (200 + 14 * fur), 10 + Math.sin(a) * (230 + 14 * fur)); ctx.stroke(); } }
  if (o.layers && fur > .01) { r = rng(sd + 5); for (let i = 0; i < 90; i++) { const a = i / 90 * 6.283, len = 38 * fur * (.7 + .5 * r()); ctx.strokeStyle = i % 3 ? '#6b4423' : '#a8743f'; ctx.lineWidth = 11;
      ctx.beginPath(); ctx.moveTo(Math.cos(a) * 178, 10 + Math.sin(a) * 206); ctx.lineTo(Math.cos(a) * (178 + len), 10 + Math.sin(a) * (206 + len)); ctx.stroke(); } }
  ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.ellipse(0, 10, 185, 215, 0, 0, 7); ctx.stroke();
  // frost
  if (frost > .01) { r = rng(sd + 11); ctx.strokeStyle = alphaCol('#ffffff', .95); ctx.lineWidth = 5; const nf = Math.round(46 * frost);
    for (let i = 0; i < nf; i++) { const a = r() * 6.283, rad = r() < .6 ? 175 + r() * 60 : 40 + r() * 100, x = Math.cos(a) * rad * (rad > 150 ? 1 : .9), y = 30 + Math.sin(a) * rad * (rad > 150 ? 1.15 : 1.1), s = 10 + r() * 9;
      glow('rgba(160,200,255,.9)', 10); ctx.beginPath(); for (let k = 0; k < 3; k++) { const an = k * Math.PI / 3; ctx.moveTo(x - Math.cos(an) * s, y - Math.sin(an) * s); ctx.lineTo(x + Math.cos(an) * s, y + Math.sin(an) * s); } ctx.stroke(); } noGlow(); }
  if (o.fall) { r = rng(sd + 21); ctx.fillStyle = alphaCol('#ffffff', .95); for (let i = 0; i < 24; i++) { const x = (r() - .5) * 420, ph = ((t * .9 + r()) % 1), y = -40 + ph * 520; ctx.globalAlpha = 1 - ph; ctx.beginPath(); ctx.arc(x, y, 6 + r() * 6, 0, 7); ctx.fill(); } ctx.globalAlpha = 1; }
  // breath
  if (o.breath && !o.mannequin) { for (let i = 0; i < 4; i++) { const ph = ((t * .55 + i / 4) % 1); ctx.fillStyle = alphaCol('#ffffff', .75 * (1 - ph)); ctx.strokeStyle = alphaCol('#9cc3ee', .6 * (1 - ph)); ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(30 + ph * 140, 110 - ph * 160, 18 + ph * 50, 0, 7); ctx.fill(); ctx.stroke(); } }
  ctx.restore();
}
V.parka = (e, lt, t) => { // winter parka hood around a face, front view (light theme). All values number or [[sec, v]]:
  // ruff 'sun' (long fur sticking out like rays) | 'flat' (thin decorative trim) | 'none' (string or [[sec, s]]), fur 0..1 grows the fur in, layers: true (grey wolf outside + brown wolverine inside),
  // frost 0..1 (white crystals on the fur edge and cheeks), fall: true (frost bits falling off), cold 0..1 (blue face, shiver), breath: true (breath puffs), warm 0..1 (orange warm pocket in front of the face),
  // wind 0..1: blue wind lines from the left; with a 'sun' ruff they break into swirls at the fur edge, otherwise they hit the face. mannequin: true (grey head on a stand), tunnel: true (wind-tunnel walls + fan),
  // mood happy|calm|cold|shock (or [[sec, m]]), color, hl: true (glow ring around the ruff, hlAt / hlAt_on), pair: true (two small heads: left la/ruffA, right lb/ruffB; marks ma/mb 'check'|'cross' at maAt/mbAt). Put y 0.45, s 0.9.
  const o = { ruff: kfv(e.ruff, 'sun', lt), fur: kfv(e.fur, 1, lt), layers: e.layers, frost: kfv(e.frost, 0, lt), cold: kfv(e.cold, 0, lt), breath: e.breath, warm: kfv(e.warm, 0, lt), mood: kfv(e.mood, undefined, lt),
    mannequin: e.mannequin, color: e.color, wind: kfv(e.wind, 0, lt), fall: e.fall }, pu = .5 + .5 * Math.sin(t * 6), ink = INKC();
  if (e.pair) { for (const [ru, x, lab, mk, mat] of [[e.ruffA || 'sun', -250, e.la || '', e.ma, e.maAt], [e.ruffB || 'flat', 250, e.lb || '', e.mb, e.mbAt]]) { ctx.save(); ctx.translate(x, -60); ctx.scale(.5, .5); parkaHead({ ...o, ruff: ru, layers: false }, lt, t); ctx.restore();
      font('IDB', 50); ctx.fillStyle = '#1d1a22'; ctx.textAlign = 'center'; ctx.fillText(lab, x, 300); markBadge({ mark: mk, markAt: mat || 0 }, lt, x + 150, -260); } return; }
  if (e.tunnel) { ctx.fillStyle = '#dcd6ca'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-560, -620, 1120, 50, 8); ctx.fill(); ctx.stroke(); rr(-560, 640, 1120, 50, 8); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.translate(-470, 0); ctx.fillStyle = '#fbf7ee'; ctx.beginPath(); ctx.arc(0, 0, 110, 0, 7); ctx.fill(); ctx.stroke(); ctx.rotate(t * 9); ctx.fillStyle = '#8a8478';
      for (let k = 0; k < 4; k++) { ctx.rotate(Math.PI / 2); ctx.beginPath(); ctx.ellipse(0, -52, 24, 50, 0, 0, 7); ctx.fill(); } ctx.restore(); }
  parkaHead(o, lt, t);
  // wind
  if (o.wind > .01) { const blocked = o.ruff === 'sun' && o.fur > .5, stopX = blocked ? -360 : -110; ctx.lineCap = 'round';
    for (let i = 0; i < 7; i++) { const y = -300 + i * 95, ph = ((t * .7 + i * .37) % 1), head = lerp(-760, 260, ph); ctx.globalAlpha = o.wind * Math.sin(Math.min(1, ph * 1.4) * Math.PI) ;
      ctx.strokeStyle = '#2f6fd6'; ctx.lineWidth = 9; const x1 = Math.min(head, stopX + (blocked ? 0 : 0)); const x0 = Math.min(head - 220, x1);
      if (x1 > x0) { ctx.beginPath(); ctx.moveTo(x0, y); ctx.quadraticCurveTo((x0 + x1) / 2, y - 24, x1, y); ctx.stroke(); }
      if (head > stopX) { const k = clamp((head - stopX) / 300); if (blocked) { ctx.strokeStyle = alphaCol('#2f6fd6', .8 * (1 - k)); ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(stopX + 20, y, 20 + 30 * k, t * 8 + i, t * 8 + i + 4.5); ctx.stroke(); }
        else { ctx.strokeStyle = alphaCol('#2f6fd6', .7 * (1 - k)); ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(stopX, y); ctx.lineTo(stopX + 160 * k, y + (y < 30 ? -60 : 60) * k); ctx.stroke(); } } }
    ctx.globalAlpha = 1; }
  if (e.hl && lt >= (e.hlAt || 0)) { const k = clamp((lt - (e.hlAt || 0)) / .4); ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 12; glow('rgba(255,90,31,.8)', 26);
    ctx.beginPath(); ctx.ellipse(0, 10, 300 + 8 * pu, 330 + 8 * pu, 0, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
  markBadge(e, lt, 330, -330);
};


// ---------------------------------------------------------------- ear + puffer (19.12.2026)
function doodleEar(o, t) { // big doodle ear, canal at (-20, 0), ~460 x 640. o: {ink, glow 0..1}
  const ink = o.ink; ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.fillStyle = '#ffd2b0'; ctx.strokeStyle = ink; ctx.lineWidth = 11;
  ctx.beginPath(); ctx.moveTo(-120, -250); ctx.bezierCurveTo(-60, -340, 200, -340, 220, -120); ctx.bezierCurveTo(235, 20, 150, 90, 110, 170);
  ctx.bezierCurveTo(80, 230, 90, 300, 20, 320); ctx.bezierCurveTo(-60, 345, -120, 280, -110, 210); ctx.bezierCurveTo(-100, 150, -160, 120, -170, 40); ctx.bezierCurveTo(-180, -60, -170, -180, -120, -250); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 8; ctx.strokeStyle = alphaCol(ink, .75); ctx.beginPath(); ctx.moveTo(-90, -190); ctx.bezierCurveTo(-30, -265, 150, -250, 150, -110); ctx.bezierCurveTo(150, -10, 80, 40, 60, 110); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-60, 210); ctx.bezierCurveTo(-30, 170, 20, 190, 30, 240); ctx.stroke();
  ctx.fillStyle = '#e9a98a'; ctx.beginPath(); ctx.ellipse(-30, 20, 70, 95, -.2, 0, 7); ctx.fill();
  ctx.fillStyle = '#3a2420'; ctx.beginPath(); ctx.ellipse(-35, 25, 34, 46, -.2, 0, 7); ctx.fill();
  if (o.glow > .01) { ctx.strokeStyle = alphaCol('#18b85a', .8 * o.glow); ctx.lineWidth = 10; glow('rgba(24,184,90,.8)', 24); ctx.beginPath(); ctx.ellipse(-35, 25, 60 + 8 * Math.sin(t * 8), 78 + 8 * Math.sin(t * 8), -.2, 0, 7); ctx.stroke(); noGlow(); }
  ctx.restore();
}
V.ear = (e, lt, t) => { // doodle hearing test. mode 'ear' (default): big ear on the left, phone on the right, sine wave travels from the phone into the ear canal.
  // freq Hz (number or [[sec, f]]): wave gets denser, label «8 000 Гц» (label: false hides; lx, ly, lsize), play 0..1 (or [[sec, v]]): wave + speaker rings on, glow green ring in the canal,
  // step 1..steps (dots row under the ear, current one red; steps 5, sy), vol 0..1: volume slider on the phone («50%»), phones: true (headphones band over the ear),
  // mode 'cochlea': unrolled cochlea strip: entrance (high pitch, red) on the left .. far end (low, blue) on the right, hair tufts; age 0..1 (or [[sec, v]]) bends and drops the tufts from the entrance first,
  // wave: true (a sound wave runs in from the left), labels: false hides «ВХОД / ВЫСОКИЕ» and «НИЗКИЕ». hl + hlAt, mark + markAt. Put y 0.42, s 1.0.
  const ink = INKC(), pu = .5 + .5 * Math.sin(t * 6), mode = e.mode || 'ear';
  if (mode === 'cochlea') { const age = clamp(kfv(e.age, 0, lt)), x0 = -440, x1 = 470, n = 15, sd = hash(e.id || 'coch'); ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    // snail at the far left, strip unrolled to the right
    ctx.strokeStyle = ink; ctx.lineWidth = 10; ctx.fillStyle = '#ffd9c4'; ctx.beginPath(); ctx.moveTo(x0, -40); ctx.lineTo(x1, -10); ctx.quadraticCurveTo(x1 + 40, 20, x1, 50); ctx.lineTo(x0, 80); ctx.closePath(); ctx.fill(); ctx.stroke();
    const g = ctx.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, '#e0452b'); g.addColorStop(.5, '#e8a317'); g.addColorStop(1, '#2f6fd6'); ctx.fillStyle = g; rr(x0 + 10, 40, x1 - x0 - 30, 22, 10); ctx.fill();
    const r = rng(sd);
    for (let i = 0; i < n; i++) { const u = i / (n - 1), x = lerp(x0 + 40, x1 - 40, u), yb = lerp(-30, -14, u), dead = age * 1.25 - u * 1.1, bend = clamp(dead * 2.2), gone = dead > .55; if (gone) continue;
      ctx.strokeStyle = lerpCol('#e0452b', '#2f6fd6', u); ctx.lineWidth = 9; for (let k = -1; k <= 1; k++) { const sw = Math.sin(t * 5 + i + k) * .08 * (1 - bend), a = -Math.PI / 2 + k * .3 + sw + bend * 1.25, L = lerp(95, 70, u) * (1 - .35 * bend);
        ctx.beginPath(); ctx.moveTo(x + k * 8, yb); ctx.quadraticCurveTo(x + k * 8 + Math.cos(a) * L * .5 - bend * 20, yb + Math.sin(a) * L * .5, x + k * 8 + Math.cos(a) * L, yb + Math.sin(a) * L); ctx.stroke(); }
      ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(x, yb, 8, 0, 7); ctx.fill(); }
    // fallen bits
    if (age > .2) { const rr2 = rng(sd + 3); ctx.strokeStyle = alphaCol('#e0452b', .7); ctx.lineWidth = 7; for (let i = 0; i < Math.round(8 * age); i++) { const x = x0 + 40 + rr2() * 320 * age, y = 150 + rr2() * 40; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 26, y + 10); ctx.stroke(); } }
    // spiral at the entrance
    ctx.save(); ctx.translate(x0 - 20, 20); ctx.strokeStyle = ink; ctx.lineWidth = 10; ctx.beginPath(); for (let a = 0; a < 12.6; a += .1) { const rad = 90 - a * 6.2; ctx.lineTo(Math.cos(a + Math.PI) * rad, Math.sin(a + Math.PI) * rad); } ctx.stroke(); ctx.restore();
    if (e.wave) { const ph = (lt * .8) % 1, hx = lerp(x0 - 120, x1, ph); ctx.strokeStyle = alphaCol('#7a5cff', .9); ctx.lineWidth = 8; ctx.beginPath(); for (let x = Math.max(x0 - 200, hx - 260); x <= hx; x += 6) ctx.lineTo(x, -170 + Math.sin(x * .09 - t * 20) * 26 * (1 - Math.abs(x - hx + 130) / 160)); ctx.stroke(); }
    if (e.labels !== false) { font('Hand', 62, 700); ctx.textAlign = 'center'; ctx.fillStyle = '#e0452b'; ctx.fillText('высокие', x0 + 140, 260); ctx.fillStyle = '#2f6fd6'; ctx.fillText('низкие', x1 - 110, 260);
      font('Hand', 58, 700); ctx.fillStyle = alphaCol(ink, .85); ctx.fillText('вход', x0 - 20, -140); }
    if (e.hl && lt >= (e.hlAt || 0)) { const k = clamp((lt - (e.hlAt || 0)) / .4); ctx.globalAlpha *= k; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 10; glow('rgba(255,90,31,.8)', 24); ctx.beginPath(); ctx.ellipse(x0 + 120, -20, 190, 150, 0, 0, 7); ctx.stroke(); noGlow(); }
    ctx.restore(); markBadge(e, lt, 330, -260); return; }
  // ---- ear mode
  const f = kfv(e.freq, 8000, lt), play = clamp(kfv(e.play, 0, lt)), vol = e.vol !== undefined ? kfv(e.vol, .5, lt) : null; ctx.save();
  ctx.save(); ctx.translate(-230, 0); doodleEar({ ink, glow: play }, t); ctx.restore();
  if (e.phones) { ctx.save(); ctx.translate(-230, 0); ctx.strokeStyle = ink; ctx.lineWidth = 12; ctx.fillStyle = '#2a2622'; ctx.beginPath(); ctx.arc(0, -40, 330, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke(); ctx.fillStyle = '#e0452b'; rr(-60, -90, 120, 230, 50); ctx.globalAlpha *= .0; ctx.fill(); ctx.restore(); }
  // phone on the right
  ctx.save(); ctx.translate(330, 20); ctx.rotate(-.08); ctx.fillStyle = '#2a2622'; ctx.strokeStyle = ink; ctx.lineWidth = 9; rr(-110, -210, 220, 420, 34); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#fbf7ee'; rr(-92, -185, 184, 370, 20); ctx.fill();
  ctx.fillStyle = '#2a2622'; ctx.beginPath(); ctx.moveTo(-40, -50); ctx.lineTo(-10, -50); ctx.lineTo(25, -85); ctx.lineTo(25, 85); ctx.lineTo(-10, 50); ctx.lineTo(-40, 50); ctx.closePath(); ctx.fill();
  if (play > .01) { ctx.strokeStyle = alphaCol('#e0452b', play); ctx.lineWidth = 7; for (let k = 0; k < 2; k++) { ctx.beginPath(); ctx.arc(30, 0, 40 + k * 28 + 6 * Math.sin(t * 10 + k), -.7, .7); ctx.stroke(); } }
  if (vol !== null) { ctx.fillStyle = alphaCol(ink, .2); rr(-70, 130, 140, 18, 9); ctx.fill(); ctx.fillStyle = '#2f6fd6'; rr(-70, 130, 140 * vol, 18, 9); ctx.fill(); ctx.fillStyle = '#fff'; ctx.strokeStyle = ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(-70 + 140 * vol, 139, 20, 0, 7); ctx.fill(); ctx.stroke();
    font('Hand', 46, 700); ctx.fillStyle = '#2f6fd6'; ctx.textAlign = 'center'; ctx.fillText(Math.round(vol * 100) + '%', 0, 118); }
  ctx.restore();
  // the sine wave from the phone into the canal
  if (play > .01) { const xa = 210, xb = -250, cyc = f / 650; ctx.save(); ctx.beginPath(); ctx.rect(xb, -200, xa - xb, 400); ctx.clip(); ctx.strokeStyle = alphaCol('#7a5cff', play); ctx.lineWidth = f > 15000 ? 5 : 7; ctx.beginPath();
    for (let x = xb; x <= xa; x += 2) { const u = (x - xb) / (xa - xb), env = Math.sin(Math.min(1, u * 1.3) * Math.PI * .5); ctx.lineTo(x, 25 + Math.sin(u * cyc * 6.283 + t * 18) * 60 * env * play); } ctx.stroke(); ctx.restore(); }
  // label
  if (e.label !== false) { const s = Math.round(f).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' Гц'; ctx.save(); ctx.translate(e.lx ?? 0, e.ly ?? -420); font('Hand', e.lsize || 140, 700); ctx.textAlign = 'center';
    ctx.lineWidth = 16; ctx.strokeStyle = '#fbf7ee'; ctx.strokeText(s, 0, 0); ctx.fillStyle = play > .5 ? '#7a5cff' : ink; ctx.fillText(s, 0, 0); ctx.restore(); }
  // step dots
  if (e.step) { const n = e.steps || 5, st = kfv(e.step, 1, lt); for (let i = 1; i <= n; i++) { const x = (i - (n + 1) / 2) * 110, y = e.sy ?? 430, cur = Math.round(st) === i, done = i < Math.round(st);
      ctx.fillStyle = cur ? '#e0452b' : done ? ink : '#fbf7ee'; ctx.strokeStyle = ink; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(x, y, cur ? 34 + 4 * pu : 26, 0, 7); ctx.fill(); ctx.stroke();
      font('Hand', 40, 700); ctx.textAlign = 'center'; ctx.fillStyle = cur || done ? '#fbf7ee' : ink; ctx.fillText(String(i), x, y + 14); } }
  if (e.hl && lt >= (e.hlAt || 0)) { const k = clamp((lt - (e.hlAt || 0)) / .4); ctx.globalAlpha *= k; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 10; glow('rgba(255,90,31,.8)', 24); ctx.beginPath(); ctx.ellipse(-230, 0, 280, 380, 0, 0, 7); ctx.stroke(); noGlow(); }
  ctx.restore(); markBadge(e, lt, 330, -300);
};

function pufferTorso() { ctx.beginPath(); ctx.moveTo(-150, -440); ctx.quadraticCurveTo(-300, -420, -330, -330); ctx.lineTo(-320, 430); ctx.quadraticCurveTo(0, 470, 320, 430); ctx.lineTo(330, -330); ctx.quadraticCurveTo(300, -420, 150, -440); ctx.quadraticCurveTo(0, -400, -150, -440); ctx.closePath(); }
V.puffer = (e, lt, t) => { // down jacket front (light theme), ~900 x 950 around (0,0). All values number or [[sec, v]]:
  // stitch 0..1 quilting seams appear (0 = a smooth sack), quilt 'lines' (horizontal channels, default) | 'diamond' (1936 diamond quilting), xray 0..1 down clusters visible inside,
  // slide 0..1 (needs stitch 0): the down slides to the hem: top goes flat and blue, the hem bulges; thermal 0..1: warm orange channels, blue cold stripes on the seams + heat wisps leaving at the seams,
  // mode 'cross': two cut-away strips side by side: left sewn-through (seams pinched to zero, blue cold arrows), right box baffles (fabric walls, even down); la/lb labels, ma/mb marks at maAt/mbAt.
  // color, hl: true (glow on one seam: hlY local y, hlAt), mark + markAt. Put y 0.44, s 0.9.
  const ink = '#1d1a22', col = e.color || '#ff5a1f', pu = .5 + .5 * Math.sin(t * 6), sd = hash(e.id || 'puff');
  const fluff = (x, y, r, a = 1) => { ctx.globalAlpha *= a; ctx.fillStyle = '#ffffff'; ctx.strokeStyle = alphaCol('#b9b0a2', .9); ctx.lineWidth = 3; ctx.beginPath(); for (let k = 0; k < 9; k++) { const an = k / 9 * 6.283 + t * .4; ctx.lineTo(x + Math.cos(an) * r * (k % 2 ? .65 : 1), y + Math.sin(an) * r * (k % 2 ? .65 : 1)); } ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.globalAlpha /= a; };
  if (e.mode === 'cross') { for (const [kind, x, lab, mk, mat] of [['sewn', -255, e.la || '', e.ma, e.maAt], ['box', 255, e.lb || '', e.mb, e.mbAt]]) { ctx.save(); ctx.translate(x, 0); const w = 440, n = 3, cw = w / n; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      if (kind === 'sewn') { ctx.fillStyle = hexMix(col, '#ffffff', .15); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-w / 2, 0);
        for (let i = 0; i < n; i++) ctx.quadraticCurveTo(-w / 2 + (i + .5) * cw, -150, -w / 2 + (i + 1) * cw, 0); for (let i = n - 1; i >= 0; i--) ctx.quadraticCurveTo(-w / 2 + (i + .5) * cw, 150, -w / 2 + i * cw, 0); ctx.fill(); ctx.stroke();
        const r = rng(sd); for (let i = 0; i < n; i++) for (let k = 0; k < 7; k++) { const u = .2 + r() * .6, hy = Math.sin(u * Math.PI) * 55; fluff(-w / 2 + (i + u) * cw, (r() - .5) * 1.4 * hy, 15); }
        for (let i = 1; i < n; i++) { const sx = -w / 2 + i * cw; ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(sx, 0, 9, 0, 7); ctx.fill(); const ph = (t * .9 + i * .3) % 1; ctx.strokeStyle = alphaCol('#2f6fd6', 1 - ph); ctx.lineWidth = 8;
          ctx.beginPath(); ctx.moveTo(sx, -20 - ph * 140); ctx.lineTo(sx - 14, -40 - ph * 140); ctx.moveTo(sx, -20 - ph * 140); ctx.lineTo(sx + 14, -40 - ph * 140); ctx.moveTo(sx, -20); ctx.lineTo(sx, -30 - ph * 140); ctx.stroke(); } }
      else { ctx.fillStyle = hexMix(col, '#ffffff', .15); ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-w / 2, -95); for (let i = 0; i < n; i++) ctx.quadraticCurveTo(-w / 2 + (i + .5) * cw, -125, -w / 2 + (i + 1) * cw, -95);
        ctx.lineTo(w / 2, 95); for (let i = n - 1; i >= 0; i--) ctx.quadraticCurveTo(-w / 2 + (i + .5) * cw, 125, -w / 2 + i * cw, 95); ctx.closePath(); ctx.fill(); ctx.stroke();
        const r = rng(sd + 1); for (let i = 0; i < n; i++) for (let k = 0; k < 9; k++) fluff(-w / 2 + (i + .12 + r() * .76) * cw, (r() - .5) * 150, 15);
        ctx.strokeStyle = alphaCol(ink, .8); ctx.lineWidth = 6; for (let i = 1; i < n; i++) { const sx = -w / 2 + i * cw; ctx.beginPath(); ctx.moveTo(sx, -95); ctx.lineTo(sx, 95); ctx.stroke(); } }
      font('IDB', 50); ctx.fillStyle = ink; ctx.textAlign = 'center'; ctx.fillText(lab, 0, 250); ctx.restore(); markBadge({ mark: mk, markAt: mat || 0 }, lt, x + 150, -210); } return; }
  const stitch = clamp(kfv(e.stitch, 1, lt)), xray = clamp(kfv(e.xray, 0, lt)), slide = clamp(kfv(e.slide, 0, lt)) * (1 - stitch), th = clamp(kfv(e.thermal, 0, lt)), quilt = e.quilt || 'lines';
  const top = -400, bot = 440, n = 7, ys = Array.from({ length: n + 1 }, (_, i) => lerp(top, bot, i / n));
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // sleeves
  for (const sg of [-1, 1]) { ctx.fillStyle = hexMix(col, '#000000', .12); ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(sg * 300, -390); ctx.quadraticCurveTo(sg * 430, -330, sg * 470, 380); ctx.lineTo(sg * 340, 400); ctx.lineTo(sg * 330, -200); ctx.closePath(); ctx.fill(); ctx.stroke();
    if (stitch > .01) { ctx.strokeStyle = alphaCol(ink, .5 * stitch); ctx.lineWidth = 5; for (let k = 1; k < 5; k++) { const y = lerp(-280, 380, k / 5); ctx.beginPath(); ctx.moveTo(sg * lerp(370, 345, k / 5), y); ctx.lineTo(sg * lerp(400, 465, k / 5), y - 10); ctx.stroke(); } } }
  // hem bulge when the down slid down
  if (slide > .01) { ctx.fillStyle = col; ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.beginPath(); ctx.ellipse(0, 380, 330 + 60 * slide, 60 + 90 * slide, 0, 0, Math.PI); ctx.fill(); ctx.stroke(); }
  // torso body
  ctx.save(); pufferTorso(); ctx.fillStyle = col; ctx.fill(); ctx.clip();
  if (stitch < .99) { const g = ctx.createLinearGradient(0, top, 0, bot); g.addColorStop(0, hexMix(col, slide > .3 ? '#7fa6d8' : '#ffffff', .25 + .35 * slide)); g.addColorStop(1, hexMix(col, '#000000', .15)); ctx.globalAlpha = 1 - stitch; ctx.fillStyle = g; ctx.fillRect(-400, top - 60, 800, bot - top + 120); ctx.globalAlpha = 1; }
  if (stitch > .01) { ctx.globalAlpha = stitch; for (let i = 0; i < n; i++) { const g = ctx.createLinearGradient(0, ys[i], 0, ys[i + 1]); g.addColorStop(0, hexMix(col, '#000000', .25)); g.addColorStop(.45, hexMix(col, '#ffffff', .28)); g.addColorStop(1, hexMix(col, '#000000', .3)); ctx.fillStyle = g; ctx.fillRect(-400, ys[i], 800, ys[i + 1] - ys[i]); }
    if (quilt === 'diamond') { ctx.fillStyle = col; ctx.fillRect(-400, top - 60, 800, bot - top + 120); ctx.strokeStyle = hexMix(col, '#000000', .35); ctx.lineWidth = 7; for (let k = -10; k <= 10; k++) { ctx.beginPath(); ctx.moveTo(k * 120 - 500, top - 60); ctx.lineTo(k * 120 + 500, bot + 60); ctx.moveTo(k * 120 + 500, top - 60); ctx.lineTo(k * 120 - 500, bot + 60); ctx.stroke(); } }
    ctx.globalAlpha = 1; }
  // thermal overlay
  if (th > .01) { for (let i = 0; i < n; i++) { const g = ctx.createLinearGradient(0, ys[i], 0, ys[i + 1]); g.addColorStop(0, alphaCol('#2f6fd6', .75 * th)); g.addColorStop(.18, alphaCol('#ff8a2b', .55 * th)); g.addColorStop(.5, alphaCol('#ffcf3a', .6 * th)); g.addColorStop(.82, alphaCol('#ff8a2b', .55 * th)); g.addColorStop(1, alphaCol('#2f6fd6', .75 * th)); ctx.fillStyle = g; ctx.fillRect(-400, ys[i], 800, ys[i + 1] - ys[i]); } }
  // down clusters
  if (xray > .01) { ctx.fillStyle = alphaCol('#1d1a22', .25 * xray); ctx.fillRect(-400, top - 60, 800, bot - top + 120); const r = rng(sd + 7);
    for (let i = 0; i < n; i++) for (let k = 0; k < 11; k++) { const x = (r() - .5) * 560, y0 = lerp(ys[i] + 22, ys[i + 1] - 22, r()), yF = lerp(250, 440, r()) + (r() - .5) * 40, d = r() * .5, ks = easeIO(clamp((slide - d * .6) / .6)); fluff(x + Math.sin(t * 2 + k) * 2, lerp(y0, yF, ks), 16 + r() * 6, xray); } }
  if (slide > .3) { ctx.fillStyle = alphaCol('#ffffff', .8 * (slide - .3)); for (let i = 0; i < 5; i++) { const x = -200 + i * 100, y = -260 + Math.sin(t * 3 + i) * 10; ctx.save(); ctx.translate(x, y); ctx.strokeStyle = alphaCol('#2f6fd6', .9 * (slide - .3) / .7); ctx.lineWidth = 6; for (let k = 0; k < 3; k++) { ctx.rotate(Math.PI / 3); ctx.beginPath(); ctx.moveTo(-20, 0); ctx.lineTo(20, 0); ctx.stroke(); } ctx.restore(); } }
  ctx.restore();
  // seams
  if (stitch > .01 && quilt === 'lines') { ctx.strokeStyle = alphaCol(ink, .85); ctx.lineWidth = 5; ctx.setLineDash([16, 10]); for (let i = 1; i < n; i++) { const w = 340 * Math.min(1, stitch * 1.4 - (i - 1) * .05); if (w <= 0) continue; ctx.beginPath(); ctx.moveTo(-w, ys[i]); ctx.quadraticCurveTo(0, ys[i] + 12, w, ys[i]); ctx.stroke(); } ctx.setLineDash([]); }
  if (th > .3) { for (let i = 1; i < n; i++) for (const sg of [-1, 1]) { const ph = (t * .8 + i * .21 + (sg > 0 ? .5 : 0)) % 1; ctx.strokeStyle = alphaCol('#ff8a2b', (1 - ph) * th); ctx.lineWidth = 7; ctx.beginPath(); const x0 = sg * (330 + ph * 120); ctx.moveTo(x0, ys[i]); ctx.quadraticCurveTo(x0 + sg * 20, ys[i] - 20, x0 + sg * 40, ys[i] - 5); ctx.stroke(); } }
  // outline, zipper, collar
  ctx.strokeStyle = ink; ctx.lineWidth = 10; pufferTorso(); ctx.stroke();
  ctx.strokeStyle = alphaCol(ink, .8); ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(0, -410); ctx.lineTo(0, 455); ctx.stroke(); ctx.fillStyle = '#c9c2b6'; rr(-14, -380, 28, 60, 8); ctx.fill(); ctx.stroke();
  ctx.fillStyle = hexMix(col, '#000000', .1); ctx.lineWidth = 9; ctx.strokeStyle = ink; ctx.beginPath(); ctx.moveTo(-150, -440); ctx.quadraticCurveTo(-170, -520, -120, -540); ctx.quadraticCurveTo(0, -500, 120, -540); ctx.quadraticCurveTo(170, -520, 150, -440); ctx.quadraticCurveTo(0, -400, -150, -440); ctx.fill(); ctx.stroke();
  if (e.hl && lt >= (e.hlAt || 0)) { const k = clamp((lt - (e.hlAt || 0)) / .4), y = e.hlY ?? ys[3]; ctx.globalAlpha *= k; ctx.strokeStyle = alphaCol('#ffcf3a', .6 + .4 * pu); ctx.lineWidth = 16; glow('rgba(255,207,58,.9)', 30); ctx.beginPath(); ctx.moveTo(-330, y); ctx.quadraticCurveTo(0, y + 12, 330, y); ctx.stroke(); noGlow(); ctx.globalAlpha /= k || 1; }
  ctx.restore(); markBadge(e, lt, 330, -420);
};

// ---------------------------------------------------------------- post
function post(t) {
  const fi = Math.round(t * FPS);
  if (D.theme !== 'light') {
    const g = ctx.createRadialGradient(W / 2, H / 2, H * .3, W / 2, H / 2, H * .75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.5)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  ctx.save(); ctx.globalAlpha = D.theme === 'light' ? .035 : .055; ctx.globalCompositeOperation = 'overlay';
  ctx.drawImage(GRAIN[fi % 4], 0, 0, W, H); ctx.restore();
}

window.seek = (t) => {
  ctx.resetTransform(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; noGlow();
  const si = sceneAt(t);
  background(t, si);
  if (si > 0) drawScene(t, si - 1);
  drawScene(t, si);
  ctx.resetTransform(); ctx.globalAlpha = 1;
  hud(t, si);
  captions(t);
  post(t);
};
// ---------------------------------------------------------------- nail + ferrite (20.12.2026)
V.nail = (e, lt, t) => { // doodle capillary refill test: thumb pointing up seen from the back, big nail. All values number or [[sec, v]]:
  // press 0..1 the other thumb comes down from the top right and squeezes the nail, white 0..1 nail blanched (pink returns from the nail base as a growing blob),
  // timer 'down' ring (limit, t0, tx, ty, tr) | 'up' stopwatch (t0, stop, warn, tx, ty, tsize), caps 0..1 zoom circle with capillary loops (fx, fy), empty 0..1 loops drained pale,
  // flow (dots speed, default 1), cold 0..1 bluish finger + snowflakes, warm 0..1 orange glow + heat lines, hl glow ring on the nail (hlAt / hlAt_on), mark + markAt. y 0.5, s 1.0.
  const ink = INKC(), press = clamp(kfv(e.press, 0, lt)), white = clamp(kfv(e.white, 0, lt)), caps = clamp(kfv(e.caps, 0, lt)), empty = clamp(kfv(e.empty, 0, lt)),
    cold = clamp(kfv(e.cold, 0, lt)), warm = clamp(kfv(e.warm, 0, lt)), pu = .5 + .5 * Math.sin(t * 6), sd = hash(e.id || 'nail');
  const skin = lerpCol('#ffd9b8', '#c9d6ec', cold);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (warm > .01) { const g = ctx.createRadialGradient(0, -80, 40, 0, -80, 460); g.addColorStop(0, alphaCol('#ff8a2b', .45 * warm)); g.addColorStop(1, alphaCol('#ff8a2b', 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, -80, 460, 0, 7); ctx.fill();
    ctx.strokeStyle = alphaCol('#ff5a1f', .8 * warm); ctx.lineWidth = 8; for (const sx of [-250, 250]) for (let k = 0; k < 2; k++) { const y0 = -60 - ((t * 90 + k * 120) % 240); ctx.beginPath(); ctx.moveTo(sx + k * 30, y0); for (let j = 1; j <= 6; j++) ctx.lineTo(sx + k * 30 + (j % 2 ? 14 : -14), y0 - j * 16); ctx.stroke(); } }
  // finger (thumb, pointing up), wobbly outline
  const shiv = cold > .4 ? Math.sin(t * 48) * 4 * cold : 0; ctx.translate(shiv, 0);
  ctx.fillStyle = skin; ctx.strokeStyle = ink; ctx.lineWidth = 10;
  ctx.beginPath(); ctx.moveTo(-160, 560); ctx.lineTo(-165, -170); ctx.bezierCurveTo(-165, -400, 165, -400, 165, -170); ctx.lineTo(160, 560); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 6; ctx.strokeStyle = alphaCol(ink, .55); for (const y of [175, 205]) { ctx.beginPath(); ctx.moveTo(-70, y); ctx.quadraticCurveTo(0, y + 12, 70, y); ctx.stroke(); }
  // nail: pink, blanched white, pink blob grows back from the base
  const nailPath = () => { ctx.beginPath(); ctx.moveTo(-112, -40); ctx.lineTo(-115, -200); ctx.bezierCurveTo(-115, -322, 115, -322, 115, -200); ctx.lineTo(112, -40); ctx.quadraticCurveTo(0, -18, -112, -40); ctx.closePath(); };
  const pink = lerpCol('#f39aa3', '#c3a9c9', cold);
  ctx.save(); nailPath(); ctx.clip();
  ctx.fillStyle = white > .02 ? '#f7f1ea' : pink; ctx.fillRect(-140, -340, 280, 340);
  if (white > .02 && white < .999) { const R = (1 - white) * 330, wob = (a) => R * (1 + .06 * Math.sin(a * 5 + t * 4)); ctx.fillStyle = pink; ctx.beginPath(); for (let k = 0; k <= 36; k++) { const a = k / 36 * Math.PI * 2, r = wob(a); ctx.lineTo(Math.cos(a) * r * 1.15, -30 + Math.sin(a) * r); } ctx.fill(); }
  ctx.fillStyle = alphaCol('#ffffff', .55); ctx.beginPath(); ctx.ellipse(0, -40, 70, 34, 0, Math.PI, 0); ctx.fill(); // lunula
  ctx.fillStyle = alphaCol('#ffffff', .5); rr(-80, -265, 26, 160, 13); ctx.fill(); // shine
  ctx.restore(); ctx.strokeStyle = ink; ctx.lineWidth = 9; nailPath(); ctx.stroke();
  ctx.lineWidth = 6; ctx.strokeStyle = alphaCol(ink, .5); ctx.beginPath(); ctx.moveTo(-138, -30); ctx.quadraticCurveTo(0, 0, 138, -30); ctx.stroke();
  if (white > .5 && press < .3) { ctx.save(); ctx.globalAlpha *= clamp((white - .5) * 3) * (.6 + .4 * pu); font('Hand', 56, 700); ctx.fillStyle = '#7a7064'; ctx.textAlign = 'center'; ctx.fillText('БЕЛЫЙ', 0, -120); ctx.restore(); }
  // the other thumb presses from the top right
  if (press > .01) { const k = easeOut(press), ox = (1 - k) * 360, oy = (1 - k) * -420; ctx.save(); ctx.translate(40 + ox, -175 + oy); ctx.rotate(-2.35); ctx.globalAlpha *= clamp(press * 3);
    ctx.fillStyle = '#f2c4a8'; ctx.strokeStyle = ink; ctx.lineWidth = 10; rr(-95, -40, 190, 720, 95); ctx.fill(); ctx.stroke();
    ctx.fillStyle = alphaCol('#ffffff', .55); rr(-58, -10, 116, 120, 50); ctx.fill(); ctx.strokeStyle = alphaCol(ink, .5); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-60, 130); ctx.quadraticCurveTo(0, 145, 60, 130); ctx.stroke();
    ctx.restore();
    if (press > .9) { ctx.save(); ctx.strokeStyle = alphaCol('#e0452b', .7 + .3 * pu); ctx.lineWidth = 9; for (const a of [-2.6, -2.2, -.9, -.5]) { ctx.beginPath(); ctx.moveTo(Math.cos(a) * 230, -170 + Math.sin(a) * 230); ctx.lineTo(Math.cos(a) * 290, -170 + Math.sin(a) * 290); ctx.stroke(); } ctx.restore(); } }
  if (cold > .05) { ctx.save(); ctx.strokeStyle = alphaCol('#2f6fd6', .85 * cold); ctx.lineWidth = 7; const r = rng(sd);
    for (let i = 0; i < 9; i++) { const x = (r() - .5) * 760, y = ((r() * 900 + t * 60 * (.6 + r())) % 900) - 600, s2 = 16 + r() * 16; ctx.save(); ctx.translate(x, y); ctx.rotate(t * .8 + i);
      for (let a = 0; a < 3; a++) { ctx.rotate(Math.PI / 3); ctx.beginPath(); ctx.moveTo(-s2, 0); ctx.lineTo(s2, 0); ctx.stroke(); } ctx.restore(); } ctx.restore(); }
  if (e.hl && lt >= (e.hlAt || 0)) { const k = clamp((lt - (e.hlAt || 0)) / .4); ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 10; glow('rgba(255,90,31,.8)', 26);
    ctx.beginPath(); ctx.ellipse(0, -170, 190, 210, 0, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
  // zoom circle: capillary hairpin loops under the nail
  if (caps > .01) { const cx = e.fx ?? 330, cy = e.fy ?? -560, R = 240 * spring(caps, 10, 7); ctx.save();
    ctx.strokeStyle = alphaCol(ink, .5); ctx.lineWidth = 6; ctx.setLineDash([14, 12]); ctx.beginPath(); ctx.moveTo(60, -200); ctx.lineTo(cx - R * .6, cy + R * .8); ctx.stroke(); ctx.setLineDash([]);
    ctx.beginPath(); ctx.arc(cx, cy, Math.max(1, R), 0, 7); ctx.fillStyle = lerpCol('#ffd3d0', '#f6efe8', empty); ctx.fill(); ctx.save(); ctx.clip();
    const col = lerpCol('#d8283a', '#f0c9c9', empty), fl = e.flow ?? 1;
    for (let i = 0; i < 4; i++) { const x = cx - 150 + i * 100, top = cy - 150, bot = cy + 230; ctx.strokeStyle = col; ctx.lineWidth = 24; ctx.beginPath(); ctx.moveTo(x - 22, bot); ctx.lineTo(x - 22, top + 30); ctx.arc(x, top + 30, 22, Math.PI, 0); ctx.lineTo(x + 22, bot); ctx.stroke();
      if (empty < .9) { ctx.fillStyle = alphaCol('#8a0f1e', 1 - empty); const L = (bot - top - 30) * 2 + 70; for (let d = 0; d < 6; d++) { let u = ((d / 6 + t * .35 * fl + i * .13) % 1) * L, px, py;
        if (u < bot - top - 30) { px = x - 22; py = bot - u; } else if (u < bot - top - 30 + 70) { const a = Math.PI + (u - (bot - top - 30)) / 70 * Math.PI; px = x + Math.cos(a) * 22; py = top + 30 + Math.sin(a) * 22; } else { px = x + 22; py = top + 30 + (u - (bot - top - 30) - 70); }
        ctx.beginPath(); ctx.arc(px, py, 9, 0, 7); ctx.fill(); } } }
    ctx.restore(); ctx.strokeStyle = ink; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(cx, cy, Math.max(1, R), 0, 7); ctx.stroke(); ctx.restore(); }
  ctx.restore();
  if (e.timer === 'down') { const lim = e.limit || 5, rem = Math.max(0, lim - (e.t0 || 0) - lt); ctx.save(); ctx.translate(e.tx ?? -300, e.ty ?? -420); ringTimer(rem, lim, e.done || rem <= 0, e.tr || 100); ctx.restore(); }
  if (e.timer === 'up') { let sec = Math.max(0, lt - (e.t0 || 0)); if (e.stop !== undefined) sec = Math.min(sec, e.stop); const str = sec.toFixed(1).replace('.', ',') + ' с', red = sec >= (e.warn ?? 3);
    ctx.save(); ctx.translate(e.tx ?? 0, e.ty ?? -470); font('Hand', e.tsize || 170, 700); ctx.textAlign = 'center'; ctx.lineWidth = 16; ctx.strokeStyle = '#fbf7ee'; ctx.strokeText(str, 0, 0); ctx.fillStyle = red ? '#e0452b' : '#2f6fd6'; ctx.fillText(str, 0, 0); ctx.restore(); }
  markBadge(e, lt, 300, -200);
};

function ferriteBead(w, h, open, hot, t, ink) { // bead centred at 0,0 around a horizontal cable; open 0..1 top shell lifts and shows the grey ferrite ring
  ctx.save(); ctx.lineWidth = 9; ctx.strokeStyle = ink;
  if (hot > .01) { glow(alphaCol('#ff7a1a', .9), 60 * hot); }
  const lift = open * 170;
  // ferrite ring (visible when open)
  if (open > .01) { ctx.fillStyle = lerpCol('#5d5a62', '#c9561d', hot * .6); rr(-w * .38, -h * .36, w * .76, h * .72, 22); ctx.fill(); ctx.stroke(); const r = rng(77); ctx.fillStyle = alphaCol('#ffffff', .25);
    for (let i = 0; i < 26; i++) { ctx.beginPath(); ctx.arc((r() - .5) * w * .66, (r() - .5) * h * .6, 3 + r() * 4, 0, 7); ctx.fill(); } }
  // bottom shell
  ctx.fillStyle = lerpCol('#2b2a30', '#7a2a10', hot * .5); ctx.beginPath(); ctx.roundRect(-w / 2, 0, w, h / 2, [0, 0, h / 2.4, h / 2.4]); ctx.fill(); ctx.stroke();
  // top shell
  ctx.save(); ctx.translate(0, -lift); ctx.rotate(-open * .12); ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h / 2, [h / 2.4, h / 2.4, 0, 0]); ctx.fill(); ctx.stroke();
  ctx.fillStyle = alphaCol('#ffffff', .18); rr(-w / 2 + 24, -h / 2 + 14, w - 48, 16, 8); ctx.fill(); ctx.restore();
  noGlow();
  if (hot > .01) { ctx.strokeStyle = alphaCol('#ff5a1f', .9 * hot); ctx.lineWidth = 7; for (let k = 0; k < 3; k++) { const x0 = (k - 1) * w * .28, y0 = -h / 2 - lift - 20 - ((t * 80 + k * 30) % 90); ctx.beginPath(); ctx.moveTo(x0, y0); for (let j = 1; j <= 4; j++) ctx.lineTo(x0 + (j % 2 ? 12 : -12), y0 - j * 18); ctx.stroke(); } }
  ctx.restore();
}
function zig(x0, x1, y, amp, waves, phase) { ctx.beginPath(); const n = Math.max(2, Math.round((x1 - x0) / 6)); for (let i = 0; i <= n; i++) { const x = lerp(x0, x1, i / n); ctx.lineTo(x, y + Math.sin((x / (x1 - x0 || 1)) * waves * 6.283 + phase) * amp); } ctx.stroke(); }
V.ferrite = (e, lt, t) => { // light-theme ferrite bead on a charger cable. Values number or [[sec, v]]:
  // bead 0..1 pop in, open 0..1 shell lifts to show the grey ferrite ring, antenna 0..1 red waves radiate from the cable, inbound 0..1 waves fly into the cable from a microwave (top left),
  // current 0..1 blue charge dots run left->right through the bead, noise 0..1 red squiggle runs along the cable, block 0..1 squiggle dies inside the bead and the bead glows hot,
  // victims 0..1 radio + monitor + speaker above the cable, jam 0..1 they shake with red static, drop 0..1 bead falls from above onto the cable (clip-on), scissors 0..1 scissors come at the bead and get a red cross,
  // mode 'board': a green circuit board with tiny black SMD beads glowing (hl), bx bead x (default 120), plug true draws a USB plug on the right. y 0.45, s 1.0.
  const ink = INKC(), bead = clamp(kfv(e.bead, 1, lt)), open = clamp(kfv(e.open, 0, lt)), ant = clamp(kfv(e.antenna, 0, lt)), inb = clamp(kfv(e.inbound, 0, lt)), cur = clamp(kfv(e.current, 0, lt)),
    noi = clamp(kfv(e.noise, 0, lt)), blk = clamp(kfv(e.block, 0, lt)), vic = clamp(kfv(e.victims, 0, lt)), jam = clamp(kfv(e.jam, 0, lt)), drop = clamp(kfv(e.drop, 1, lt)), sc = clamp(kfv(e.scissors, 0, lt)), pu = .5 + .5 * Math.sin(t * 6);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (e.mode === 'board') { // circuit board
    ctx.fillStyle = '#1f7a4a'; ctx.strokeStyle = ink; ctx.lineWidth = 10; rr(-430, -300, 860, 600, 30); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = alphaCol('#d9b54a', .8); ctx.lineWidth = 8; for (const [a, b, c2, d] of [[-380, -200, 380, -200], [-380, 60, -40, 60], [-40, 60, -40, 220], [60, -60, 380, -60], [60, -60, 60, 220], [-300, -200, -300, 220], [200, -200, 200, 120]]) { ctx.beginPath(); ctx.moveTo(a, b); ctx.lineTo(c2, d); ctx.stroke(); }
    ctx.fillStyle = '#1d1a22'; rr(-260, -130, 200, 140, 12); ctx.fill(); rr(120, 40, 180, 180, 12); ctx.fill(); ctx.fillStyle = '#c9c4bd'; for (let i = 0; i < 6; i++) { ctx.fillRect(-250 + i * 32, -146, 12, 16); ctx.fillRect(-250 + i * 32, 10, 12, 16); }
    font('Mono', 26, 700); ctx.fillStyle = '#8b8790'; ctx.fillText('CHIP', -205, -50);
    const smd = [[-40, 60], [200, -60], [-300, 150], [60, 180], [300, -200]]; smd.forEach(([x, y], i) => { const k = e.hl ? clamp((lt - (e.hlAt || 0) - i * .15) / .3) : 0;
      if (k > 0) { ctx.save(); ctx.globalAlpha *= k; ctx.strokeStyle = alphaCol('#ff5a1f', .6 + .4 * pu); ctx.lineWidth = 8; glow('rgba(255,90,31,.8)', 20); ctx.beginPath(); ctx.arc(x, y, 52, 0, 7); ctx.stroke(); noGlow(); ctx.restore(); }
      ctx.fillStyle = '#2b2a30'; ctx.strokeStyle = ink; ctx.lineWidth = 5; rr(x - 26, y - 14, 52, 28, 6); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#c9c4bd'; ctx.fillRect(x - 30, y - 12, 8, 24); ctx.fillRect(x + 22, y - 12, 8, 24); });
    ctx.restore(); markBadge(e, lt, 330, -260); return; }
  const bx = e.bx ?? 0, BW = 250, BH = 170, x0 = -700, x1 = e.plug === false ? 700 : 300;
  // victims above
  if (vic > .01) { const items = [['radio', -250], ['monitor', 0], ['speaker', 250]]; items.forEach(([k, x], i) => { const kk = spring(clamp(vic * 3 - i * .4), 10, 7); if (kk <= 0) return;
      const jx = jam > .01 ? (noise1(t * 30, i) * 12 * jam) : 0, jy = jam > .01 ? (noise1(t * 30 + 9, i) * 8 * jam) : 0; ctx.save(); ctx.translate(x + jx, -400 + jy); ctx.scale(kk * .72, kk * .72); ctx.fillStyle = '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 8;
      if (k === 'radio') { rr(-110, -70, 220, 140, 22); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-70, -70); ctx.lineTo(-30, -150); ctx.stroke(); ctx.beginPath(); ctx.arc(-45, 5, 40, 0, 7); ctx.stroke(); ctx.fillStyle = T.acc; rr(15, -30, 70, 26, 8); ctx.fill(); }
      else if (k === 'monitor') { rr(-130, -90, 260, 160, 16); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, 70); ctx.lineTo(0, 110); ctx.moveTo(-50, 110); ctx.lineTo(50, 110); ctx.stroke();
        ctx.fillStyle = jam > .3 && Math.floor(t * 12) % 2 ? '#3a3640' : '#7a5cff'; rr(-108, -70, 216, 120, 8); ctx.fill(); if (jam > .3) { ctx.strokeStyle = alphaCol('#ffffff', .7); ctx.lineWidth = 4; for (let j = 0; j < 4; j++) { const yy = -60 + ((t * 300 + j * 31) % 110); ctx.beginPath(); ctx.moveTo(-104, yy); ctx.lineTo(104, yy); ctx.stroke(); } } }
      else { rr(-70, -110, 140, 220, 20); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.arc(0, 30, 46, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.arc(0, -55, 22, 0, 7); ctx.stroke(); }
      if (jam > .2) { ctx.strokeStyle = alphaCol('#e0452b', .9); ctx.lineWidth = 6; for (const sg of [-1, 1]) zig(sg * 150 - 20, sg * 150 + 20, -100, 10, 3, t * 30); font('IDB', 40); ctx.fillStyle = '#e0452b'; ctx.textAlign = 'center'; if (k === 'speaker') ctx.fillText('ЖЖЖ', 0, -140); if (k === 'radio') ctx.fillText('ТРЕСК', 60, -110); }
      ctx.restore(); }); }
  // microwave (inbound source)
  if (inb > .01) { const kk = spring(clamp(inb * 2), 10, 7); ctx.save(); ctx.translate(-190, -430); ctx.scale(kk * .8, kk * .8); ctx.fillStyle = '#ffffff'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-150, -95, 300, 190, 20); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#2b2a30'; rr(-125, -70, 180, 140, 12); ctx.fill(); ctx.fillStyle = alphaCol('#ffd36b', .5 + .5 * pu); rr(-112, -57, 154, 114, 8); ctx.fill(); ctx.fillStyle = ink; for (let j = 0; j < 3; j++) { ctx.beginPath(); ctx.arc(100, -45 + j * 40, 9, 0, 7); ctx.fill(); } ctx.restore();
    ctx.save(); ctx.strokeStyle = alphaCol('#e0452b', .85 * inb); ctx.lineWidth = 7; for (let k = 0; k < 3; k++) { const f = ((t * .9 + k / 3) % 1); ctx.globalAlpha = (1 - f) * inb; ctx.save(); ctx.translate(lerp(-170, -120, f), lerp(-330, -40, f)); ctx.rotate(1.2); zig(-60, 60, 0, 12, 3, t * 20); ctx.restore(); } ctx.restore(); }
  // antenna waves from the cable
  if (ant > .01) { ctx.save(); const segR = blk > .5 ? bx - BW / 2 : x1; for (let k = 0; k < 3; k++) { const f = (t * .7 + k / 3) % 1; ctx.globalAlpha = (1 - f) * ant; ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 7;
      for (const sg of [-1, 1]) { const y = sg * (40 + f * (sg < 0 ? 300 : 150)); ctx.beginPath(); const n = 40; for (let i = 0; i <= n; i++) { const x = lerp(x0 + 60, segR - 40, i / n); ctx.lineTo(x, y + Math.sin(i * 1.7 + t * 18) * 9 * (1 - f * .5)); } ctx.stroke(); } } ctx.restore(); }
  // cable
  ctx.strokeStyle = ink; ctx.lineWidth = 50; ctx.beginPath(); ctx.moveTo(x0, 0); ctx.lineTo(x1, 0); ctx.stroke(); ctx.strokeStyle = '#3b3841'; ctx.lineWidth = 34; ctx.beginPath(); ctx.moveTo(x0, 0); ctx.lineTo(x1, 0); ctx.stroke();
  ctx.strokeStyle = alphaCol('#ffffff', .2); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x0, -8); ctx.lineTo(x1, -8); ctx.stroke();
  // plug
  if (e.plug !== false) { ctx.fillStyle = '#e9e5ef'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(x1 - 10, -48, 150, 96, 22); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#c9c4bd'; rr(x1 + 136, -28, 110, 56, 18); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#7d7882'; rr(x1 + 158, -10, 66, 20, 8); ctx.fill(); }
  // charge dots
  if (cur > .01) { ctx.save(); ctx.globalAlpha *= cur; ctx.fillStyle = '#2f9bff'; glow('rgba(47,155,255,.8)', 18); for (let i = 0; i < 9; i++) { const x = x0 + ((t * 180 + i * (x1 - x0) / 9) % (x1 - x0)); ctx.beginPath(); ctx.arc(x, 0, 12, 0, 7); ctx.fill(); } noGlow(); ctx.restore(); }
  // noise squiggle
  if (noi > .01) { ctx.save(); ctx.strokeStyle = '#ff3b3b'; ctx.lineWidth = 7; glow('rgba(255,59,59,.7)', 14); const stop = blk > .01 ? bx : x1; const head = lerp(x0, x1 + 200, (t * .45) % 1);
    ctx.globalAlpha *= noi; ctx.beginPath(); const n = 160; for (let i = 0; i <= n; i++) { const x = lerp(x0, x1, i / n); let a = 18; if (x > stop - BW * .5) a *= clamp(1 - (x - (stop - BW * .5)) / (BW * .5)) * blk + (1 - blk); if (blk < .01 && x > head) a = 0;
      ctx.lineTo(x, Math.sin(x * .22 + t * 40) * a); } ctx.stroke(); noGlow(); ctx.restore(); }
  // bead
  if (bead > .01) { const k = spring(bead, 10, 7), dy = (1 - easeOut(drop)) * -360; ctx.save(); ctx.translate(bx, dy); ctx.scale(k, k); ferriteBead(BW, BH, open, blk * (.6 + .4 * pu), t, ink);
    if (e.hl && lt >= (e.hlAt || 0)) { const kk = clamp((lt - (e.hlAt || 0)) / .4); ctx.globalAlpha *= kk; ctx.strokeStyle = alphaCol('#ff5a1f', .55 + .45 * pu); ctx.lineWidth = 10; glow('rgba(255,90,31,.8)', 26); ctx.beginPath(); ctx.ellipse(0, -open * 80, BW * .8, BH * .9 + open * 110, 0, 0, 7); ctx.stroke(); noGlow(); }
    ctx.restore(); }
  if (sc > .01) { const k = easeOut(sc); ctx.save(); ctx.translate(bx + 40, lerp(-520, -150, k)); ctx.rotate(.4 + Math.sin(t * 10) * .12 * (1 - k)); ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.fillStyle = '#e0452b';
    for (const sg of [-1, 1]) { ctx.save(); ctx.rotate(sg * .22); ctx.beginPath(); ctx.ellipse(sg * 40, -130, 36, 48, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#c9c4bd'; ctx.beginPath(); ctx.moveTo(sg * 10, -80); ctx.lineTo(sg * 4, 140); ctx.lineTo(-sg * 14, -80); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore(); }
    ctx.restore(); if (sc > .85) dCross([bx, -150], 70); }
  ctx.restore(); markBadge(e, lt, 330, -230);
};

// ---------------------------------------------------------------- train + wrist (22.12.2026)
function dial(x, y, r, val, max, unit, o = {}) { // round doodle gauge: needle 0..max over 270°, big number below centre. o: {red: 'low'|'high', dec: 1, col}
  const ink = INKC(); ctx.save(); ctx.translate(x, y); ctx.lineCap = 'round';
  ctx.fillStyle = '#fbf7ee'; ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.stroke();
  const a0 = Math.PI * .75, span = Math.PI * 1.5, ang = (v) => a0 + span * clamp(v / max);
  if (o.red) { ctx.strokeStyle = alphaCol('#e0452b', .75); ctx.lineWidth = r * .12; ctx.beginPath(); if (o.red === 'low') ctx.arc(0, 0, r * .8, ang(0), ang(max * .2)); else ctx.arc(0, 0, r * .8, ang(max * .8), ang(max)); ctx.stroke(); }
  ctx.strokeStyle = ink; for (let i = 0; i <= 10; i++) { const a = ang(max * i / 10); ctx.lineWidth = i % 5 ? 4 : 8; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r * .9, Math.sin(a) * r * .9); ctx.lineTo(Math.cos(a) * r * (i % 5 ? .8 : .72), Math.sin(a) * r * (i % 5 ? .8 : .72)); ctx.stroke(); }
  const a = ang(val) + Math.sin(performance.now ? 0 : 0); ctx.strokeStyle = o.col || '#e0452b'; ctx.lineWidth = r * .07; ctx.beginPath(); ctx.moveTo(-Math.cos(a) * r * .12, -Math.sin(a) * r * .12); ctx.lineTo(Math.cos(a) * r * .74, Math.sin(a) * r * .74); ctx.stroke();
  ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(0, 0, r * .09, 0, 7); ctx.fill();
  const txt = (o.dec ? val.toFixed(o.dec).replace('.', ',') : String(Math.round(val)));
  font('IDB', r * .42); ctx.textAlign = 'center'; ctx.fillStyle = o.red === 'low' && val < max * .2 ? '#e0452b' : ink; ctx.fillText(txt, 0, r * .62);
  if (unit) { font('Hand', r * .26, 700); ctx.fillStyle = alphaCol(ink, .7); ctx.fillText(unit, 0, r * .9 + 6); }
  ctx.restore();
}
function airPuff(x, y, k, t, dir = -1, col = '#9cc3ee') { // white-blue burst of escaping air, k 0..1 strength
  if (k <= .02) return; ctx.save(); ctx.lineCap = 'round';
  for (let i = 0; i < 7; i++) { const ph = (t * 2.4 + i / 7) % 1, a = -Math.PI / 2 + (i - 3) * .32 + (dir > 0 ? Math.PI : 0) * 0, len = 40 + 110 * ph;
    ctx.strokeStyle = alphaCol(col, k * (1 - ph)); ctx.lineWidth = 12 * (1 - ph) + 3; const dx = Math.cos(a + (dir > 0 ? 0 : 0)), dy = Math.sin(a);
    ctx.beginPath(); ctx.moveTo(x + dx * len * .4, y + dy * len * .4); ctx.lineTo(x + dx * len, y + dy * len); ctx.stroke(); }
  ctx.fillStyle = alphaCol('#ffffff', .55 * k); for (let i = 0; i < 4; i++) { const ph = (t * 1.6 + i / 4) % 1; ctx.beginPath(); ctx.arc(x + (i - 1.5) * 26 * ph * 2, y - 40 - 120 * ph, 18 + 30 * ph, 0, 7); ctx.fill(); }
  ctx.restore();
}
function brakeSparks(x, y, k, t, seed = 1) { if (k <= .02) return; ctx.save(); ctx.lineCap = 'round';
  for (let i = 0; i < 9; i++) { const r = rng(hash(seed + ':' + i + ':' + Math.floor(t * 20))); const a = Math.PI + .25 + r() * .9, len = 30 + r() * 70 * k;
    ctx.strokeStyle = r() > .5 ? '#ffb21a' : '#ff5a1f'; ctx.lineWidth = 5; ctx.globalAlpha = k; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * len, y + Math.sin(a) * len); ctx.stroke(); }
  ctx.restore(); }
const integ = (arr, d, lt) => { let s = 0; for (let x = 0; x < lt; x += .02) s += kfv(arr, d, x) * Math.min(.02, lt - x); return s; }; // ∫ value dt from element start
function trainHead(x, y, lean, mood, t, sd) { // passenger head in a window, leans forward (right)
  ctx.save(); ctx.translate(x, y + 40); ctx.rotate(lean * .45); ctx.translate(lean * 26, -40); ctx.strokeStyle = INKC(); ctx.lineWidth = 6;
  ctx.fillStyle = '#ffd9b8'; ctx.beginPath(); ctx.arc(0, 0, 30, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = INKC();
  if (mood === 'shock') { ctx.beginPath(); ctx.arc(6, -6, 6, 0, 7); ctx.arc(20, -6, 6, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(16, 14, 5, 7, 0, 0, 7); ctx.fill(); }
  else { ctx.beginPath(); ctx.arc(8, -5, 4, 0, 7); ctx.arc(20, -5, 4, 0, 7); ctx.fill(); ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(14, 8, 8, .2, Math.PI - .2); ctx.stroke(); }
  ctx.restore(); }
function trainCar(x0, x1, top, bot, o, t) { // passenger car body from x0 to x1, o: {col, lean, mood, loco, brake, sparks, rot, sd}
  const ink = INKC(), col = o.col || '#2f8a5a';
  ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = ink; ctx.lineWidth = 8;
  // bogies + wheels first (behind skirt)
  const wr = 34, wy = bot + 40; const bog = o.loco ? [x0 + 90, x1 - 150] : [x0 + 95, x1 - 95];
  for (const bx of bog) for (const dx of [-48, 48]) { const cx = bx + dx; ctx.save(); ctx.translate(cx, wy); ctx.rotate(o.rot || 0);
      ctx.fillStyle = '#6d675c'; ctx.beginPath(); ctx.arc(0, 0, wr, 0, 7); ctx.fill(); ctx.stroke(); ctx.strokeStyle = '#fbf7ee'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-wr * .7, 0); ctx.lineTo(wr * .7, 0); ctx.moveTo(0, -wr * .7); ctx.lineTo(0, wr * .7); ctx.stroke(); ctx.restore();
      const gap = (1 - clamp(o.brake || 0)) * 12, sx = cx + wr + 6 + gap; ctx.fillStyle = (o.brake || 0) > .5 ? '#e0452b' : '#3c3833'; ctx.strokeStyle = ink; ctx.lineWidth = 5; rr(sx, wy - 22, 14, 44, 4); ctx.fill(); ctx.stroke();
      brakeSparks(cx + 10, wy + wr - 2, o.sparks || 0, t, cx); }
  ctx.strokeStyle = ink; ctx.lineWidth = 8;
  // body
  ctx.fillStyle = col; if (o.loco) { ctx.beginPath(); ctx.moveTo(x0, top + 20); ctx.lineTo(x1 - 140, top + 20); ctx.quadraticCurveTo(x1 - 10, top + 30, x1, bot - 40); ctx.lineTo(x1, bot); ctx.lineTo(x0, bot); ctx.closePath(); }
  else rr(x0, top, x1 - x0, bot - top, 26);
  ctx.fill(); ctx.stroke();
  ctx.fillStyle = alphaCol('#ffffff', .85); rr(x0 + 8, top + (bot - top) * .66, x1 - x0 - 16, 14, 7); ctx.fill(); // stripe
  if (o.loco) { ctx.fillStyle = '#bfe0ff'; ctx.beginPath(); ctx.moveTo(x1 - 150, top + 44); ctx.lineTo(x1 - 70, top + 48); ctx.quadraticCurveTo(x1 - 30, top + 70, x1 - 22, top + 110); ctx.lineTo(x1 - 150, top + 110); ctx.closePath(); ctx.fill(); ctx.stroke();
    trainHead(x1 - 100, top + 92, o.lean || 0, o.mood, t, 9); ctx.fillStyle = '#ffd34d'; ctx.beginPath(); ctx.arc(x1 - 16, bot - 30, 13, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#3c3833'; rr(x0 + 60, top - 16, 120, 30, 8); ctx.fill(); ctx.stroke(); }
  else { const n = Math.max(2, Math.round((x1 - x0 - 60) / 130)), ww = 92, step = (x1 - x0 - 40) / n;
    for (let i = 0; i < n; i++) { const wx = x0 + 20 + step * i + (step - ww) / 2; ctx.fillStyle = '#bfe0ff'; rr(wx, top + 30, ww, 82, 14); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.roundRect(wx, top + 30, ww, 82, 14); ctx.clip();
      if (i % 2 === 0 || i === n - 1) trainHead(wx + ww / 2 - 8, top + 92, o.lean || 0, o.mood, t, i); ctx.restore(); ctx.strokeStyle = ink; ctx.lineWidth = 7; rr(wx, top + 30, ww, 82, 14); ctx.stroke(); } }
  ctx.restore();
}
V.train = (e, lt, t) => { // wordless stop-crane story (doodle). Values number or [[sec, v]] from element start. Put y 0.44, s 1.0, from none.
  // mode side (default): loco + cars on rails, camera rides with the train; spd 0..1 (background scroll, ~80 km/h at 1), brake 0..1 (shoes press, red), lean 0..1 (heads lean forward),
  //   mood happy|shock (or [[sec, mood]]), pipe: true (x-ray brake pipe under the cars, blue full → red empty by p), p 1 full (5 atm) .. 0, vent 0..1 (air burst at the handle in the first car),
  //   split 0..1 (rear car pulls away, hose tears, air bursts at both ends), speedo: true (km/h dial top right, vmax 80), gauge: true (atm dial top left), cars (2).
  // mode inside: car interior; spd (poles outside), pull 0..1 (red handle pulled down by a passenger's arm), vent, lean, mood, tea: true (glass slides on the table).
  // mode brake: close-up of one wheel; p (pipe), res (reservoir 0..1, default 1), cyl 0..1 (brake cylinder fills, piston pushes the shoe), spin (wheel turns/sec), sparks auto, flow: true (dashed arrows reservoir → cylinder).
  const ink = INKC(), mode = e.mode || 'side', pu = .5 + .5 * Math.sin(t * 6);
  const spd = clamp(kfv(e.spd, 0, lt)), p = clamp(kfv(e.p, 1, lt)), lean = clamp(kfv(e.lean, 0, lt)), mood = kfv(e.mood, lean > .3 ? 'shock' : 'happy', lt), vent = clamp(kfv(e.vent, 0, lt));
  const pos = integ(e.spd, 0, lt) * 900 + (e.pos0 || 0);
  const pcol = hexMix('#e0452b', '#2f6fd6', p);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (mode === 'brake') {
    const cyl = clamp(kfv(e.cyl, 0, lt)), res = clamp(kfv(e.res, 1, lt)), spin = kfv(e.spin, 0, lt), rot = integ(e.spin, 0, lt) * 6.283;
    // rail
    ctx.fillStyle = '#b9ad98'; ctx.fillRect(-700, 370, 1400, 700);
    ctx.fillStyle = '#8c857a'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-520, 330, 1040, 40, 6); ctx.fill(); ctx.stroke();
    for (let i = -3; i <= 3; i++) { const x = ((i * 320 - pos * 1.2) % 1040 + 1560) % 1040 - 520; ctx.fillStyle = '#7a5a3c'; rr(x - 60, 372, 120, 30, 6); ctx.fill(); ctx.stroke(); }
    // wheel
    ctx.save(); ctx.translate(-110, 140); ctx.rotate(rot); ctx.fillStyle = '#6d675c'; ctx.beginPath(); ctx.arc(0, 0, 190, 0, 7); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#8c857a'; ctx.beginPath(); ctx.arc(0, 0, 150, 0, 7); ctx.fill(); ctx.stroke(); ctx.strokeStyle = '#fbf7ee'; ctx.lineWidth = 10;
    for (let i = 0; i < 6; i++) { const a = i * 1.047; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 40, Math.sin(a) * 40); ctx.lineTo(Math.cos(a) * 140, Math.sin(a) * 140); ctx.stroke(); }
    ctx.fillStyle = ink; ctx.beginPath(); ctx.arc(0, 0, 40, 0, 7); ctx.fill(); ctx.restore();
    if (spin > .05) { ctx.strokeStyle = alphaCol(ink, .35); ctx.lineWidth = 6; for (const r of [205, 225]) { ctx.beginPath(); ctx.arc(-110, 140, r, -1.9 - (t * 4 % 1) * .3, -1.0 - (t * 4 % 1) * .3); ctx.stroke(); } }
    // brake shoe + lever pushed by the piston
    const push = cyl, shoeX = -110 + 190 + 14 + (1 - push) * 40; const hot = push > .6 && spin > .05;
    ctx.fillStyle = hot ? '#e0452b' : '#3c3833'; ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(shoeX, 20); ctx.quadraticCurveTo(shoeX + 30, 140, shoeX, 260); ctx.lineTo(shoeX + 50, 260); ctx.quadraticCurveTo(shoeX + 80, 140, shoeX + 50, 20); ctx.closePath(); ctx.fill(); ctx.stroke();
    if (hot) { glow('rgba(255,120,30,.9)', 30); ctx.strokeStyle = alphaCol('#ffb21a', .5 + .5 * pu); ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(-110, 140, 196, -.7, .7); ctx.stroke(); noGlow(); brakeSparks(-110 + 120, 140 + 150, 1, t, 3); brakeSparks(shoeX, 260, .8, t, 5); }
    ctx.strokeStyle = ink; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(shoeX + 50, 140); ctx.lineTo(300, 140); ctx.stroke();
    // brake cylinder (right) with piston rod
    ctx.fillStyle = '#fbf7ee'; ctx.lineWidth = 8; rr(280, 60, 210, 160, 24); ctx.fill(); ctx.stroke();
    ctx.fillStyle = alphaCol('#2f6fd6', .25 + .6 * cyl); rr(290 + (1 - cyl) * 0, 70, 10 + 180 * cyl, 140, 16); ctx.fill();
    ctx.fillStyle = '#6d675c'; rr(290 + 180 * cyl - 6, 66, 22, 148, 6); ctx.fill(); ctx.stroke();
    // reservoir (top right) and brake pipe (top)
    ctx.fillStyle = '#fbf7ee'; rr(120, -330, 360, 150, 75); ctx.fill(); ctx.stroke(); ctx.save(); ctx.beginPath(); ctx.roundRect(120, -330, 360, 150, 75); ctx.clip();
    ctx.fillStyle = alphaCol('#2f6fd6', .2 + .65 * res); ctx.fillRect(120, -330 + 150 * (1 - res), 360, 150 * res); ctx.restore(); ctx.strokeStyle = ink; rr(120, -330, 360, 150, 75); ctx.stroke();
    // valve box (distributor)
    ctx.fillStyle = '#f2c230'; rr(-60, -170, 130, 120, 16); ctx.fill(); ctx.stroke();
    // pipe
    ctx.strokeStyle = ink; ctx.lineWidth = 38; ctx.beginPath(); ctx.moveTo(-540, -400); ctx.lineTo(5, -400); ctx.lineTo(5, -170); ctx.stroke(); ctx.strokeStyle = pcol; ctx.lineWidth = 24; ctx.stroke();
    // links valve→reservoir, valve→cylinder
    ctx.strokeStyle = ink; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(70, -110); ctx.lineTo(160, -110); ctx.lineTo(160, -180); ctx.moveTo(30, -50); ctx.lineTo(30, 20); ctx.lineTo(385, 20); ctx.lineTo(385, 60); ctx.stroke();
    ctx.strokeStyle = alphaCol('#2f6fd6', .35 + .5 * res); ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(70, -110); ctx.lineTo(160, -110); ctx.lineTo(160, -180); ctx.stroke();
    ctx.strokeStyle = alphaCol('#2f6fd6', .2 + .7 * cyl); ctx.beginPath(); ctx.moveTo(30, -50); ctx.lineTo(30, 20); ctx.lineTo(385, 20); ctx.lineTo(385, 60); ctx.stroke();
    if (e.flow && cyl > .02 && cyl < .98) { ctx.setLineDash([18, 22]); ctx.lineDashOffset = -t * 120; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(160, -180); ctx.lineTo(160, -110); ctx.lineTo(30, -110); ctx.lineTo(30, 20); ctx.lineTo(385, 20); ctx.lineTo(385, 60); ctx.stroke(); ctx.setLineDash([]); }
    airPuff(-500, -440, vent, t);
    if (e.gauge !== false) dial(-330, -200, 120, 5 * p, 6, 'атм', { red: 'low', dec: 1 });
    ctx.restore(); markBadge(e, lt, 330, -330); return;
  }
  if (mode === 'inside') {
    const pull = clamp(kfv(e.pull, 0, lt));
    // window band with scenery
    ctx.fillStyle = '#d6ecff'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-500, -470, 1000, 330, 24); ctx.fill(); ctx.save(); ctx.beginPath(); ctx.roundRect(-500, -470, 1000, 330, 24); ctx.clip();
    ctx.fillStyle = '#9fd18a'; ctx.beginPath(); ctx.moveTo(-520, -200); for (let x = -520; x <= 520; x += 40) ctx.lineTo(x, -230 + 30 * Math.sin((x + pos * .15) / 140)); ctx.lineTo(520, -130); ctx.lineTo(-520, -130); ctx.fill();
    for (let i = 0; i < 4; i++) { const x = ((i * 360 - pos) % 1440 + 1440 * 4) % 1440 - 720; ctx.strokeStyle = '#7a5a3c'; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(x, -470); ctx.lineTo(x, -150); ctx.stroke(); }
    if (spd > .3) { ctx.strokeStyle = alphaCol('#ffffff', .7); ctx.lineWidth = 5; for (let i = 0; i < 5; i++) { const y = -440 + i * 60, x = ((t * 1800 * spd + i * 333) % 1300) - 650; ctx.beginPath(); ctx.moveTo(-x, y); ctx.lineTo(-x + 160 * spd, y); ctx.stroke(); } }
    ctx.restore(); ctx.strokeStyle = ink; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(0, -470); ctx.lineTo(0, -140); ctx.stroke();
    // wall + floor
    ctx.fillStyle = '#efe0c4'; rr(-700, -140, 1400, 420, 0); ctx.fill(); ctx.fillStyle = '#c9a77c'; ctx.fillRect(-700, 280, 1400, 700); ctx.strokeStyle = alphaCol(ink, .2); ctx.lineWidth = 4; for (let y = 330; y < 900; y += 70) { ctx.beginPath(); ctx.moveTo(-700, y); ctx.lineTo(700, y); ctx.stroke(); } ctx.strokeStyle = alphaCol(ink, .5); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-520, 280); ctx.lineTo(520, 280); ctx.stroke();
    // table with tea glass
    const slide = lean * 120; ctx.strokeStyle = ink; ctx.lineWidth = 8; ctx.fillStyle = '#b07a4f'; rr(-120, 0, 240, 26, 8); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, 26); ctx.lineTo(0, 280); ctx.stroke();
    if (e.tea) { const tx = -40 + slide, tip = clamp((slide - 110) / 30); ctx.save(); ctx.translate(tx, 0); ctx.rotate(tip * 1.2); ctx.fillStyle = alphaCol('#d47a1c', .8); ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-26, -80); ctx.lineTo(26, -80); ctx.lineTo(20, 0); ctx.lineTo(-20, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = '#8c857a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-30, -60); ctx.lineTo(30, -60); ctx.moveTo(-28, -20); ctx.lineTo(28, -20); ctx.stroke(); ctx.restore();
      if (lean > .2) { ctx.fillStyle = alphaCol('#d47a1c', .7); ctx.beginPath(); ctx.ellipse(tx + 40, -4, 30 * lean, 8, 0, 0, 7); ctx.fill(); } }
    // seated passengers facing right (behind table on the left) and one facing left (right side)
    const seat = (x, face, pm) => { ctx.save(); ctx.translate(x, 150); ctx.fillStyle = '#2f6fd6'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(-90 * face - (face > 0 ? 0 : 0), -150, 30 * face, 260, 10); ctx.fill(); ctx.stroke(); rr(face > 0 ? -90 : -60, 60, 150, 50, 10); ctx.fill(); ctx.stroke();
      ctx.rotate(lean * .38 * face); ctx.translate(lean * 40 * face, 0); ctx.strokeStyle = ink; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(-20 * face, 40); ctx.lineTo(-10 * face, -90); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-14 * face, -50); ctx.lineTo(40 * face, -10 + lean * 30); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-20 * face, 40); ctx.lineTo(60 * face, 50); ctx.lineTo(60 * face, 130); ctx.stroke();
      ctx.lineWidth = 7; dFace([-10 * face, -140], pm, t, x, face * .6); ctx.restore(); };
    seat(-260, 1, mood); seat(260, -1, mood);
    // stop handle on the right wall
    const hx = 400, hy = -90; ctx.fillStyle = '#e0452b'; ctx.strokeStyle = ink; ctx.lineWidth = 8; rr(hx - 50, hy - 40, 100, 70, 10); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.translate(hx, hy + 20); ctx.rotate(lerp(-.15, 1.25, pull)); ctx.strokeStyle = ink; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 150); ctx.stroke(); ctx.strokeStyle = '#e0452b'; ctx.lineWidth = 10; ctx.stroke();
    ctx.fillStyle = '#e0452b'; ctx.strokeStyle = ink; ctx.lineWidth = 7; rr(-40, 140, 80, 40, 14); ctx.fill(); ctx.stroke(); ctx.restore();
    if (pull > 0 && pull < 1 || kfv(e.arm, 0, lt) > 0) { const ax = hx + Math.sin(lerp(-.15, 1.25, pull)) * -150, ay = hy + 20 + Math.cos(lerp(-.15, 1.25, pull)) * 160; ctx.strokeStyle = ink; ctx.lineWidth = 34; ctx.beginPath(); ctx.moveTo(560, 120); ctx.quadraticCurveTo(480, 120, ax, ay); ctx.stroke(); ctx.strokeStyle = '#f2c230'; ctx.lineWidth = 20; ctx.stroke(); ctx.fillStyle = '#ffd9b8'; ctx.strokeStyle = ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(ax, ay, 26, 0, 7); ctx.fill(); ctx.stroke(); }
    if (pu > .5 && pull < .05 && e.blink) { ctx.strokeStyle = alphaCol('#e0452b', .8); ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(hx, hy + 120, 120, 0, 7); ctx.stroke(); }
    airPuff(hx, hy - 50, vent, t);
    ctx.restore(); markBadge(e, lt, 330, -330); return;
  }
  // ---- side
  const brake = clamp(kfv(e.brake, 0, lt)), split = clamp(kfv(e.split, 0, lt)), gy = 250;
  // far hills + poles
  ctx.fillStyle = '#cfe3b8'; ctx.beginPath(); ctx.moveTo(-560, gy - 60); for (let x = -560; x <= 560; x += 40) ctx.lineTo(x, gy - 170 + 50 * Math.sin((x + pos * .12) / 170) + 20 * Math.sin((x + pos * .12) / 53)); ctx.lineTo(560, gy); ctx.lineTo(-560, gy); ctx.fill();
  for (let i = 0; i < 4; i++) { const x = ((i * 420 - pos * .9) % 1680 + 1680 * 4) % 1680 - 840; ctx.strokeStyle = '#7a5a3c'; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(x, gy); ctx.lineTo(x, gy - 470); ctx.moveTo(x - 50, gy - 440); ctx.lineTo(x + 50, gy - 440); ctx.stroke(); }
  ctx.strokeStyle = alphaCol(ink, .5); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-560, gy - 430); ctx.lineTo(560, gy - 430); ctx.stroke();
  // embankment + grass down to the bottom of the frame
  ctx.fillStyle = '#a8c98a'; ctx.fillRect(-700, gy + 60, 1400, 900); ctx.fillStyle = '#93b877'; for (let i = 0; i < 22; i++) { const x = ((i * 97 - pos * 1.4) % 1400 + 1400 * 4) % 1400 - 700, y = gy + 120 + (i * 53) % 700; ctx.beginPath(); ctx.ellipse(x, y, 40, 12, 0, 0, 7); ctx.fill(); }
  // rails + sleepers
  ctx.fillStyle = '#b9ad98'; ctx.fillRect(-560, gy + 8, 1120, 60); for (let i = 0; i < 16; i++) { const x = ((i * 80 - pos) % 1280 + 1280 * 4) % 1280 - 640; ctx.fillStyle = '#7a5a3c'; ctx.fillRect(x, gy + 10, 40, 22); }
  ctx.strokeStyle = ink; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-560, gy + 4); ctx.lineTo(560, gy + 4); ctx.stroke();
  // train: loco on the right, cars to the left; rear car slides away by split
  const top = gy - 300, bot = gy - 80, rot = pos / 34, sparks = brake > .5 && spd > .04 ? clamp(spd * 3) : 0, carL = 470;
  const o = { lean, mood, brake, sparks, rot };
  const sp = split * 300; ctx.save(); ctx.translate(e.tx ?? -170, 0);
  if (e.pipe) { // brake pipe under the train (drawn under bodies, over wheels)
    ctx.strokeStyle = ink; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(-1100 - sp, bot + 6); ctx.lineTo(-carL + 50 - sp, bot + 6); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-carL + 70, bot + 6); ctx.lineTo(500, bot + 6); ctx.stroke();
    ctx.strokeStyle = pcol; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(-1100 - sp, bot + 6); ctx.lineTo(-carL + 50 - sp, bot + 6); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-carL + 70, bot + 6); ctx.lineTo(500, bot + 6); ctx.stroke();
    if (p > .1) { ctx.setLineDash([14, 26]); ctx.lineDashOffset = -t * 60; ctx.strokeStyle = alphaCol('#ffffff', .8 * p); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-1100 - sp, bot + 6); ctx.lineTo(500, bot + 6); ctx.stroke(); ctx.setLineDash([]); } }
  trainCar(-2 * carL + 40 - sp, -carL - 20 - sp, top, bot, { ...o, col: '#2f8a5a' }, t);
  trainCar(-carL + 60, 40, top, bot, { ...o, col: '#2f8a5a' }, t);
  trainCar(80, 560, top - 10, bot, { ...o, loco: true, col: '#e0452b' }, t);
  // couplers / hoses
  const hose = (x0, x1, torn) => { ctx.strokeStyle = ink; ctx.lineWidth = 12; ctx.beginPath(); if (!torn) { ctx.moveTo(x0, bot + 6); ctx.quadraticCurveTo((x0 + x1) / 2, bot + 50, x1, bot + 6); } else { ctx.moveTo(x0, bot + 6); ctx.lineTo(x0 + 22, bot + 44); ctx.moveTo(x1, bot + 6); ctx.lineTo(x1 - 22, bot + 44); } ctx.stroke();
    ctx.fillStyle = '#3c3833'; rr(x0 - 4, bot - 40, (x1 - x0) / 2 + 4, 18, 4); ctx.fill(); rr((x0 + x1) / 2, bot - 40, (x1 - x0) / 2 + 4, 18, 4); ctx.fill(); };
  hose(40, 80, false);
  if (split < .02) hose(-carL - 20, -carL + 60, false); else { hose(-carL - 20 - sp, -carL + 60, true); airPuff(-carL - 2 - sp, bot + 50, clamp(p * 3) * (1 - clamp((lt - 99) / 1)), t); airPuff(-carL + 40, bot + 50, clamp(p * 3), t); }
  airPuff(-carL + 330, top - 10, vent, t);
  // speed lines
  if (spd > .25) { ctx.strokeStyle = alphaCol(ink, .35 * spd); ctx.lineWidth = 6; for (let i = 0; i < 6; i++) { const y = top + 20 + i * 42, x = ((t * 2600 + i * 271) % 1400) - 700; ctx.beginPath(); ctx.moveTo(-x - 900, y); ctx.lineTo(-x - 900 + 200 * spd, y); ctx.stroke(); } }
  ctx.restore(); ctx.restore();
  if (e.speedo) dial(e.sx ?? 300, e.sy ?? -400, e.sr ?? 140, 80 * spd, 100, 'км/ч', { red: 'high' });
  if (e.gauge) dial(e.gx ?? -300, e.gy ?? -400, e.gr ?? 140, 5 * p, 6, 'атм', { red: 'low', dec: 1, col: '#2f6fd6' });
  markBadge(e, lt, 330, -330);
};

V.wrist = (e, lt, t) => { // doodle inner forearm and palm (palm up, fingers up, thumb on the viewer's right); ~560 x 1000 around (0,0), wrist crease at y 40.
  // All values number or [[sec, v]]: pinch 0..1 (thumb and little finger touch, wrist bends a little), pl true|false (has the palmaris longus tendon; default true),
  // pop 0..1 (how much the tendons stand out, default = pinch), hl 0..1 (orange glow on the middle tendon or on its empty place), xray 0..1 (skin fades, muscles and tendons show;
  // missing PL = dashed outline), graft 0..1 (the PL tendon lifts out to the right, for surgeons), flip: true (left hand), mark + markAt, label (text under the arm).
  const ink = INKC(), skin = '#ffd9b8', pinch = clamp(kfv(e.pinch, 0, lt)), pop = clamp(kfv(e.pop, pinch, lt)), hl = clamp(kfv(e.hl, 0, lt)), xr = clamp(kfv(e.xray, 0, lt)), graft = clamp(kfv(e.graft, 0, lt));
  const hasPL = kfv(e.pl, true, lt) !== false, pu = .5 + .5 * Math.sin(t * 6);
  ctx.save(); if (e.flip) ctx.scale(-1, 1); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = ink; ctx.lineWidth = 9;
  // forearm (goes down off frame)
  const arm = () => { ctx.beginPath(); ctx.moveTo(-135, 40); ctx.bezierCurveTo(-150, 250, -190, 420, -215, 600); ctx.lineTo(215, 600); ctx.bezierCurveTo(190, 420, 150, 250, 135, 40); ctx.closePath(); };
  ctx.fillStyle = skin; arm(); ctx.fill(); ctx.stroke();
  // palm
  const bend = pinch * .12; ctx.save(); ctx.translate(0, 40); ctx.scale(1, 1 - bend); ctx.translate(0, -40);
  ctx.fillStyle = skin; rr(-165, -270, 330, 330, 90); ctx.fill(); ctx.stroke();
  // fingers: index..little from right to left (thumb on the right); little finger bends toward the thumb on pinch
  const F = [[105, 250], [35, 285], [-35, 265], [-105, 205]];
  F.forEach(([x, L], i) => { const curl = i === 3 ? pinch : pinch * .25; const len = L * (1 - .45 * curl); ctx.save(); ctx.translate(x, -250); ctx.rotate((i - 1.5) * .06 + (i === 3 ? .55 * pinch : 0));
    ctx.fillStyle = skin; rr(-32, -len, 64, len + 40, 32); ctx.fill(); ctx.stroke(); ctx.lineWidth = 5; for (const k of [.36, .68]) { ctx.beginPath(); ctx.moveTo(-16, -len * k); ctx.quadraticCurveTo(0, -len * k + 8, 16, -len * k); ctx.stroke(); } ctx.restore(); ctx.lineWidth = 9; });
  // palm lines
  ctx.lineWidth = 5; ctx.strokeStyle = alphaCol(ink, .55); ctx.beginPath(); ctx.moveTo(-150, -150); ctx.quadraticCurveTo(-20, -110, 120, -170); ctx.moveTo(-150, -80); ctx.quadraticCurveTo(0, -60, 70, -120); ctx.moveTo(100, -40); ctx.quadraticCurveTo(40, -110, 60, -230); ctx.stroke();
  // thumb from the lower right of the palm; on pinch swings over to the little finger
  ctx.strokeStyle = ink; ctx.lineWidth = 9; ctx.save(); ctx.translate(140, -20); ctx.rotate(lerp(.5, -.7, pinch)); ctx.fillStyle = skin; rr(-36, -lerp(210, 345, pinch), 72, lerp(210, 345, pinch) + 30, 36); ctx.fill(); ctx.stroke(); ctx.restore();
  if (pinch > .9) { ctx.fillStyle = alphaCol('#e0452b', .6 * pu); ctx.beginPath(); ctx.arc(-120, -300, 22, 0, 7); ctx.fill(); }
  ctx.restore();
  // wrist creases
  ctx.strokeStyle = alphaCol(ink, .6); ctx.lineWidth = 5; for (const y of [60, 88]) { ctx.beginPath(); ctx.moveTo(-110, y); ctx.quadraticCurveTo(0, y + 10, 110, y); ctx.stroke(); }
  // x-ray: muscles and tendons inside the forearm
  if (xr > .02) { ctx.save(); arm(); ctx.clip(); ctx.globalAlpha = xr;
    ctx.fillStyle = 'rgba(255,240,225,0.55)'; ctx.fillRect(-260, 40, 520, 600);
    const mus = (x, y, w, h, col, dash) => { ctx.fillStyle = dash ? 'transparent' : col; ctx.strokeStyle = dash ? alphaCol('#e0452b', .8) : ink; ctx.lineWidth = 6; if (dash) ctx.setLineDash([16, 12]); ctx.beginPath(); ctx.ellipse(x, y, w, h, 0, 0, 7); if (!dash) ctx.fill(); ctx.stroke(); ctx.setLineDash([]); };
    mus(-80, 470, 55, 150, '#e07a6a'); mus(80, 470, 55, 150, '#e07a6a');
    ctx.strokeStyle = '#f2e3a0'; ctx.lineWidth = 16; for (const x of [-70, 70]) { ctx.beginPath(); ctx.moveTo(x, 330); ctx.quadraticCurveTo(x * .9, 160, x * .8, 40); ctx.stroke(); }
    if (hasPL) { mus(0, 520, 40, 110, '#d9604c'); ctx.strokeStyle = '#ffd34d'; ctx.lineWidth = 18; ctx.beginPath(); ctx.moveTo(0, 410); ctx.lineTo(0, 20); ctx.stroke(); ctx.strokeStyle = ink; ctx.lineWidth = 4; ctx.stroke(); }
    else { mus(0, 520, 40, 110, '', true); ctx.strokeStyle = alphaCol('#e0452b', .8); ctx.setLineDash([16, 12]); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, 410); ctx.lineTo(0, 40); ctx.stroke(); ctx.setLineDash([]); }
    ctx.restore();
    if (hasPL) { ctx.save(); ctx.globalAlpha = xr * .8; ctx.fillStyle = alphaCol('#ffd34d', .55); ctx.beginPath(); ctx.moveTo(0, 40); ctx.lineTo(-120, -220); ctx.lineTo(120, -220); ctx.closePath(); ctx.fill(); ctx.restore(); } }
  // raised tendons on the wrist (skin view): FCR on the thumb side always, PL in the middle when present
  const cord = (x, k, hot) => { if (k <= .02) return; const y0 = 70, y1 = 330; ctx.save(); ctx.globalAlpha = k * (1 - xr);
    ctx.strokeStyle = alphaCol('#b07a5a', .8); ctx.lineWidth = 30; ctx.beginPath(); ctx.moveTo(x + 8, y0); ctx.quadraticCurveTo(x + 4, (y0 + y1) / 2, x + 6, y1); ctx.stroke();
    ctx.strokeStyle = '#fff1e3'; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(x - 3, y0); ctx.quadraticCurveTo(x - 6, (y0 + y1) / 2, x - 4, y1); ctx.stroke();
    if (hot > 0) { ctx.globalAlpha = hot; glow('rgba(255,90,31,.8)', 24); ctx.strokeStyle = alphaCol('#ff5a1f', .5 + .5 * pu); ctx.lineWidth = 8; rr(x - 40, y0 - 20, 80, y1 - y0 + 40, 40); ctx.stroke(); noGlow(); }
    ctx.restore(); };
  cord(62, pop * .8, 0);
  if (hasPL && graft < .02) cord(0, pop, hl);
  else if (!hasPL && hl > 0) { ctx.save(); ctx.globalAlpha = hl; ctx.strokeStyle = alphaCol('#ff5a1f', .5 + .5 * pu); ctx.lineWidth = 8; ctx.setLineDash([14, 12]); rr(-40, 50, 80, 300, 40); ctx.stroke(); ctx.setLineDash([]); font('Hand', 90, 700); ctx.fillStyle = '#e0452b'; ctx.textAlign = 'center'; ctx.fillText('?', 0, 230); ctx.restore(); }
  if (hasPL && graft >= .02) { // tendon lifted out like a string
    ctx.save(); ctx.strokeStyle = alphaCol('#e0452b', .7); ctx.setLineDash([12, 10]); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, 70); ctx.lineTo(0, 330); ctx.stroke(); ctx.setLineDash([]);
    const dx = 330 * easeOut(graft), dy = -60 * graft; ctx.translate(dx, dy); ctx.rotate(.25 * graft); ctx.strokeStyle = ink; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(0, 60); ctx.bezierCurveTo(30, 150, -30, 250, 0, 340); ctx.stroke();
    ctx.strokeStyle = '#ffd34d'; ctx.lineWidth = 14; ctx.stroke(); ctx.restore(); }
  ctx.restore();
  if (e.label) { font('IDB', 64); ctx.fillStyle = INKC(); ctx.textAlign = 'center'; ctx.fillText(e.label, 0, e.ly ?? 560); }
  markBadge(e, lt, 260, -300);
};

window.DURATION = D.duration;
window.filmReady = true;
window.seek(Number(Q.get('t') || 0));
