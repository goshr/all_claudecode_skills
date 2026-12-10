// Timeline of "Why Hanoi Had Rats With No Tails" (1902 Hanoi rat bounty) — old header follows: "Britain Taxed Sunlight" (our original short, the 1696-1851 window tax), timed to the voice words
// (public/windows/words.json) in the cartoon-3d-short camera grammar. The world is the template town; five hero houses
// stand on the near quay (fronts at z -36.5, facing the river) where windows get bricked up shot by shot; a dark
// interior room set sits far away at (0, D0, -600).
export const FPS = 30;
export const TOTAL = 1731;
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

// ---------------- the colonial street (near quay) + far-away sets ----------------
export const FRONT_Z = -36.5;
/** street houses on the near quay (fronts at z -36.5); the municipal office stands in the gap at x -43 */
export const HEROES = [
  { x: -22, w: 9, h: 8.4, si: 0 },
  { x: -32.5, w: 9, h: 8.4, si: 1 },
  { x: -53.5, w: 9, h: 9.8, si: 3 },
  { x: -64, w: 9, h: 8.4, si: 4 },
];
export const OFFICE = { x: -43, w: 11, h: 9.8 };
export const STEP_Y = D0 + 0.45; // top of the office steps (z -36.5 .. -35.2)
export const DESK: V3 = [-43, D0, -34.0];
export const MANHOLE: V3 = [-14, D0, -33.2];
export const HEAP: V3 = [-36.6, D0, -32.9];
export const SEWER: V3 = [0, D0, -600];
export const FARM: V3 = [-20, D0, -118];
export const CLASS: V3 = [0, D0, -700];
export const WIN_X = [-3.375, -1.125, 1.125, 3.375];
export const winPos = (h: number, fl: number, i: number): V3 => [HEROES[h].x + WIN_X[i], D0 + fl * 2.8 + 0.9 + 0.625, FRONT_Z];
export const doorX = (h: number) => HEROES[h].x + WIN_X[2];
export const ABSENT = (_h: number, _fl: number, _i: number) => false;
export const KNOCK_T = 1e9;
export const brickK = (_id: number, _t: number, _h: number, _fl: number, _i: number) => 0;
export const ROOM: V3 = [0, D0, -800];

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "hook" | "aerial" | "build" | "nest" | "plague" | "manhole" | "hunt" | "heap" | "offer" | "tail" | "strange" | "babies"
  | "snip" | "queue" | "farm" | "fire" | "cancel" | "econ" | "final" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean;
  sunAz?: number; sunEl?: number; disc?: boolean; stink: (t: number) => number; flow?: number; ladder?: boolean; pile?: boolean; tunnel?: boolean };
const S0 = () => 0, I = (t: number) => t;
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 134, light: "day", crowd: "hook", tau: I, stink: S0, sunAz: 120 },
  { id: 2, a: 134, b: 272, light: "day", crowd: "aerial", tau: I, stink: S0, sunAz: 120, tunnel: true },
  { id: 3, a: 272, b: 387, light: "day", crowd: "nest", tau: I, stink: S0, sunAz: 150, sunEl: 70 },
  { id: 4, a: 387, b: 429, light: "day", crowd: "plague", tau: I, stink: S0, sunAz: 120 },
  { id: 5, a: 429, b: 498, light: "day", crowd: "manhole", tau: I, stink: S0, sunAz: 120 },
  { id: 6, a: 498, b: 543, light: "day", crowd: "hunt", tau: I, stink: S0, sunAz: 150, sunEl: 70 },
  { id: 7, a: 543, b: 672, light: "day", crowd: "heap", tau: I, stink: S0, sunAz: 120, pile: true },
  { id: 8, a: 672, b: 770, light: "day", crowd: "offer", tau: I, stink: S0, sunAz: 120 },
  { id: 9, a: 770, b: 860, light: "day", crowd: "tail", tau: I, stink: S0, sunAz: 120 },
  { id: 10, a: 860, b: 984, light: "day", crowd: "strange", tau: I, stink: S0, sunAz: 120 },
  { id: 11, a: 984, b: 1119, light: "day", crowd: "babies", tau: I, stink: S0, sunAz: 150, sunEl: 70 },
  { id: 12, a: 1119, b: 1222, light: "day", crowd: "snip", tau: I, stink: S0, sunAz: 120 },
  { id: 13, a: 1222, b: 1287, light: "day", crowd: "queue", tau: I, stink: S0, sunAz: 120 },
  { id: 14, a: 1287, b: 1372, light: "day", crowd: "farm", tau: I, stink: S0, sunAz: 120 },
  { id: 15, a: 1372, b: 1480, light: "day", crowd: "fire", tau: I, stink: S0, sunAz: 120 },
  { id: 16, a: 1480, b: 1555, light: "day", crowd: "cancel", tau: I, stink: S0, sunAz: 120 },
  { id: 17, a: 1555, b: 1647, light: "day", crowd: "econ", tau: I, stink: S0, sunAz: 120 },
  { id: 18, a: 1647, b: TOTAL, light: "day", crowd: "final", tau: I, stink: S0, sunAz: 120 },
];
export const XFADE: Record<number, number> = { 3: 8, 17: 8 };
export const FLASH_AT = 134;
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
const SW = SEWER, CL = CLASS, FA = FARM, DK = DESK;
// 1 hook: official pays a hunter at the desk, rats pour along the quay behind and past them
const C1 = (f: number) => dolly([-42.0, D0 + 1.9, -28.4], [-42.6, D0 + 0.75, -34.0], pushK(f, 0, 0.003, 0.006, 30), { fov: 44 });
// 2 aerial of the colonial quarter, then the brick sewer going in
const C2a = (f: number) => zoom([34, 30, 46], [-30, 7, -42], 44, pushK(f, 134, 0.002));
const C2b = (f: number) => dolly([24.0, D0 + 2.6, -24.5], [30.0, D0 + 1.2, -32.8], pushK(f, W(6.85), 0.0025, 0.005, 26), { fov: 44 });
// 3 inside the sewer: rats move in
const C3 = (f: number) => dolly([SW[0] + 1.0, D0 + 0.55, SW[2] - 0.4], [SW[0] - 3.0, D0 + 0.3, SW[2] - 1.1], pushK(f, 272, 0.002), { fov: 46 });
// 4 plague: sneezing rat on a sack, a woman recoils
const C4 = (f: number) => dolly([-32.0, D0 + 1.25, -31.0], [-33.3, D0 + 0.95, -35.0], pushK(f, 387, 0.004, 0.008, 24), { fov: 42, roll: -0.03 });
// 5 hunters climb down a manhole
const C5 = (f: number) => dolly([-12.0, D0 + 2.6, -29.2], [-14.0, D0 + 0.6, -33.4], pushK(f, 429, 0.0025), { fov: 44 });
// 6 sewer hunt
const C6 = (f: number) => dolly([SW[0] - 2.8, D0 + 1.3, SW[2]], [SW[0] + 3.0, D0 + 0.6, SW[2]], pushK(f, 498, 0.003, 0.006, 24), { fov: 46 });
// 7 the heap of 20,000, then the rats still coming
const C7a = (f: number) => dolly([-35.6, D0 + 2.2, -27.0], [-36.6, D0 + 0.9, -33.0], pushK(f, 543, 0.0025), { fov: 46 });
const C7b = (f: number) => zoom([-29.5, D0 + 3.4, -26.0], [-38.5, D0 + 0.8, -33.0], 50, pushK(f, W(21.2), 0.002, 0.005, 26));
// 8 the reward offer from the office steps; insert on the coin
const C8a = (f: number) => dolly([-42.0, D0 + 3.0, -28.0], [-43.0, D0 + 1.9, -35.5], pushK(f, 672, 0.0025), { fov: 46 });
const C8b = (f: number) => dolly([-42.75, D0 + 1.95, -33.9], [-42.83, D0 + 1.9, -35.75], pushK(f, W(24.45), 0.003, 0.006, 24), { fov: 40 });
// 9 tails only, at the desk
const C9 = (f: number) => dolly([-42.1, D0 + 1.55, -29.6], [-42.6, D0 + 1.05, -34.0], pushK(f, 770, 0.003), { fov: 42 });
// 10 a tailless rat strolls past staring townsfolk; low insert on the stub
const C10a = (f: number) => dolly([-21.0, D0 + 1.1, -28.8], [-22.0, D0 + 0.8, -34.4], pushK(f, 860, 0.0025), { fov: 44 });
const C10b = (f: number) => dolly([-22.0, D0 + 0.3, -31.9], [-22.45, D0 + 0.18, -33.45], pushK(f, W(31.95), 0.003, 0.006, 24), { fov: 40 });
// 11 babies in the sewer nook
const C11 = (f: number) => dolly([SW[0] + 3.3, D0 + 0.75, SW[2] + 0.3], [SW[0] + 1.55, D0 + 0.35, SW[2] - 1.3], pushK(f, 984, 0.003, 0.005, 26), { fov: 40 });
// 12 snip, release, wait
const C12 = (f: number) => dolly([-31.3, D0 + 1.45, -30.4], [-32.6, D0 + 0.95, -34.0], pushK(f, 1119, 0.003), { fov: 42 });
// 13 the queue to the desk
const C13 = (f: number) => dolly([-31.0, D0 + 2.3, -30.9], [-40.6, D0 + 1.3, -33.9], pushK(f, 1222, 0.0025), { fov: 46 });
// 14 the rat farm at the city edge
const C14 = (f: number) => dolly([FA[0] + 0.6, D0 + 2.0, FA[2] + 6.0], [FA[0] - 0.1, D0 + 0.8, FA[2]], pushK(f, 1287, 0.002, 0.004, 24), { fov: 46 });
// 15 the firefighter analogy, then the whole row burning
const C15a = (f: number) => dolly([-50.6, D0 + 2.2, -28.0], [-53.5, D0 + 1.9, -34.6], pushK(f, 1372, 0.0025), { fov: 46 });
const C15b = (f: number) => zoom([-44.0, D0 + 4.0, -19.0], [-58.5, D0 + 3.6, -36.0], 48, pushK(f, W(47.7), 0.002));
// 16 cancelled: rats stay on the desk
const C16 = (f: number) => dolly([-42.2, D0 + 1.5, -29.6], [-42.8, D0 + 0.95, -34.0], pushK(f, 1480, 0.003), { fov: 42 });
// 17 the economist at the chalkboard
const C17 = (f: number) => dolly([CL[0] + 0.7, D0 + 1.6, CL[2] + 3.6], [CL[0] + 0.1, D0 + 1.7, CL[2] - 2.6], pushK(f, 1555, 0.0025), { fov: 44 });
// 18 the rule: push in on the smug tailless rat, more pop up
const C18 = (f: number) => dolly([CL[0] + 1.6, D0 + 1.35, CL[2] + 1.0], [CL[0] + 0.55, D0 + 1.05, CL[2] - 0.85], pushK(f, 1647, 0.004, 0.008, 26), { fov: 40 });
const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: C1 }],
  2: [{ f: 134, s: C2a }, { f: W(6.85), cut: true, s: C2b }],
  3: [{ f: 272, s: C3 }],
  4: [{ f: 387, s: C4 }],
  5: [{ f: 429, s: C5 }],
  6: [{ f: 498, s: C6 }],
  7: [{ f: 543, s: C7a }, { f: W(21.2), cut: true, s: C7b }],
  8: [{ f: 672, s: C8a }, { f: W(24.45), cut: true, s: C8b }],
  9: [{ f: 770, s: C9 }],
  10: [{ f: 860, s: C10a }, { f: W(31.95), cut: true, s: C10b }],
  11: [{ f: 984, s: C11 }],
  12: [{ f: 1119, s: C12 }],
  13: [{ f: 1222, s: C13 }],
  14: [{ f: 1287, s: C14 }],
  15: [{ f: 1372, s: C15a }, { f: W(47.7), cut: true, s: C15b }],
  16: [{ f: 1480, s: C16 }],
  17: [{ f: 1555, s: C17 }],
  18: [{ f: 1647, s: C18 }],
};
const KICKS: [number, number][] = [[6.85, 0.5], [21.2, 0.5], [24.45, 0.4], [27.75, 0.4], [31.95, 0.5], [37.8, 0.6], [43.0, 0.6], [47.7, 0.5], [49.6, 0.8], [56.3, 0.6]];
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
  { f: 0, cInf: 11 }, // hook
  { f: 134, cInf: 0 }, // aerial
  { f: W(6.85), cInf: 9 }, // sewer works
  { f: 272, cInf: 8, focus: () => [SEWER[0] - 2.6, D0 + 0.3, SEWER[2] - 1.05] }, // nest
  { f: 387, cInf: 13 }, // plague
  { f: 429, cInf: 8 }, // manhole
  { f: 498, cInf: 9, focus: () => [SEWER[0] + 2.7, D0 + 0.9, SEWER[2]] }, // hunt
  { f: 543, cInf: 9 }, // heap
  { f: W(21.2), cInf: 0 },
  { f: 672, cInf: 8 }, // offer
  { f: W(24.45), cInf: 13 },
  { f: 770, cInf: 11 }, // tails at the desk
  { f: 860, cInf: 10 }, // strange
  { f: W(31.95), cInf: 13 },
  { f: 984, cInf: 12 }, // babies
  { f: 1119, cInf: 11 }, // snip
  { f: 1222, cInf: 6 }, // queue
  { f: 1287, cInf: 10 }, // farm
  { f: 1372, cInf: 9 }, // fire
  { f: W(47.7), cInf: 0 },
  { f: 1480, cInf: 11 }, // cancel
  { f: 1555, cInf: 9 }, // economist
  { f: 1647, cInf: 13 }, // final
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
export const FOREGROUND: Fg[] = [];
// kept for cast.ts imports from the previous short
export const OUTLETS: V3[] = [];
export const DOOR: V3 = [0, D0, 0], TABLE: V3 = [0, D0, 0], PUMP: V3 = [0, D0, 0], POSY: V3 = [0, D0, 0];
export const BALC_Y = D0;
