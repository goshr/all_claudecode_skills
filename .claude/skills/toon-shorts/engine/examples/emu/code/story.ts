// Timeline of "Australia Lost a War to Birds" (our original short, the 1932 Emu War), timed to the voice words
// (public/emu/words.json) in the cartoon-3d-short camera grammar. The world is a Western Australian wheat farm:
// a red-dirt road along x (z = 0), fences at z = +-8.5, standing wheat rows to the north, a stubble paddock to the
// south where the emus run, the farmhouse at FARM, and a sandstone wall with the coat of arms far away at CREST.
export const FPS = 30;
export const TOTAL = 1680;
export const D0 = 6.0;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
const T = (f: number) => f / FPS;
const W = (t: number) => Math.round(t * FPS);

// ---------------- places ----------------
export const FENCE_Z = 8.5;
/** north fence is open along the farm frontage */
export const FARM_GAP: [number, number] = [0, 56];
export const FARM: V3 = [32, D0, -24];
export const FLOOR = D0 + 0.35; // verandah deck
export const TABLE: V3 = [31.8, FLOOR, -18.7];
export const CREST: V3 = [0, D0, -600];
export const CREST_Z = -608; // wall face
export const PILE: V3 = [-4.2, D0, -4.9];
export const TEN_X = -20, TEN_Z = 1.0;
export const HAMMER_T = 36.36;

// ---------------- truck ----------------
export type TruckPose = { on: boolean; x: number; z: number; yaw: number; lift: number; pitch: number; roll: number; gunPitch: number };
const OFF: TruckPose = { on: false, x: 0, z: 0, yaw: 0, lift: 0, pitch: 0, roll: 0, gunPitch: 0 };
export const BUMPS = [27.42, 27.9, 28.4, 28.86];
const bumpK = (t: number) => { let k = 0; for (const b of BUMPS) { const u = (t - b) * 6; if (u > 0 && u < 3) k = Math.max(k, Math.sin((u / 3) * Math.PI) * Math.exp(-u * 0.4)); } return k; };
const rough = (t: number, a: number) => ({ lift: a * (0.06 * Math.abs(Math.sin(t * 11)) + 0.03 * Math.abs(Math.sin(t * 17.3))), pitch: a * 0.04 * Math.sin(t * 9.1), roll: a * 0.035 * Math.sin(t * 6.3 + 1) });
export const truckX9 = (t: number) => -21.6 - 12 * (t - 25.3);
export const truckAt = (id: number, t: number): TruckPose => {
  switch (id) {
    case 7: { const u = Math.max(0, t - 22.5); const r = rough(t, u > 0 ? 0.6 : 0); return { on: true, x: 14 - 3 * u * u, z: 13, yaw: Math.PI, ...r, gunPitch: 0.02 }; }
    case 8: { const r = rough(t, 1); return { on: true, x: -12 * (t - 23.5), z: 14, yaw: Math.PI, ...r, gunPitch: 0.03 }; }
    case 9: {
      const r = rough(t, 1.4), b = bumpK(t);
      return { on: true, x: truckX9(t), z: 14, yaw: Math.PI, lift: r.lift + 0.32 * b, pitch: r.pitch + 0.09 * b * Math.sin(t * 23), roll: r.roll + 0.07 * b * Math.sin(t * 19),
        gunPitch: t > 27.3 ? 0.35 + 0.45 * b + 0.15 * Math.sin(t * 13) : 0.05 };
    }
    case 10: { if (t < 32.5) return OFF; const r = rough(t, 0.5); return { on: true, x: -30 + 13 * (t - 32.6), z: -1.3, yaw: 0, ...r, gunPitch: 0.05 }; }
    case 14: { if (t > 48.1) return OFF; const u = Math.max(0, t - 46.5); return { on: true, x: 4 + 2.5 * u * u + 2 * u, z: -1.2, yaw: 0, ...rough(t, 0.4), gunPitch: 0.1 }; }
    default: return OFF;
  }
};
/** world point of a truck-local point (x forward, y up, z left of the driver) */
export const truckPt = (tp: TruckPose, lx: number, ly: number, lz: number): V3 => {
  const c = Math.cos(tp.yaw), s = Math.sin(tp.yaw);
  return [tp.x + lx * c + lz * s, D0 + tp.lift + ly + lx * Math.sin(tp.pitch), tp.z - lx * s + lz * c];
};

// ---------------- Lewis guns on the ground ----------------
export type GunPose = { pos: V3; yaw: number; pitch: number };
const YZ = -Math.PI / 2; // local +x (muzzle) toward world +z
export const gunsAt = (id: number, t: number): GunPose[] => {
  switch (id) {
    case 1: return [{ pos: [-2.3, D0, 2.2], yaw: YZ + 0.35, pitch: 0.04 }];
    case 4: return t < 12.2 ? [] : [{ pos: [-5.7, D0, 0.9], yaw: YZ + 0.55, pitch: 0.03 }, { pos: [-7.1, D0, 0.9], yaw: YZ + 0.55, pitch: 0.03 }];
    case 5: return [{ pos: [-3.6, D0, 1.0], yaw: YZ + 0.4, pitch: 0.03 }];
    case 6: return t < 17.7 ? [{ pos: [-1.5, D0, 11.4], yaw: YZ + 0.05, pitch: 0.02 + (t > 17 ? 0.01 * Math.sin(t * 60) : 0) }] : [];
    case 12: return t < 41.33 ? [{ pos: [-3.0, D0, -4.6], yaw: YZ + 0.2, pitch: 0.05 }] : [];
    default: return [];
  }
};
export const MUZZLE = 1.25; // barrel tip, metres along the gun's local x from the pivot
export const GUN_H = 0.42;  // pivot height on the bipod
/** casing pile growth 0..1 */
export const pileK = (id: number, t: number) => (id === 12 && t < 41.33 ? 0.22 + 0.78 * smooth((t - 37.4) / 2.2) : 0);
/** verandah table broken? */
export const tableBroken = (id: number, t: number) => id === 11 && t >= HAMMER_T;
/** windmill fan angle */
export const fanAngle = (t: number) => t * 2.4;

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Crowd = "hook" | "vets" | "invade" | "beg" | "easy" | "fire" | "truck" | "lucky" | "unlucky" | "sprinter" | "hammer" | "count"
  | "praise" | "home" | "crest";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; sunAz?: number; sunEl?: number; disc?: boolean };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 114, light: "day", crowd: "hook", sunAz: 110, sunEl: 40 },
  { id: 2, a: 114, b: 228, light: "day", crowd: "vets", sunAz: 110 },
  { id: 3, a: 228, b: 300, light: "day", crowd: "invade", sunAz: 100 },
  { id: 4, a: 300, b: 453, light: "day", crowd: "beg", sunAz: 110 },
  { id: 5, a: 453, b: 486, light: "day", crowd: "easy", sunAz: 120 },
  { id: 6, a: 486, b: 621, light: "day", crowd: "fire", sunAz: 110 },
  { id: 7, a: 621, b: 705, light: "day", crowd: "truck", sunAz: 120 },
  { id: 8, a: 705, b: 759, light: "day", crowd: "lucky", sunAz: 120 },
  { id: 9, a: 759, b: 880, light: "day", crowd: "unlucky", sunAz: 120 },
  { id: 10, a: 880, b: 1024, light: "day", crowd: "sprinter", sunAz: 120 },
  { id: 11, a: 1024, b: 1109, light: "day", crowd: "hammer", sunAz: 120 },
  { id: 12, a: 1109, b: 1283, light: "golden", crowd: "count" },
  { id: 13, a: 1283, b: 1394, light: "golden", crowd: "praise" },
  { id: 14, a: 1394, b: 1500, light: "golden", crowd: "home" },
  { id: 15, a: 1500, b: TOTAL, light: "day", crowd: "crest", sunAz: 165, sunEl: 50 },
];
export const XFADE: Record<number, number> = { 12: 8, 15: 8 };
export const FLASH_AT = 114;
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

const C1 = (f: number) => dolly([0.55, D0 + 1.5, 17.6], [0.05, D0 + 1.42, 13.6], pushK(f, 0, 0.0025, 0.006, 30), { fov: 42 });
const C2a = (f: number) => zoom([-34, D0 + 28, 34], [22, D0 - 2, -26], 46, pushK(f, 114, 0.002));
const C2b = (f: number) => dolly([5.4, D0 + 1.6, -5.4], [4.0, D0 + 1.35, -9.6], pushK(f, 160, 0.0025), { fov: 42 });
const C3 = (f: number) => dolly([-5.0, D0 + 3.6, -2.6], [-15.5, D0 + 0.2, -17.5], pushK(f, 228, 0.002), { fov: 48 });
const C4a = (f: number) => dolly([20.5, D0 + 1.6, 7.1], [20.4, D0 + 1.3, 0.6], pushK(f, 300, 0.0025), { fov: 50 });
const C4b = (x: number) => (f: number): Shot => ({ pos: [x + 0.3, D0 + 1.45, 5.3], look: [x, D0 + 1.15, 0.8], fov: 38 });
const C5 = (f: number) => dolly([-2.25, D0 + 1.72, -2.2], [-2.6, D0 + 1.62, 0.5], pushK(f, 453, 0.003, 0.008, 20), { fov: 40 });
const C6a = (f: number) => dolly([-1.85, D0 + 1.0, 9.6], [-1.0, D0 + 0.75, 20], pushK(f, 486, 0.002), { fov: 46 });
const C6b = (f: number) => zoom([0, D0 + 11, 45], [0, D0, 29.5], 50, pushK(f, 531, 0.002));
const C7 = (f: number) => dolly([13.2, D0 + 2.3, 25.5], [13.0, D0 + 1.4, 13], pushK(f, 621, 0.002), { fov: 46 });
const C8 = (f: number): Shot => { const tp = truckAt(8, T(f)); return { pos: [tp.x + 4.5, D0 + 2.2, tp.z + 11.0], look: [tp.x - 2.0, D0 + 1.2, tp.z - 0.5], fov: 50 }; };
const C9a = (f: number): Shot => { const x = truckX9(T(f)); return { pos: [x - 9.5, D0 + 1.0, 18.8], look: [x - 0.5, D0 + 1.4, 14], fov: 50 }; };
const C9b = (f: number): Shot => { const x = truckX9(T(f)); return { pos: [x + 0.6, D0 + 2.2, 18.7], look: [x + 0.75, D0 + 2.45, 14], fov: 50 }; };
const C10a = (f: number) => dolly([0.1, D0 + 1.3, 6.4], [0, D0 + 1.1, 0.7], pushK(f, 880, 0.002), { fov: 44 });
const C10b = (f: number): Shot => { const x = -30 + 13 * (T(f) - 32.6); return { pos: [x + 1.2, D0 + 1.4, 8.4], look: [x + 1.0, D0 + 1.15, 0], fov: 48 }; };
const C11 = (f: number) => dolly([32.3, D0 + 1.75, -15.3], [31.8, D0 + 1.2, -18.9], pushK(f, 1024, 0.0025, 0.006, 20), { fov: 42 });
const C12a = (f: number) => dolly([-0.6, D0 + 1.3, -0.9], [-3.6, D0 + 0.7, -5.1], pushK(f, 1109, 0.002), { fov: 46 });
const C12b = (f: number) => dolly([TEN_X + 0.9, D0 + 0.85, 4.0], [TEN_X + 1.2, D0 + 0.85, TEN_Z], pushK(f, 1240, 0.003), { fov: 42 });
const C13 = (f: number) => dolly([5.4, D0 + 1.6, 6.6], [0.5, D0 + 1.25, 16.5], pushK(f, 1283, 0.002), { fov: 46 });
const C14a = (f: number) => zoom([-7, D0 + 1.9, -2.6], [16, D0 + 1.4, -0.6], 44, pushK(f, 1394, 0.001));
const C14b = (f: number) => dolly([10.6, D0 + 1.75, -4.2], [8.2, D0 + 1.2, -10.2], pushK(f, 1443, 0.0025), { fov: 46 });
const C15a = (f: number) => dolly([2.0, D0 + 1.5, -594], [0.9, D0 + 3.6, -607], pushK(f, 1500, 0.0012, 0.004, 24), { fov: 54 });
const C15b = (f: number): Shot => {
  const f0 = W(52.9), a = C15a(f0), s = glide((f - f0) / (TOTAL - f0));
  const to: V3 = [1.2, D0 + 7.5, -588];
  return { pos: a.pos.map((v, i) => v + (to[i] - v) * s) as V3, look: a.look.map((v, i) => v + ([0.6, D0 + 5.4, -607][i] - v) * s) as V3, fov: 46 + 4 * s };
};
const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: C1 }],
  2: [{ f: 114, s: C2a }, { f: 160, cut: true, s: C2b }],
  3: [{ f: 228, s: C3 }],
  4: [{ f: 300, s: C4a }, { f: 366, cut: true, s: C4b(-1.0) }, { f: W(13.3) - 4, dur: 12, s: C4b(-3.15) }, { f: W(14.2) - 4, dur: 12, s: C4b(-6.4) }],
  5: [{ f: 453, s: C5 }],
  6: [{ f: 486, s: C6a }, { f: 531, cut: true, s: C6b }],
  7: [{ f: 621, s: C7 }],
  8: [{ f: 705, s: C8 }],
  9: [{ f: 759, s: C9a }, { f: 819, cut: true, s: C9b }],
  10: [{ f: 880, s: C10a }, { f: 978, cut: true, s: C10b }],
  11: [{ f: 1024, s: C11 }],
  12: [{ f: 1109, s: C12a }, { f: 1240, cut: true, s: C12b }],
  13: [{ f: 1283, s: C13 }],
  14: [{ f: 1394, s: C14a }, { f: 1443, cut: true, s: C14b }],
  15: [{ f: 1500, s: C15a }, { f: W(52.9), cut: true, s: C15b }],
};
const KICKS: [number, number][] = [[1.92, 0.35], [8.72, 0.3], [17.0, 0.7], [17.25, 0.5], [HAMMER_T, 1.0], ...BUMPS.map((b) => [b, 0.9] as [number, number])];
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

// ---------------- lens ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = [
  { f: 0, cInf: 12, focus: () => [0.05, D0 + 1.6, 13.6] }, // hook: the emu
  { f: 114, cInf: 0 }, // aerial
  { f: 160, cInf: 10 }, // the veteran farmer
  { f: 228, cInf: 0 }, // flock in the wheat
  { f: 300, cInf: 9 }, // begging
  { f: 366, cInf: 8 }, // line-up
  { f: 453, cInf: 12 }, // smug soldier
  { f: 486, cInf: 6, focus: () => [-0.5, D0 + 1.0, 16.5] }, // over the gun
  { f: 531, cInf: 0 }, // scatter
  { f: 621, cInf: 6 }, // truck
  { f: 705, cInf: 6 },
  { f: 759, cInf: 5 },
  { f: 819, cInf: 9 },
  { f: 880, cInf: 9 }, // emu vs major
  { f: 978, cInf: 6 },
  { f: 1024, cInf: 12 }, // hammer
  { f: 1109, cInf: 9 }, // casing pile
  { f: 1240, cInf: 13 }, // ten casings
  { f: 1283, cInf: 7, focus: () => [0.5, D0 + 1.3, 15.5] }, // emu army
  { f: 1394, cInf: 4 },
  { f: 1443, cInf: 10 },
  { f: 1500, cInf: 5, focus: () => [1.5, D0 + 3, -603] }, // crest + emu
  { f: W(52.9), cInf: 0 },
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

// ---------------- legacy names the copied build.ts still imports ----------------
export const FRONT_Z = -36.5;
export const HEROES: { x: number; w: number; h: number; si: number; fresh?: boolean }[] = [];
export const WIN_X = [-3.375, -1.125, 1.125, 3.375];
export const ABSENT = (_h: number, _fl: number, _i: number) => false;
export const ROOM: V3 = [0, D0, -900];
