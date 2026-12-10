// Timeline of "Rome Taxed Pee" (our original short: Vespasian's urine tax, 'pecunia non olet'), timed to the voice
// words (public/pee/words.json) in the cartoon-3d-short camera grammar. The world is the template town restyled as
// Rome AD 70 on the Tiber: five hero shop-houses on the near quay (fronts z -36.5) hold the fullonica, the tannery and
// the jar corner; a columned palace stands east of the stone bridge; a 19th-century Paris street corner sits far
// away at PARIS; the Colosseum under construction at COLOS.
export const FPS = 30;
export const TOTAL = 1616;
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

// ---------------- sets ----------------
export const FRONT_Z = -36.5;
export const HEROES = [
  { x: -22, w: 9, h: 8.4, si: 0 },
  { x: -32.5, w: 9, h: 8.4, si: 1 },
  { x: -43, w: 9, h: 9.8, si: 2 },   // fullonica
  { x: -53.5, w: 9, h: 8.4, si: 3 },
  { x: -64, w: 9, h: 8.4, si: 4 },   // tannery
];
export type Jar = [number, number, number, number, number];
/** urine jars (amphora-style pots): x, y, z, height (m), lean */
export const JARS: Jar[] = [
  // the street corner by the first house (shots 6, 9)
  [-16.9, D0, -35.6, 0.95, 0], [-16.2, D0, -35.0, 0.85, 0.08], [-17.0, D0, -34.6, 0.8, -0.06], [-15.6, D0, -35.8, 0.9, 0], [-15.9, D0, -34.2, 0.75, 0.1],
  [-15.0, D0, -35.1, 0.8, -0.1],
  // along the hero fronts
  [-24.6, D0, -35.9, 0.85, 0], [-30.2, D0, -35.9, 0.9, 0.05], [-34.9, D0, -35.9, 0.8, 0], [-50.6, D0, -35.9, 0.9, 0], [-56.4, D0, -35.9, 0.85, 0.06],
  // beside the hook spot
  [-21.25, D0, -33.05, 0.95, 0],
  // the tannery side
  [-61.0, D0, -33.6, 0.85, 0], [-60.3, D0, -34.1, 0.75, 0.1],
];
/** "name stuck to toilets": a ring of jars around the emperor (shot 14 only) */
export const RING: V3 = [-11.0, D0, -33.6];
export const ringJars = () => {
  const out: Jar[] = [];
  for (let i = 0; i < 30; i++) {
    const k = i % 3, n = [8, 10, 12][k], j = Math.floor(i / 3);
    const a = (j / n) * Math.PI * 2 + k * 0.5 + 0.3, r = 1.05 + k * 0.6;
    out.push([RING[0] + Math.cos(a) * r, D0, RING[2] + Math.sin(a) * r * 0.85, 0.7 + ((i * 7) % 5) * 0.06, ((i * 13) % 7 - 3) * 0.03]);
  }
  return out;
};
export const TUBS: [number, number][] = [[-45.4, -33.9], [-43.0, -33.4], [-40.6, -33.9]];
export const TUB_R = 0.78, TUB_H = 0.82;
export const HOOK: V3 = [-22.0, D0, -33.4];
/** palace: podium x 14..46, front edge z -38.5, top D0 + 1.2; columns at z -39.4 */
export const POD = D0 + 1.2;
export const PAL = { x0: 14, x1: 46, front: -38.5, back: -52, colZ: -39.6, colH: 7.0 };
export const VESP_AT: V3 = [30.4, POD, -38.95];
export const TITUS_AT: V3 = [31.5, POD, -39.05];
export const CHEST: V3 = [29.0, POD, -39.6];
/** the jar cart rolls in along the quay to the corner (shot 6) */
export const CART_Z = -33.0;
export const cartX = (id: number, t: number) => (id === 9 ? -14.0 : -4.0 - 10.0 * smooth((t - 19.6) / 1.6));
export const PARIS: V3 = [0, D0, -650];
export const COLOS: V3 = [60, D0, -150];
export const COL_A = 30, COL_B = 24;

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "hook" | "aerial" | "laundry" | "stomp" | "tan" | "corner" | "palace" | "chest" | "tax" | "titus" | "coin" | "yet"
  | "full" | "ring" | "paris" | "italy" | "dirty" | "colos" | "end" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean;
  sunAz?: number; sunEl?: number; disc?: boolean; stink: (t: number) => number; flow?: number; ladder?: boolean; pile?: boolean;
  cart?: boolean; ring?: boolean; flag?: "fr" | "it" };
const S0 = () => 0;
const sh = (id: number, a: number, b: number, crowd: Crowd, o: Partial<ShotDef> = {}): ShotDef =>
  ({ id, a, b, light: "day", crowd, tau: (t) => t, stink: S0, flow: 0, sunAz: 120, ...o });
export const SHOTS: ShotDef[] = [
  sh(1, 0, 108, "hook"),
  sh(2, 108, 212, "aerial"),
  sh(3, 212, 363, "laundry"),
  sh(4, 363, 478, "stomp"),
  sh(5, 478, 550, "tan"),
  sh(6, 550, 674, "corner", { cart: true }),
  sh(7, 674, 738, "palace"),
  sh(8, 738, 799, "chest"),
  sh(9, 799, 829, "tax"),
  sh(10, 829, 909, "titus"),
  sh(11, 909, 1025, "coin"),
  sh(12, 1025, 1120, "yet"),
  sh(13, 1120, 1173, "full"),
  sh(14, 1173, 1254, "ring", { ring: true }),
  sh(15, 1254, 1366, "paris", { flag: "fr" }),
  sh(16, 1366, 1410, "italy", { flag: "it" }),
  sh(17, 1410, 1500, "dirty"),
  sh(18, 1500, 1563, "colos", { light: "golden", sunAz: 35 }),
  sh(19, 1563, TOTAL, "end", { light: "golden", sunAz: 40 }),
];
export const XFADE: Record<number, number> = { 15: 6, 18: 8 };
export const FLASH_AT = 108;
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
const H = HOOK, P = PARIS, C = COLOS, VA = VESP_AT, TA = TITUS_AT;
// heads: an adult card's face sits ~1.62 m over its feet
const C1 = (f: number) => dolly([H[0] + 0.45, D0 + 1.72, H[2] + 2.75], [H[0] + 0.1, D0 + 1.42, H[2]], pushK(f, 0, 0.003, 0.006, 30), { fov: 40 });
const C2a = (f: number) => zoom([30, 34, 40], [-24, 6, -40], 48, pushK(f, 108, 0.0025));
const C2b = (f: number) => dolly([-52.4, D0 + 1.7, -31.2], [-53.5, D0 + 1.3, -34.6], pushK(f, W(5.92), 0.003, 0.006, 28), { fov: 42 });
const C3a = (f: number) => dolly([-41.0, D0 + 3.6, -24.8], [-43.0, D0 + 1.2, -34.2], pushK(f, 212, 0.002), { fov: 50 });
const C3b = (f: number) => dolly([TUBS[1][0] + 0.1, D0 + 2.55, TUBS[1][1] + 1.95], [TUBS[1][0], D0 + 0.66, TUBS[1][1]], pushK(f, W(9.45), 0.003, 0.006, 28), { fov: 44 });
const C4 = (f: number) => dolly([-42.6, D0 + 2.9, -24.4], [-43.0, D0 + 1.1, -33.8], pushK(f, 363, 0.0025), { fov: 54 });
const C4b = (f: number) => dolly([TUBS[2][0] + 0.3, D0 + 1.95, TUBS[2][1] + 2.3], [TUBS[2][0], D0 + 1.75, TUBS[2][1]], pushK(f, W(14.46), 0.003, 0.006, 28), { fov: 40 });
const C5 = (f: number) => dolly([-64.0, D0 + 1.9, -30.0], [-64.6, D0 + 1.3, -34.2], pushK(f, 478, 0.0025), { fov: 46 });
const C6a = (f: number) => dolly([-11.6, D0 + 1.75, -29.2], [-16.0, D0 + 1.0, -35.0], pushK(f, 550, 0.002), { fov: 44 });
const C6b = (f: number) => dolly([-20.0, D0 + 1.7, -28.6], [-15.8, D0 + 1.1, -33.6], pushK(f, W(20.14), 0.0025, 0.005, 28), { fov: 44 });
const C7 = (f: number) => dolly([VA[0] + 0.8, D0 + 1.5, -33.2], [VA[0], POD + 1.45, VA[2]], pushK(f, 674, 0.0025), { fov: 36 });
const C8 = (f: number) => dolly([CHEST[0] + 0.4, POD + 2.6, CHEST[2] + 2.6], [CHEST[0] + 0.2, POD + 1.0, CHEST[2] - 0.4], pushK(f, 738, 0.003, 0.006, 26), { fov: 46 });
const C9 = (f: number) => dolly([-19.0, D0 + 1.65, -29.6], [-15.6, D0 + 1.15, -34.0], pushK(f, 799, 0.003), { fov: 42 });
const C10 = (f: number) => dolly([TA[0] + 0.25, POD + 1.68, TA[2] + 2.55], [TA[0], POD + 1.5, TA[2]], pushK(f, 829, 0.003, 0.006, 28), { fov: 40 });
const C11a = (f: number) => dolly([31.0, POD + 1.6, -35.2], [31.0, POD + 1.35, -39.1], pushK(f, 909, 0.0025), { fov: 40 });
const C11b = (f: number) => dolly([TA[0] + 0.05, POD + 1.62, TA[2] + 1.65], [TA[0] - 0.16, POD + 1.58, TA[2]], pushK(f, W(31.3), 0.003, 0.006, 26), { fov: 40 });
const C12a = (f: number) => dolly([TA[0] + 0.2, POD + 1.66, TA[2] + 2.4], [TA[0], POD + 1.5, TA[2]], pushK(f, 1025, 0.003), { fov: 40 });
const C12b = (f: number) => dolly([VA[0] - 0.15, POD + 1.66, VA[2] + 2.3], [VA[0], POD + 1.5, VA[2]], pushK(f, W(35.15), 0.0025, 0.006, 30), { fov: 40 });
const C13 = (f: number) => dolly([CHEST[0] + 0.1, POD + 2.2, CHEST[2] + 2.9], [CHEST[0] + 0.15, POD + 1.0, CHEST[2] - 0.3], pushK(f, 1120, 0.003, 0.006, 26), { fov: 46 });
const C14 = (f: number) => dolly([RING[0] + 0.3, D0 + 1.9, RING[2] + 4.4], [RING[0], D0 + 1.2, RING[2]], 0.5 + 0.55 * glide((f - 1180) / 50), { fov: 46 });
const C15 = (f: number) => dolly([P[0] + 1.9, D0 + 1.75, P[2] + 4.8], [P[0] + 0.3, D0 + 1.5, P[2] - 0.6], pushK(f, 1254, 0.0025), { fov: 46 });
const C16 = (f: number) => dolly([P[0] - 1.4, D0 + 1.7, P[2] + 4.4], [P[0] + 0.2, D0 + 1.6, P[2] - 0.6], pushK(f, 1366, 0.003), { fov: 46 });
const C17 = (f: number) => dolly([TUBS[0][0] + 0.6, D0 + 1.8, TUBS[0][1] + 2.8], [TUBS[0][0] + 0.2, D0 + 1.55, TUBS[0][1]], pushK(f, 1410, 0.003, 0.006, 28), { fov: 42 });
const C18 = (f: number): Shot => {
  const u = glide((f - 1500) / 63);
  return { pos: [C[0] - 12 + 10 * u, D0 + 3 + 26 * u, C[2] + 58 - 14 * u], look: [C[0], D0 + 10 - 2 * u, C[2] - 4], fov: 50 };
};
const C19 = (f: number) => dolly([VA[0] + 0.3, POD + 1.7, VA[2] + 2.6], [VA[0], POD + 1.45, VA[2]], pushK(f, 1563, 0.003, 0.006, 30), { fov: 40 });
const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: C1 }],
  2: [{ f: 108, s: C2a }, { f: W(5.92), cut: true, s: C2b }],
  3: [{ f: 212, s: C3a }, { f: W(9.45), cut: true, s: C3b }],
  4: [{ f: 363, s: C4 }, { f: W(14.46), cut: true, s: C4b }],
  5: [{ f: 478, s: C5 }],
  6: [{ f: 550, s: C6a }, { f: W(20.14), cut: true, s: C6b }],
  7: [{ f: 674, s: C7 }],
  8: [{ f: 738, s: C8 }],
  9: [{ f: 799, s: C9 }],
  10: [{ f: 829, s: C10 }],
  11: [{ f: 909, s: C11a }, { f: W(31.3), cut: true, s: C11b }],
  12: [{ f: 1025, s: C12a }, { f: W(35.15), cut: true, s: C12b }],
  13: [{ f: 1120, s: C13 }],
  14: [{ f: 1173, s: C14 }],
  15: [{ f: 1254, s: C15 }],
  16: [{ f: 1366, s: C16 }],
  17: [{ f: 1410, s: C17 }],
  18: [{ f: 1500, s: C18 }],
  19: [{ f: 1563, s: C19 }],
};
/** stomp beats in shot 4 (the camera kicks a little on each) */
export const STOMPS = [12.6, 13.18, 13.72, 14.3, 14.64, 14.96, 15.34];
const KICKS: [number, number][] = [[5.92, 0.4], [9.45, 0.4], ...STOMPS.map((s) => [s, 0.3] as [number, number]), [20.14, 0.4], [26.96, 0.6], [29.32, 0.5], [36.42, 0.4], [38.16, 0.7]];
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
  { f: 0, cInf: 12 },
  { f: 108, cInf: 0 },
  { f: W(5.92), cInf: 11 },
  { f: 212, cInf: 6 },
  { f: W(9.45), cInf: 12 },
  { f: 363, cInf: 8 },
  { f: W(14.46), cInf: 12 },
  { f: 478, cInf: 9 },
  { f: 550, cInf: 7 },
  { f: 674, cInf: 5, focus: () => [VA[0], POD + 1.5, VA[2]] },
  { f: 738, cInf: 11 },
  { f: 799, cInf: 10 },
  { f: 829, cInf: 13 },
  { f: 909, cInf: 9 },
  { f: W(31.3), cInf: 14, focus: () => [TA[0] - 0.3, POD + 1.6, TA[2] + 0.2] },
  { f: 1025, cInf: 13 },
  { f: W(35.15), cInf: 13 },
  { f: 1120, cInf: 11 },
  { f: 1173, cInf: 8, focus: () => [RING[0], D0 + 1.4, RING[2]] },
  { f: 1254, cInf: 7 },
  { f: 1366, cInf: 7 },
  { f: 1410, cInf: 11 },
  { f: 1500, cInf: 0 },
  { f: 1563, cInf: 12 },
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
// kept for cast.ts / build.ts imports from the previous shorts
export const OUTLETS: V3[] = [];
export const DOOR: V3 = [0, D0, 0], TABLE: V3 = [0, D0, 0], PUMP: V3 = [0, D0, 0], POSY: V3 = [0, D0, 0];
export const BALC_Y = D0;
export const WIN_X = [-3.375, -1.125, 1.125, 3.375];
export const winPos = (h: number, fl: number, i: number): V3 => [HEROES[h].x + WIN_X[i], D0 + fl * 2.8 + 0.9 + 0.625, FRONT_Z];
export const doorX = (h: number) => HEROES[h].x + WIN_X[2];
export const ABSENT = (_h: number, _fl: number, _i: number) => false;
export const brickK = (_id: number, _t: number, _h: number, _fl: number, _i: number) => 0;
export const KNOCK_T = 1e9;
export const ROOM: V3 = [0, D0, -900];
