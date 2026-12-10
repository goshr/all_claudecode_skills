// Our cast as lit flat sprites in the 3D world. Each frame every character asks for a drawing (a key + a draw call);
// the pool keeps one canvas per distinct drawing. Characters (people and emus) are yaw-only billboards shaded by
// cardShade(); standing ones get a soft multiply contact blob. Effects are unlit cards. Cards, effects and blobs live
// on the NOINK layer so the world ink pass never outlines their quads.
import * as THREE from "three";
import {
  Pen, bodyFront, bodySide, fxShadow, fxContact, fxBurst, Outfit, Expr, FrontOpts, SideOpts,
  DIGGER, MAJOR, FARMER, emu, EmuOpts, EmuPose, EmuExpr, fxMuzzle, fxTracer, fxDust, fxFly, fxBuzz, fxCasing, fxSweat,
} from "./toon";
import {
  FPS, D0, SHOTS, V3, smooth, clamp01, truckAt, truckPt, truckX9, TruckPose, gunsAt, GunPose, MUZZLE, GUN_H, TABLE, HAMMER_T, CREST, TEN_X, TEN_Z,
} from "./story";
import { NOINK } from "./ink";
import { cardShade, blobMaterial, CARD_K } from "./cardshade";


// ---------------- canvas pool ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
const makeEntry = (w: number, h: number): Entry => {
  const cv = document.createElement("canvas");
  cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, tex, w, h };
};
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: Req = { key: `${w}x${h}|${key}`, w, h, k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = i >= 0 ? this.free.splice(i, 1)[0] : makeEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g));
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

// ---------------- sprite meshes ----------------
const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
export const SU = 0.00216; // metres per design unit: 1000 units = 2.16 m
export const SU_SWING = 2.3 / 1830; // swing canvas: rope of 1830 units = 2.3 m
const BODY = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();
const CARD = new THREE.PlaneGeometry(1, 1);
/** world roots that hold actors (to find the scene's sun when world.ts does not pass it) */
const ROOTS = new Set<THREE.Object3D>();

/** lit flat character: cardShade() material, receives shadows (dims to the bright floor only), casts its silhouette
 *  when world.ts says so (golden). Drawn after the contact blobs (renderOrder 1). */
export class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; dmat: THREE.MeshDepthMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D, geo: THREE.BufferGeometry = BODY) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.mat.alphaToCoverage = false; // A2C + MSAA left 1 px sky-depth seams on blurred far cards (POST)
    this.dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.customDepthMaterial = this.dmat;
    // rim width is in output pixels: tell the card shader the render height (1920 = 1080 x 1920 frame)
    this.mesh.onBeforeRender = (r) => { const rt = r.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : r.domElement.height) / 1920; };
    this.mesh.castShadow = false; this.mesh.receiveShadow = true; this.mesh.visible = false;
    this.mesh.rotation.order = "YXZ"; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
    ROOTS.add(parent);
  }
  bind() { const t = this.r?.tex; if (t) { this.mat.map = t; this.dmat.map = t; } }
}
/** unlit effect card: hard cut-out (ink drawings), soft see-through (dust, mist) or a multiply ground blob */
export class Fx {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; blob: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mat.alphaToCoverage = false; // A2C + MSAA left 1 px sky-depth seams on blurred far cards (POST)
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blank);
    this.mesh = new THREE.Mesh(CARD, this.mat);
    this.mesh.visible = false; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  use(soft: boolean) { this.mesh.material = soft ? this.soft : this.mat; }
  bind() {
    const t = this.r?.tex;
    if (!t) return;
    if (this.r!.key.includes("|blob|")) {
      // no mipmaps: at grazing views the mip chain averages the blob with its white surround and it fades out
      if (t.generateMipmaps) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; }
      this.blob.map = t; this.mesh.material = this.blob; this.mesh.renderOrder = 0.5;
    }
    else { this.mat.map = t; this.soft.map = t; this.mesh.renderOrder = 0; }
  }
}

// ---------------- placements ----------------
export type Place = {
  key: string; draw: (p: Pen) => void; x: number; y: number; z: number;
  scale?: number; mirror?: boolean; yaw?: number; geo?: "body" | "swing"; roll?: number; size?: [number, number, number];
};
export type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; rot?: number; soft?: boolean };
/** sun = world direction TOWARD the sun (optional: when absent the scene's shadow-casting light is used) */
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; sun?: THREE.Vector3 };

const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const vOf = (i: number) => (i * 7 + (i >> 2)) % 4;
/** head-shape seed: 7 shapes, so marching soldiers in step still share canvases */
const seedOf = (i: number) => ((i * 5 + 3) % 7) + 1;
/** drawing resolution by distance: [canvas w, h, scale from the 600 x 1000 design]; sized for the 1440 x 2560 final */
const tier = (d: number): [number, number, number] =>
  d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : d < 16 ? [480, 800, 0.8] : [240, 400, 0.4];

// ---------------- light ----------------
const SUN = new THREE.Vector3(0.5, 0.75, -0.4).normalize();
const tmp = new THREE.Vector3();
let LNAME: "day" | "golden" = "day";
const sunOf = (root: THREE.Object3D) => {
  let s: THREE.DirectionalLight | null = null;
  root.traverse((o) => { if (!s && o instanceof THREE.DirectionalLight && o.castShadow) s = o; });
  return s as THREE.DirectionalLight | null;
};
/** the sun of the world that is calling: the attached root whose sun target sits on this camera's view axis */
const findSun = (cam: CamInfo, out: THREE.Vector3) => {
  if (cam.sun) return out.copy(cam.sun).normalize();
  let best: THREE.DirectionalLight | null = null, err = Infinity;
  for (const r of ROOTS) {
    if (!r.parent) continue;
    const s = sunOf(r);
    if (!s) continue;
    const d = tmp.copy(s.target.position).sub(cam.pos), e = Math.abs(d.dot(cam.right)) / (d.length() || 1);
    if (e < err) { err = e; best = s; }
  }
  return best ? out.copy(best.position).sub(best.target.position).normalize() : out;
};
/** canvas angle the sun comes FROM on an upright card facing the camera, in 45-degree steps (small texture cache) */
const light2D = (cam: CamInfo, mirror: boolean) => {
  const sx = SUN.dot(cam.right) * (mirror ? -1 : 1), sy = -SUN.y;
  return Math.round(Math.atan2(sy, sx) / (Math.PI / 4)) * (Math.PI / 4);
};

/** front / side view and mirroring for someone at (x, z) walking along (dx, dz); fs = foreshortening of the walk */
const viewOf = (cam: CamInfo, x: number, z: number, dx: number, dz: number) => {
  const tx = cam.pos.x - x, tz = cam.pos.z - z, tl = Math.hypot(tx, tz) || 1;
  const c = (tx * dx + tz * dz) / tl;
  return { side: c < 0.57, mirror: dx * cam.right.x + dz * cam.right.z < 0, fs: Math.round(Math.sqrt(Math.max(0, 1 - c * c)) * 20) / 20 };
};

// ---------------- life: blinks and reaction timing ----------------
/** reference expression and action changes land 0-3 f before the word onset */
const LEAD = 2 / FPS;
/** eyelid 0 open .. 1 shut. Reference: gaps 0.5-2.3 s, 4-frame blink half / shut / shut / half, plus a blink across
 *  every expression swap (the shut frames hide the swap) */
const LID = [0.5, 1, 1, 0.5];
const lidAt = (t: number, i: number, swaps: number[] = []) => {
  const f = Math.round(t * FPS);
  for (const ts of swaps) { const k = f - Math.round((ts - LEAD) * FPS) + 1; if (k >= 0 && k < 4) return LID[k]; }
  let s = Math.round(-60 * hh(i, 9));
  for (let n = 0; s <= f && n < 400; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID[k];
    s += Math.round(15 + 54 * hh(i * 31 + n, 13)); // next blink 0.5-2.3 s later
  }
  return 0;
};
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));

type Who = { i: number; o: Outfit; okey: string };
/** one character drawing in the 600 x 1000 design space, sized by distance, lit from the scene's sun */
const person = (cam: CamInfo, who: Who, x: number, y: number, z: number, view: { side: boolean; mirror: boolean }, fo: FrontOpts, so: SideOpts, scale = 1): Place & { tierKey: string } => {
  const d = cam.pos.distanceTo(tmp.set(x, y + 1.2, z)) / scale;
  const [w, h, k] = tier(d);
  const mirror = view.side && view.mirror, light = light2D(cam, mirror), seed = seedOf(who.i);
  const f2: FrontOpts = { ...fo, light, seed }, s2: SideOpts = { ...so, light, seed };
  const key = view.side ? `S|${who.okey}|${fkey(s2)}` : `F|${who.okey}|${fkey(f2)}`;
  return {
    key, x, y, z, scale, mirror, tierKey: `${w}`,
    draw: (p) => (view.side ? bodySide(p, who.o, s2) : bodyFront(p, who.o, f2)),
    size: [w, h, k],
  };
};

/** ground shadow under a standing / sitting card (review rounds 2-4), multiply, blue-violet: a TIGHT contact pool right under
 *  the feet (~.5 on screen at the core) so nobody floats, plus by day (cards cast no real shadow) a lighter soft tail
 *  stretched AWAY from the sun, length ~1.6 m / tan(sun elevation), capped. Golden: world.ts casts real card shadows. */
const CONTACT: Record<"day" | "golden", [number, number, number]> = { day: [0.2, 0.21, 0.33], golden: [0.24, 0.2, 0.33] };
const TAIL: [number, number, number] = [0.42, 0.44, 0.62];
const toSrgb = (v: number) => { const c = clamp01(v); return c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055; };
const hexOf = (c: [number, number, number], k: number) => "#" + c.map((v) => Math.round(255 * toSrgb(1 - (1 - v) * k)).toString(16).padStart(2, "0")).join("");
const blob = (out: Stage, x: number, y: number, z: number, sc = 1, k = 1) => {
  const hl = Math.hypot(SUN.x, SUN.z) || 1, ox = -SUN.x / hl, oz = -SUN.z / hl, rot = Math.atan2(-ox, -oz);
  if (LNAME === "day") {
    const el = Math.asin(Math.min(0.99, Math.max(0.1, SUN.y)));
    const len = Math.min(2.4, Math.max(0.5, 1.6 / Math.tan(el))) * sc, h = len + 0.55 * sc, c = 0.3 * h; // feet at v = .2 of the card
    const tc = hexOf(TAIL, k);
    out.fx.push({ key: `blob|shadow|${tc}`, cw: 128, ch: 256, draw: (p) => fxShadow(p, tc), x: x + ox * c, y: y + 0.018, z: z + oz * c,
      w: 0.72 * sc, h, flat: true, rot });
  }
  const cc = hexOf(CONTACT[LNAME], k);
  out.fx.push({ key: `blob|contact|${cc}`, cw: 128, ch: 128, draw: (p) => fxContact(p, cc), x: x + ox * 0.03 * sc, y: y + 0.022, z: z + oz * 0.03 * sc,
    w: 0.52 * sc, h: 0.4 * sc, flat: true, rot });
};

// ---------------- crowd by shot ----------------
export type Stage = { places: Place[]; fx: FxPlace[] };


// ================= "Australia Lost a War to Birds" cast =================
type Who2 = { o: Outfit; k: string };
const DIGS = [0, 1, 2].map((v) => DIGGER(v)), FARMS = [0, 1, 2, 3].map((v) => FARMER(v));
const dig = (v: number): Who2 => ({ o: DIGS[v % 3], k: `d${v % 3}` });
const farmer = (v: number): Who2 => ({ o: FARMS[v % 4], k: `fa${v % 4}` });
const MAJ: Who2 = { o: MAJOR, k: "maj" };
/** a standing person (front view unless side is forced) */
const put = (out: Stage, cam: CamInfo, t: number, i: number, w: Who2, x: number, y: number, z: number, fo: FrontOpts,
  o: { side?: boolean; mirror?: boolean; so?: SideOpts; scale?: number; blob?: boolean } = {}) => {
  const view = o.side !== undefined ? { side: o.side, mirror: !!o.mirror } : { side: false, mirror: false };
  const blink = lidAt(t, i);
  out.places.push(person(cam, { i, o: w.o, okey: w.k }, x, y, z, view, { blink, ...fo }, { blink, ...(o.so ?? {}) }, o.scale ?? 1));
  if (o.blob !== false) blob(out, x, y, z, o.scale ?? 1);
};
type EmuP = { pose: EmuPose; expr?: EmuExpr; phase?: number; dir?: [number, number]; scale?: number; neck?: number; blob?: boolean; mirror?: boolean };
/** an emu card; side poses face their walking direction dir (screen-projected) */
const emuAt = (out: Stage, cam: CamInfo, t: number, i: number, x: number, y: number, z: number, o: EmuP) => {
  const sc = o.scale ?? 0.95, d = cam.pos.distanceTo(tmp.set(x, y + 1.2, z)) / sc;
  const [w, h, k] = tier(d);
  const mirror = o.pose === "front" ? false : o.mirror ?? (o.dir ? o.dir[0] * cam.right.x + o.dir[1] * cam.right.z < 0 : hh(i, 21) < 0.5);
  const light = light2D(cam, mirror), blink = q(lidAt(t, i + 900), 2);
  const eo: EmuOpts = { pose: o.pose, expr: o.expr ?? "neutral", phase: q(o.phase ?? 0, 12), blink, light, neck: o.neck ?? 0 };
  out.places.push({ key: `EMU|${fkey(eo)}`, x, y, z, scale: sc, mirror, size: [w, h, k], draw: (p) => emu(p, eo) });
  if (o.blob !== false) blob(out, x, y, z, sc * 0.9);
};
/** running emu with a dust puff trail; dist = metres run so far */
const emuRun = (out: Stage, cam: CamInfo, t: number, i: number, x: number, z: number, dir: [number, number], dist: number, expr: EmuExpr = "neutral", sc = 0.95, dust = true) => {
  emuAt(out, cam, t, i, x, D0, z, { pose: "run", phase: dist / 3.2 + hh(i, 3), dir, expr, scale: sc, blob: false });
  if (dust) for (let n = 0; n < 2; n++) {
    const age = ((t * 2.2 + n * 0.5 + hh(i, 4)) % 1);
    out.fx.push({ key: `dust${q(age, 12)}`, cw: 300, ch: 300, draw: (p) => fxDust(p, q(age, 12)), soft: true, x: x - dir[0] * (0.6 + 2.2 * age), y: D0 + 0.25 + 0.2 * age, z: z - dir[1] * (0.6 + 2.2 * age), w: 1.0 + 1.2 * age, h: 1.0 + 1.2 * age });
  }
};
const muzzleOf = (g: GunPose): V3 => {
  const c = Math.cos(g.yaw), s = Math.sin(g.yaw), r = MUZZLE * Math.cos(g.pitch);
  return [g.pos[0] + c * r, g.pos[1] + GUN_H + MUZZLE * Math.sin(g.pitch), g.pos[2] - s * r];
};
const truckMuzzle = (tp: TruckPose) => truckPt(tp, -0.93 + MUZZLE * Math.cos(tp.gunPitch), 1.85 + MUZZLE * Math.sin(tp.gunPitch), 0);
/** firing: a flash on alternate frames at the muzzle, plus tracers flying along dir */
const fire = (out: Stage, t: number, m: V3, dir: V3, size = 0.55, tracers = true) => {
  const fr = Math.round(t * FPS);
  if (fr % 2 === 0) { const k = q(0.6 + 0.4 * hh(fr, 1), 4); out.fx.push({ key: `muzzle${k}`, cw: 300, ch: 300, draw: (p) => fxMuzzle(p, k), x: m[0], y: m[1], z: m[2], w: size, h: size, rot: hh(fr, 2) * 3 }); }
  if (tracers) for (let n = 0; n < 2; n++) {
    const u = ((t * 3 + n * 0.5) % 1) * 30;
    out.fx.push({ key: "tracer", cw: 400, ch: 60, draw: fxTracer, x: m[0] + dir[0] * u, y: m[1] + dir[1] * u, z: m[2] + dir[2] * u, w: 1.6, h: 0.24, rot: Math.atan2(dir[1], Math.hypot(dir[0], dir[2])) });
  }
};
const puffAt = (out: Stage, t: number, t0: number, x: number, y: number, z: number, s = 1.2) => {
  const u = (t - t0) / 0.7;
  if (u < 0 || u > 1) return;
  out.fx.push({ key: `dust${q(u, 12)}`, cw: 300, ch: 300, draw: (p) => fxDust(p, q(u, 12)), soft: true, x, y: y + 0.3 * u, z, w: s * (0.8 + u), h: s * (0.8 + u) });
};
const wheelDust = (out: Stage, t: number, tp: TruckPose) => {
  for (let n = 0; n < 4; n++) {
    const age = (t * 2.5 + n * 0.25) % 1, [x, , z] = truckPt(tp, -2.8 - 3 * age, 0, (n % 2 ? 0.9 : -0.9));
    out.fx.push({ key: `dust${q(age, 12)}`, cw: 300, ch: 300, draw: (p) => fxDust(p, q(age, 12)), soft: true, x, y: D0 + 0.3 + 0.5 * age, z, w: 1.6 + 2 * age, h: 1.6 + 2 * age });
  }
};
/** the crew riding the truck tray: gunner behind the gun, the Major beside him */
const crew = (out: Stage, cam: CamInfo, t: number, tp: TruckPose, ge: Expr, me: Expr, o: { bounce?: number; wave?: boolean; tilt?: number } = {}) => {
  const b = o.bounce ?? 0;
  const g = truckPt(tp, -1.6, 1.08 + b, 0.1), m = truckPt(tp, -0.25, 1.08 + b * 0.7, 0.5);
  put(out, cam, t, 1300, dig(0), g[0], g[1], g[2], { mode: "stand", expr: ge, tilt: o.tilt ?? 0, wave: o.wave ? q(Math.sin(t * 8), 10) : undefined }, { blob: false, scale: 0.95 });
  put(out, cam, t, 1301, MAJ, m[0], m[1], m[2], { mode: "stand", expr: me, wave: q(0.85 + 0.1 * Math.sin(t * 6), 10), tilt: -(o.tilt ?? 0) * 0.7 }, { blob: false, scale: 0.95 });
};
const grazers = (out: Stage, cam: CamInfo, t: number, base: number, n: number, x0: number, x1: number, z0: number, z1: number, sc = 0.95) => {
  for (let i = 0; i < n; i++) {
    const x = x0 + (x1 - x0) * hh(base + i, 31), z = z0 + (z1 - z0) * hh(base + i, 32), pk = (t * 0.6 + hh(base + i, 33)) % 1 < 0.45;
    emuAt(out, cam, t, base + i, x, D0, z, { pose: pk ? "peck" : "stand", expr: "neutral", scale: sc });
  }
};
const hammerK = (t: number) => t < 35.6 ? q(0.4 + 0.08 * Math.sin(t * 7), 20) : t < HAMMER_T - 0.1 ? q(0.4 * (1 - smooth((t - 35.6) / 0.5)), 20) : t < HAMMER_T ? q(clamp01((t - HAMMER_T + 0.1) / 0.1), 20) : 1;

export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  const L = LEAD;
  switch (s.crowd) {
    case "hook": {
      emuAt(out, cam, t, 1, 0.05, D0, 13.6, { pose: "front", expr: t < 3.04 - L ? "stare" : "smug", scale: 1.0 });
      const g = gunsAt(1, t)[0], m = muzzleOf(g);
      put(out, cam, t, 10, dig(0), g.pos[0] - 0.4, D0, g.pos[2] - 0.75, { mode: "sit", expr: t < 2.2 ? "stern" : "nervous" });
      put(out, cam, t, 11, dig(1), -0.9, D0, 1.4, { mode: "stand", expr: t < 2.2 ? "grin" : "nervous" });
      put(out, cam, t, 12, MAJ, -3.7, D0, 1.0, { mode: "stand", expr: "stern", wave: 0.9 });
      if (t > 1.92 - L && t < 2.35) fire(out, t, m, [0.3, 0.02, 1], 0.6, false);
      puffAt(out, t, 2.05, 1.3, D0, 12.6, 1.0); puffAt(out, t, 2.2, -1.2, D0, 13.0, 0.9);
      break;
    }
    case "vets": {
      if (t < 5.33) {
        put(out, cam, t, 20, farmer(0), 8.5, D0, -9.6, { mode: "stand", expr: "grin", prop: ["shovel", 0.5] });
        put(out, cam, t, 21, farmer(1), 24, D0, -12, { mode: "stand", expr: "smile" });
        put(out, cam, t, 22, farmer(2), 30, D0, -15.5, { mode: "stand", expr: "smile" });
      } else {
        put(out, cam, t, 20, farmer(0), 4.0, D0, -9.6, { mode: "stand", expr: "grin", prop: ["shovel", q(0.5 + 0.5 * Math.sin(t * 3), 8)] });
        put(out, cam, t, 23, farmer(3), 5.5, D0, -11.2, { mode: "stand", expr: "smile_closed", facing: -1 });
      }
      break;
    }
    case "invade": {
      for (let i = 0; i < 34; i++) {
        const sx = -27 + 21 * hh(i, 41), sz = -11 - 18 * hh(i, 42), ta = 8.0 + 0.9 * hh(i, 43);
        const from: [number, number] = [sx - 10 + 6 * hh(i, 44), sz - 22];
        const u = clamp01((t - 7.6) / (ta - 7.6));
        if (u < 1) {
          const x = from[0] + (sx - from[0]) * u, z = from[1] + (sz - from[1]) * u, d: [number, number] = [sx - from[0], sz - from[1]];
          emuRun(out, cam, t, 100 + i, x, z, [d[0] / Math.hypot(...d), d[1] / Math.hypot(...d)], Math.hypot(...d) * u, "neutral", 0.95, false);
        } else {
          const pk = t > 9.54 - L ? (t * 2 + hh(i, 45)) % 1 < 0.55 : (t * 1.2 + hh(i, 45)) % 1 < 0.45;
          emuAt(out, cam, t, 100 + i, sx, D0, sz, { pose: pk ? "peck" : "stand", expr: pk ? "happy" : "neutral", scale: 0.95 });
        }
      }
      break;
    }
    case "beg": {
      if (t < 12.2) {
        put(out, cam, t, 30, MAJ, 19.25, D0, 0.6, { mode: "stand", expr: "stern", facing: 1 });
        put(out, cam, t, 31, farmer(0), 20.7, D0, 1.0, { mode: "stand", expr: "worried", wave: q(0.5 + 0.4 * Math.sin(t * 7), 10), facing: -1 });
        put(out, cam, t, 32, farmer(2), 21.65, D0, 0.3, { mode: "stand", expr: "worried", wave: q(0.6 + 0.3 * Math.sin(t * 6 + 1), 10), facing: -1 });
      } else {
        put(out, cam, t, 33, MAJ, -1.0, D0, 0.8, { mode: "stand", expr: "stern", wave: 0.95 });
        put(out, cam, t, 34, dig(1), -2.65, D0, 0.8, { mode: "stand", expr: "neutral" });
        put(out, cam, t, 35, dig(2), -3.7, D0, 0.9, { mode: "stand", expr: "grin" });
        emuAt(out, cam, t, 36, -6.6, D0, -12.5, { pose: "front", expr: "smug", scale: 0.95 });
      }
      break;
    }
    case "easy": {
      put(out, cam, t, 40, dig(1), -2.6, D0, 0.5, { mode: "stand", expr: "grin", wave: 0.6 });
      grazers(out, cam, t, 400, 9, -9, 7, 22, 40);
      break;
    }
    case "fire": {
      if (t < 17.7) {
        const g = gunsAt(6, t)[0], m = muzzleOf(g);
                put(out, cam, t, 51, MAJ, -3.3, D0, 12.6, { mode: "stand", expr: "stern", wave: 0.9 });
        if (t > 17.0 - L) fire(out, t, m, [0.05, 0.02, 1], 0.7);
        const shock = t > 17.25;
        emuAt(out, cam, t, 52, 0.9, D0, 16.4, { pose: "stand", expr: shock ? "shock" : "neutral", dir: [-1, -0.6] });
        emuAt(out, cam, t, 53, -0.7, D0, 20.5, { pose: shock ? "stand" : "peck", expr: shock ? "shock" : "neutral", dir: [-1, -1] });
        grazers(out, cam, t, 560, 8, -8, 6, 24, 36);
        emuAt(out, cam, t, 54, -3.0, D0, 18.6, { pose: "stand", expr: shock ? "shock" : "neutral", dir: [1, -1] });
      } else {
        const C: V3 = [0, D0, 30.5];
        for (let i = 0; i < 36; i++) {
          const a = (i / 36) * Math.PI * 2 + 0.2 * hh(i, 51), r0 = 1.0 + 3.6 * hh(i, 52), t0 = 18.05 + 0.3 * hh(i, 53), v = 4.6 + 2.2 * hh(i, 54);
          const dir: [number, number] = [Math.cos(a), Math.sin(a)], dd = Math.max(0, t - t0) * v;
          const x = C[0] + dir[0] * (r0 + dd), z = C[2] + dir[1] * (r0 + dd);
          if (t < t0) emuAt(out, cam, t, 500 + i, x, D0, z, { pose: "stand", expr: "shock", dir });
          else emuRun(out, cam, t, 500 + i, x, z, dir, dd);
        }
      }
      break;
    }
    case "truck": {
      const tp = truckAt(7, t);
      crew(out, cam, t, tp, t > 22.48 - L ? "grin" : "stern", t > 22.48 - L ? "laugh" : "stern");
      const d = truckPt(tp, 0.75, 0.95, 0.35);
      put(out, cam, t, 60, dig(2), d[0], d[1], d[2], { mode: "sit", expr: "neutral" }, { blob: false, scale: 0.85 });
      if (t > 22.5) wheelDust(out, t, tp);
      grazers(out, cam, t, 600, 5, -6, 4, 16, 26);
      break;
    }
    case "lucky": {
      const tp = truckAt(8, t);
      crew(out, cam, t, tp, "grin", "laugh", { bounce: 0.04 * Math.abs(Math.sin(t * 9)) });
      const d = truckPt(tp, 0.75, 0.95, 0.35);
      put(out, cam, t, 60, dig(2), d[0], d[1], d[2], { mode: "sit", expr: "grin" }, { blob: false, scale: 0.85 });
      wheelDust(out, t, tp);
      for (let k = 0; k < 5; k++) {
        const x = -5.5 - 2.0 * k - 9 * (t - 23.5) + hh(k, 61) * 1.5, z = 11 + 5 * hh(k, 62);
        emuRun(out, cam, t, 610 + k, x, z, [-1, 0], 9 * (t - 23.5) + k, "neutral");
      }
      break;
    }
    case "unlucky": {
      const tp = truckAt(9, t), x9 = truckX9(t);
      if (t < 27.3) {
        crew(out, cam, t, tp, t > 26.24 - L ? "shock" : "grin", t > 26.24 - L ? "shock" : "grin", { bounce: 0.05 * Math.abs(Math.sin(t * 10)) });
        for (let k = 0; k < 6; k++) {
          const x = truckX9(25.3) + 4 + k * 1.8 - 16.5 * (t - 25.3), z = 15.3 + 2.0 * hh(k, 71) - (k % 2 ? 2.6 : 0);
          emuRun(out, cam, t, 620 + k, x, z, [-1, 0], 16.5 * (t - 25.3) + k * 2, "smug");
        }
      } else {
        const b = 0.25 * Math.max(0, Math.sin((t - 27.3) * 11)) ** 2;
        crew(out, cam, t, tp, (Math.floor(t * 5) % 2 ? "dazed" : "shock"), "nervous", { bounce: b, tilt: 12 * Math.sin(t * 9) });
        const m = truckMuzzle(tp), p = tp.gunPitch;
        fire(out, t, m, [-Math.cos(p), Math.sin(p) * 1.4, 0.15 * Math.sin(t * 5)], 0.6);
        for (let k = 0; k < 4; k++) emuRun(out, cam, t, 630 + k, x9 - 9 - k * 2.4 - 3 * (t - 27.3), 10 + 3 * hh(k, 72), [-1, 0], 16 * t + k, "smug");
      }
      wheelDust(out, t, tp);
      break;
    }
    case "sprinter": {
      if (t < 32.6) {
        const tall = t > 31.32 - L;
        put(out, cam, t, 70, MAJ, -0.62, D0, 0.75, { mode: "stand", expr: tall ? "shock" : "nervous", look: 1, facing: 1 });
        emuAt(out, cam, t, 71, 0.62, D0, 0.6, { pose: "stand", expr: "smug", mirror: true, neck: tall ? -26 : 0, scale: 0.98 });
      } else {
        const tp = truckAt(10, t);
        crew(out, cam, t, tp, "shock", "shock", { bounce: 0.03 * Math.abs(Math.sin(t * 9)) });
        emuRun(out, cam, t, 72, tp.x + 1.9, 1.8, [1, 0], 13 * t, "smug");
        wheelDust(out, t, tp);
      }
      break;
    }
    case "hammer": {
      const [tx, ty, tz] = TABLE, hit = t >= HAMMER_T;
      put(out, cam, t, 80, dig(2), tx + 0.05, ty, tz - 0.75, { mode: "stand", expr: hit ? (t > HAMMER_T + 0.25 ? "shock" : "grin") : "stern", prop: ["hammer", hammerK(t)], facing: -1 });
      // the fly: buzzes over the table, zips up and away unharmed on the hit
      const esc = Math.max(0, t - HAMMER_T + 0.05);
      const fx = tx + 0.25 * Math.sin(t * 5.3) + 1.6 * esc, fy = ty + 1.05 + 0.12 * Math.sin(t * 9.1) + 2.2 * esc, fz = tz + 0.25 + 0.15 * Math.cos(t * 4.1);
      const wing = Math.round(t * FPS) % 2;
      out.fx.push({ key: `fly${wing}`, cw: 200, ch: 160, draw: (p) => fxFly(p, wing), x: fx, y: fy, z: fz, w: 0.2, h: 0.16 });
      const bt = q((t * 3) % 1, 6);
      out.fx.push({ key: `buzz${bt}`, cw: 200, ch: 200, draw: (p) => fxBuzz(p, bt), x: fx + 0.04, y: fy + 0.02, z: fz, w: 0.4, h: 0.4 });
      if (hit && t < HAMMER_T + 0.25) { const u = q((t - HAMMER_T) / 0.25, 8); out.fx.push({ key: `bang${u}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, u, "#fff3b0", 12), x: tx, y: ty + 0.5, z: tz + 0.2, w: 1.4, h: 1.4 }); }
      puffAt(out, t, HAMMER_T, tx, ty, tz + 0.3, 1.4);
            break;
    }
    case "count": {
      if (t < 41.33) {
        const g = gunsAt(12, t)[0], m = muzzleOf(g);
        put(out, cam, t, 90, dig(0), g.pos[0] + 0.35, D0, g.pos[2] - 0.75, { mode: "sit", expr: t > 39.4 ? "dazed" : "stern" });
        put(out, cam, t, 91, dig(1), -5.6, D0, -5.9, { mode: "stand", expr: "pained" });
        put(out, cam, t, 92, MAJ, -1.8, D0, -6.3, { mode: "stand", expr: t > 40.2 - L ? "worried" : "stern" });
        if (t > 37.2 && t < 39.6) {
          fire(out, t, m, [0.2, 0.02, 1], 0.55, false);
          for (let n = 0; n < 3; n++) { const u = (t * 4 + n / 3) % 1; out.fx.push({ key: "casing", cw: 120, ch: 300, draw: fxCasing, x: g.pos[0] - 0.2 - 0.6 * u, y: D0 + GUN_H + 0.25 + 0.5 * u - 1.2 * u * u, z: g.pos[2] - 0.1, w: 0.05, h: 0.12, rot: u * 9 + n }); }
        }
        if (t > 39.8) emuAt(out, cam, t, 93, -8.0 + 1.6 * (t - 39.8), D0, -11.2, { pose: "stand", expr: "smug", dir: [1, 0] });
      } else {
        for (let k = 0; k < 10; k++) { const x = TEN_X + 0.4 + k * 0.134, pop = clamp01((t - 41.36 - k * 0.04) / 0.08);
          if (pop > 0) out.fx.push({ key: "casing", cw: 120, ch: 300, draw: fxCasing, x, y: D0 + 0.12 * pop, z: TEN_Z + 0.4, w: 0.1 * pop, h: 0.25 * pop }); }
        emuAt(out, cam, t, 94, TEN_X + 1.0, D0, TEN_Z - 0.35, { pose: "front", expr: t > 42.16 - L ? "happy" : "smug", scale: 0.95 });
      }
      break;
    }
    case "praise": {
      for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) {
        const i = r * 5 + c, smug = t > 44.36 - L;
        emuAt(out, cam, t, 700 + i, -4 + c * 2.0 + 0.3 * hh(i, 81), D0, 13.6 + r * 2.1, { pose: "front", expr: smug ? "smug" : "stare", scale: 0.95 });
      }
      put(out, cam, t, 720, MAJ, 2.5, D0, 11.2, { mode: "stand", expr: t > 45.06 - L ? "laugh" : "relief_open", wave: 0.95, facing: -1 });
      break;
    }
    case "home": {
      if (t < 48.1) {
        const tp = truckAt(14, t);
        if (tp.on) {
          crew(out, cam, t, tp, "smile_closed", "neutral", { wave: true });
          wheelDust(out, t, tp);
        }
        for (let k = 0; k < 7; k++) emuAt(out, cam, t, 730 + k, 1 + k * 2.6 + hh(k, 82), D0, 6.3 + 2.5 * hh(k, 83), { pose: k % 3 === 1 ? "stand" : "front", expr: "smug", dir: [-1, 0] });
      } else {
        put(out, cam, t, 740, farmer(0), 8.2, D0, -10.2, { mode: "stand", expr: "worried" });
        for (let k = 0; k < 9; k++) {
          const a = (k / 9) * Math.PI * 2 + 0.4, r = 1.6 + 1.6 * hh(k, 84), x = 8.2 + Math.cos(a) * r * 1.3, z = -10.6 + Math.sin(a) * r;
          if (z > -8.9 && Math.abs(x - 8.2) < 1.2) continue;
          const pk = (t * 1.3 + hh(k, 85)) % 1 < 0.5;
          emuAt(out, cam, t, 741 + k, x, D0, z, { pose: pk ? "peck" : "stand", expr: "neutral" });
        }
        if ((t * 2) % 1 < 0.7) out.fx.push({ key: "sweat", cw: 120, ch: 160, draw: fxSweat, x: 8.55, y: D0 + 1.85, z: -10.1, w: 0.1, h: 0.13 });
      }
      break;
    }
    case "crest": {
      const [cx, , cz] = CREST, x0 = cx + 7, x1 = cx + 2.7, z = cz - 3.8;
      const u = clamp01((t - 50.4) / 1.3);
      if (u < 1) emuRun(out, cam, t, 800, x0 + (x1 - x0) * u, z, [-1, 0], 6 * u * 1.3, "neutral", 0.95, false);
      else emuAt(out, cam, t, 800, x1, D0, z, { pose: "front", expr: t > 53.5 ? "happy" : "smug", scale: 0.95 });
      break;
    }
  }
  return out;
};
