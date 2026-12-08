// Extra painted textures for the Grace Groner short (flat colour + dark seams, same style as paint.js)
import { rng } from './paint.js';
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const INK = '#241726';
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
const txt = (g, s, x, y, size, col, opts = {}) => {
  g.save(); g.font = `${opts.weight || 900} ${size}px ${opts.font || '"Arial Black", Arial, sans-serif'}`; g.textAlign = opts.align || 'center'; g.textBaseline = 'middle';
  if (opts.stroke) { g.lineJoin = 'round'; g.lineWidth = opts.stroke; g.strokeStyle = opts.strokeCol || INK; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y); g.restore();
};
export function brick(seed = 11, base = [178, 86, 64]) {
  const [c, g] = cv(512, 512), r = rng(seed); g.fillStyle = '#d8c8b0'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 16; y++) for (let x = -1; x < 9; x++) {
    const k = 0.85 + r() * 0.3; g.fillStyle = `rgb(${base[0] * k | 0},${base[1] * k | 0},${base[2] * k | 0})`;
    g.fillRect(x * 64 + (y % 2) * 32 + 3, y * 32 + 3, 58, 26);
  }
  return c;
}
export function wallpaper(bg = '#a9c4a8', dot = '#e8d9c4', kind = 'flowers', seed = 3) {
  const [c, g] = cv(512, 512), r = rng(seed); g.fillStyle = bg; g.fillRect(0, 0, 512, 512);
  if (kind === 'stripes') for (let x = 0; x < 512; x += 64) { g.fillStyle = dot; g.globalAlpha = 0.35; g.fillRect(x, 0, 24, 512); g.globalAlpha = 1; }
  else for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
    const cx = x * 128 + 64 + (y % 2) * 64, cy = y * 128 + 64; g.fillStyle = dot;
    for (let k = 0; k < 5; k++) { const a = k / 5 * 6.283; g.beginPath(); g.ellipse(cx + Math.cos(a) * 11, cy + Math.sin(a) * 11, 8, 8, 0, 0, 7); g.fill(); }
    g.fillStyle = '#f2c46a'; g.beginPath(); g.ellipse(cx, cy, 6, 6, 0, 0, 7); g.fill();
  }
  return c;
}
export function checker(a = '#f1e6d2', b = '#c9b79c') {
  const [c, g] = cv(256, 256); for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? a : b; g.fillRect(x * 64, y * 64, 64, 64); }
  g.strokeStyle = 'rgba(36,23,38,.35)'; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 256); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(256, i * 64); g.stroke(); }
  return c;
}
export function cork(seed = 5) {
  const [c, g] = cv(512, 512), r = rng(seed); g.fillStyle = '#c99a62'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2500; i++) { g.fillStyle = ['#b5844f', '#d8ad78', '#a8733f'][(r() * 3) | 0]; g.fillRect(r() * 512, r() * 512, 2 + r() * 4, 2 + r() * 3); }
  return c;
}
export function asphalt(seed = 9) {
  const [c, g] = cv(512, 512), r = rng(seed); g.fillStyle = '#5d5e66'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 3000; i++) { g.fillStyle = ['#53545c', '#696a72', '#4c4d55'][(r() * 3) | 0]; g.fillRect(r() * 512, r() * 512, 2, 2); }
  return c;
}
/** sign / label: lines = [[text, size, color], ...] */
export function sign(w, h, bg, lines, opts = {}) {
  const [c, g] = cv(w, h); g.fillStyle = bg; rr(g, 0, 0, w, h, opts.r ?? 16); g.fill();
  if (opts.border !== false) { g.lineWidth = opts.bw || 14; g.strokeStyle = opts.borderCol || INK; rr(g, 7, 7, w - 14, h - 14, opts.r ?? 14); g.stroke(); }
  const tot = lines.reduce((s, l) => s + l[1] * 1.15, 0); let y = h / 2 - tot / 2;
  for (const [t, size, col, o] of lines) { y += size * 0.575; txt(g, t, w / 2, y, size, col, o || {}); y += size * 0.575; }
  return c;
}
export function frameArt(kind = 'landscape') {
  const [c, g] = cv(320, 256); g.fillStyle = '#c9963e'; g.fillRect(0, 0, 320, 256); g.fillStyle = '#8f6424'; g.fillRect(14, 14, 292, 228);
  if (kind === 'landscape') { g.fillStyle = '#9fd0ee'; g.fillRect(22, 22, 276, 120); g.fillStyle = '#7cb05a'; g.beginPath(); g.ellipse(110, 190, 170, 80, 0, 0, 7); g.fill(); g.fillStyle = '#5f9248'; g.beginPath(); g.ellipse(260, 200, 140, 70, 0, 0, 7); g.fill(); g.fillStyle = '#fff2b0'; g.beginPath(); g.arc(240, 70, 22, 0, 7); g.fill(); }
  else if (kind === 'flowers') { g.fillStyle = '#efe3cf'; g.fillRect(22, 22, 276, 212); for (let i = 0; i < 6; i++) { g.fillStyle = ['#e07a8a', '#f2c46a', '#9a80c8'][i % 3]; g.beginPath(); g.arc(90 + (i % 3) * 70, 90 + ((i / 3) | 0) * 70, 26, 0, 7); g.fill(); } }
  else { g.fillStyle = '#e9d8c0'; g.fillRect(22, 22, 276, 212); g.fillStyle = '#f6dcc8'; g.beginPath(); g.arc(160, 110, 50, 0, 7); g.fill(); g.fillStyle = '#7a6aa0'; g.fillRect(100, 160, 120, 74); }
  g.lineWidth = 10; g.strokeStyle = INK; g.strokeRect(5, 5, 310, 246);
  return c;
}
/** warm interior seen through Grace's window: table piled with money + certificates */
export function windowMoney() {
  const [c, g] = cv(512, 512); const gr = g.createRadialGradient(256, 300, 30, 256, 300, 360); gr.addColorStop(0, '#ffe7a6'); gr.addColorStop(1, '#e8a25a'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  g.fillStyle = '#7a4a2c'; g.fillRect(90, 330, 332, 26); g.fillRect(110, 356, 20, 156); g.fillRect(382, 356, 20, 156);
  for (let s = 0; s < 6; s++) for (let k = 0; k < 4 + (s % 3); k++) { const x = 105 + s * 52, y = 316 - k * 16; g.fillStyle = '#6fae5f'; g.fillRect(x, y, 46, 14); g.strokeStyle = INK; g.lineWidth = 3; g.strokeRect(x, y, 46, 14); g.fillStyle = '#d9efc8'; g.fillRect(x + 18, y + 3, 10, 8); }
  g.fillStyle = '#f6efd8'; g.fillRect(170, 150, 172, 110); g.strokeStyle = '#3f7d4a'; g.lineWidth = 8; g.strokeRect(178, 158, 156, 94); txt(g, 'ABBOTT', 256, 192, 30, '#2e5c38'); txt(g, 'ONE SHARE', 256, 228, 18, '#2e5c38');
  g.fillStyle = '#c2464a'; g.fillRect(0, 0, 90, 512); g.fillRect(422, 0, 90, 512);
  return c;
}
export function certificate() {
  const [c, g] = cv(512, 352); g.fillStyle = '#f6efd8'; g.fillRect(0, 0, 512, 352); g.strokeStyle = '#3f7d4a'; g.lineWidth = 14; g.strokeRect(14, 14, 484, 324);
  g.lineWidth = 3; g.strokeRect(34, 34, 444, 284);
  txt(g, 'ABBOTT', 256, 110, 66, '#2e5c38'); txt(g, 'LABORATORIES', 256, 168, 34, '#2e5c38'); txt(g, 'ONE SHARE  •  1935', 256, 226, 26, '#7a5a2a');
  g.fillStyle = '#c2464a'; g.beginPath(); g.arc(420, 278, 30, 0, 7); g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
  return c;
}
export function newspaper(head, year) {
  const [c, g] = cv(400, 512); g.fillStyle = '#efe8d8'; g.fillRect(0, 0, 400, 512); g.strokeStyle = INK; g.lineWidth = 10; g.strokeRect(5, 5, 390, 502);
  txt(g, 'THE DAILY TIMES', 200, 46, 30, INK); g.fillStyle = INK; g.fillRect(24, 70, 352, 4);
  txt(g, head, 200, 126, head.length > 10 ? 40 : 52, INK); txt(g, year, 200, 182, 34, '#b8282b');
  g.fillStyle = '#9a948a'; g.fillRect(30, 214, 340, 160); for (let i = 0; i < 6; i++) { g.fillStyle = '#b8b2a6'; g.fillRect(30, 392 + i * 18, i % 2 ? 300 : 340, 8); }
  return c;
}
export function calendar() { return sign(400, 460, '#f6f0e2', [['JANUARY', 40, '#ffffff', { stroke: 8 }], ['1935', 130, '#2a1e1a'], ['', 20, INK]], { r: 10 }); }
export function moonWindow() {
  const [c, g] = cv(256, 320); g.fillStyle = '#28305c'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#f6eec8'; g.beginPath(); g.arc(170, 90, 34, 0, 7); g.fill();
  const r = rng(7); for (let i = 0; i < 30; i++) { g.fillStyle = '#f6eec8'; g.fillRect(r() * 256, r() * 320, 3, 3); } return c;
}
export function brightWindow() { const [c, g] = cv(128, 160); const gr = g.createLinearGradient(0, 0, 0, 160); gr.addColorStop(0, '#dff2ff'); gr.addColorStop(1, '#a9d4f0'); g.fillStyle = gr; g.fillRect(0, 0, 128, 160); g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.moveTo(20, 160); g.lineTo(70, 0); g.lineTo(95, 0); g.lineTo(45, 160); g.fill(); return c; }
export function books(seed = 4) {
  const [c, g] = cv(512, 512), r = rng(seed); g.fillStyle = '#5a3a24'; g.fillRect(0, 0, 512, 512);
  for (let row = 0; row < 4; row++) { let x = 10; const y0 = row * 128; g.fillStyle = '#3e2616'; g.fillRect(0, y0 + 116, 512, 12);
    while (x < 500) { const w = 16 + r() * 22, h = 70 + r() * 40; g.fillStyle = ['#a8343a', '#2f5d8a', '#3f7d4a', '#d9a441', '#6a4a8a', '#e8dcc4'][(r() * 6) | 0]; g.fillRect(x, y0 + 116 - h, w, h); g.strokeStyle = INK; g.lineWidth = 2; g.strokeRect(x, y0 + 116 - h, w, h); x += w + 2; } }
  return c;
}
export function jarLabel() { return sign(256, 128, '#f6efd8', [['DIVIDENDS', 40, '#2e5c38']], { r: 8, bw: 8 }); }
