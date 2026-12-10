// Our cast as lit flat sprites in the 3D world. Each frame every character asks for a drawing (a key + a draw call);
// the pool keeps one canvas per distinct drawing, so soldiers marching in step share canvases (7 head shapes x 4
// outfits). Characters are yaw-only billboards shaded by cardShade() (scene tint, bright floor, side gradient toward
// the sun, painted crescent in the drawing); standing ones get a soft multiply contact blob. Effects are unlit cards.
// Cards, effects and blobs live on the NOINK layer so the world ink pass never outlines their quads.
import * as THREE from "three";
import {
  fxPuff,
  Pen, bodyFront, bodySide, swingKid, soldier, townsfolk, OFFICER, KID, PARENT, fxNote, fxBurst, fxSplash, fxStars, fxCreak, fxRing, fxBlob, fxShadow, fxContact, fxPlank, fxDrum,
  MP, DOCTOR, WORKER, fxStink, fxStinkCloud, fxFlow, fxBubble, fxDrip, Prop, TAXMAN, fxCoins, fxTick, fxBrickBit, fxCandle, fxGlow,
  FRENCH, INSPECTOR, FIREMAN, ECONOMIST, HUNTER, LOCAL, drawRat, RatOpts, fxFlame, fxManhole, fxCross, fxSnip, fxFlea, fxSweat,
  Outfit, Expr, FrontOpts, SideOpts,
} from "./toon";
import {
  FPS, D0, FILES, ROW_GAP, COUNT, PARK, SHOTS, SNAP, DROP0, DROP1, DROP_H, V3, front, marchPhase, stomp, deckY, dropW, dropU, shapeZ,
  smooth, clamp01, BridgeState, OUTLETS, DOOR, TABLE, BALC_Y, PUMP, POSY, HEROES, WIN_X, winPos, doorX, brickK, KNOCK_T, ROOM, FRONT_Z,
  DESK, MANHOLE, HEAP, SEWER, FARM, CLASS, STEP_Y, OFFICE,
} from "./story";
import { LIGHTS } from "./lights";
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
const SOLDIER = [0, 1, 2, 3].map((v) => soldier(v));
const BARE = [0, 1, 2, 3].map((v) => soldier(v, { hat: null }));
const FOLK = [0, 1, 2, 3, 4, 5].map((v) => townsfolk(v));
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
const SWAPS: Record<number, number[]> = { 4: [16.17, 17.3], 5: [19.48, 20.6], 6: [21.9, 23.7], 7: [29.4, 30.6], 8: [SNAP] };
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

const exprMarch = (id: number, t: number, i: number, tau: number): { expr: Expr; look: number } => {
  const lau = i % 3 === 0, whi = i % 5 === 1, L = LEAD;
  switch (id) {
    case 1: return { expr: lau ? "laugh" : whi ? "whistle" : "grin", look: 0 };
    case 2: case 3: return { expr: i % 4 === 3 ? "smile_closed" : i % 2 ? "neutral" : "stern", look: 0 };
    case 4: return t < 16.17 - L ? { expr: i % 2 ? "neutral" : "stern", look: 0 } : t < 17.3 - L ? { expr: lau ? "shock" : "nervous", look: 0 } : { expr: "neutral", look: 0 };
    case 5: return { expr: t < 19.48 - L ? "neutral" : t < 20.6 - L ? "grin" : i % 2 ? "laugh" : "grin", look: 0 };
    case 6: return { expr: (i === 2 && t > 21.9 - L) || (t > 23.7 - L && i % 4 === 1) ? "whistle" : t > 23.7 - L && lau ? "laugh" : "grin", look: 0 };
    case 7: return t < 29.4 - L ? { expr: lau ? "laugh" : "grin", look: 0 } : t < 30.6 - L ? { expr: i % 2 ? "nervous" : "grin", look: -1 } : { expr: "nervous", look: 0 };
    case 8: return { expr: tau < SNAP - L ? "nervous" : "shock", look: tau < SNAP + 0.6 ? -1 : 0 };
    default: return { expr: whi ? "whistle" : "grin", look: 0 };
  }
};

/** the marching column (shots 1-8, 13) */
const column = (id: number, t: number, b: BridgeState, cam: CamInfo, out: Stage) => {
  const s = SHOTS[id - 1], tau = s.tau(t);
  const stopT = SNAP + 0.3, walkT = id === 8 ? Math.min(tau, stopT) : tau;
  const F = front(walkT), ph = marchPhase(walkT), st = stomp(tau);
  const falling = id === 8 && tau >= DROP0;
  for (let i = 0; i < COUNT; i++) {
    const row = i >> 2, x0 = FILES[i & 3] + (hh(i) - 0.5) * 0.08, z = F + row * ROW_GAP + (hh(i, 2) - 0.5) * 0.1;
    let x = x0, y = Math.abs(z) <= 30 ? deckY(z, b) : D0;
    const who: Who = { i, o: SOLDIER[vOf(i)], okey: `s${vOf(i)}` };
    let { expr, look } = exprMarch(id, t, i, tau);
    let mode: "march" | "stand" | "fall" | "sit" = id === 8 && tau >= SNAP + 0.25 ? "stand" : "march";
    let tilt = 0;
    if (falling) {
      // the soldiers lag the falling deck a little (cartoon hang time), then sit in the water
      const lagY = D0 + b.bounce * shapeZ(z) - dropU(tau - 0.13) * DROP_H * dropW(z);
      const air = Math.max(0, lagY - y);
      y += air;
      const u = clamp01((tau - DROP0) / (DROP1 - DROP0));
      x = x0 + (hh(i, 3) - 0.5) * 0.7 * u;
      mode = tau < DROP1 + 0.13 ? "fall" : "sit";
      tilt = mode === "fall" ? (hh(i, 4) - 0.5) * 50 * u : 0;
      if (mode === "sit") expr = i % 3 ? "dazed" : "shock";
    }
    const view = viewOf(cam, x, z, 0, -1);
    const blink = expr !== "whistle" ? lidAt(t, i, SWAPS[id]) : 0;
    const fo: FrontOpts = { phase: mode === "march" ? ph : 0, expr, mode, look, blink, lift: 60 * st, tilt };
    // side views: the stance foot keeps pace with the column (0.8 m steps at 2 steps/s), foreshortened by the view
    const so: SideOpts = { phase: mode === "march" ? ph : 0, expr, mode: mode === "march" ? "march" : "stand", blink, stomp: st, stride: view.fs };
    out.places.push(person(cam, who, x, y, z, mode === "fall" || mode === "sit" ? { side: false, mirror: false } : view, fo, so));
    if (mode === "march" || mode === "stand") blob(out, x, y, z);
    // whistled notes drift up from whistlers near the lens
    if (expr === "whistle" && (id === 6 || id === 1 || id === 13) && cam.pos.distanceTo(tmp.set(x, y, z)) < 16) {
      for (let n = 0; n < 4; n++) {
        const age = ((t - 21.9 + n * 0.42 + hh(i, 5)) % 1.68) / 1.68;
        const pop = Math.min(1, age * 7) * (age > 0.82 ? (1 - age) / 0.18 : 1);
        if (pop <= 0.02) continue;
        const kind = (n + i) % 2, side = 0.16 + 0.32 * age + 0.05 * Math.sin(age * 9 + n);
        out.fx.push({ key: `note${kind}`, cw: 220, ch: 260, draw: (p) => fxNote(p, kind), x: x + cam.right.x * side, y: y + 1.5 + 0.85 * age, z: z + cam.right.z * side - 0.1,
          w: 0.17 * pop, h: 0.2 * pop, rot: 0.3 * Math.sin(age * 6 + n) });
      }
    }
  }
};

const sitters = (cam: CamInfo, t: number, out: Stage, spots: [number, number, number][], exprs: (i: number) => Expr, stars: (i: number) => boolean, water: boolean) => {
  spots.forEach(([x, y, z], i) => {
    const bare = i % 3 === 1;
    const v = vOf(i + 3), who: Who = { i, o: bare ? BARE[v] : SOLDIER[v], okey: `${bare ? "b" : "s"}${v}` };
    const expr = exprs(i), bob = water ? 0.03 * Math.sin(t * 2.2 + i) : 0;
    out.places.push(person(cam, who, x, y + bob, z, { side: false, mirror: false }, { mode: "sit", expr, blink: lidAt(t, i), look: 0 }, {}));
    if (stars(i)) {
      const u = (t * 0.9 + hh(i)) % 1;
      out.fx.push({ key: `stars${q(u, 30)}`, cw: 420, ch: 210, draw: (p) => fxStars(p, q(u, 30)), x, y: y + bob + 1.3, z, w: 0.75, h: 0.375 });
    }
    if (water) {
      const u = ((t + hh(i, 7) * 2) % 2.2) / 2.2;
      out.fx.push({ key: `ring${q(u, 30)}`, cw: 600, ch: 600, draw: (p) => fxRing(p, q(u, 30)), x, y: 0.03, z, w: 2.0, h: 2.0, flat: true });
      // darker water right where the body meets the surface (only the front arc shows below the card)
      out.fx.push({ key: `blob|contact|${WATERLINE}`, cw: 128, ch: 128, draw: (p) => fxContact(p, WATERLINE), x, y: 0.034 + bob * 0.3, z, w: 0.7, h: 0.5, flat: true });
      if (bare) out.fx.push({ key: "shako", cw: 200, ch: 200, draw: shakoAlone, x: x + 0.55 + 0.3 * hh(i, 8), y: 0.12 + 0.03 * Math.sin(t * 2 + i), z: z - 0.3, w: 0.42, h: 0.42, rot: -0.5 + hh(i, 6) });
    } else {
      out.fx.push({ key: "puddle", cw: 300, ch: 150, draw: puddle, x, y: D0 + 0.02, z: z - 0.05, w: 1.5, h: 0.75, flat: true });
      blob(out, x, y, z, 1.05, 0.8);
    }
  });
};
const WATERLINE = hexOf([0.3, 0.36, 0.52], 1);
/** flotsam in the near water of the river shots (9-10), so the bottom of the frame is not empty: hats, planks, a drum.
 *  World positions 2.5-5 m in front of both river cameras (z -27 / -25.4 looking +z); half under the surface, bobbing. */
const FLOAT: { kind: "shako" | "plank" | "drum"; x: number; z: number; s: number; r: number }[] = [
  // round-4 river cameras sit at z -24.6 / -24.2: the two nearest pieces were 0.7-1.5 m from the lens (cut-off blobs)
  { kind: "shako", x: -0.25, z: -22.5, s: 0.46, r: 0.6 }, // (drum removed: cut by the frame edge it read as a blob)
  { kind: "shako", x: 0.95, z: -24.6, s: 0.42, r: 0.25 }, // (near plank removed: cut by the frame edge)
];
const flotsam = (t: number, out: Stage) =>
  FLOAT.forEach((f, i) => {
    const bob = 0.03 * Math.sin(t * 1.9 + i * 1.7), r = f.r + 0.08 * Math.sin(t * 1.3 + i);
    const [cw, ch, draw, ar] = f.kind === "shako" ? [200, 200, shakoAlone, 1] as const : f.kind === "plank" ? [320, 110, fxPlank, 110 / 320] as const : [260, 240, fxDrum, 240 / 260] as const;
    const w = f.s, h = f.s * ar;
    out.fx.push({ key: f.kind, cw, ch, draw, x: f.x, y: 0.28 * h + bob, z: f.z, w, h, rot: r });
    out.fx.push({ key: `ring${q(((t * 0.45 + i * 0.3) % 1), 30)}`, cw: 600, ch: 600, draw: (p) => fxRing(p, q(((t * 0.45 + i * 0.3) % 1), 30)), x: f.x, y: 0.03, z: f.z, w: 1.1 * f.s + 0.5, h: 1.1 * f.s + 0.5, flat: true });
  });
const shakoAlone = (p: Pen) => {
  p.poly([[42, 160], [158, 160], [166, 50], [34, 50]], "#3a3d47", 8);
  p.ell(100, 158, 60, 10, "#16171b", 7, 0, 180);
  p.ell(100, 96, 14, 12, "#c9ccd2", 6);
  p.ell(100, 36, 14, 14, "#2b7a4b", 6);
};
const puddle = (p: Pen) => { p.ell(150, 75, 140, 58, "#6f97c6", 0); p.ell(120, 62, 60, 16, "#a9c9ea", 0); };

/** the extras hold still and only cheer on cue: "pride of the whole town", "like a crowd of tourists" */
const CHEER: [number, number][] = [[47.4 - LEAD, 49.0]];
const townsfolkAt = (cam: CamInfo, t: number, out: Stage) => {
  const spots: [number, number][] = [];
  for (let i = 0; i < 26; i++) {
    const bank = i < 13 ? -1 : 1, k = i % 13, sx = k % 2 ? 1 : -1;
    spots.push([sx * (5.2 + (k >> 1) * 1.7 + hh(i) * 0.6), bank * (31.6 + hh(i, 2) * 3.2)]);
  }
  const on = CHEER.some(([a, b]) => t >= a && t < b);
  spots.forEach(([x, z], i) => {
    const kid = i % 5 === 2, o = kid ? KID : FOLK[i % 6], hop = kid && on ? Math.max(0, Math.sin(t * 7 + i)) * 0.18 : 0;
    const who: Who = { i: i + 200, o, okey: kid ? "kid" : `f${i % 6}` };
    const expr: Expr = (["smile", "grin", "laugh", "smile_closed"] as Expr[])[i % 4];
    const fo: FrontOpts = { mode: "stand", expr, wave: i % 3 === 2 || !on ? undefined : q(Math.sin(t * 9 + i * 1.3), 30), blink: lidAt(t, i + 40) };
    out.places.push(person(cam, who, x, D0 + hop, z, { side: false, mirror: false }, fo, {}, kid ? 0.72 : 1));
    blob(out, x, D0, z, kid ? 0.72 : 1, hop > 0 ? 0.6 : 1);
  });
};

/** soldiers strolling out of step across the rebuilt bridge (shot 15): own pace kept (sound), poses on ones */
const tourists = (cam: CamInfo, t: number, out: Stage) => {
  const t0 = 62.08;
  for (let i = 0; i < 24; i++) {
    const sp = 0.55 + hh(i) * 0.5, z = -4 + (i / 24) * 28 + hh(i, 2) * 1.5 - sp * (t - t0), x = (hh(i, 3) - 0.5) * 4.0;
    const bare = i % 5 === 2, v = vOf(i), who: Who = { i, o: bare ? BARE[v] : SOLDIER[v], okey: `${bare ? "b" : "s"}${v}` };
    const prop = i % 7 === 3 ? "icecream" : bare ? "shako" : null;
    const lick = prop === "icecream" && (t * 0.7 + hh(i, 4)) % 1 < 0.45;
    const expr: Expr = lick ? "lick" : (["smile", "smile_closed", "grin", "smile"] as Expr[])[i % 4];
    const phase = q(((t - t0) * sp / 1.4 + hh(i, 5)) % 1, 120); // cadence sp/1.4 Hz unchanged = 0.7 m per step
    const look = Math.round(Math.sin(t * 0.8 + i * 1.7) * 1.2);
    const fo: FrontOpts = { mode: "stroll", phase, expr, look: Math.max(-1, Math.min(1, look)), prop, blink: lidAt(t, i) };
    const view = viewOf(cam, x, z, 0, -1);
    const so: SideOpts = { mode: "march", phase, expr, stomp: 0.55, stride: 0.875 * view.fs };
    out.places.push(person(cam, who, x, D0, z, view, fo, so));
    blob(out, x, D0, z);
  }
};

// officer hammering the new rule onto a sign at the bridge end (shot 14)
export const HITS = [59.79, 60.33, 61.69];
export const SIGN_AT: V3 = [2.25, D0, -30.9];
/** 0 = hammer up, 1 = struck. Reference action timing: 4 f wind-up, held ~7 f at the top, a 1-frame strike on the word */
const hammerK = (t: number) => {
  let k = 1;
  for (const th of HITS) {
    const n = (t - th) * FPS; // frames to contact
    if (n >= -11 && n < -7) k = Math.min(k, 1 - smooth((n + 11) / 4));
    else if (n >= -7 && n < 0) k = 0;
  }
  return k;
};
const officer = (cam: CamInfo, t: number, out: Stage) => {
  const fo: FrontOpts = { mode: "stand", expr: "stern", prop: ["hammer", q(hammerK(t), 30)], blink: lidAt(t, 99), facing: 1 };
  out.places.push(person(cam, { i: 99, o: OFFICER, okey: "off" }, 3.35, D0, -31.55, { side: false, mirror: false }, fo, {}));
  blob(out, 3.35, D0, -31.55, 1.1);
  for (const th of HITS) if (t >= th && t < th + 5 / FPS) {
    const u = (t - th) / (5 / FPS);
    out.fx.push({ key: `burst${q(u, 30)}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, q(u, 30)), x: 2.95, y: D0 + 1.55, z: -31.0, w: 0.9, h: 0.9 });
  }
};

// swing in the park (shot 12): pushes land at the back end of every swing, the arc grows
export const SWING_T = 1.55, PUSH0 = 48.79;
const pushes = [0, 1, 2, 3].map((k) => PUSH0 + k * SWING_T);
export const swingAmp = (t: number) => 6 + pushes.reduce((a, tp) => a + 11 * smooth((t - tp) / 0.3), 0);
export const swingAngle = (t: number) => -((swingAmp(t) * Math.PI) / 180) * Math.cos((2 * Math.PI * (t - PUSH0)) / SWING_T);
/** the swing kid's back (seat + ~.12 m, ~8 cm behind the rope) in world space when the swing is at angle th */
const kidBack = (th: number): [number, number] => {
  const lx = -0.083, ly = -2.174; // local to the swing card (pivot at the origin), card yawed by PI
  return [PARK[0] - (lx * Math.cos(th) - ly * Math.sin(th)), PARK[1] + 2.88 + lx * Math.sin(th) + ly * Math.cos(th)];
};
/** where the parent stands for push k: hands reach the kid's back at the back of the arc with the arms ~ straight */
const pushSpot = (k: number) => {
  const A = (swingAmp(pushes[k]) * Math.PI) / 180, [bx, by] = kidBack(-A);
  const cy = 975 - (by - D0) / SU, dy = cy - 515, dx = Math.sqrt(Math.max(120 * 120, 222 * 222 - dy * dy));
  return { px: bx + (53 + dx) * SU, hand: [300 + 53 + dx, cy] as [number, number] };
};
const park = (cam: CamInfo, t: number, out: Stage) => {
  const th = swingAngle(t), vel = Math.sin((2 * Math.PI * (t - PUSH0)) / SWING_T);
  const A = (swingAmp(t) * Math.PI) / 180, kick = q(0.35 + 0.55 * vel, 40);
  const expr: Expr = A < 0.35 ? "smile" : A < 0.6 ? "grin" : "laugh";
  const light = light2D(cam, true), lid = lidAt(t, 78);
  out.places.push({ key: `swing|${kick}|${expr}|${q(light)}|${lid}`, geo: "swing", x: PARK[0], y: PARK[1] + 2.88, z: PARK[2], yaw: Math.PI, roll: th,
    draw: (p) => swingKid(p, KID, kick, expr, light, lid), size: [490, 1610, 0.7] });
  const push = Math.max(0, ...pushes.map((tp) => 1 - Math.abs(t - tp + 0.05) / 0.32));
  // stand at this push's spot; step back to the next spot between pushes (the arc grows after every push)
  let k = 0;
  while (k < pushes.length - 1 && t > pushes[k] + 0.35) k++;
  const cur = pushSpot(k), prev = pushSpot(Math.max(0, k - 1));
  const step = k > 0 ? smooth((t - (pushes[k - 1] + 0.35)) / (SWING_T - 0.7)) : 1;
  const px = prev.px + (cur.px - prev.px) * step, pz = PARK[2] + 0.1;
  const so: SideOpts = { mode: "push", pose: q(push, 40), expr: push > 0.3 ? "grin" : "smile", blink: lidAt(t, 77), hand: cur.hand };
  out.places.push({ ...person(cam, { i: 77, o: PARENT, okey: "parent" }, px, D0, pz, { side: true, mirror: true }, {}, so), mirror: false, yaw: Math.PI });
  blob(out, px, D0, pz);
};

/** everything with a face in shot `id` at time t */
export const stageOld = (id: number, t: number, b: BridgeState, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  if (s.crowd === "march" || s.crowd === "fall") column(id, t, b, cam, out);
  if (s.towns) townsfolkAt(cam, t, out);
  if (s.crowd === "water") {
    const spots: [number, number, number][] = [];
    for (let i = 0; i < 40; i++) spots.push([FILES[i & 3] * 1.12 + (hh(i, 11) - 0.5) * 0.6, -0.6, -21.6 + (i >> 2) * 1.6 + (hh(i, 12) - 0.5) * 0.7]);
    const happy: Expr[] = ["relief", "relief_open", "smile", "relief"], hurt: Expr[] = ["pained", "dazed", "pained", "dazed"];
    sitters(cam, t, out, spots, (i) => (id === 9 ? happy : hurt)[i % 4], (i) => id === 10 && i % 4 === 1, true);
    flotsam(t, out);
  }
  if (s.crowd === "bank") {
    const spots: [number, number, number][] = [[-7.2, D0, -33.6], [-6.1, D0, -32.1], [-5.0, D0, -34.3], [-4.3, D0, -31.6], [-3.4, D0, -33.2],
      [-2.4, D0, -31.9], [-6.8, D0, -35.4], [-4.1, D0, -35.6], [-1.9, D0, -34.6]];
    const ex: Expr[] = ["dazed", "relief", "smile_closed", "pained"];
    sitters(cam, t, out, spots, (i) => ex[i % 4], (i) => i % 4 === 0, false);
    officer(cam, t, out);
  }
  if (s.crowd === "tourists") tourists(cam, t, out);
  if (id === 12) park(cam, t, out);
  return out;
};

// ---------------- one-off effects ----------------
export const snapFx = (tau: number, at: V3, out: Stage) => {
  if (tau >= SNAP && tau < SNAP + 0.45) {
    const u = (tau - SNAP) / 0.45;
    out.fx.push({ key: `bigburst${q(u, 30)}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, q(u, 30)), x: at[0], y: at[1] + 0.12, z: at[2] - 0.15, w: 1.5, h: 1.5 });
  }
};
export const splashFx = (tau: number, out: Stage) => {
  const u = (tau - DROP1) / 1.1;
  if (u < 0 || u >= 1) return;
  for (const [x, z, s] of [[-2.9, -24, 1], [2.9, -21, 0.9], [-2.9, -15, 0.85], [2.9, -9, 0.8], [0, -27.5, 1.2], [-2.9, -5, 0.6]] as const)
    out.fx.push({ key: `splash${q(u, 30)}`, cw: 800, ch: 800, draw: (p) => fxSplash(p, q(u, 30)), x, y: 2.6 * s, z, w: 7 * s, h: 7 * s }); // base of the drawing on the water line
};
export const creakFx = (t: number, pts: V3[], out: Stage, size = 0.8) =>
  pts.forEach(([x, y, z], i) => {
    const u = q((t * 1.3 + i * 0.37) % 1, 30);
    out.fx.push({ key: `creak${u}`, cw: 300, ch: 300, draw: (p) => fxCreak(p, u), x, y, z, w: size, h: size, rot: i * 0.6 - 0.6 });
  });
export { FPS };

// ================= "The Smell That Saved London" cast =================
const MPS = [0, 1, 2, 3, 4].map((v) => MP(v)), WORKERS = [0, 1, 2].map((v) => WORKER(v));
type Who2 = { o: Outfit; k: string };
const folk = (i: number): Who2 => ({ o: FOLK[i % 6], k: `f${i % 6}` });
const mp = (i: number): Who2 => ({ o: MPS[i % 5], k: `mp${i % 5}` });
/** a standing / walking person; dir = walking direction (front view toward the lens unless side is forced) */
const put = (out: Stage, cam: CamInfo, t: number, i: number, w: Who2, x: number, y: number, z: number, fo: FrontOpts,
  o: { side?: boolean; mirror?: boolean; so?: SideOpts; scale?: number; blob?: boolean } = {}) => {
  const view = o.side !== undefined ? { side: o.side, mirror: !!o.mirror } : { side: false, mirror: false };
  const blink = lidAt(t, i);
  out.places.push(person(cam, { i, o: w.o, okey: w.k }, x, y, z, view, { blink, ...fo }, { blink, ...(o.so ?? {}) }, o.scale ?? 1));
  if (o.blob !== false) blob(out, x, y, z, o.scale ?? 1);
};
/** rising stink waves over an area: k = how many survive (the river clearing fades them out) */
const stinkField = (out: Stage, t: number, k: number, x0: number, x1: number, z0: number, z1: number, y: number, n: number, seed: number, size = 1) => {
  for (let i = 0; i < n; i++) {
    if (hh(i, seed + 3) > k) continue;
    const u = (t * 0.5 + hh(i, seed)) % 1, pop = Math.min(1, u * 5) * (u > 0.8 ? (1 - u) / 0.2 : 1);
    if (pop < 0.05) continue;
    const x = x0 + (x1 - x0) * hh(i, seed + 1), z = z0 + (z1 - z0) * hh(i, seed + 2), sz = size * (0.8 + 0.4 * hh(i, seed + 4));
    out.fx.push({ key: `stink${q(u, 24)}`, cw: 300, ch: 420, draw: (p) => fxStink(p, q(u, 24)), x, y: y + 1.6 * u * sz, z, w: 1.1 * sz * pop, h: 1.55 * sz * pop });
  }
};
const clouds = (out: Stage, t: number, pts: [number, number, number, number][], drift: [number, number, number]) =>
  pts.forEach(([x, y, z, s], i) => out.fx.push({ key: `scloud${i % 3}`, cw: 600, ch: 300, draw: (p) => fxStinkCloud(p, i % 3), soft: true,
    x: x + drift[0] * t, y: y + drift[1] * t, z: z + drift[2] * t, w: 2 * s, h: s }));
const flows = (out: Stage, t: number, on: number) => {
  if (on <= 0) return;
  OUTLETS.forEach(([x, y, z], i) => {
    const u = q((t * 1.4 + i * 0.3) % 1, 24);
    out.fx.push({ key: `flow${u}`, cw: 200, ch: 600, draw: (p) => fxFlow(p, u), x, y: y - 1.0, z: z + 0.55, w: 1.4 * on, h: 2.85 });
    out.fx.push({ key: `blob|slick|#a79870`, cw: 128, ch: 128, draw: (p) => fxContact(p, "#a79870"), x, y: 0.04, z: z + 2.6, w: 5.5, h: 4.2, flat: true });
  });
};
const bubbles = (out: Stage, t: number, x0: number, x1: number, z0: number, z1: number, n: number) => {
  for (let i = 0; i < n; i++) {
    const u = (t * 0.8 + hh(i, 41)) % 1, x = x0 + (x1 - x0) * hh(i, 42), z = z0 + (z1 - z0) * hh(i, 43);
    out.fx.push({ key: `bubble${q(u, 20)}`, cw: 200, ch: 200, draw: (p) => fxBubble(p, q(u, 20)), x, y: 0.18, z, w: 0.7, h: 0.7 });
    out.fx.push({ key: `ring${q(u, 30)}`, cw: 600, ch: 600, draw: (p) => fxRing(p, q(u, 30)), x, y: 0.03, z, w: 1.6, h: 1.6, flat: true });
  }
};
const walkPhase = (t: number, sp: number, i: number) => q(((t * sp) / 1.4 + hh(i, 5)) % 1, 120);
const hanky = (i: number): Prop => (["hanky", "hanky", "sleeve", "posy"] as Prop[])[i % 4];

export const stageStink = (id: number, t: number, _b: BridgeState, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1] as (typeof SHOTS)[number] & { stink: (t: number) => number; flow?: number };
  LNAME = s.light;
  findSun(cam, SUN);
  const sk = s.stink(t);
  flows(out, t, s.flow ?? (sk > 0.5 ? 1 : 0));
  const river = (n: number, size = 1.2) => stinkField(out, t, sk, -60, 40, -26, 26, 0.2, n, 7, size);
  switch (s.crowd) {
    case "hook": case "bridge": {
      river(id === 1 ? 70 : 30, 1.4);
      for (let i = 0; i < 12; i++) {
        const back = id === 5 && i === 0 && t > 16.7 - LEAD;
        const sp = 0.5 + hh(i) * 0.3, x = (hh(i, 3) - 0.5) * 3.4;
        const tt = id === 1 ? t + 9 : t;
        let z = -6 + i * 2.2 + hh(i, 2) * 1.2 - sp * (tt - 14.0);
        if (back) z = -6 - sp * (16.7 - 14.0) + 0.55 * (t - 16.7);
        const ph = walkPhase(tt, back ? 0.55 : sp, i);
        const expr = (["gag", "sniff", "gag", "worried"] as const)[i % 4];
        if (back) put(out, cam, t, 300 + i, folk(i), x, D0, z, {}, { side: true, mirror: false, so: { mode: "march", phase: ph, expr: "gag", stomp: 0.5, stride: 0.7 } });
        else put(out, cam, t, 300 + i, folk(i), x, D0, z, { mode: "stroll", phase: ph, expr, prop: hanky(i), facing: 0 });
      }
      break;
    }
    case "outlet": river(60, 2.4); break;
    case "hot": river(40, 1.3); bubbles(out, t, -40, -12, -8, 8, 14); break;
    case "street": {
      clouds(out, t - 11.7, [[0, D0 + 2.2, -44, 3.2], [-2.6, D0 + 1.4, -47, 2.6], [2.4, D0 + 3.0, -49, 3.0], [0.8, D0 + 0.9, -52, 2.4]], [0, 0, -4.2]);
      stinkField(out, t, 1, -4, 4, -58, -42, D0, 14, 19, 0.9);
      const spots: [number, number][] = [[-2.2, -63], [0.6, -61.8], [2.4, -64.6], [-0.8, -66.5], [3.4, -68]];
      spots.forEach(([x, z], i) => {
        const hit = t > 12.6 + i * 0.12 - LEAD;
        put(out, cam, t, 320 + i, folk(i + 1), x, D0, z, { mode: "stand", expr: hit ? (i % 2 ? "gag" : "shock") : "neutral", prop: hit ? hanky(i + 1) : null, tilt: hit ? -5 : 0 });
      });
      break;
    }
    case "parl": case "curtains": case "balcony": case "run": case "nets": case "posy": {
      stinkField(out, t, sk, -70, -16, -31, -26, 0.2, 26, 13, 1.3);
      if (s.crowd === "parl" || s.crowd === "posy") {
        const panic = id === 10 && t > 39.94 - LEAD, vote = id === 10 && t > 41.64 - LEAD;
        [-41.8, -40.6, -39.4, -38.2].forEach((x, i) => {
          const fo: FrontOpts = vote ? { mode: "stand", expr: i % 2 ? "grin" : "relief_open", prop: "paper" }
            : panic ? { mode: "stand", expr: i % 2 ? "shock" : "nervous", tilt: i % 2 ? -4 : 4 }
            : { mode: "stand", expr: (["sniff", "gag", "stern", "gag"] as const)[i], prop: (["paper", "hanky", "paper", "sleeve"] as Prop[])[i] };
          put(out, cam, t, 340 + i, mp(i), x, D0, TABLE[2] - 0.9, fo);
        });
      }
      if (s.crowd === "posy") {
        stinkField(out, t, 1, 8, 20, -30, -26, 0.4, 10, 31, 1.1);
        put(out, cam, t, 360, { o: FOLK[0], k: "f0" }, POSY[0], D0, POSY[2], { mode: "stand", expr: "sniff", prop: "posy", facing: -1 });
      }
      if (s.crowd === "curtains") {
        [-49.2, -44.6].forEach((x, i) => put(out, cam, t, 370 + i, { o: WORKERS[i], k: `w${i}` }, x, BALC_Y, -37.45, { mode: "stand", expr: i ? "gag" : "worried", prop: "bucket" }, { blob: false }));
        for (let i = 0; i < 18; i++) {
          const u = (t * 1.1 + hh(i, 51)) % 1, x = -74 + (Math.floor(hh(i, 52) * 9)) * 6 + (i % 2 ? 4.4 : 1.6);
          out.fx.push({ key: "drip", cw: 120, ch: 200, draw: fxDrip, x, y: D0 + 5.0 - 4.6 * u * u, z: -37.75, w: 0.13, h: 0.22 });
        }
      }
      if (s.crowd === "balcony") {
        stinkField(out, t, 1, -38, -28, -36, -31, D0 + 0.5, 14, 23, 1.4);
        [-36.4, -35.0, -33.6, -32.2, -30.8].forEach((x, i) => put(out, cam, t, 380 + i, mp(i + 1), x, BALC_Y, -37.45,
          { mode: "stand", expr: t > 33.36 - LEAD ? (i % 2 ? "gag" : "pained") : (["gag", "sniff", "worried", "gag", "sniff"] as const)[i], prop: (["hanky", "sleeve", "posy", "hanky", null] as Prop[])[i] }, { blob: false }));
      }
      if (s.crowd === "run") {
        for (let i = 0; i < 6; i++) {
          const t0 = 26.3 + i * 0.32, u = t - t0;
          if (u < 0) continue;
          const z = Math.min(-33.7 - (i % 3) * 0.7, DOOR[2] - 0.3 + 2.4 * u), x = DOOR[0] + (hh(i, 61) - 0.5) * 2.4 + (i % 2 ? 0.5 : -0.5) * Math.min(1, u);
          const ph = q(((t * 2.6) / 1.4 + hh(i, 5)) % 1, 120);
          put(out, cam, t, 390 + i, mp(i), x, D0, z, { mode: "stroll", phase: ph, lift: 90, expr: "gag", prop: "sleeve", tilt: 6 });
        }
      }
      if (s.crowd === "nets") {
        const cx = -38 - 2.6 * (t - 55.36);
        clouds(out, 0, [[cx - 3.0, D0 + 2.4, -32.0, 2.4]], [0, 0, 0]);
        [0, 1, 2].forEach((i) => {
          const x = cx + 0.8 + i * 1.5 + hh(i, 71) * 0.4, ph = q(((t * 2.4) / 1.4 + hh(i, 5)) % 1, 120);
          put(out, cam, t, 400 + i, mp(i + 2), x, D0, -32.2 + i * 0.45, {}, { side: true, mirror: true, so: { mode: "march", phase: ph, expr: "stern", stomp: 0.8, stride: 1 } });
          out.fx.push({ key: "netpole", cw: 300, ch: 420, draw: netCard, x: x - 0.6, y: D0 + 2.4, z: -32.2 + i * 0.45 + 0.05, w: 1.0, h: 1.4, rot: 0.4 });
        });
      }
      break;
    }
    case "dig": {
      const spots: [number, number, number][] = [[24.2, -30.9, 0], [28.6, -31.0, 1], [33.4, -30.8, 2], [36.8, -35.6, 0], [22.4, -35.4, 1]];
      spots.forEach(([x, z, v], i) => {
        const k = q(0.5 + 0.5 * Math.sin(t * 4.2 + i * 1.7), 12);
        put(out, cam, t, 410 + i, { o: WORKERS[v], k: `w${v}` }, x, D0, z, { mode: "stand", expr: i % 2 ? "stern" : "neutral", prop: ["shovel", k], tilt: 6 * (k - 0.5) });
      });
      break;
    }
    case "sniff": {
      stinkField(out, t, 1, 8, 20, -30, -26, 0.4, 12, 31, 1.1);
      const ok = t > 50.5 - LEAD;
      put(out, cam, t, 360, { o: FOLK[0], k: "f0" }, POSY[0], D0, POSY[2], { mode: "stand", expr: ok ? "smile_closed" : "sniff", wave: ok ? 0.2 : undefined, facing: -1 });
      break;
    }
    case "pump": {
      const off = t > 54.8 - LEAD;
      put(out, cam, t, 420, { o: DOCTOR, k: "doc" }, PUMP[0] - 0.85, D0, PUMP[2] + 0.4, { mode: "stand", expr: off ? "stern" : "neutral", prop: off ? ["handle", q(clamp01((t - 54.8) / 0.25), 10)] : null, facing: 1 });
      [[3.7, -66.2], [4.0, -67.6], [3.5, -69.0], [4.2, -70.4], [3.8, -71.8]].forEach(([x, z], i) =>
        put(out, cam, t, 430 + i, folk(i + 2), x, D0, z, { mode: "stand", expr: off ? (i % 2 ? "shock" : "worried") : "neutral", prop: "bucket" }));
      if (t > 54.86 && t < 54.86 + 5 / FPS) {
        const u = (t - 54.86) / (5 / FPS);
        out.fx.push({ key: `burst${q(u, 30)}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, q(u, 30)), x: PUMP[0] + 0.3, y: D0 + 1.9, z: PUMP[2] + 0.3, w: 0.9, h: 0.9 });
      }
      break;
    }
    case "clear": river(50, 1.4); break;
    case "end": {
      for (let i = 0; i < 14; i++) {
        const sp = 0.5 + hh(i) * 0.4, z = -4 + (i / 14) * 26 + hh(i, 2) * 1.5 - sp * (t - 61), x = (hh(i, 3) - 0.5) * 4.0;
        const kid = i % 6 === 4, w: Who2 = kid ? { o: KID, k: "kid" } : folk(i);
        const prop: Prop = kid || i % 7 === 3 ? "icecream" : null, lick = prop === "icecream" && (t * 0.7 + hh(i, 4)) % 1 < 0.45;
        const expr = lick ? "lick" : (["smile", "smile_closed", "grin", "smile"] as const)[i % 4];
        put(out, cam, t, 450 + i, w, x, D0, z, { mode: "stroll", phase: walkPhase(t, sp, i), expr, prop, look: Math.max(-1, Math.min(1, Math.round(Math.sin(t * 0.8 + i * 1.7) * 1.2))) }, { scale: kid ? 0.72 : 1 });
      }
      break;
    }
  }
  if (s.towns) townsfolkAt(cam, t, out);
  return out;
};
const netCard = (p: Pen) => {
  p.band([[60, 400], [190, 120]], "#9a6a3c", 12, 4, "round");
  p.ell(215, 80, 70, 60, "rgba(240,240,235,0.55)", 7, 0, 360, -20);
  for (let i = -2; i <= 2; i++) p.stroke([[215 + i * 22, 30], [215 + i * 22, 130]], 2, "#9a9a9a");
};

// ================= "Britain Taxed Sunlight" cast =================
const TAX: Who2 = { o: TAXMAN, k: "tax" };
const wk = (v: number): Who2 => ({ o: WORKERS[v % 3], k: `w${v % 3}` });
const hammerAt = (t: number, hits: number[]) => {
  let k = 1;
  for (const th of hits) { const n = (t - th) * FPS; if (n >= -11 && n < -7) k = Math.min(k, 1 - smooth((n + 11) / 4)); else if (n >= -7 && n < 0) k = 0; }
  return k;
};
const pop = (t: number, t0: number) => clamp01((t - t0) / 0.12) * (t - t0 > 1.4 ? clamp01(1 - (t - t0 - 1.4) / 0.3) : 1);
const ticks = (out: Stage, t: number, list: { p: V3; t0: number }[]) => list.forEach(({ p, t0 }) => {
  const k = pop(t, t0); if (k <= 0) return;
  out.fx.push({ key: "tick", cw: 200, ch: 200, draw: fxTick, x: p[0], y: p[1], z: p[2] + 0.25, w: 0.7 * k, h: 0.7 * k });
});
const openWins = (id: number, t: number, h: number) => {
  const out: V3[] = [];
  const floors = Math.max(1, Math.floor(HEROES[h].h / 2.8));
  for (let fl = 0; fl < floors; fl++) for (let i = 0; i < 4; i++) if (!(fl === 0 && i === 2) && brickK(id, t, h, fl, i) < 0.5 && !((HEROES[h] as { fresh?: boolean }).fresh && !((fl === 1 && i === 1) || (fl === 2 && i === 2)))) out.push(winPos(h, fl, i));
  return out;
};
const familyRoom = (out: Stage, cam: CamInfo, t: number) => {
  const [rx, ry, rz] = ROOM;
  put(out, cam, t, 500, folk(1), rx - 1.9, ry, rz - 1.95, { mode: "stand", expr: "pained", prop: "sleeve" }, { blob: false });
  put(out, cam, t, 501, folk(0), rx - 0.4, ry, rz - 2.1, { mode: "stand", expr: "nervous" }, { blob: false });
  put(out, cam, t, 502, { o: KID, k: "kid" }, rx + 0.5, ry, rz - 1.0, { mode: "stand", expr: "gag", prop: "hanky" }, { scale: 0.72, blob: false });
  const u = q(t % 1, 12);
  out.fx.push({ key: `candle${u}`, cw: 120, ch: 300, draw: (p) => fxCandle(p, u), x: rx - 0.8, y: ry + 0.98, z: rz - 1.35, w: 0.09, h: 0.24 });
  out.fx.push({ key: "glow", cw: 256, ch: 256, draw: fxGlow, soft: true, x: rx - 0.8, y: ry + 1.05, z: rz - 1.3, w: 1.6, h: 1.6 });
  stinkField(out, t, 1, rx - 2.4, rx + 0.8, rz - 2.4, rz - 0.6, ry + 1.9, 6, 61, 0.45);
};
export const stageWin = (id: number, t: number, _b: BridgeState, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  switch (s.crowd as string) {
    case "hook": {
      const [wx, wy] = winPos(0, 1, 1), k = clamp01((t - 0.5) / 2.6);
      put(out, cam, t, 600, wk(0), wx + 0.55, D0 + 2.05, FRONT_Z + 0.75, { mode: "stand", expr: "stern", prop: ["shovel", q(0.5 + 0.5 * Math.sin(t * 6), 8)] }, { blob: false });
      put(out, cam, t, 601, folk(2), wx - 1.6, D0, FRONT_Z + 1.8, { mode: "stand", expr: k > 0.6 ? "smile" : "worried", facing: 1 });
      if (k > 0 && k < 1) for (let n = 0; n < 2; n++) { const u = (t * 2 + n * 0.5) % 1; out.fx.push({ key: "bit", cw: 120, ch: 80, draw: fxBrickBit, x: wx + 0.2 - 0.3 * u, y: wy - 0.7 + 1.45 * k - 0.6 * u * u, z: FRONT_Z + 0.4, w: 0.12, h: 0.08, rot: u * 3 }); }
      break;
    }
    case "aerial": {
      for (let i = 0; i < 8; i++) { const x = -60 + i * 6 + 2.5 * Math.sin(t * 0.4 + i) , z = -32.5 - (i % 3) * 0.9; put(out, cam, t, 610 + i, folk(i), x, D0, z, { mode: "stroll", phase: walkPhase(t, 0.6, i), expr: "smile" }); }
      break;
    }
    case "coins": {
      ([[2, -45.4, 6, 9.4], [3, -51.2, 1, 10.5]] as const).forEach(([h, x, n, t0]) => {
        const k = clamp01((t - t0) / 0.3);
        if (k > 0) out.fx.push({ key: `coins${n}`, cw: 300, ch: 300, draw: (p) => fxCoins(p, n), x, y: D0 + 0.55 * (n > 3 ? 1.6 : 1), z: FRONT_Z + 2.2, w: (n > 3 ? 1.7 : 1.0) * k, h: (n > 3 ? 1.7 : 1.0) * k });
      });
      put(out, cam, t, 620, TAX, -48.2, D0, -33.0, { mode: "stand", expr: "grin", prop: "paper" });
      break;
    }
    case "count": {
      const x = -20.5 - 1.6 * (t - 11.8), ph = walkPhase(t, 1.3, 7);
      put(out, cam, t, 630, TAX, x, D0, -34.0, {}, { side: true, mirror: -cam.right.x < 0, so: { mode: "march", phase: ph, expr: "stern", stomp: 0.4, stride: 0.7 } });
      const list: { p: V3; t0: number }[] = [];
      for (let fl = 0; fl < 3; fl++) for (let i = 0; i < 4; i++) { if (fl === 0 && i === 2) continue; const p = winPos(0, fl, i); list.push({ p, t0: 12.2 + list.length * 0.2 }); }
      ticks(out, t, list);
      break;
    }
    case "brick": {
      if (t < 17.5) {
        [[0, 0], [0, 1]].forEach(([fl, i], n) => { const [wx] = winPos(0, fl, i); put(out, cam, t, 640 + n, wk(n + 1), wx + 0.1, D0, FRONT_Z + 0.85, { mode: "stand", expr: n ? "neutral" : "stern", prop: "bucket", facing: n ? -1 : 1 }); });
        put(out, cam, t, 645, folk(4), -20.8, D0, -34.6, { mode: "stand", expr: "grin", facing: -1 });
      } else {
        put(out, cam, t, 646, folk(2), doorX(1) + 0.9, D0, FRONT_Z + 1.4, { mode: "stand", expr: "grin" });
      }
      break;
    }
    case "fresh": {
      put(out, cam, t, 650, wk(0), -55.2, D0, -34.4, { mode: "stand", expr: "stern", prop: "bucket" });
      put(out, cam, t, 651, wk(2), -51.8, D0, -34.9, { mode: "stand", expr: "neutral", prop: ["shovel", q(0.5 + 0.5 * Math.sin(t * 4), 8)] });
      break;
    }
    case "room": familyRoom(out, cam, t); break;
    case "bill": {
      put(out, cam, t, 660, folk(2), doorX(1), D0, FRONT_Z + 1.2, { mode: "stand", expr: "relief_open", prop: "paper" });
      familyRoom(out, cam, t);
      break;
    }
    case "lie": {
      put(out, cam, t, 670, TAX, -40.5, D0, -34.3, { mode: "stand", expr: "stern", prop: "paper", facing: -1 });
      put(out, cam, t, 671, folk(4), doorX(2), D0, FRONT_Z + 0.9, { mode: "stand", expr: t > 31.42 - LEAD ? "nervous" : "smile", facing: 1 });
      break;
    }
    case "check": {
      put(out, cam, t, 680, TAX, -41.3, D0, -33.5, { mode: "stand", expr: t > 35.0 ? "grin" : "stern", wave: t > 35.0 ? q(0.6 + 0.3 * Math.sin(t * 5), 10) : undefined, prop: t > 35.0 ? null : "paper" });
      ticks(out, t, openWins(id, t, 2).map((p, n) => ({ p, t0: 35.4 + n * 0.22 })));
      put(out, cam, t, 681, wk(1), -46.7, D0, -35.3, { mode: "stand", expr: "grin", prop: "bucket" });
      break;
    }
    case "doctor": {
      put(out, cam, t, 690, { o: DOCTOR, k: "doc" }, -30.6, D0, -33.2, { mode: "stand", expr: "stern", wave: q(0.4 + 0.2 * Math.sin(t * 3), 10), facing: -1 });
      put(out, cam, t, 691, folk(3), doorX(1) - 0.2, D0, FRONT_Z + 0.9, { mode: "stand", expr: "pained", prop: "sleeve" });
      put(out, cam, t, 692, { o: KID, k: "kid" }, doorX(1) - 1.4, D0, FRONT_Z + 1.2, { mode: "stand", expr: "dazed" }, { scale: 0.72 });
      stinkField(out, t, 1, doorX(1) - 1.8, doorX(1) + 0.6, FRONT_Z + 0.3, FRONT_Z + 1.0, D0 + 1.8, 5, 71, 0.5);
      break;
    }
    case "cheer": {
      const on = t > 47.4 - LEAD;
      for (let i = 0; i < 12; i++) {
        const x = -30.6 - (i % 6) * 0.72 - hh(i, 81) * 0.25 - (i >= 6 ? 0.36 : 0), z = -32.3 - Math.floor(i / 6) * 1.1, hop = on ? Math.max(0, Math.sin(t * 8 + i)) * 0.18 : 0;
        const kid = i % 5 === 2, w: Who2 = kid ? { o: KID, k: "kid" } : i % 4 === 1 ? wk(i) : folk(i);
        put(out, cam, t, 700 + i, w, x, D0 + hop, z, { mode: "stand", expr: on ? (i % 2 ? "laugh" : "grin") : (i % 3 ? "smile" : "neutral"), wave: on && i % 3 !== 1 ? q(Math.sin(t * 9 + i * 1.3), 20) : undefined, prop: on && i % 3 === 1 ? "paper" : null }, { scale: kid ? 0.72 : 1 });
      }
      if (t > 47.5 && t < 47.5 + 6 / FPS) { const u = (t - 47.5) / (6 / FPS); out.fx.push({ key: `burst${q(u, 30)}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, q(u, 30)), x: -33, y: D0 + 3.4, z: -33.8, w: 2.2, h: 2.2 }); }
      break;
    }
    case "knock": {
      const [wx, wy] = winPos(0, 0, 0);
      put(out, cam, t, 720, wk(2), wx + 0.75, D0, FRONT_Z + 0.9, { mode: "stand", expr: "stern", prop: ["hammer", q(hammerAt(t, [49.3, KNOCK_T]), 30)], facing: -1 });
      if (t >= KNOCK_T && t < KNOCK_T + 1.0) {
        const a = t - KNOCK_T;
        for (let n = 0; n < 7; n++) { const vx = (hh(n, 91) - 0.5) * 3, vy = 1.5 + hh(n, 92) * 2.5; const y = wy - 0.1 + vy * a - 4.9 * a * a; if (y < D0) continue;
          out.fx.push({ key: "bit", cw: 120, ch: 80, draw: fxBrickBit, x: wx + vx * a, y, z: FRONT_Z + 0.3 + 1.5 * a, w: 0.16, h: 0.11, rot: a * 9 + n }); }
        const u = clamp01(a / 0.8);
        out.fx.push({ key: `puff${q(u, 20)}`, cw: 300, ch: 300, draw: (p) => fxPuff(p, q(u, 20)), soft: true, x: wx, y: wy, z: FRONT_Z + 0.3, w: 1.6, h: 1.6 });
      }
      put(out, cam, t, 721, folk(5), doorX(4) - 1.2, D0, FRONT_Z + 1.1, { mode: "stand", expr: "smile_closed", facing: 1 });
      break;
    }
    case "today": {
      for (let i = 0; i < 9; i++) {
        const sp = 0.45 + hh(i) * 0.35, x = -24 - i * 1.6 + sp * (t - 52.0) * -1, z = -32.6 - (i % 3) * 0.7;
        const kid = i % 4 === 2, w: Who2 = kid ? { o: KID, k: "kid" } : folk(i + 1);
        const prop: Prop = kid || i % 5 === 3 ? "icecream" : null, lick = prop === "icecream" && (t * 0.7 + hh(i, 4)) % 1 < 0.45;
        const point = i === 1;
        put(out, cam, t, 730 + i, w, x, D0, z, point ? { mode: "stand", expr: "grin", wave: 0.7 } : { mode: "stroll", phase: walkPhase(t, sp, i), expr: lick ? "lick" : (["smile", "smile_closed", "grin"] as const)[i % 3], prop }, { scale: kid ? 0.72 : 1 });
      }
      break;
    }
  }
  return out;
};


// ================= "Why Hanoi Had Rats With No Tails" cast =================
const FR: Who2 = { o: FRENCH, k: "fr" }, INS: Who2 = { o: INSPECTOR, k: "ins" }, FIRE: Who2 = { o: FIREMAN, k: "fire" }, ECON: Who2 = { o: ECONOMIST, k: "econ" };
const HUN: Who2[] = [0, 1, 2, 3].map((v) => ({ o: HUNTER(v), k: `hu${v}` }));
const LOC: Who2[] = [0, 1, 2, 3, 4, 5].map((v) => ({ o: LOCAL(v), k: `lo${v}` }));
/** one rat card; dir = running direction in world xz (the drawing faces screen-right, mirrored when it runs left) */
const rat = (out: Stage, cam: CamInfo, x: number, y: number, z: number, o: RatOpts, s = 0.4, dir: [number, number] = [1, 0], shadow = true, roll = 0) => {
  const d = cam.pos.distanceTo(tmp.set(x, y + 0.25 * s, z)) / s;
  const [w, h, k] = tier(d * 1.6);
  const side = o.pose === "run" || o.pose === "dead";
  const mirror = side && dir[0] * cam.right.x + dir[1] * cam.right.z < 0;
  out.places.push({ key: `rat|${fkey(o)}`, draw: (p) => drawRat(p, o), x, y, z, scale: s, mirror, roll, size: [w, h, k] });
  if (shadow) blob(out, x, y, z, s * 0.75, 0.8);
};
const runPh = (t: number, i: number, hz = 4) => q(((t * hz + hh(i, 21)) % 1 + 1) % 1, 6);
/** a stream of running rats along a strip: from (x0, z0..z1) heading dx, looping inside [xa, xb] */
const ratStream = (out: Stage, cam: CamInfo, t: number, n: number, xa: number, xb: number, z0: number, z1: number, dx: number, seed: number, o: Partial<RatOpts> = {}, s = 0.38, y = D0) => {
  const L = xb - xa;
  for (let i = 0; i < n; i++) {
    const v = 2.0 + 1.4 * hh(i, seed), u = (((t * v + hh(i, seed + 1) * L) % L) + L) % L;
    const x = dx > 0 ? xa + u : xb - u, z = z0 + (z1 - z0) * hh(i, seed + 2);
    rat(out, cam, x, y, z, { pose: "run", tail: true, ph: runPh(t, i + seed), ...o }, s * (0.85 + 0.3 * hh(i, seed + 3)), [dx, 0]);
  }
};
/** a card at a person's raised right hand (FrontOpts prop in RAISED); returns the world point */
const handPt = (cam: CamInfo, x: number, y: number, z: number, hi = 0.95, scale = 1): V3 =>
  [x + cam.right.x * 0.35 * scale, y + (0.62 + 0.9 * hi) * scale, z + cam.right.z * 0.35 * scale];
const sparkle = (out: Stage, t: number, p: V3, t0: number, size = 0.6) => {
  const a = t - t0; if (a < 0 || a > 0.5) return;
  const u = q(a / 0.5, 15);
  out.fx.push({ key: `burst${u}`, cw: 500, ch: 500, draw: (pp) => fxBurst(pp, u), x: p[0], y: p[1], z: p[2] + 0.05, w: size, h: size });
};
const glowAt = (out: Stage, x: number, y: number, z: number, s = 1.6) => out.fx.push({ key: "glow", cw: 256, ch: 256, draw: fxGlow, soft: true, x, y, z, w: s, h: s });
const sweat = (out: Stage, t: number, x: number, y: number, z: number, cam: CamInfo) => {
  const u = (t * 1.4) % 1;
  out.fx.push({ key: "sweat", cw: 100, ch: 140, draw: fxSweat, x: x - cam.right.x * 0.28, y: y + 1.95 - 0.25 * u, z: z - cam.right.z * 0.28 + 0.05, w: 0.1, h: 0.14 });
};
const coinsPop = (out: Stage, t: number, x: number, y: number, z: number, t0: number, n = 3, w = 0.5) => {
  const k = clamp01((t - t0) / 0.15); if (k <= 0) return;
  out.fx.push({ key: `coins${n}`, cw: 300, ch: 300, draw: (p) => fxCoins(p, n), x, y: y + 0.5 * w * k, z, w: w * k, h: w * k });
};
const tailsInBasket = (out: Stage, x: number, y: number, z: number) => {
  out.fx.push({ key: "tails", cw: 300, ch: 300, x, y, z, w: 0.5, h: 0.5, draw: (p) => {
    for (let k = 0; k < 6; k++) p.line([[60 + k * 36, 290], [50 + k * 40, 200 - (k % 3) * 30], [80 + k * 30, 110 - (k % 2) * 40]], "#e9a0a8", 14);
  } });
};
const fire = (out: Stage, t: number, pts: [number, number, number, number][]) => pts.forEach(([x, y, z, s], i) => {
  const u = q((t * 2.2 + hh(i, 51)) % 1, 8);
  out.fx.push({ key: `flame${u}`, cw: 240, ch: 360, draw: (p) => fxFlame(p, u), x, y: y + 0.75 * s, z, w: 1.0 * s, h: 1.5 * s });
  if (i % 2 === 0) {
    const v = (t * 0.35 + hh(i, 52)) % 1;
    out.fx.push({ key: `puff${q(v, 20)}`, cw: 300, ch: 300, draw: (p) => fxPuff(p, q(v, 20)), soft: true, x: x + 0.6 * v, y: y + 1.6 * s + 2.5 * v, z: z - 0.3, w: (1.4 + 2 * v) * s, h: (1.4 + 2 * v) * s });
  }
});
const stinkAt = (out: Stage, t: number, x: number, y: number, z: number, n = 3, size = 0.5) => {
  for (let i = 0; i < n; i++) {
    const u = (t * 0.8 + i / n) % 1, pop = Math.min(1, u * 5) * (u > 0.8 ? (1 - u) / 0.2 : 1);
    out.fx.push({ key: `stink${q(u, 24)}`, cw: 300, ch: 420, draw: (p) => fxStink(p, q(u, 24)), x: x + (i - (n - 1) / 2) * 0.25 * size, y: y + 0.8 * u * size, z, w: 0.7 * size * pop, h: 1.0 * size * pop });
  }
};
const popK = (t: number, t0: number) => { const a = (t - t0) / 0.18; return a <= 0 ? 0 : a >= 1 ? 1 : 1.25 * Math.sin(a * Math.PI * 0.62) / Math.sin(Math.PI * 0.62); };

export const stage = (id: number, t: number, _b: BridgeState, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  const [dx0, , dz0] = DESK, [sx, , sz] = SEWER, [fx0, , fz0] = FARM, [cx0, , cz0] = CLASS;
  const L = LEAD;
  switch (s.crowd) {
    case "hook": {
      // the official pays out a coin for a tail ... while rats pour along the quay behind and past them
      const fx = dx0 - 0.35, fz = dz0 - 0.75;
      put(out, cam, t, 800, FR, fx, D0, fz, { mode: "stand", expr: t > 2.9 - L ? "nervous" : "grin", prop: "coin", facing: 1 });
      put(out, cam, t, 801, HUN[0], dx0 + 1.15, D0, dz0 + 0.3, { mode: "stand", expr: "grin", prop: "tail", facing: -1 });
      sparkle(out, t, handPt(cam, fx, D0, fz), 0.4);
      tailsInBasket(out, dx0 + 0.75, D0 + 0.95, dz0);
      ratStream(out, cam, t, 5, -46, -39, -33.1, -32.5, 1, 3, {}, 0.42);
      if (t > 2.9 - L) ratStream(out, cam, t, 14, -46, -39, -33.2, -32.2, 1, 7, {}, 0.42);
      if (t > 3.3 - L) ratStream(out, cam, t, 6, -46, -39, -32.4, -31.9, 1, 11, {}, 0.46);
      ratStream(out, cam, t, 3, -44.3, -41.7, -34.05, -33.95, 1, 13, { expr: "happy" }, 0.36, D0 + 0.82); // across the desk top
      break;
    }
    case "aerial": {
      if (t < 6.85) {
        for (let i = 0; i < 8; i++) { const x = -62 + i * 5.6 + 2.5 * Math.sin(t * 0.4 + i), z = -32.4 - (i % 3) * 0.9; put(out, cam, t, 810 + i, LOC[i % 6], x, D0, z, { mode: "stroll", phase: walkPhase(t, 0.6, i), expr: "smile" }); }
        put(out, cam, t, 818, FR, -43.0, STEP_Y, -35.8, { mode: "stand", expr: "grin" });
      } else {
        put(out, cam, t, 820, HUN[0], 29.3, D0, -31.0, { mode: "stand", expr: "stern", prop: ["shovel", q(0.5 + 0.5 * Math.sin(t * 6), 8)] });
        put(out, cam, t, 821, HUN[2], 30.4, D0, -30.6, { mode: "stand", expr: "neutral", prop: "bucket", facing: -1 });
        put(out, cam, t, 822, FR, 27.6, D0, -30.2, { mode: "stand", expr: "grin", prop: "paper", facing: 1 });
      }
      break;
    }
    case "nest": {
      // rats move into the warm dark tunnel: walkers on the near walkway, settlers on the far one
      for (let i = 0; i < 6; i++) {
        const x = sx - 12 + 1.2 * i + 1.1 * (t - 9.07), z = sz - 1.35 - 0.3 * hh(i, 31);
        if (x < sx - 6.6) rat(out, cam, x, D0, z, { pose: "run", tail: true, ph: runPh(t, i, 3), expr: i % 2 ? "happy" : "plain" }, 0.44, [1, 0]);
      }
      ([[-1.6, -1.05, "happy"], [-2.6, -1.1, "smug"], [-3.6, -1.05, "happy"], [-4.7, -1.15, "plain"], [-5.8, -1.05, "smug"]] as const).forEach(([ox, oz, e], i) =>
        rat(out, cam, sx + ox, D0, sz + oz, { pose: "sit", tail: true, expr: e, wave: i === 1 ? q(0.5 + 0.5 * Math.sin(t * 5), 8) : -1 }, 0.46));
      rat(out, cam, sx - 0.85, D0 + 0.5, sz - 1.68, { pose: "dead", tail: true }, 0.3, [1, 0], false); // napping on the crate (on its back)
      for (const gx of [-6, -2, 2, 6]) glowAt(out, sx + gx, D0 + 2.2, sz - 2.0, 1.8);
      for (const gx of [-4, 0, 4]) glowAt(out, sx + gx, D0 + 2.2, sz + 2.0, 1.6);
      break;
    }
    case "plague": {
      const rx = -33.9, rz = -35.45;
      const sneeze = t > 13.62 - L;
      rat(out, cam, rx, D0 + 0.6, rz, { pose: "sit", tail: true, expr: sneeze ? "sneeze" : "plain" }, 0.55, [1, 0], false);
      if (sneeze) {
        stinkAt(out, t, rx + 0.1, D0 + 1.15, rz + 0.1, 3, 0.4);
        for (let i = 0; i < 5; i++) { const a = ((t - 13.6) * 2.2 + i * 0.2) % 1; out.fx.push({ key: "flea", cw: 120, ch: 120, draw: fxFlea, x: rx + (i - 2) * 0.12 + 0.4 * a, y: D0 + 0.95 + 0.5 * Math.sin(a * Math.PI), z: rz + 0.2, w: 0.05, h: 0.05 }); }
      }
      put(out, cam, t, 830, LOC[1], -32.6, D0, -34.4, { mode: "stand", expr: sneeze ? "shock" : "neutral", prop: sneeze ? "hanky" : null, facing: -1 });
      if (sneeze) sparkle(out, t, [rx + 0.15, D0 + 0.95, rz + 0.2], 13.62, 0.45);
      break;
    }
    case "manhole": {
      const [mx, , mz] = MANHOLE;
      out.fx.push({ key: "manhole", cw: 256, ch: 256, draw: fxManhole, x: mx, y: D0 + 0.02, z: mz, w: 1.15, h: 1.15, flat: true });
      out.fx.push({ key: "lid", cw: 256, ch: 256, draw: (p) => { p.ell(128, 128, 118, 118, "#6d655c", 9); for (let k = -2; k <= 2; k++) p.stroke([[60, 128 + k * 26], [196, 128 + k * 26]], 6, "#4d463f"); }, x: mx + 1.0, y: D0 + 0.42, z: mz - 0.5, w: 0.85, h: 0.85 });
      const k = clamp01((t - 14.6) / 1.2);
      put(out, cam, t, 840, HUN[1], mx - 0.05, D0 - 0.95 - 0.6 * k, mz + 0.05, { mode: "stand", expr: "grin", prop: ["stick", 0.2] }, { blob: false });
      put(out, cam, t, 841, HUN[2], mx + 0.55, D0 - 0.55 * k, mz + 0.45, { mode: "stand", expr: "stern", prop: "basket" }, { blob: k < 0.1 });
      put(out, cam, t, 842, HUN[3], mx - 0.8, D0, mz + 0.3, { mode: "stand", expr: "grin", prop: ["stick", q(0.3 + 0.3 * Math.sin(t * 3), 8)], facing: 1 });
      put(out, cam, t, 843, FR, mx + 0.2, D0, mz - 1.3, { mode: "stand", expr: "stern", wave: 0.2, facing: -1 });
      break;
    }
    case "hunt": {
      // hunters swing sticks, rats flee toward the lens along both walkways
      put(out, cam, t, 850, HUN[2], sx + 2.6, D0, sz + 0.78, { mode: "stand", expr: "stern", prop: ["stick", q(0.5 + 0.5 * Math.sin(t * 9), 10)], facing: -1 });
      put(out, cam, t, 851, HUN[3], sx + 3.2, D0, sz - 0.78, { mode: "stand", expr: "grin", prop: ["stick", q(0.5 + 0.5 * Math.sin(t * 9 + 2), 10)] });
      put(out, cam, t, 852, HUN[0], sx + 4.4, D0, sz + 1.0, { mode: "stand", expr: "grin", prop: "basket" });
      ratStream(out, cam, t, 7, sx - 1, sx + 2.4, sz + 0.85, sz + 1.3, -1, 41, { expr: "shock" }, 0.42);
      ratStream(out, cam, t, 7, sx - 1, sx + 2.8, sz - 1.3, sz - 0.85, -1, 45, { expr: "shock" }, 0.42);
      for (const gx of [-2, 2, 6]) glowAt(out, sx + gx, D0 + 2.2, sz - 2.0, 1.8);
      for (const gx of [0, 4]) glowAt(out, sx + gx, D0 + 2.2, sz + 2.0, 1.6);
      break;
    }
    case "heap": {
      const [hx, , hz] = HEAP;
      // rats piled over the mound (front half, toward the lens) + a few on top
      for (let i = 0; i < 46; i++) {
        const th = Math.acos(1 - hh(i, 61) * 0.95), ph = Math.PI * (0.08 + 0.84 * hh(i, 62));
        const x = hx + 0.95 * Math.sin(th) * Math.cos(ph) * 0.95, y = D0 + 0.65 * Math.cos(th) - 0.03, z = hz + 0.7 * Math.sin(th) * Math.sin(ph) * 0.95 + 0.3;
        rat(out, cam, x, y, z, { pose: "dead", tail: i % 3 !== 0 }, 0.55 + 0.12 * hh(i, 63), [hh(i, 64) > 0.5 ? 1 : -1, 0], false, (hh(i, 65) - 0.5) * 0.8);
      }
      const late = t > 21.2 - L;
      put(out, cam, t, 860, FR, hx + 0.7, D0, hz + 1.4, { mode: "stand", expr: late ? "nervous" : "grin", prop: "paper", facing: -1 });
      if (late) sweat(out, t, hx + 0.7, D0, hz + 1.4, cam);
      put(out, cam, t, 861, HUN[1], hx - 0.6, D0, hz + 1.6, { mode: "stand", expr: "grin", prop: "basket", facing: 1 });
      if (late) {
        ratStream(out, cam, t, 18, hx - 7, hx + 7, hz + 2.0, hz + 3.0, -1, 71, {}, 0.6);
        ratStream(out, cam, t, 10, hx - 7, hx + 7, hz - 1.2, hz - 2.4, 1, 75, {}, 0.55);
      }
      break;
    }
    case "offer": {
      const ox = OFFICE.x, oz = -35.75;
      const cheer = t > 24.5 - L;
      put(out, cam, t, 870, FR, ox, STEP_Y, oz, { mode: "stand", expr: cheer ? "grin" : "stern", prop: "coin" });
      sparkle(out, t, handPt(cam, ox, STEP_Y, oz), 24.62, 0.7);
      for (let i = 0; i < 9; i++) {
        const x = ox - 1.3 + (i % 5) * 0.65 + (i >= 5 ? 0.3 : 0) + (hh(i, 71) - 0.5) * 0.2, z = -33.4 + (i >= 5 ? 0.9 : 0), hop = cheer ? Math.max(0, Math.sin(t * 8 + i)) * 0.15 : 0;
        const w = i % 3 === 1 ? HUN[i % 4] : LOC[i % 6];
        put(out, cam, t, 871 + i, w, x, D0 + hop, z, { mode: "stand", expr: cheer ? (i % 2 ? "laugh" : "grin") : (i % 3 ? "smile" : "neutral"), wave: cheer && i % 3 !== 1 ? q(Math.sin(t * 9 + i * 1.3), 20) : undefined, facing: x < ox ? 1 : -1 });
      }
      break;
    }
    case "tail": {
      const fx = dx0 - 0.25, fz = dz0 - 0.75, swap = 27.75;
      const ph = t < 26.4 - L ? 0 : t < swap - L ? 1 : 2;
      put(out, cam, t, 880, FR, fx, D0, fz, { mode: "stand", expr: ph === 0 ? "neutral" : ph === 1 ? "gag" : "grin", prop: ph === 1 ? "hanky" : ph === 2 ? "coin" : null, facing: 1 });
      put(out, cam, t, 881, HUN[1], dx0 + 0.9, D0, dz0 + 0.3, { mode: "stand", expr: ph === 2 ? "grin" : "smile", prop: ph < 2 ? "rat" : "tail", facing: -1 });
      if (ph === 1) stinkAt(out, t, dx0 + 1.2, D0 + 1.35, dz0 + 0.45, 3, 0.45);
      if (ph === 2) { sparkle(out, t, handPt(cam, fx, D0, fz), swap + 0.05, 0.55); coinsPop(out, t, dx0 + 0.2, D0 + 0.82, dz0 + 0.3, swap + 0.1, 2, 0.32); }
      tailsInBasket(out, dx0 + 0.75, D0 + 0.95, dz0);
      break;
    }
    case "strange": {
      const st = t > 30.98 - L;
      put(out, cam, t, 890, LOC[2], -22.7, D0, -34.7, { mode: "stand", expr: st ? "shock" : "neutral", facing: 1 });
      put(out, cam, t, 891, LOC[3], -21.4, D0, -35.0, { mode: "stand", expr: st ? "shock" : "smile", facing: -1, prop: st ? null : "basket" });
      if (t < 31.95) {
        const x = -20.9 - 0.9 * (t - 30.3);
        if (t > 30.3) rat(out, cam, x, D0, -33.4, { pose: "run", tail: false, bandage: true, ph: runPh(t, 3, 3), expr: "smug" }, 0.4, [-1, 0]);
      } else {
        rat(out, cam, -22.4 - 0.35 * (t - 31.95), D0, -33.45, { pose: "run", tail: false, bandage: true, ph: runPh(t, 3, 3), expr: "smug" }, 0.4, [-1, 0]);
      }
      break;
    }
    case "babies": {
      const bx = sx + 1.6, bz = sz - 1.3;
      rat(out, cam, bx - 0.3, D0, bz - 0.1, { pose: "sit", tail: false, bandage: true, expr: "happy" }, 0.4);
      rat(out, cam, bx + 0.25, D0, bz - 0.2, { pose: "sit", tail: false, bandage: true, expr: t > 35.4 ? "smug" : "happy" }, 0.42);
      ([[-0.35, 0.32, 34.45], [-0.05, 0.4, 34.7], [0.25, 0.34, 34.95], [0.5, 0.28, 35.2], [0.1, 0.18, 35.45]] as const).forEach(([ox, oz, t0], i) => {
        const k = popK(t, t0 - L); if (k <= 0) return;
        rat(out, cam, bx + ox, D0, bz + oz, { pose: "sit", tail: true, expr: i % 2 ? "happy" : "plain" }, 0.19 * k, [1, 0], k > 0.9);
        if (t > 36.74 - L) { const u = q(((t - 36.74) * 1.4 + i * 0.2) % 1, 30); out.fx.push({ key: `stars${u}`, cw: 420, ch: 210, draw: (p) => fxStars(p, u), x: bx + ox + 0.1, y: D0 + 0.12, z: bz + oz + 0.05, w: 0.22, h: 0.11 }); }
      });
      for (const gx of [-2, 2]) glowAt(out, sx + gx, D0 + 2.2, sz - 2.0, 1.8);
      glowAt(out, bx, D0 + 0.5, bz + 0.3, 1.4);
      break;
    }
    case "snip": {
      const hx = -32.5, hz = -34.0;
      const k = t < 37.8 - L ? 0 : t < 38.44 - L ? 1 : t < 39.42 - L ? 2 : 3;
      if (k < 3) put(out, cam, t, 900, HUN[2], hx, D0, hz, { mode: "stand", expr: k === 1 ? "stern" : "grin", prop: k === 0 ? "rat" : k === 1 ? "scissors" : null, wave: k === 2 ? q(Math.sin(t * 10), 10) : undefined, facing: 1 });
      else put(out, cam, t, 900, HUN[2], hx, D0, hz - 0.2, { mode: "sit", expr: "whistle" });
      if (k === 1) {
        const hp = handPt(cam, hx, D0, hz, 0.6);
        const u = q(clamp01((t - 37.8) / 0.3), 10);
        out.fx.push({ key: `snip${u}`, cw: 200, ch: 200, draw: (p) => fxSnip(p, u), x: hp[0], y: hp[1] + 0.1, z: hp[2] + 0.05, w: 0.5, h: 0.5 });
        const fall = clamp01((t - 37.85) / 0.4);
        out.fx.push({ key: "tail1", cw: 120, ch: 300, draw: (p) => p.line([[60, 20], [80, 120], [40, 200], [70, 280]], "#e9a0a8", 22), x: hp[0] + 0.05, y: hp[1] - 0.3 - 1.2 * fall * fall, z: hp[2] + 0.05, w: 0.12, h: 0.3, rot: fall * 2 });
      }
      if (k >= 2) rat(out, cam, hx + 0.1 - 0.75 * (t - 38.44), D0, hz + 0.35, { pose: "run", tail: false, bandage: true, ph: runPh(t, 5), expr: "happy" }, 0.4, [-1, 0]);
      if (k === 3) { tailsInBasket(out, hx + 0.42, D0 + 0.22, hz + 0.25); out.fx.push({ key: `notes`, cw: 220, ch: 260, draw: (p) => fxNote(p, 0), x: hx + 0.35, y: D0 + 1.45 + 0.1 * Math.sin(t * 4), z: hz, w: 0.17, h: 0.2 }); }
      break;
    }
    case "queue": {
      put(out, cam, t, 910, FR, dx0 - 0.25, D0, dz0 - 0.75, { mode: "stand", expr: "nervous", prop: "stamp", facing: 1 });
      sweat(out, t, dx0 - 0.25, D0, dz0 - 0.75, cam);
      coinsPop(out, t, dx0 + 0.2, D0 + 0.82, dz0 + 0.25, 40.5, 4, 0.36);
      for (let i = 0; i < 9; i++) {
        const x = dx0 + 1.0 + i * 0.9 + (hh(i, 81) - 0.5) * 0.2, z = dz0 + 0.75 + (hh(i, 82) - 0.5) * 0.3;
        const w = i % 4 === 3 ? LOC[i % 6] : HUN[i % 4];
        put(out, cam, t, 911 + i, w, x, D0, z, { mode: "stand", expr: i % 2 ? "grin" : "smile", prop: i % 3 === 0 ? "basket" : i % 3 === 1 ? "tail" : "rat", facing: -1 });
      }
      break;
    }
    case "farm": {
      const shock = t > 43.74 - L;
      put(out, cam, t, 920, INS, fx0 - 0.4, D0, fz0 + 1.45, { mode: "stand", expr: shock ? "shock" : "stern", prop: "paper", facing: 1 });
      put(out, cam, t, 921, HUN[3], fx0 + 0.6, D0, fz0 + 1.7, { mode: "stand", expr: shock ? "nervous" : "smile", facing: -1 });
      if (shock) sweat(out, t, fx0 + 0.6, D0, fz0 + 1.7, cam);
      ([[-1.3, 0.2, 0.85], [0.1, 0.0, 0.95], [1.5, 0.3, 0.85], [-0.6, -1.4, 0.95], [0.9, -1.3, 0.85], [-2.0, -1.2, 0.95]] as const).forEach(([ox, oz, hgt], c) => {
        for (let j = 0; j < 3; j++) {
          const x = fx0 + ox - 0.3 + 0.3 * j, bob = 0.04 * Math.sin(t * 6 + c * 2 + j);
          rat(out, cam, x, D0 + hgt - 0.08 + bob, fz0 + oz + 0.22, { pose: "peek", tail: true, expr: (c + j) % 3 === 0 ? "happy" : "plain" }, 0.36, [1, 0], false);
        }
      });
      break;
    }
    case "fire": {
      const wide = t >= 47.7;
      const hz = HEROES[2], h3 = HEROES[3];
      const pts: [number, number, number, number][] = [];
      for (let fl = 0; fl < 3; fl++) for (const i of [0, 1, 3]) { const [x, y] = winPos(2, fl, i); pts.push([x, y - 0.55, FRONT_Z + 0.25, 0.75]); }
      for (let k = 0; k < 5; k++) pts.push([hz.x - 3.6 + k * 1.8, D0 + hz.h + 1.0, FRONT_Z - 1.6, 1.5]);
      if (wide) {
        for (let fl = 0; fl < 3; fl++) for (const i of [0, 2, 3]) { const [x, y] = winPos(3, fl, i); if (y < D0 + h3.h) pts.push([x, y - 0.55, FRONT_Z + 0.25, 0.75]); }
        for (let k = 0; k < 5; k++) pts.push([h3.x - 3.6 + k * 1.8, D0 + h3.h + 1.0, FRONT_Z - 1.6, 1.5]);
      }
      fire(out, t, pts);
      put(out, cam, t, 930, FIRE, hz.x + 0.8, D0, -33.3, { mode: "stand", expr: wide ? "laugh" : "grin", prop: wide ? "coin" : "match", facing: -1 });
      put(out, cam, t, 931, FR, hz.x - 0.5, D0, -33.0, { mode: "stand", expr: wide ? "shock" : "neutral", prop: wide ? null : "coin", facing: 1 });
      if (!wide) sparkle(out, t, handPt(cam, hz.x - 0.5, D0, -33.0), 46.4, 0.5);
      if (wide) coinsPop(out, t, hz.x + 1.6, D0, -33.0, 47.8, 5, 0.7);
      break;
    }
    case "cancel": {
      const cx = t > 49.76 - L;
      put(out, cam, t, 940, FR, dx0 - 0.25, D0, dz0 - 0.75, { mode: "stand", expr: t > 50.9 - L ? "shock" : "stern", facing: 1 });
      if (cx) {
        const k = popK(t, 49.76 - L);
        out.fx.push({ key: "coins3", cw: 300, ch: 300, draw: (p) => fxCoins(p, 3), x: dx0, y: D0 + 0.45, z: dz0 + 0.45, w: 0.55, h: 0.55 });
        out.fx.push({ key: "cross", cw: 300, ch: 300, draw: fxCross, x: dx0, y: D0 + 0.48, z: dz0 + 0.5, w: 0.7 * k, h: 0.7 * k });
      }
      const wave = t > 50.9 - L;
      ([[0.3, D0 + 0.82, 0.0, "smug"], [0.75, D0 + 0.82, -0.1, "happy"], [-0.55, D0 + 0.82, 0.05, "smug"], [0.9, D0, 0.6, "happy"], [-0.9, D0, 0.7, "smug"]] as const).forEach(([ox, y, oz, e], i) =>
        rat(out, cam, dx0 + ox, y, dz0 + oz, { pose: "sit", tail: i % 2 === 0, bandage: i % 2 === 1, expr: e, wave: wave && i % 2 === 0 ? q(0.5 + 0.5 * Math.sin(t * 7 + i), 8) : -1 }, 0.36, [1, 0], y === D0));
      break;
    }
    case "econ":
    case "final": {
      const ex = cx0 + 0.15, ez = cz0 - 2.4, fin = s.crowd === "final";
      put(out, cam, t, 950, ECON, ex, D0, ez, { mode: "stand", expr: fin ? (t > 56.3 - L ? "shock" : "nervous") : "smile", prop: fin ? null : "pointer", facing: -1 });
      const [rx, rz] = [cx0 + 0.55, cz0 - 0.75];
      rat(out, cam, rx, D0 + 0.82, rz, { pose: "sit", tail: false, bandage: true, expr: "smug", wave: !fin && t > 52.2 && t < 53.4 ? q(0.5 + 0.5 * Math.sin(t * 7), 8) : -1 }, 0.4, [1, 0], false);
      if (fin) {
        ([[-0.5, D0 + 0.82, -0.1, 56.3], [0.45, D0 + 0.82, 0.0, 56.45], [-0.25, D0 + 1.04, -0.25, 56.6], [0.9, D0, 0.55, 56.5], [-0.9, D0, 0.6, 56.7], [0.2, D0 + 0.82, 0.12, 56.85], [1.4, D0, 0.1, 56.95], [-1.4, D0, 0.2, 57.05]] as const).forEach(([ox, y, oz, t0], i) => {
          const k = popK(t, t0 - L); if (k <= 0) return;
          rat(out, cam, rx + ox, y, rz + oz, { pose: "sit", tail: true, expr: i % 3 === 0 ? "happy" : i % 3 === 1 ? "smug" : "plain" }, 0.32 * k, [1, 0], y === D0 && k > 0.9);
        });
      }
      break;
    }
  }
  return out;
};
