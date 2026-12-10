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
  VESPASIAN, TITUS, FULLER, TANNER, TAXC, MERCHANT, ROMAN, FRENCH, ITALIAN, fxCoinBig, fxSparkle, fxDirt, fxSplashY, fxFly, fxQuestion, fxTogaFloat,
  Outfit, Expr, FrontOpts, SideOpts,
} from "./toon";
import {
  FPS, D0, FILES, ROW_GAP, COUNT, PARK, SHOTS, SNAP, DROP0, DROP1, DROP_H, V3, front, marchPhase, stomp, deckY, dropW, dropU, shapeZ,
  smooth, clamp01, BridgeState, OUTLETS, DOOR, TABLE, BALC_Y, PUMP, POSY, HEROES, WIN_X, winPos, doorX, brickK, KNOCK_T, ROOM, FRONT_Z,
  HOOK, TUBS, TUB_H, STOMPS, VESP_AT, TITUS_AT, CHEST, POD, CART_Z, cartX, RING, PARIS, COLOS, COL_B,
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



// ================= "Rome Taxed Pee" cast =================
const pop = (t: number, t0: number, hold = 1.4) => clamp01((t - t0) / 0.12) * (t - t0 > hold ? clamp01(1 - (t - t0 - hold) / 0.3) : 1);
const VES: Who2 = { o: VESPASIAN, k: "ves" }, TIT: Who2 = { o: TITUS, k: "tit" }, TANW: Who2 = { o: TANNER, k: "tan" };
const TAXW: Who2 = { o: TAXC, k: "taxc" }, MERW: Who2 = { o: MERCHANT, k: "mer" }, FREW: Who2 = { o: FRENCH, k: "fre" }, ITAW: Who2 = { o: ITALIAN, k: "ita" };
const FULS = [0, 1, 2].map((v) => FULLER(v)), FUL_D = FULLER(0, true), ROMS = [0, 1, 2, 3, 4, 5].map((v) => ROMAN(v));
const ful = (v: number): Who2 => ({ o: FULS[v % 3], k: `ful${v % 3}` });
const rom = (v: number): Who2 => ({ o: ROMS[v % 6], k: `rom${v % 6}` });
const sparkle = (out: Stage, t: number, t0: number, x: number, y: number, z: number, s = 0.4) => {
  const k = pop(t, t0, 0.5);
  if (k > 0) out.fx.push({ key: `spark${q(k, 10)}`, cw: 200, ch: 200, draw: (p) => fxSparkle(p, q(k, 10)), x, y, z, w: s * k, h: s * k, rot: (t - t0) * 2 });
};
const flies = (out: Stage, t: number, cx: number, cy: number, cz: number, n: number, r = 0.5, moth = false) => {
  for (let i = 0; i < n; i++) {
    const a = t * (2.6 + i * 0.7) + i * 2.1, w = q((t * 14 + i) % 1, 4);
    out.fx.push({ key: `fly${moth ? "m" : ""}${w}`, cw: 160, ch: 120, draw: (p) => fxFly(p, w, moth), x: cx + r * Math.cos(a), y: cy + 0.25 * Math.sin(a * 1.7), z: cz + r * 0.6 * Math.sin(a), w: moth ? 0.26 : 0.12, h: moth ? 0.2 : 0.09 });
  }
};
/** fullers stomping in the tubs: bob on the beat, yellow splash on the stomp */
const stompers = (out: Stage, cam: CamInfo, t: number, beats: number[], splash: boolean, which = [0, 1, 2]) => {
  which.forEach((k) => {
    const [x, z] = TUBS[k], ph = (t * 1.9 + k * 0.33) % 1, bob = 0.09 * Math.abs(Math.sin(ph * Math.PI));
    const expr: Expr = k === 1 ? "laugh" : k === 0 ? "grin" : "whistle";
    put(out, cam, t, 800 + k, ful(k), x, D0 + TUB_H - 0.62 + bob, z, { mode: "stand", expr, wave: k === 2 ? undefined : q(Math.sin(t * 6 + k), 10) }, { blob: false });
    if (!splash) return;
    beats.forEach((b, n) => {
      if (n % 3 !== k) return;
      const u = (t - b) / 0.5;
      if (u >= 0 && u < 1) out.fx.push({ key: `splY${q(u, 20)}`, cw: 800, ch: 800, draw: (p) => fxSplashY(p, q(u, 20)), x, y: D0 + TUB_H - 0.1, z: z + 0.15, w: 1.4, h: 1.4 });
    });
  });
};
export const stage = (id: number, t: number, _b: BridgeState, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  const [vx, vy, vz] = VESP_AT, [tx, ty, tz] = TITUS_AT;
  switch (s.crowd) {
    case "hook": {
      const [hx, , hz] = HOOK;
      put(out, cam, t, 900, VES, hx, D0, hz, { mode: "stand", expr: t < 2.95 - LEAD ? "sniff" : "grin", prop: "coinNose" });
      stinkField(out, t, 1, -21.45, -21.05, -33.1, -33.0, D0 + 0.95, 4, 11, 0.32);
      sparkle(out, t, 2.44, hx + 0.32, D0 + 1.62, hz + 0.3, 0.3);
      put(out, cam, t, 901, rom(2), -25.4 + 0.9 * (t - 0), D0, -35.3, { mode: "stroll", phase: walkPhase(t, 0.8, 1), expr: "smile" });
      break;
    }
    case "aerial": {
      if (t < 5.92) {
        for (let i = 0; i < 10; i++) { const z = -26 + i * 5.4 + (t - 3.6) * (i % 2 ? 0.9 : -0.9); put(out, cam, t, 910 + i, rom(i), i % 2 ? 1.0 : -1.0, D0 + 0.27, z, { mode: "stroll", phase: walkPhase(t, 0.9, i), expr: "smile" }); }
        for (let i = 0; i < 8; i++) put(out, cam, t, 920 + i, rom(i + 3), -60 + i * 6.5 + 1.5 * Math.sin(t * 0.4 + i), D0, -32.8 - (i % 3) * 0.9, { mode: "stroll", phase: walkPhase(t, 0.6, i), expr: "smile" });
      } else {
        put(out, cam, t, 930, MERW, -53.5, D0, -34.6, { mode: "stand", expr: "grin", prop: "jar" });
        sparkle(out, t, 6.2, -53.0, D0 + 0.85, -34.3, 0.34);
        put(out, cam, t, 931, rom(1), -55.6, D0, -35.0, { mode: "stand", expr: "smile", facing: 1 });
      }
      break;
    }
    case "laundry": {
      stompers(out, cam, t, [], false, t < 9.45 ? [0, 1, 2] : [0, 2]);
      if (t < 9.45) {
        put(out, cam, t, 940, rom(4), -38.4, D0, -33.0, { mode: "stand", expr: "gag", prop: "hanky" });
        put(out, cam, t, 941, rom(0), -47.6, D0, -33.2, { mode: "stroll", phase: walkPhase(t, 0.7, 3), expr: "smile" });
      } else {
        const [x, z] = TUBS[1];
        out.fx.push({ key: "togaFloat", cw: 300, ch: 200, draw: fxTogaFloat, x: x + 0.05 * Math.sin(t * 2), y: D0 + TUB_H - 0.15, z: z + 0.05, w: 1.05, h: 0.7, flat: true, rot: 0.2 + 0.08 * Math.sin(t * 1.5) });
        for (let i = 0; i < 7; i++) {
          const u = ((t - 9.45) * 0.9 + hh(i, 61)) % 1, a = hh(i, 62) * Math.PI * 2, d = 0.15 + 0.7 * u;
          out.fx.push({ key: `dirt${i % 3}`, cw: 120, ch: 120, draw: (p) => fxDirt(p, i % 3), x: x + d * Math.cos(a), y: D0 + TUB_H - 0.1 + 0.9 * u - 1.1 * u * u, z: z + 0.35 + d * 0.5 * Math.sin(a), w: 0.11 * (1 - u * 0.5), h: 0.11 * (1 - u * 0.5), rot: u * 6 });
        }
        for (let i = 0; i < 4; i++) {
          const u = (t * 0.8 + hh(i, 71)) % 1;
          out.fx.push({ key: `bubble${q(u, 20)}`, cw: 200, ch: 200, draw: (p) => fxBubble(p, q(u, 20)), x: x + (hh(i, 72) - 0.5) * 1.0, y: D0 + TUB_H - 0.12, z: z + 0.2 + hh(i, 73) * 0.4, w: 0.22, h: 0.22 });
        }
        sparkle(out, t, 11.2, x + 0.35, D0 + 1.4, z + 0.45, 0.32);
      }
      break;
    }
    case "stomp": stompers(out, cam, t, STOMPS, true); break;
    case "tan": {
      put(out, cam, t, 950, TANW, -65.1, D0, -33.6, { mode: "stand", expr: t < 17.0 ? "grin" : "smile_closed", prop: "jar" });
      put(out, cam, t, 951, rom(3), -61.4, D0, -33.4, { mode: "stand", expr: "gag", prop: "sleeve" });
      stinkField(out, t, 1, -63.6, -63.3, -33.9, -33.6, D0 + 0.6, 2, 21, 0.25);
      break;
    }
    case "corner": {
      const cx = cartX(id, t), moving = t > 19.5 && t < 21.3;
      put(out, cam, t, 960, rom(1), -15.0, D0, -33.7, t < 19.4 ? { mode: "stand", expr: "smile", prop: "jar" } : { mode: "stand", expr: "smile_closed" });
      put(out, cam, t, 961, rom(0), -12.0 - 1.1 * (t - 18.3), D0, -34.4, { mode: "stroll", phase: walkPhase(t, 1.1, 2), expr: "whistle" });
      put(out, cam, t, 962, ful(1), cx - 2.55, D0, CART_Z, moving ? { mode: "stroll", phase: walkPhase(t, 1.6, 4), expr: "neutral" } : t > 21.0 - LEAD ? { mode: "stand", expr: "gag", prop: "jar" } : { mode: "stand", expr: "neutral" });
      if (t > 21.0) stinkField(out, t, 1, cx - 2.4, cx - 2.2, CART_Z + 0.2, CART_Z + 0.3, D0 + 0.9, 3, 31, 0.3);
      stinkField(out, t, 0.5, -17.2, -16.0, -35.8, -35.2, D0 + 0.9, 3, 33, 0.28);
      break;
    }
    case "palace": {
      put(out, cam, t, 970, VES, vx, vy, vz, { mode: "stand", expr: t < 23.7 ? "grin" : "smile_closed", wave: q(0.5 + 0.5 * Math.sin(t * 7), 10) });
      for (let i = 0; i < 6; i++) {
        const sx = i < 3 ? -1 : 1, x = vx + sx * (3.2 + (i % 3) * 1.1), z = -36.6 + (i % 3) * 0.6, y = z > -37.2 ? D0 : D0 + 0.3;
        put(out, cam, t, 971 + i, rom(i), x, y, z, { mode: "stand", expr: i % 2 ? "laugh" : "grin", wave: i % 3 !== 1 ? q(Math.sin(t * 9 + i), 20) : undefined, facing: (sx > 0 ? -1 : 1) as -1 | 1 });
      }
      break;
    }
    case "chest": {
      put(out, cam, t, 980, VES, CHEST[0] + 0.25, POD, CHEST[2] - 0.75, { mode: "stand", expr: "worried", look: -1 });
      flies(out, t, CHEST[0], POD + 0.75, CHEST[2] + 0.1, 1, 0.35, true);
      break;
    }
    case "tax": {
      put(out, cam, t, 985, TAXW, -15.0, D0, -33.9, { mode: "stand", expr: "grin", prop: "tablet" });
      ([[-16.2, -35.0, 26.75], [-15.6, -35.8, 26.95], [-16.9, -35.6, 27.15]] as const).forEach(([x, z, t0], n) => {
        const k = pop(t, t0, 2);
        if (k > 0) out.fx.push({ key: `coins${2 + n}`, cw: 300, ch: 300, draw: (p) => fxCoins(p, 2 + n), x, y: D0 + 1.25, z: z + 0.3, w: 0.5 * k, h: 0.5 * k });
      });
      break;
    }
    case "titus": {
      put(out, cam, t, 990, TIT, tx, ty, tz, { mode: "stand", expr: t < 29.2 - LEAD ? "gag" : "shock" });
      put(out, cam, t, 991, VES, vx, vy, vz, { mode: "stand", expr: "smile" }, { blob: false });
      if (t < 29.2) stinkField(out, t, 0.6, tx + 0.4, tx + 0.5, tz + 0.3, tz + 0.4, ty + 0.9, 2, 41, 0.22);
      break;
    }
    case "coin": {
      const ins = t >= 31.3;
      put(out, cam, t, 995, VES, vx, vy, vz, { mode: "stand", expr: "smile", prop: "coin" });
      put(out, cam, t, 996, TIT, tx, ty, tz, { mode: "stand", expr: t > 33.26 - LEAD ? "sniff" : "worried", facing: -1 });
      if (ins) {
        const sp = Math.cos((t - 31.3) * 2.2);
        out.fx.push({ key: `coinBig${q(sp, 8)}`, cw: 400, ch: 400, draw: (p) => fxCoinBig(p, q(sp, 8)), x: tx - 0.21, y: ty + 1.55, z: tz + 0.42, w: 0.16, h: 0.16 });
        sparkle(out, t, 31.6, tx - 0.18, ty + 1.64, tz + 0.46, 0.12);
      } else sparkle(out, t, 30.5, vx + 0.55, vy + 1.62, vz + 0.2, 0.25);
      break;
    }
    case "yet": {
      if (t < 35.15) {
        const shake = t > 34.18 - LEAD && t < 34.95 ? 9 * Math.sin((t - 34.18) * 24) : 0;
        put(out, cam, t, 1000, TIT, tx, ty, tz, { mode: "stand", expr: "stern", headTilt: q(shake, 2), facing: -1 });
      } else {
        put(out, cam, t, 1001, VES, vx, vy, vz, { mode: "stand", expr: t < 36.42 - LEAD ? "neutral" : "smile", prop: "coinUp" });
        sparkle(out, t, 36.42, vx + 0.42, vy + 2.0, vz + 0.2, 0.22);
      }
      break;
    }
    case "full": {
      put(out, cam, t, 1010, VES, CHEST[0] + 0.25, POD, CHEST[2] - 0.75, { mode: "stand", expr: t > 38.16 - LEAD ? "laugh" : "grin", wave: q(Math.sin(t * 8), 10) });
      for (let i = 0; i < 6; i++) {
        const u = ((t - 37.4) * 1.6 + i / 6) % 1;
        if (t < 37.4) continue;
        const sp = Math.cos(t * 9 + i);
        out.fx.push({ key: `coinBig${q(sp, 8)}`, cw: 400, ch: 400, draw: (p) => fxCoinBig(p, q(sp, 8)), x: CHEST[0] + (hh(i, 81) - 0.5) * 0.6, y: POD + 2.6 - 2.0 * u, z: CHEST[2] + 0.1, w: 0.16, h: 0.16 });
      }
      sparkle(out, t, 38.2, CHEST[0] + 0.3, POD + 0.85, CHEST[2] + 0.3, 0.3);
      break;
    }
    case "ring": {
      put(out, cam, t, 1020, VES, RING[0], D0, RING[2], { mode: "stand", expr: t < 39.6 - LEAD ? "grin" : t < 40.56 - LEAD ? "nervous" : "shock" });
      stinkField(out, t, 0.6, RING[0] - 2.0, RING[0] + 2.0, RING[2] - 1.6, RING[2] - 0.6, D0 + 0.8, 6, 51, 0.3);
      flies(out, t, RING[0], D0 + 1.6, RING[2] + 0.3, 3, 0.55);
      break;
    }
    case "paris": {
      const [px, py, pz] = PARIS, walk = t < 43.0, x = walk ? px + 2.4 - 1.4 * clamp01((t - 41.8) / 1.2) : px + 1.0;
      put(out, cam, t, 1030, FREW, x, py + 0.18, pz - 0.3, walk ? { mode: "stroll", phase: walkPhase(t, 1.2, 1), expr: "whistle" } : { mode: "stand", expr: t > 44.28 - LEAD ? "shock" : "nervous", look: -1 });
      const k = pop(t, 44.3, 2);
      if (k > 0) out.fx.push({ key: "question", cw: 160, ch: 240, draw: fxQuestion, x: x + 0.15, y: py + 2.35, z: pz - 0.2, w: 0.28 * k, h: 0.42 * k });
      break;
    }
    case "italy": {
      const [px, py, pz] = PARIS;
      put(out, cam, t, 1040, ITAW, px + 0.35, py + 0.18, pz - 0.1, { mode: "stand", expr: "grin", wave: q(0.5 + 0.5 * Math.sin(t * 8), 10), facing: 1 });
      break;
    }
    case "dirty": {
      const [x, z] = TUBS[0], ph = (t * 1.9) % 1, bob = 0.06 * Math.abs(Math.sin(ph * Math.PI));
      const prop: Prop = t < 47.9 - LEAD ? "coinUp" : t < 48.42 - LEAD ? "coinNose" : "coinUp";
      const expr: Expr = t < 47.9 - LEAD ? "grin" : t < 48.42 - LEAD ? "sniff" : "laugh";
      put(out, cam, t, 1050, { o: FUL_D, k: "fulD" }, x, D0 + TUB_H - 0.62 + bob, z, { mode: "stand", expr, prop }, { blob: false });
      put(out, cam, t, 1051, MERW, x + 1.0, D0, z + 0.3, { mode: "stand", expr: "smile", facing: -1 });
      stinkField(out, t, 0.8, x - 0.55, x - 0.45, z + 0.3, z + 0.4, D0 + 1.0, 2, 61, 0.22);
      sparkle(out, t, 47.68, x + 0.35, D0 + TUB_H + 1.6, z + 0.3, 0.28);
      break;
    }
    case "colos": {
      const [cx, cy, cz] = COLOS;
      for (let i = 0; i < 7; i++) put(out, cam, t, 1060 + i, ful(i), cx - 14 + i * 4.2 + 0.6 * Math.sin(t + i), cy, cz + COL_B + 4 + (i % 3) * 1.6, i % 2 ? { mode: "stand", expr: "neutral", prop: ["shovel", q(0.5 + 0.5 * Math.sin(t * 4 + i), 8)] } : { mode: "stroll", phase: walkPhase(t, 0.8, i), expr: "neutral" });
      break;
    }
    case "end": {
      put(out, cam, t, 1070, VES, vx, vy, vz, { mode: "stand", expr: t < 52.9 - LEAD ? "neutral" : "smile_closed", prop: "jar" });
      stinkField(out, t, 1, vx + 0.3, vx + 0.6, vz + 0.2, vz + 0.3, vy + 0.95, 3, 71, 0.28);
      flies(out, t, vx + 0.45, vy + 1.1, vz + 0.3, 1, 0.3);
      break;
    }
  }
  return out;
};
