// Timeline of "Do I Need to File Taxes?" (deepgulp, built on the stink example). Old header: "The Smell That Saved London" (our original short, 1858 Great Stink): shots timed to the voice words
// (public/stink/words.json), in the camera grammar of the cartoon-3d-short skill: continuous slow push-ins, symmetric
// smootherstep glides of 18-40 f, hard cuts on big reframes, 7-frame flip kicks on impacts, no hand-held float.
// The world is the template town: river along x (water y 0, walls at z +-30), bank tops at D0 = 6, the chain bridge at
// x = 0, Parliament on the near bank (x -80..-14, front at z -38), main street x -6..6 running to -z.
export const FPS = 30;
export const TOTAL = 1545;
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
export type Crowd = "hook" | "sees" | "limit" | "trap" | "hustle" | "mail" | "zero" | "paycheck" | "eitc" | "proof" | "gone" | "check" | "transcript" | "end";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean;
  sunAz?: number; sunEl?: number; disc?: boolean; stink: (t: number) => number; curtains?: boolean; tunnel?: boolean; flow?: number };
const S0 = () => 0, I = (t: number) => t;
const sh = (id: number, a: number, b: number, crowd: Crowd, light: Light = "day", x: Partial<ShotDef> = {}): ShotDef =>
  ({ id, a, b, light, crowd, tau: I, stink: S0, flow: 0, ...x });
export const SHOTS: ShotDef[] = [
  sh(1, 0, 124, "hook"),
  sh(2, 124, 187, "sees", "day", { sunAz: 120 }),
  sh(3, 187, 372, "limit", "day", { sunAz: 120 }),
  sh(4, 372, 532, "trap", "day", { sunAz: 120 }),
  sh(5, 532, 658, "hustle"),
  sh(6, 658, 747, "mail"),
  sh(7, 747, 842, "zero"),
  sh(8, 842, 903, "paycheck", "day", { sunAz: 120 }),
  sh(9, 903, 1001, "eitc"),
  sh(10, 1001, 1101, "proof", "day", { sunAz: 110 }),
  sh(11, 1101, 1171, "gone", "golden"),
  sh(12, 1171, 1340, "check"),
  sh(13, 1340, 1466, "transcript"),
  sh(14, 1466, TOTAL, "end"),
];
/** crossfades (frames) at place changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 2: 8, 3: 8, 4: 6, 5: 8, 6: 8, 7: 8, 8: 8, 9: 8, 10: 8, 11: 8, 12: 8, 14: 8 };
export const FLASH_AT = 124;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- where Sam and the props stand ----------------
export const BR: V3 = [0.3, D0, -2];      // on the bridge
export const DESK: V3 = [-40, D0, -34.5]; // behind the table in front of the "IRS" building
export const QUAY: V3 = [14, D0, -33.2];  // on the quay, river behind the camera's subject
export const STREET: V3 = [1.95, D0, -63.6];
export const DOOR2: V3 = [-43.2, D0, -37.2];
export const END: V3 = [0.3, D0, -9.5];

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
/** camera aimed at subject S from horizontal direction dir (unit, subject -> lens), d metres away; shift > 0 puts S
 *  right of centre. k = dolly factor (push-in). */
const aim = (S: V3, dir: [number, number], d: number, camH: number, lookH: number, shift: number, fov: number, k: number, roll = 0): Shot => {
  const rx = dir[1], rz = -dir[0];
  const look: V3 = [S[0] - rx * shift, D0 + lookH, S[2] - rz * shift];
  return dolly([look[0] + dir[0] * d, D0 + camH, look[2] + dir[1] * d], look, k, { fov, roll });
};
const nrm = (x: number, z: number): [number, number] => { const l = Math.hypot(x, z); return [x / l, z / l]; };
const DBR = nrm(-1.8, 3.6), DDESK = nrm(0.8, 4.6), DQUAY = nrm(0.8, -3.7), DST = nrm(-3.5, 5.1);
const pk = (f: number, f0: number, r: number, punch: number) => pushK(f, shotAt(f0).a, r) * pushK(f, f0, 0, punch, 30);
const Cbr = (f0: number, r = 0.0012, punch = 0, roll = 0) => (f: number) => aim(BR, DBR, 4.3, 1.75, 1.4, -0.12, 40, pk(f, f0, r, punch), roll);
const C2a = (f: number) => zoom([-12, D0 + 4.5, 33], [-44, D0 + 13, -44], 36, pushK(f, 124, 0.002));
const C2b = (f: number) => zoom([-12, D0 + 4.5, 33], [-44, D0 + 15, -44], 32, pushK(f, W(5.3), 0.002, 0.005, 25));
const Cdesk = (f0: number, r = 0.0012, punch = 0, fov = 40) => (f: number) => aim(DESK, DDESK, 4.9, 1.85, 1.45, 0, fov, pk(f, f0, r, punch));
const Cquay = (f0: number, r = 0.0012, punch = 0, roll = 0) => (f: number) => aim(QUAY, DQUAY, 4.3, 1.8, 1.45, 0, 40, pk(f, f0, r, punch), roll);
const Cst = (f0: number, punch = 0) => (f: number) => aim(STREET, DST, 5.0, 1.85, 1.35, 0.3, 40, pk(f, f0, 0.0012, punch));
const Cdoor = (f0: number, punch = 0) => (f: number) => dolly([-40.6, D0 + 1.7, -31.8], [-42.5, D0 + 1.55, -37.0], pk(f, f0, 0.0012, punch), { fov: 42 });
const Cphone = (f0: number, punch = 0) => (f: number) => aim(BR, DBR, 2.5, 1.5, 1.42, 0, 38, pk(f, f0, 0.001, punch));
const Cend = (f: number) => dolly([1.7, D0 + 1.75, -15.5], [0.3, D0 + 1.5, -9.5], pushK(f, 1466, 0.0012), { fov: 40 });
const CRANE: V3[] = [[2, 9, -18], [6, 13, -26], [0.3, D0 + 1.3, -9.5]];
const Cend2 = (f: number): Shot => {
  const f0 = W(50.6), a = Cend(f0), s = glide((f - f0) / (TOTAL - f0 + 40)), r = 1 - s, [C, B, L] = CRANE;
  return { pos: [0, 1, 2].map((i) => r * r * a.pos[i] + 2 * s * r * C[i] + s * s * B[i]) as V3,
    look: [0, 1, 2].map((i) => a.look[i] + (L[i] - a.look[i]) * s) as V3, fov: (a.fov ?? 40) + (48 - (a.fov ?? 40)) * s, roll: 0 };
};

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: Cbr(0) }, { f: W(2.96), dur: 22, s: Cbr(W(2.96), 0.0012, 0.004, -0.04) }],
  2: [{ f: 124, s: C2a }, { f: W(5.3), dur: 22, s: C2b }],
  3: [{ f: 187, s: Cdesk(187) }, { f: W(9.14), dur: 22, s: Cdesk(W(9.14), 0.0010, 0.002, 40) }],
  4: [{ f: 372, s: Cdesk(372, 0.0012, 0, 50) }, { f: W(15.96), dur: 22, s: Cdesk(W(15.96), 0.0012, 0.004, 48) }],
  5: [{ f: 532, s: Cquay(532) }, { f: W(20.84), dur: 22, s: Cquay(W(20.84), 0.0012, 0.004, 0.04) }],
  6: [{ f: 658, s: Cst(658) }, { f: W(24.3), dur: 22, s: Cst(W(24.3), 0.004) }],
  7: [{ f: 747, s: Cbr(747, 0.0012, 0, 0.03) }, { f: W(26.34), dur: 22, s: Cbr(W(26.34), 0.0012, 0.004) }],
  8: [{ f: 842, s: Cdesk(842, 0.0012, 0, 40) }],
  9: [{ f: 903, s: Cquay(903) }, { f: W(31.96), dur: 22, s: Cquay(W(31.96), 0.0012, 0.004, -0.03) }],
  10: [{ f: 1001, s: Cdoor(1001) }, { f: W(35.22), dur: 22, s: Cdoor(W(35.22), 0.004) }],
  11: [{ f: 1101, s: Cquay(1101, 0.0012, 0, 0.04) }],
  12: [{ f: 1171, s: Cbr(1171) }, { f: W(41.58) - 10, dur: 28, s: Cphone(W(41.58)) }],
  13: [{ f: 1340, s: Cphone(1340, 0.004) }, { f: W(45.96), dur: 22, s: Cphone(W(45.96), 0.004) }],
  14: [{ f: 1466, s: Cend }, { f: W(50.6), dur: 40, s: Cend2 }],
};

// impact kicks: flip sign every frame, decay over 7 f
const KICKS: [number, number][] = []; // no shakes: the owner wants smooth camera moves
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
  { f: 0, cInf: 12 }, { f: 124, cInf: 0 }, { f: 187, cInf: 11 }, { f: 372, cInf: 8 }, { f: 532, cInf: 12 }, { f: 658, cInf: 9 },
  { f: 747, cInf: 12 }, { f: 842, cInf: 11 }, { f: 903, cInf: 12 }, { f: 1001, cInf: 9 }, { f: 1101, cInf: 12 }, { f: 1171, cInf: 12 },
  { f: 1340, cInf: 14 }, { f: 1466, cInf: 10 }, { f: W(50.6), cInf: 0 },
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
