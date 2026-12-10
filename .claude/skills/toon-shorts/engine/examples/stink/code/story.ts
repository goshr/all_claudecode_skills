// Timeline of "The Smell That Saved London" (our original short, 1858 Great Stink): shots timed to the voice words
// (public/stink/words.json), in the camera grammar of the cartoon-3d-short skill: continuous slow push-ins, symmetric
// smootherstep glides of 18-40 f, hard cuts on big reframes, 7-frame flip kicks on impacts, no hand-held float.
// The world is the template town: river along x (water y 0, walls at z +-30), bank tops at D0 = 6, the chain bridge at
// x = 0, Parliament on the near bank (x -80..-14, front at z -38), main street x -6..6 running to -z.
export const FPS = 30;
export const TOTAL = 1992;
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

// ---------------- the bridge stands still in this story ----------------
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

// ---------------- places ----------------
export const OUTLETS: V3[] = [[14, 1.6, -30], [30, 1.6, -30], [52, 1.6, -30], [-24, 1.6, -30], [-62, 1.6, -30], [-110, 1.6, -30]];
export const DOOR: V3 = [-47, D0, -38];
export const TABLE: V3 = [-40, D0, -33.6];
export const BALC_Y = D0 + 4.85;
export const PUMP: V3 = [2.8, D0, -64];
export const TUNNEL: V3 = [30, D0 + 0.6, -33.2];
export const POSY: V3 = [14, D0, -33.2];

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "hook" | "outlet" | "hot" | "street" | "bridge" | "parl" | "terrace" | "curtains" | "run" | "balcony" | "posy"
  | "panic" | "vote" | "dig" | "sniff" | "pump" | "nets" | "clear" | "end" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean;
  sunAz?: number; sunEl?: number; disc?: boolean; stink: (t: number) => number; curtains?: boolean; tunnel?: boolean; flow?: number };
const S1 = () => 1, S0 = () => 0;
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 111, light: "day", crowd: "hook", tau: (t) => t, stink: S1 },
  { id: 2, a: 111, b: 260, light: "day", crowd: "outlet", tau: (t) => t, stink: S1, flow: 1 },
  { id: 3, a: 260, b: 352, light: "day", crowd: "hot", tau: (t) => t, stink: S1, sunAz: 8, sunEl: 13, disc: true },
  { id: 4, a: 352, b: 423, light: "day", crowd: "street", tau: (t) => t, stink: S1 },
  { id: 5, a: 423, b: 555, light: "day", crowd: "bridge", tau: (t) => t, stink: S1 },
  { id: 6, a: 555, b: 684, light: "day", crowd: "parl", tau: (t) => t, stink: S1, sunAz: 120 },
  { id: 7, a: 684, b: 783, light: "day", crowd: "curtains", tau: (t) => t, stink: S1, curtains: true, sunAz: 120 },
  { id: 8, a: 783, b: 907, light: "day", crowd: "run", tau: (t) => t, stink: S1, curtains: true, sunAz: 110 },
  { id: 9, a: 907, b: 1089, light: "day", crowd: "balcony", tau: (t) => t, stink: S1, curtains: true, sunAz: 120 },
  { id: 10, a: 1089, b: 1349, light: "golden", crowd: "posy", tau: (t) => t, stink: () => 0.8, curtains: true },
  { id: 11, a: 1349, b: 1457, light: "day", crowd: "dig", tau: (t) => t, stink: S1, tunnel: true },
  { id: 12, a: 1457, b: 1562, light: "day", crowd: "sniff", tau: (t) => t, stink: S1 },
  { id: 13, a: 1562, b: 1661, light: "golden", crowd: "pump", tau: (t) => t, stink: () => 0.8 },
  { id: 14, a: 1661, b: 1721, light: "day", crowd: "nets", tau: (t) => t, stink: S1, curtains: true, sunAz: 110 },
  { id: 15, a: 1721, b: 1831, light: "day", crowd: "clear", tau: (t) => t, stink: (t) => 1 - smooth((t - 57.7) / 2.6), flow: 0 },
  { id: 16, a: 1831, b: TOTAL, light: "day", crowd: "end", tau: (t) => t, stink: S0, towns: true },
];
/** crossfades (frames) at place/time changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 10: 8, 11: 8, 13: 8, 14: 8, 16: 8 };
export const FLASH_AT = 111;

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
const rolled = (s: (f: number) => Shot, roll: number) => (f: number): Shot => ({ ...s(f), roll });

const W = (x: number) => (word(x));
/** frame of a voice time in seconds */
const word = (t: number) => Math.round(t * FPS);

// ---- framings ----
const C1a = (f: number) => dolly([-27, 10.5, 19], [-3, 6.6, -3], pushK(f, 0, 0.0025), { fov: 44 });
const C1b = (f: number) => dolly([-9, D0 + 2.4, 12], [0.4, D0 + 1.6, -1.5], pushK(f, W(1.94), 0.003), { fov: 40, roll: -0.04 });
const C2a = (f: number) => zoom([46, 36, 74], [-22, 9, -40], 46, pushK(f, 111, 0.002));
const C2b = (f: number) => dolly([21.5, 3.6, -15.5], [13.4, 1.0, -30], pushK(f, W(6.78), 0.0025, 0.006, 35), { fov: 42 });
const C3a = (f: number) => dolly([-44, 2.2, 7], [0, 6.2, 0], pushK(f, 260, 0.002), { fov: 42 });
const C4a = (f: number) => dolly([2.2, D0 + 1.7, -76], [0, D0 + 2.0, -42], pushK(f, 352, 0.003), { fov: 42 });
const C5a = (f: number) => dolly([1.3, D0 + 1.8, -18.5], [0, D0 + 1.5, -6], pushK(f, 423, 0.0025), { fov: 40 });
const C5b = (f: number) => dolly([-0.6, D0 + 1.7, -15.5], [0.2, D0 + 1.6, -7.5], pushK(f, W(16.6), 0.002), { fov: 38, roll: 0.04 });
const C6a = (f: number) => zoom([-12, D0 + 4.5, 33], [-44, D0 + 9.5, -44], 46, pushK(f, 555, 0.002));
const C6b = (f: number) => dolly([-38.6, D0 + 1.8, -29.0], [-40, D0 + 1.5, -34.6], pushK(f, W(20.16), 0.0025), { fov: 40 });
const C7a = (f: number) => dolly([-53, D0 + 2.4, -25.5], [-46.5, D0 + 6.6, -38], pushK(f, 684, 0.0025), { fov: 46 });
const C8a = (f: number) => dolly([-45.6, D0 + 1.35, -30.8], [-47, D0 + 1.6, -37.5], pushK(f, 783, 0.0025, 0.006, 30), { fov: 42 });
const C9a = (f: number) => dolly([-31.2, D0 + 5.0, -27.0], [-33.6, D0 + 6.1, -37.4], pushK(f, 907, 0.0022), { fov: 40 });
const C9b = (f: number) => dolly([-31.6, D0 + 5.5, -31.8], [-33.2, D0 + 6.2, -37.4], pushK(f, W(33.36), 0.002, 0.006, 32), { fov: 38, roll: 0.04 });
const C10a = (f: number) => dolly([14.6, D0 + 1.8, -36.2], [14, D0 + 1.55, -32.4], pushK(f, 1089, 0.0025), { fov: 40 });
const C10b = (f: number) => dolly([-40.4, D0 + 1.9, -29.3], [-40, D0 + 1.6, -34.6], pushK(f, W(39.94), 0.003), { fov: 40 });
const C10c = (f: number) => dolly([-43.2, D0 + 2.5, -29.6], [-40, D0 + 1.9, -34.5], pushK(f, W(41.64), 0.002, 0.006, 30), { fov: 42 });
const C11a = (f: number) => dolly([33, D0 + 4.6, -23.0], [30, D0 + 0.8, -33.8], pushK(f, 1349, 0.0025), { fov: 48 });
const C11b = (f: number) => dolly([27.5, D0 + 3.4, -25.5], [30.5, D0 + 1.0, -33.6], pushK(f, W(46.1), 0.002), { fov: 44, roll: -0.03 });
const C12a = (f: number) => dolly([14.7, D0 + 1.75, -36.3], [14, D0 + 1.6, -32.6], pushK(f, 1457, 0.0025, 0.006, 30), { fov: 38 });
const C13a = (f: number) => dolly([-1.6, D0 + 1.85, -58.2], [2.4, D0 + 1.3, -64.2], pushK(f, 1562, 0.0025), { fov: 40 });
const C13b = (f: number) => dolly([0.2, D0 + 1.6, -60.4], [2.4, D0 + 1.4, -64.0], pushK(f, W(54.2), 0.003), { fov: 38, roll: 0.04 });
const C14a = (f: number) => dolly([-34.8, D0 + 2.0, -29.4], [-42.5, D0 + 2.0, -34.2], pushK(f, 1661, 0.003), { fov: 44 });
const C15a = (f: number) => dolly([-22, 13, 24], [6, 2.5, -12], pushK(f, 1721, 0.002), { fov: 46 });
const C16a = (f: number) => dolly([1.7, D0 + 1.75, -15.5], [0, D0 + 1.5, -9], pushK(f, 1831, 0.0025), { fov: 40 });
const CRANE: V3[] = [[0, 18, -16], [22, 30, -60], [-20, 8, -4]];
const C16b = (f: number): Shot => {
  const f0 = W(63.94), a = C16a(f0), s = glide((f - f0) / (TOTAL - f0)), r = 1 - s, [C, B, L] = CRANE;
  return { pos: [0, 1, 2].map((i) => r * r * a.pos[i] + 2 * s * r * C[i] + s * s * B[i]) as V3,
    look: [0, 1, 2].map((i) => a.look[i] + (L[i] - a.look[i]) * s) as V3, fov: (a.fov ?? 40) + (48 - (a.fov ?? 40)) * s, roll: 0 };
};

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: C1a }, { f: W(1.94) - 14, dur: 30, s: C1b }],
  2: [{ f: 111, s: C2a }, { f: W(6.78), cut: true, s: C2b }],
  3: [{ f: 260, s: C3a }],
  4: [{ f: 352, s: C4a }],
  5: [{ f: 423, s: C5a }, { f: W(16.6) - 12, dur: 26, s: C5b }],
  6: [{ f: 555, s: C6a }, { f: W(20.16), cut: true, s: C6b }],
  7: [{ f: 684, s: C7a }],
  8: [{ f: 783, s: C8a }],
  9: [{ f: 907, s: C9a }, { f: W(33.36), cut: true, s: C9b }],
  10: [{ f: 1089, s: C10a }, { f: W(39.94), cut: true, s: C10b }, { f: W(41.64), cut: true, s: C10c }],
  11: [{ f: 1349, s: C11a }, { f: W(46.1) - 12, dur: 26, s: C11b }],
  12: [{ f: 1457, s: C12a }],
  13: [{ f: 1562, s: C13a }, { f: W(54.2) - 10, dur: 22, s: C13b }],
  14: [{ f: 1661, s: C14a }],
  15: [{ f: 1721, s: C15a }],
  16: [{ f: 1831, s: C16a }, { f: W(63.94), cut: true, s: C16b }],
};

// impact kicks: flip sign every frame, decay over 7 f
const KICKS: [number, number][] = [[6.78, 0.6], [27.12, 0.5], [33.36, 0.4], [41.64, 0.5], [54.86, 0.8]];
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
  { f: 0, cInf: 0 }, // hook wide
  { f: W(1.94) - 14, dur: 30, cInf: 10, focus: () => [0.4, D0 + 1.6, -1.5] }, // bridge walkers
  { f: 111, cInf: 0 }, // aerial
  { f: W(6.78), cInf: 13 }, // outlet insert (focus = look)
  { f: 260, cInf: 0 }, // hot river wide
  { f: 352, cInf: 10, focus: () => [0.5, D0 + 1.6, -63] }, // street, the recoiling people
  { f: 423, cInf: 10, focus: () => [0.3, D0 + 1.6, -9] }, // bridge crowd MS
  { f: 555, cInf: 0 }, // Parliament wide
  { f: W(20.16), cInf: 12, focus: () => [-40, D0 + 1.65, -34.4] }, // MPs at the table
  { f: 684, cInf: 0 }, // curtains (architecture, sharp)
  { f: 783, cInf: 9, focus: (f) => [-47, D0 + 1.6, -36.5 + 3.5 * clamp01((f - 790) / 90)] }, // the runners
  { f: 907, cInf: 7 }, // balcony MS
  { f: W(33.36), cInf: 12 }, // closer
  { f: 1089, cInf: 13 }, // posy MS (golden)
  { f: W(39.94), cInf: 12, focus: () => [-40, D0 + 1.65, -34.4] },
  { f: 1349, cInf: 0 }, // dig wide
  { f: W(46.1) - 12, dur: 26, cInf: 8 },
  { f: 1457, cInf: 13 }, // sniff MS
  { f: 1562, cInf: 9, focus: () => [2.1, D0 + 1.6, -63.6] }, // pump
  { f: 1661, cInf: 8 }, // nets
  { f: 1721, cInf: 0 }, // river clearing
  { f: 1831, cInf: 10, focus: () => [0.3, D0 + 1.6, -9.5] }, // end crowd
  { f: W(63.94), cInf: 0 }, // crane out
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
  { a: 1457, b: 1562, kit: "plant_bushDetailed", pos: [15.9, D0, -35.0], s: 1.0, yaw: 0.4 },
];
