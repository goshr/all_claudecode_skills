// Timeline of "Britain Taxed Sunlight" (our original short, the 1696-1851 window tax), timed to the voice words
// (public/windows/words.json) in the cartoon-3d-short camera grammar. The world is the template town; five hero houses
// stand on the near quay (fronts at z -36.5, facing the river) where windows get bricked up shot by shot; a dark
// interior room set sits far away at (0, D0, -600).
export const FPS = 30;
export const TOTAL = 1668;
export const D0 = 6.0;
export const HALF = 27;
export const FILES = [-1.65, -0.55, 0.55, 1.65];
export const ROW_GAP = 1.3;
export const COUNT = 0;
export const PARK: V3 = [70, D0, -75];
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;

// ---------------- the bridge stands still ----------------
export const front = (_tau: number) => 0;
export const marchPhase = (tau: number) => ((tau % 1) + 1) % 1;
export const SNAP = 1e9, DROP0 = 1e9, DROP1 = 1e9, DROP_H = 0;
export const stomp = (_tau: number) => 1;
export const shapeZ = (z: number) => (Math.abs(z) < HALF ? Math.cos((Math.PI * z) / (2 * HALF)) : 0);
export const dropW = (_z: number) => 0;
export const dropU = (_tau: number) => 0;
export type BridgeState = { bounce: number; drop: number; snap: number; collapsed: boolean };
export const deckY = (_z: number, _b: BridgeState) => D0;
export const bridgeState = (_id: number, _t: number): BridgeState => ({ bounce: 0, drop: 0, snap: 0, collapsed: false });
export const ANCHOR: V3 = [-2.7, D0 + 0.62, -37];
export const snapEnd = (_s: number): V3 => ANCHOR;

// ---------------- hero houses + windows ----------------
export const FRONT_Z = -36.5;
export const HEROES = [
  { x: -22, w: 9, h: 8.4, si: 0 },
  { x: -32.5, w: 9, h: 8.4, si: 1 },   // the "winking" house
  { x: -43, w: 9, h: 9.8, si: 3 },
  { x: -53.5, w: 9, h: 8.4, si: 6, fresh: true }, // a new home built with few windows
  { x: -64, w: 9, h: 8.4, si: 4 },
];
export const WIN_X = [-3.375, -1.125, 1.125, 3.375];
export const winPos = (h: number, fl: number, i: number): V3 => [HEROES[h].x + WIN_X[i], D0 + fl * 2.8 + 0.9 + 0.625, FRONT_Z];
export const doorX = (h: number) => HEROES[h].x + WIN_X[2];
/** windows a new home simply never had (wall, not brick) */
export const ABSENT = (h: number, fl: number, i: number) => !!HEROES[h].fresh && !((fl === 1 && i === 1) || (fl === 2 && i === 2)) && !(fl === 0 && i === 2);
const SCHED: Record<string, number> = {};
const at = (h: number, list: [number, number][], tb: number) => list.forEach(([fl, i]) => (SCHED[`${h}.${fl}.${i}`] = tb));
at(0, [[0, 0]], 16.0); at(0, [[0, 1]], 16.88); at(0, [[2, 1], [1, 3]], 18.0);
at(1, [[0, 0], [0, 1], [0, 3], [1, 0], [1, 1], [1, 3], [2, 0], [2, 1], [2, 2], [2, 3]], 17.45);
at(2, [[1, 1], [2, 2], [0, 3], [1, 0]], 18.0);
at(4, [[1, 1], [1, 2], [2, 0], [2, 3]], 18.0);
export const KNOCK_T = 49.78;
/** fraction of the window laid with bricks (0 open .. 1 sealed) */
export const brickK = (id: number, t: number, h: number, fl: number, i: number) => {
  if (id === 1) return h === 0 && fl === 1 && i === 1 ? clamp01((t - 0.5) / 2.6) : 0;
  if (h === 0 && fl === 0 && i === 0 && t >= KNOCK_T) return 0;
  const tb = SCHED[`${h}.${fl}.${i}`];
  return tb === undefined ? 0 : clamp01((t - tb) / 0.7 + 1);
};
export const ROOM: V3 = [0, D0, -600];

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "hook" | "aerial" | "coins" | "count" | "brick" | "fresh" | "room" | "bill" | "lie" | "check" | "doctor" | "cheer"
  | "knock" | "today" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean;
  sunAz?: number; sunEl?: number; disc?: boolean; stink: (t: number) => number; flow?: number; ladder?: boolean; pile?: boolean };
const S0 = () => 0;
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 107, light: "day", crowd: "hook", tau: (t) => t, stink: S0, flow: 0, ladder: true, sunAz: 120 },
  { id: 2, a: 107, b: 270, light: "day", crowd: "aerial", tau: (t) => t, stink: S0, flow: 0, sunAz: 120 },
  { id: 3, a: 270, b: 354, light: "day", crowd: "coins", tau: (t) => t, stink: S0, flow: 0, sunAz: 120 },
  { id: 4, a: 354, b: 443, light: "day", crowd: "count", tau: (t) => t, stink: S0, flow: 0, sunAz: 120 },
  { id: 5, a: 443, b: 592, light: "day", crowd: "brick", tau: (t) => t, stink: S0, flow: 0, sunAz: 120 },
  { id: 6, a: 592, b: 659, light: "day", crowd: "fresh", tau: (t) => t, stink: S0, flow: 0, sunAz: 120, pile: true },
  { id: 7, a: 659, b: 736, light: "golden", crowd: "room", tau: (t) => t, stink: S0, flow: 0 },
  { id: 8, a: 736, b: 841, light: "golden", crowd: "bill", tau: (t) => t, stink: S0, flow: 0 },
  { id: 9, a: 841, b: 971, light: "golden", crowd: "lie", tau: (t) => t, stink: S0, flow: 0, pile: true },
  { id: 10, a: 971, b: 1174, light: "golden", crowd: "check", tau: (t) => t, stink: S0, flow: 0, pile: true },
  { id: 11, a: 1174, b: 1302, light: "day", crowd: "doctor", tau: (t) => t, stink: S0, flow: 0, sunAz: 120, pile: true },
  { id: 12, a: 1302, b: 1465, light: "day", crowd: "cheer", tau: (t) => t, stink: S0, flow: 0, sunAz: 110, pile: true },
  { id: 13, a: 1465, b: 1564, light: "day", crowd: "knock", tau: (t) => t, stink: S0, flow: 0, sunAz: 120, pile: true },
  { id: 14, a: 1564, b: TOTAL, light: "day", crowd: "today", tau: (t) => t, stink: S0, flow: 0, sunAz: 120 },
];
export const XFADE: Record<number, number> = { 7: 8, 11: 8, 14: 8 };
export const FLASH_AT = 107;
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = (a: Cam, b: Cam, k: number): Cam => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: a.fov + (b.fov - a.fov) * k, roll: a.roll + (b.roll - a.roll) * k,
});
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mix(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
const T = (f: number) => f / FPS;
const W = (t: number) => Math.round(t * FPS);
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
const zoom = (pos: V3, look: V3, fov: number, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos, look, fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k), ...rest });
const R = ROOM;

const C1 = (f: number) => dolly([-20.6, D0 + 3.3, -30.2], [-23.1, D0 + 3.4, -36.5], pushK(f, 0, 0.0025, 0.005, 30), { fov: 42 });
const C2a = (f: number) => zoom([42, 33, 58], [-32, 8, -42], 46, pushK(f, 107, 0.002));
const C2b = (f: number) => dolly([-21.2, D0 + 3.4, -30.6], [-22, D0 + 3.6, -36.5], pushK(f, W(8.14), 0.0025, 0.006, 30), { fov: 44 });
const C3a = (f: number) => dolly([-48.2, D0 + 4.0, -14.5], [-48.2, D0 + 3.0, -36.5], pushK(f, 270, 0.0025), { fov: 46 });
const C3b = (f: number) => dolly([-38.5, D0 + 2.4, -27.2], [-46, D0 + 3.4, -36.5], pushK(f, 300, 0.002), { fov: 46 });
const C4a = (f: number) => dolly([-18.6, D0 + 1.9, -28.4], [-22.5, D0 + 2.4, -36.0], pushK(f, 354, 0.002), { fov: 44 });
const C4b = (f: number) => dolly([-22.8, D0 + 1.9, -28.2], [-26.8, D0 + 2.4, -36.0], pushK(f, 392, 0.002), { fov: 44 });
const C5a = (f: number) => dolly([-22.2, D0 + 1.8, -30.6], [-24.2, D0 + 1.6, -36.5], pushK(f, 443, 0.0025), { fov: 42 });
const C5b = (f: number) => dolly([-32.0, D0 + 5.0, -16.0], [-32.5, D0 + 4.6, -36.5], pushK(f, W(17.5), 0.0015, 0.006, 32), { fov: 44 });
const C6 = (f: number) => dolly([-50.6, D0 + 3.0, -21.8], [-53.5, D0 + 4.0, -36.5], pushK(f, 592, 0.0025), { fov: 44 });
const C7 = (f: number) => dolly([R[0] + 1.7, D0 + 1.8, R[2] + 2.3], [R[0] - 0.6, D0 + 1.1, R[2] - 1.3], pushK(f, 659, 0.0025), { fov: 46 });
const C8a = (f: number) => dolly([-30.4, D0 + 1.8, -31.2], [-31.6, D0 + 1.6, -35.3], pushK(f, 736, 0.0025), { fov: 40 });
const C8b = (f: number) => dolly([R[0] + 0.6, D0 + 1.5, R[2] + 1.2], [R[0] - 0.9, D0 + 1.25, R[2] - 1.4], pushK(f, W(26.22), 0.002, 0.005, 30), { fov: 40, roll: 0.04 });
const C9a = (f: number) => dolly([-38.6, D0 + 1.8, -30.6], [-41.2, D0 + 1.6, -35.3], pushK(f, 841, 0.0025), { fov: 42 });
const C9b = (f: number) => dolly([-40.6, D0 + 1.7, -32.2], [-41.9, D0 + 1.6, -35.5], pushK(f, W(31.2), 0.002, 0.006, 26), { fov: 38, roll: -0.04 });
const C10a = (f: number) => zoom([-13, D0 + 3.6, -17], [-40, D0 + 4.2, -38], 46, pushK(f, 971, 0.002));
const C10b = (f: number) => dolly([-40.8, D0 + 1.5, -30.0], [-43, D0 + 3.4, -36.5], pushK(f, W(35.1), 0.0025), { fov: 46 });
const C10c = (f: number) => dolly([-45.4, D0 + 1.7, -31.4], [-47.2, D0 + 1.3, -35.1], pushK(f, W(37.6), 0.003, 0.006, 26), { fov: 42 });
const C11 = (f: number) => dolly([-29.0, D0 + 1.9, -29.4], [-32.0, D0 + 1.8, -35.4], pushK(f, 1174, 0.0025), { fov: 42 });
const C12 = (f: number) => dolly([-31.0, D0 + 2.5, -24.6], [-33.4, D0 + 1.9, -34], pushK(f, 1302, 0.002), { fov: 50 });
const C12b = (f: number) => dolly([-28.6, D0 + 2.0, -29.4], [-33, D0 + 2.2, -34], pushK(f, W(47.5), 0.002, 0.006, 30), { fov: 44, roll: 0.04 });
const C13a = (f: number) => dolly([-23.6, D0 + 1.7, -31.4], [-25.4, D0 + 1.5, -36.3], pushK(f, 1465, 0.0025), { fov: 40 });
const C13b = (f: number) => dolly([-62.4, D0 + 1.7, -31.0], [-64.2, D0 + 1.5, -35.4], pushK(f, W(50.56), 0.0025), { fov: 40 });
const C14a = (f: number) => dolly([-28.2, D0 + 1.9, -29.2], [-31.4, D0 + 2.2, -36.0], pushK(f, 1564, 0.0025), { fov: 42 });
const CRANE: V3[] = [[-28, 16, -22], [-10, 28, 12], [-34, 6, -40]];
const C14b = (f: number): Shot => {
  const f0 = W(53.4), a = C14a(f0), s = glide((f - f0) / (TOTAL - f0)), r = 1 - s, [C, B, L] = CRANE;
  return { pos: [0, 1, 2].map((i) => r * r * a.pos[i] + 2 * s * r * C[i] + s * s * B[i]) as V3,
    look: [0, 1, 2].map((i) => a.look[i] + (L[i] - a.look[i]) * s) as V3, fov: (a.fov ?? 40) + (48 - (a.fov ?? 40)) * s, roll: 0 };
};
const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: C1 }],
  2: [{ f: 107, s: C2a }, { f: W(8.14), cut: true, s: C2b }],
  3: [{ f: 270, s: C3a }],
  4: [{ f: 354, s: C4a }, { f: 392, dur: 36, s: C4b }],
  5: [{ f: 443, s: C5a }, { f: W(17.5), cut: true, s: C5b }],
  6: [{ f: 592, s: C6 }],
  7: [{ f: 659, s: C7 }],
  8: [{ f: 736, s: C8a }, { f: W(26.22), cut: true, s: C8b }],
  9: [{ f: 841, s: C9a }, { f: W(31.2) - 10, dur: 22, s: C9b }],
  10: [{ f: 971, s: C10a }, { f: W(35.1), cut: true, s: C10b }, { f: W(37.6), cut: true, s: C10c }],
  11: [{ f: 1174, s: C11 }],
  12: [{ f: 1302, s: C12 }, { f: W(47.5) - 12, dur: 24, s: C12b }],
  13: [{ f: 1465, s: C13a }, { f: W(50.56), cut: true, s: C13b }],
  14: [{ f: 1564, s: C14a }, { f: W(53.4), cut: true, s: C14b }],
};
const KICKS: [number, number][] = [[8.14, 0.5], [17.5, 0.5], [26.22, 0.4], [47.5, 0.8], [49.3, 0.6], [KNOCK_T, 0.9]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
export const camAt = (id: number, f: number): Cam => {
  const c = run(CAMS[id], f), a = kickAt(T(f));
  if (!a) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a;
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};

// ---------------- lens ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = [
  { f: 0, cInf: 13 }, // hook: the window being bricked
  { f: 107, cInf: 0 }, // aerial
  { f: W(8.14), cInf: 12 }, // window insert
  { f: 270, cInf: 0 }, // the row + coins
  { f: 354, cInf: 9, focus: (f) => [-17 - 1.0 * (T(f) - 11.8), D0 + 1.6, -34.2] }, // the tax man
  { f: 443, cInf: 11 }, // bricking
  { f: W(17.5), cInf: 0 }, // winking facade
  { f: 592, cInf: 0 }, // new home
  { f: 659, cInf: 12, focus: () => [R[0] - 0.8, D0 + 1.3, R[2] - 1.4] }, // dark room
  { f: 736, cInf: 12, focus: () => [-31.4, D0 + 1.6, -35.0] }, // bill
  { f: W(26.22), cInf: 13, focus: () => [R[0] - 0.8, D0 + 1.3, R[2] - 1.4] },
  { f: 841, cInf: 12 }, // lie (golden)
  { f: 971, cInf: 0 }, // golden wide row
  { f: W(35.1), cInf: 6 },
  { f: W(37.6), cInf: 13 }, // brick pile
  { f: 1174, cInf: 10, focus: () => [-30.6, D0 + 1.6, -33.2] }, // doctor
  { f: 1302, cInf: 0 }, // cheer
  { f: 1465, cInf: 12 }, // knock out
  { f: W(50.56), cInf: 12 },
  { f: 1564, cInf: 9, focus: () => [-30.6, D0 + 1.6, -34.0] }, // today
  { f: W(53.4), cInf: 0 },
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
export const focusAt = (id: number, f: number): V3 => {
  const d = dofAt(f);
  return d.focus ? d.focus(f) : camAt(id, f).look;
};
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [
  { a: 736, b: W(26.22), kit: "plant_bushDetailed", pos: [-29.6, D0, -32.6], s: 0.9, yaw: 0.4 },
];
// kept for cast.ts imports from the previous short
export const OUTLETS: V3[] = [];
export const DOOR: V3 = [0, D0, 0], TABLE: V3 = [0, D0, 0], PUMP: V3 = [0, D0, 0], POSY: V3 = [0, D0, 0];
export const BALC_Y = D0;
