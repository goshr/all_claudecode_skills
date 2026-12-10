// Flat ink-outlined prop cards for the IRS short (drawn in Canvas2D, shown as unlit FX cards in the 3D world).
import { Pen, INK } from "./toon";

const FONT = (px: number) => `900 ${px}px "Arial Black", Impact, "DejaVu Sans", sans-serif`;
export const txt = (p: Pen, s: string, x: number, y: number, px: number, col: string, ol = 0) => {
  const g = p.g; g.font = FONT(px); g.textAlign = "center"; g.textBaseline = "middle";
  if (ol) { g.lineWidth = ol; g.strokeStyle = INK; g.lineJoin = "round"; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y);
};
const rr = (x0: number, y0: number, x1: number, y1: number, r: number): [number, number][] => {
  const pts: [number, number][] = [];
  const c = [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]] as const;
  for (const [cx, cy, a0] of c) for (let i = 0; i <= 6; i++) { const a = ((a0 + i * 15) * Math.PI) / 180; pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
  return pts;
};

/** tax form, 400 x 520: header band with the form name, ruled lines, optional stamp */
export const fxDoc = (p: Pen, name: string, band = "#2f5fa8", stamp: "" | "ok" | "no" = "") => {
  p.poly([[20, 20], [330, 20], [380, 70], [380, 500], [20, 500]], "#fbf7ec", 10);
  p.poly([[330, 20], [330, 70], [380, 70]], "#e4dccb", 8);
  p.poly([[40, 45], [310, 45], [310, 160], [40, 160]], band, 0);
  txt(p, name, 175, 104, name.length > 5 ? 66 : 88, "#ffffff");
  for (let i = 0; i < 6; i++) { p.g.fillStyle = "#b9b2a2"; p.g.fillRect(50, 200 + i * 45, i % 2 ? 230 : 290, 14); }
  if (stamp === "ok") { p.ell(290, 420, 70, 70, "#3fae5a", 10); p.stroke([[255, 420], [282, 448], [330, 392]], 18, "#ffffff"); }
  if (stamp === "no") { p.ell(290, 420, 70, 70, "#d8443c", 10); p.stroke([[262, 392], [318, 448]], 18, "#ffffff"); p.stroke([[318, 392], [262, 448]], 18, "#ffffff"); }
};
/** stack of bills with a price tag, 520 x 420 */
export const fxMoney = (p: Pen, label: string) => {
  for (let i = 0; i < 6; i++) {
    const y = 330 - i * 34;
    p.poly([[60, y], [460, y], [470, y + 40], [70, y + 40]], i % 2 ? "#7cc46a" : "#6ab35a", 8);
  }
  p.ell(265, 160, 38, 22, "#4f9a44", 6);
  p.poly(rr(70, 20, 450, 120, 26), "#ffd23f", 10);
  txt(p, label, 260, 72, 76, INK);
};
/** rounded sign with big text, 600 x 260 */
export const fxSign = (p: Pen, s: string, bg: string, fg = "#ffffff") => {
  p.poly(rr(20, 20, 580, 240, 50), bg, 12);
  txt(p, s, 300, 132, s.length > 5 ? 110 : 150, fg, 14);
};
/** gold coin, 160 x 160 */
export const fxCoin = (p: Pen) => {
  p.ell(80, 80, 66, 66, "#f2c230", 9);
  p.ell(80, 80, 46, 46, "#ffd95a", 5);
  txt(p, "$", 80, 84, 64, "#b98710");
};
/** US mailbox on a post, 400 x 520; flag 0 down .. 1 up */
export const fxMailbox = (p: Pen, flag: number) => {
  p.poly([[180, 300], [220, 300], [220, 510], [180, 510]], "#8a5a34", 9);
  p.poly([[40, 300], [40, 160], [60, 110], [120, 80], [280, 80], [340, 110], [360, 160], [360, 300]], "#3d68b8", 11);
  p.ell(60, 200, 22, 100, "#2c4f92", 9);
  const a = (-Math.PI / 2) * flag;
  const P = (x: number, y: number): [number, number] => [340 + (x - 340) * Math.cos(a) - (y - 200) * Math.sin(a), 200 + (x - 340) * Math.sin(a) + (y - 200) * Math.cos(a)];
  p.poly([P(330, 200), P(420, 200), P(420, 212), P(330, 212)].map(([x, y]) => [x - 40, y] as [number, number]), "#d8443c", 7);
  p.poly([P(390, 160), P(430, 160), P(430, 205), P(390, 205)].map(([x, y]) => [x - 40, y] as [number, number]), "#d8443c", 7);
};
/** envelope with an IRS seal, 420 x 280 */
export const fxEnvelope = (p: Pen) => {
  p.poly([[20, 30], [400, 30], [400, 260], [20, 260]], "#fbf7ec", 10);
  p.stroke([[20, 30], [210, 160], [400, 30]], 9);
  p.poly(rr(60, 175, 210, 245, 14), "#d8443c", 7);
  txt(p, "IRS", 135, 212, 50, "#ffffff");
};
/** paycheck with a bite out of it, 600 x 300; bite 0..1 */
export const fxPaycheck = (p: Pen, bite: number) => {
  p.poly([[20, 30], [580, 30], [580, 270], [20, 270]], "#e9f3df", 10);
  txt(p, "PAYCHECK", 230, 85, 58, "#2f6a3a");
  txt(p, "$ 1,240.00", 300, 175, 68, INK);
  p.g.fillStyle = "#9bb58f"; p.g.fillRect(50, 222, 380, 12);
  if (bite > 0) {
    p.g.save(); p.g.globalCompositeOperation = "destination-out";
    for (let i = 0; i < 4; i++) { p.g.beginPath(); p.g.arc(585, 60 + i * 55, 70 * bite, 0, 7); p.g.fill(); }
    p.g.restore();
    txt(p, "TAX", 500, 240, 40, "#d8443c");
  }
};
/** glass jar filling with coins, 380 x 480; fill 0..1 */
export const fxJar = (p: Pen, fill: number) => {
  p.poly([[60, 90], [320, 90], [340, 140], [340, 450], [40, 450], [40, 140]], "rgba(215,236,247,0.55)", 11);
  const n = Math.round(fill * 24);
  for (let i = 0; i < n; i++) { const r = Math.floor(i / 6), c = i % 6; p.ell(75 + c * 46 + (r % 2) * 20, 420 - r * 40, 26, 16, "#f2c230", 6); }
  p.poly([[50, 50], [330, 50], [330, 95], [50, 95]], "#c9a15a", 10);
  p.poly(rr(90, 190, 290, 270, 18), "#ffffff", 7);
  txt(p, "EITC", 190, 232, 56, "#2f6a3a");
};
/** wall calendar page, 400 x 440 */
export const fxCalendar = (p: Pen, year: number, flip: number) => {
  p.poly([[20, 40], [380, 40], [380, 420], [20, 420]], "#fbf7ec", 11);
  p.poly([[20, 40], [380, 40], [380, 140], [20, 140]], year >= 2029 ? "#d8443c" : "#2f5fa8", 11);
  for (const x of [90, 310]) p.ell(x, 40, 14, 26, "#9aa1ad", 7);
  txt(p, String(year), 200, 96, 86, "#ffffff");
  for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) { p.g.fillStyle = "#c9c2b2"; p.g.fillRect(50 + c * 52, 175 + r * 58, 34, 30); }
  if (flip > 0) p.poly([[20, 140 + 280 * (1 - flip)], [380, 140 + 280 * (1 - flip)], [380, 140], [20, 140]], "#e9e2d2", 9);
};
/** big watching eye, 600 x 340; open 0..1 */
export const fxEye = (p: Pen, open: number) => {
  const h = 150 * open;
  p.ell(300, 170, 270, Math.max(8, h), "#ffffff", 14);
  if (open > 0.2) { p.ell(300, 170, 95 * open, 95 * open, "#2f6fb5", 10); p.ell(300, 170, 45 * open, 45 * open, INK, 0); p.ell(325, 145, 18, 18, "#ffffff", 0); }
  p.arc(300, 170 + 30, 300, 230, 200, 340, 12);
};
/** speech bubble with a symbol, 360 x 320 */
export const fxBubble = (p: Pen, sym: string, col = INK) => {
  p.poly([...rr(20, 20, 340, 230, 70), [150, 230], [110, 300], [200, 230]] as [number, number][], "#ffffff", 10);
  txt(p, sym, 180, 128, sym.length > 2 ? 80 : 150, col);
};
/** phone in a hand-held card, 380 x 720. page: 0 login, 1 account, 2..5 transcript rows shown */
export const fxPhone = (p: Pen, page: number) => {
  p.poly(rr(20, 20, 360, 700, 46), "#20232b", 11);
  p.poly(rr(42, 70, 338, 650, 16), "#f4f6fa", 0);
  p.g.fillStyle = "#1d3f7a"; p.g.fillRect(42, 70, 296, 92);
  txt(p, "IRS", 190, 104, 50, "#ffffff");
  txt(p, "Online Account", 190, 146, 26, "#cfe0ff");
  if (page < 1) {
    for (const y of [240, 320]) p.poly(rr(70, y, 310, y + 56, 10), "#ffffff", 5);
    p.poly(rr(90, 420, 290, 490, 20), "#2f6fb5", 6);
    txt(p, "LOG IN", 190, 456, 40, "#ffffff");
    return;
  }
  txt(p, page < 2 ? "Records" : "Wage & Income", 190, 205, 34, "#1d3f7a");
  const rows: [string, string][] = [["W-2", "#2f6fb5"], ["1099-NEC", "#3f9a5a"], ["1099-K", "#c9822e"], ["1099-INT", "#7b5ac9"]];
  const n = page < 2 ? 0 : Math.min(4, page - 1);
  if (page < 2) { p.poly(rr(70, 260, 310, 360, 14), "#2f6fb5", 6); txt(p, "TRANSCRIPT", 190, 312, 32, "#ffffff"); }
  for (let i = 0; i < n; i++) {
    const y = 250 + i * 92;
    p.poly(rr(62, y, 318, y + 76, 12), "#ffffff", 5);
    p.g.fillStyle = rows[i][1]; p.g.fillRect(62, y, 18, 76);
    txt(p, rows[i][0], 175, y + 38, 36, INK);
    p.stroke([[272, y + 40], [286, y + 54], [306, y + 26]], 8, "#3fae5a");
  }
};
/** small house / car icons for the landlord's bubble, 360 x 320 */
export const fxHouse = (p: Pen) => {
  p.poly([...rr(20, 20, 340, 230, 70), [150, 230], [110, 300], [200, 230]] as [number, number][], "#ffffff", 10);
  p.poly([[110, 130], [180, 70], [250, 130], [250, 200], [110, 200]], "#e0763a", 8);
  p.poly([[165, 150], [195, 150], [195, 200], [165, 200]], "#7a4a2a", 6);
  p.poly([[235, 60], [270, 60], [270, 150], [235, 150]], "#3d68b8", 7);
  txt(p, "$", 252, 104, 46, "#ffffff");
};
