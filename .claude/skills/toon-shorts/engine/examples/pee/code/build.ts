// Static scenery: merged batches (one mesh per material), box-section strands rebuilt along a path every frame
// (chains, rails), and the town on both banks: gabled houses with painted facades, church, mill + chimneys, quay,
// hills and CC0 Kenney props (trees, lanterns, stalls, hedges).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { D0, HEROES, FRONT_Z, WIN_X, ABSENT, ROOM, JARS, Jar, TUBS, TUB_R, TUB_H, PAL, POD, CHEST, PARIS, COLOS, COL_A, COL_B, V3 } from "./story";
import { brick, rng, ctex, rep, facadeHD, roofHD, stoneHD, planksHD } from "./paint";
import { twoTone } from "./shade";

export type Kit = Record<string, THREE.Object3D>;
export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------------- materials (shared, cached) ----------------
const mats = new Map<string, THREE.Material>();
/** materials whose Strands are built as real interlocking chain links (MAT pass) instead of a textured box tube */
const CHAIN_MATS = new WeakSet<THREE.Material>();
export const lam = (key: string, make: () => THREE.MeshLambertMaterialParameters) => {
  let m = mats.get(key) as THREE.MeshLambertMaterial | undefined;
  if (!m) {
    if (key === "chainHD") {
      // MAT pass: the chain material (world.ts) becomes slate blue-grey iron with a soft painted-metal highlight;
      // its Strands switch to link geometry, so links read in close-ups (bank f1780, overhead f1650)
      const c = twoTone(new THREE.MeshPhongMaterial({ color: "#7a8490", specular: "#6c727b", shininess: 30 }));
      CHAIN_MATS.add(c);
      m = c as unknown as THREE.MeshLambertMaterial;
    } else m = twoTone(new THREE.MeshLambertMaterial(make()));
    mats.set(key, m);
  }
  return m;
};
const lamOf = new Map<string, THREE.MeshLambertMaterial>();
// the nature kit ships a teal palette; our valley wants storybook greens and browns
const GREENS = ["#62ae4c", "#56a447", "#72b853"];
const RECOLOR: Record<string, string> = { grass: "#6aab4f", leafsDark: "#4a9142", woodBark: "#8a5a3c", woodInner: "#e8cfa4", wood: "#a8724a",
  woodDark: "#7a4f33", dirt: "#8a6a4a", stone: "#b7b4ad" };
/** Kenney GLB materials -> Lambert, so the whole world shares one lighting model */
const toLambert = (m: THREE.Material) => {
  let l = lamOf.get(m.uuid);
  if (!l) {
    const s = m as THREE.MeshStandardMaterial;
    const col = m.name === "leafsGreen" ? GREENS[lamOf.size % 3] : RECOLOR[m.name];
    l = twoTone(new THREE.MeshLambertMaterial({ color: col ? new THREE.Color(col) : s.color?.clone() ?? new THREE.Color("#ffffff"), map: s.map ?? null, side: s.side, alphaTest: s.alphaTest }));
    lamOf.set(m.uuid, l);
  }
  return l;
};

// ---------------- geometry pieces ----------------
const f32 = (a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute) => {
  const out = new Float32Array(a.count * a.itemSize);
  for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) out[i * a.itemSize + k] = a.getComponent(i, k);
  return new THREE.Float32BufferAttribute(out, a.itemSize);
};
/** quad a,b,c,d counter-clockwise seen from its front; uv (u0,v0) at a, (u1,v1) at c */
export const quad = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, d: THREE.Vector3, u1 = 1, v1 = 1, u0 = 0, v0 = 0) => {
  const g = new THREE.BufferGeometry();
  const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(d, a)).normalize();
  g.setAttribute("position", new THREE.Float32BufferAttribute([a, b, c, a, c, d].flatMap((v) => [v.x, v.y, v.z]), 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 2, 3, 4, 5].flatMap(() => [n.x, n.y, n.z]), 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute([u0, v0, u1, v0, u1, v1, u0, v0, u1, v1, u0, v1], 2));
  return g;
};
export const tri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3) => {
  const g = new THREE.BufferGeometry();
  const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(c, a)).normalize();
  g.setAttribute("position", new THREE.Float32BufferAttribute([a, b, c].flatMap((v) => [v.x, v.y, v.z]), 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 2].flatMap(() => [n.x, n.y, n.z]), 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 1], 2));
  return g;
};
/** axis box from min to max, texture tiled every `tile` metres (0 = one image per face) */
export const boxGeo = (min: THREE.Vector3, max: THREE.Vector3, tile = 0, bottom = false) => {
  const [x0, y0, z0] = [min.x, min.y, min.z], [x1, y1, z1] = [max.x, max.y, max.z];
  const t = (a: number) => (tile ? a / tile : 1);
  const w = x1 - x0, h = y1 - y0, d = z1 - z0;
  const faces = [
    quad(V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1), t(w), t(h)),
    quad(V(x1, y0, z0), V(x0, y0, z0), V(x0, y1, z0), V(x1, y1, z0), t(w), t(h)),
    quad(V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1), V(x0, y1, z0), t(d), t(h)),
    quad(V(x1, y0, z1), V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), t(d), t(h)),
    quad(V(x0, y1, z1), V(x1, y1, z1), V(x1, y1, z0), V(x0, y1, z0), t(w), t(d)),
  ];
  if (bottom) faces.push(quad(V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1), t(w), t(d)));
  return mergeGeometries(faces, false);
};

/** collects pieces by material and merges them into one static mesh per material */
export class Batch {
  private g = new Map<THREE.Material, THREE.BufferGeometry[]>();
  add(geo: THREE.BufferGeometry, mat: THREE.Material, m?: THREE.Matrix4) {
    const src = geo.index ? geo.toNonIndexed() : geo;
    const x = new THREE.BufferGeometry();
    x.setAttribute("position", f32(src.attributes.position));
    if (src.attributes.normal) x.setAttribute("normal", f32(src.attributes.normal)); else x.computeVertexNormals();
    x.setAttribute("uv", src.attributes.uv ? f32(src.attributes.uv) : new THREE.Float32BufferAttribute(new Float32Array(src.attributes.position.count * 2), 2));
    if (m) x.applyMatrix4(m);
    const l = this.g.get(mat);
    if (l) l.push(x); else this.g.set(mat, [x]);
  }
  addObject(o: THREE.Object3D, m: THREE.Matrix4) {
    o.updateMatrixWorld(true);
    o.traverse((c) => {
      const mesh = c as THREE.Mesh;
      if (!mesh.isMesh) return;
      this.add(mesh.geometry, toLambert(Array.isArray(mesh.material) ? mesh.material[0] : mesh.material), new THREE.Matrix4().multiplyMatrices(m, mesh.matrixWorld));
    });
  }
  build(parent: THREE.Object3D, cast = true) {
    for (const [mat, list] of this.g) {
      const mesh = new THREE.Mesh(mergeGeometries(list, false), mat);
      mesh.castShadow = cast; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false;
      parent.add(mesh);
    }
    this.g.clear();
  }
}

// ---------------- strands: box-section tube along a path, rebuilt in place ----------------
// chain-link template (MAT pass): a stadium-shaped ring tube in link space (x along the chain, y in the ring plane,
// z across), NS centre-line samples x NR tube sides, smooth normals (clean ink silhouettes, no facet creases)
const LNS = 16, LNR = 6;
type LinkT = { p: Float32Array; n: Float32Array; idx: number[]; pitch: number };
const linkTemplate = (h: number): LinkT => {
  const ow = h * 0.85, rb = ow * 0.14, ol = ow * 1.62, rc = ow / 2 - rb, hl = ol / 2 - rb - rc;
  const p = new Float32Array(LNS * LNR * 3), n = new Float32Array(LNS * LNR * 3), idx: number[] = [];
  for (let j = 0; j < LNS; j++) {
    const th = (2 * Math.PI * (j + 0.5)) / LNS, nx = Math.cos(th), ny = Math.sin(th);
    const cx = rc * nx + Math.sign(nx) * hl, cy = rc * ny;
    for (let k = 0; k < LNR; k++) {
      const ph = (2 * Math.PI * k) / LNR, cp = Math.cos(ph), sp = Math.sin(ph), o = (j * LNR + k) * 3;
      p[o] = cx + rb * cp * nx; p[o + 1] = cy + rb * cp * ny; p[o + 2] = rb * sp;
      n[o] = cp * nx; n[o + 1] = cp * ny; n[o + 2] = sp;
      const a = j * LNR + k, b = j * LNR + ((k + 1) % LNR), c = ((j + 1) % LNS) * LNR + ((k + 1) % LNR), d = ((j + 1) % LNS) * LNR + k;
      idx.push(a, d, c, a, c, b); // outward winding
    }
  }
  return { p, n, idx, pitch: ol - 4 * rb };
};

export class Strand {
  mesh: THREE.Mesh;
  private pos: Float32Array; private nor: Float32Array; private uv: Float32Array;
  private lt: LinkT | null = null; private maxLinks = 0;
  constructor(public n: number, public w: number, public h: number, mat: THREE.Material, public tile = 1, cast = true) {
    const g = new THREE.BufferGeometry();
    if (CHAIN_MATS.has(mat)) {
      // link mode: up to maxLinks interlocking links laid along the path every frame (draw range = links used)
      const lt = (this.lt = linkTemplate(h)), nv = LNS * LNR;
      this.maxLinks = 440;
      this.pos = new Float32Array(this.maxLinks * nv * 3); this.nor = new Float32Array(this.maxLinks * nv * 3); this.uv = new Float32Array(this.maxLinks * nv * 2);
      const idx = new Uint32Array(this.maxLinks * lt.idx.length);
      for (let l = 0; l < this.maxLinks; l++) for (let i = 0; i < lt.idx.length; i++) idx[l * lt.idx.length + i] = lt.idx[i] + l * nv;
      g.setAttribute("position", new THREE.BufferAttribute(this.pos, 3));
      g.setAttribute("normal", new THREE.BufferAttribute(this.nor, 3));
      g.setAttribute("uv", new THREE.BufferAttribute(this.uv, 2));
      g.setIndex(new THREE.BufferAttribute(idx, 1));
      g.setDrawRange(0, 0);
    } else {
      this.pos = new Float32Array(n * 12); this.nor = new Float32Array(n * 12); this.uv = new Float32Array(n * 8);
      g.setAttribute("position", new THREE.BufferAttribute(this.pos, 3));
      g.setAttribute("normal", new THREE.BufferAttribute(this.nor, 3));
      g.setAttribute("uv", new THREE.BufferAttribute(this.uv, 2));
      const idx: number[] = [];
      for (let i = 0; i < n - 1; i++) for (let k = 0; k < 4; k++) {
        const a = i * 4 + k, b = i * 4 + ((k + 1) % 4), c = (i + 1) * 4 + ((k + 1) % 4), d = (i + 1) * 4 + k;
        idx.push(a, b, c, a, c, d);
      }
      g.setIndex(idx);
    }
    this.mesh = new THREE.Mesh(g, mat);
    this.mesh.frustumCulled = false; this.mesh.castShadow = cast; this.mesh.receiveShadow = true;
  }
  private T = new THREE.Vector3(); private S = new THREE.Vector3(); private N = new THREE.Vector3();
  /** link mode: links every `pitch` along the polyline, centred, alternating ring plane (vertical / horizontal) */
  private setLinks(pts: THREE.Vector3[], lt: LinkT) {
    const { T, S, N } = this, nv = LNS * LNR;
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
    const total = cum[cum.length - 1], count = Math.max(0, Math.min(this.maxLinks, Math.floor(total / lt.pitch)));
    const s0 = (total - (count - 1) * lt.pitch) / 2;
    let seg = 1;
    for (let l = 0; l < count; l++) {
      const s = s0 + l * lt.pitch;
      while (seg < pts.length - 1 && cum[seg] < s) seg++;
      const a = pts[seg - 1], b = pts[seg], u = (s - cum[seg - 1]) / Math.max(1e-6, cum[seg] - cum[seg - 1]);
      const px = a.x + (b.x - a.x) * u, py = a.y + (b.y - a.y) * u, pz = a.z + (b.z - a.z) * u;
      T.subVectors(b, a).normalize();
      S.set(-T.z, 0, T.x); // T x up
      if (S.lengthSq() < 1e-6) S.set(1, 0, 0);
      S.normalize(); N.crossVectors(S, T).normalize();
      const odd = l % 2 === 1;
      // ring plane: (T, N) for even links, (T, S) for odd links; z (thickness) across it
      const yx = odd ? S.x : N.x, yy = odd ? S.y : N.y, yz = odd ? S.z : N.z;
      const zx = odd ? -N.x : S.x, zy = odd ? -N.y : S.y, zz = odd ? -N.z : S.z;
      const base = l * nv * 3;
      for (let v = 0; v < nv * 3; v += 3) {
        const x = lt.p[v], y = lt.p[v + 1], z = lt.p[v + 2], o = base + v;
        this.pos[o] = px + T.x * x + yx * y + zx * z;
        this.pos[o + 1] = py + T.y * x + yy * y + zy * z;
        this.pos[o + 2] = pz + T.z * x + yz * y + zz * z;
        const nx = lt.n[v], ny = lt.n[v + 1], nz = lt.n[v + 2];
        this.nor[o] = T.x * nx + yx * ny + zx * nz;
        this.nor[o + 1] = T.y * nx + yy * ny + zy * nz;
        this.nor[o + 2] = T.z * nx + yz * ny + zz * nz;
      }
    }
    const g = this.mesh.geometry;
    g.setDrawRange(0, count * lt.idx.length);
    g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true;
  }
  set(pts: THREE.Vector3[]) {
    if (this.lt) { this.setLinks(pts, this.lt); return; }
    const { T, S, N } = this;
    let len = 0;
    for (let i = 0; i < this.n; i++) {
      const p = pts[Math.min(i, pts.length - 1)];
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
      T.subVectors(b, a).normalize();
      S.crossVectors(T, V(0, 1, 0));
      if (S.lengthSq() < 1e-6) S.set(1, 0, 0);
      S.normalize(); N.crossVectors(S, T).normalize();
      if (i) len += p.distanceTo(pts[Math.min(i - 1, pts.length - 1)]);
      for (let k = 0; k < 4; k++) {
        const sx = k === 0 || k === 3 ? -1 : 1, sy = k < 2 ? -1 : 1, j = (i * 4 + k) * 3;
        this.pos[j] = p.x + S.x * sx * this.w / 2 + N.x * sy * this.h / 2;
        this.pos[j + 1] = p.y + S.y * sx * this.w / 2 + N.y * sy * this.h / 2;
        this.pos[j + 2] = p.z + S.z * sx * this.w / 2 + N.z * sy * this.h / 2;
        const nx = S.x * sx + N.x * sy, ny = S.y * sx + N.y * sy, nz = S.z * sx + N.z * sy, nl = Math.hypot(nx, ny, nz);
        this.nor[j] = nx / nl; this.nor[j + 1] = ny / nl; this.nor[j + 2] = nz / nl;
        this.uv[(i * 4 + k) * 2] = k / 4; this.uv[(i * 4 + k) * 2 + 1] = len / this.tile;
      }
    }
    const g = this.mesh.geometry;
    g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true; g.attributes.uv.needsUpdate = true;
  }
}

// ---------------- set dressing around the lens ----------------
/** a sight line of the film: from the lens toward the shot's subject, `len` along d (d has unit forward component) */
export type Ray = { o: THREE.Vector3; d: THREE.Vector3; len: number; core: boolean };
let sight: Ray[] = [];
/** does any sight line pass through this box? (centre lines only for small props, so they can still frame a shot) */
const inTheWay = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, coreOnly = false) => {
  for (const { o, d, len, core } of sight) {
    if (coreOnly && !core) continue;
    let t0 = 0, t1 = len;
    for (const [oo, dd, a, b] of [[o.x, d.x, x0, x1], [o.y, d.y, y0, y1], [o.z, d.z, z0, z1]]) {
      if (Math.abs(dd) < 1e-9) { if (oo < a || oo > b) t0 = Infinity; continue; }
      const ta = (a - oo) / dd, tb = (b - oo) / dd;
      t0 = Math.max(t0, Math.min(ta, tb)); t1 = Math.min(t1, Math.max(ta, tb));
    }
    if (t0 <= t1) return true;
  }
  return false;
};

// ---------------- cartoon vegetation (MAT pass) ----------------
// Kenney's faceted low-poly trees and box hedges -> rounded storybook shapes: clustered smooth spheres for canopies
// (the two-tone sun term gives each lobe a lit cap and a cool belly), tapered trunks, rounded-box hedges. Smooth
// normals mean the world ink draws clean silhouettes and lobe-to-lobe folds instead of a crease on every facet.
type VegKind = "round" | "fat" | "tall" | "cone" | "bush" | "hedge";
const VEG: Record<string, VegKind> = {
  tree_oak: "round", tree_default: "round", tree_detailed: "round", tree_fat: "fat", "tree-high-round": "tall", tree: "tall",
  tree_cone: "cone", plant_bushLarge: "bush", plant_bushDetailed: "bush", plant_bush: "bush", hedge: "hedge",
};
const LEAF = ["#5aa83c", "#4c9a37", "#69b545", "#55a243", "#3f8f3c"];
/** canopy paint (equal px per metre on a unit sphere: 256 around x 128 pole to pole): light crown, darker belly,
 *  soft leaf-clump dabs (kept low contrast: the two-tone sun term does the main modelling) */
const leafTex = (i: number) => ctex("leafHD" + i, 256, 128, (g, r) => {
  const base = new THREE.Color(LEAF[i]), top = base.clone().offsetHSL(0.012, 0.03, 0.08), bot = base.clone().offsetHSL(-0.015, 0.0, -0.08);
  const gr = g.createLinearGradient(0, 0, 0, 128);
  gr.addColorStop(0, "#" + top.getHexString()); gr.addColorStop(0.42, "#" + base.getHexString()); gr.addColorStop(1, "#" + bot.getHexString());
  g.fillStyle = gr; g.fillRect(0, 0, 256, 128);
  for (let k = 0; k < 46; k++) {
    const x = r() * 256, y = 10 + r() * 108, rad = 5 + r() * 9, light = y < 64 ? r() < 0.7 : r() < 0.25;
    for (const ox of [-256, 0, 256]) {
      g.strokeStyle = light ? "rgba(225,255,170,0.22)" : "rgba(20,70,30,0.2)"; g.lineWidth = 2.5; g.lineCap = "round";
      g.beginPath(); g.arc(x + ox, y + rad * 0.6, rad, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
    }
  }
});
const leafMat = (i: number) => lam("leafHD" + i, () => ({ map: leafTex(i) }));
const barkMat = () => lam("barkHD", () => ({ color: "#8f5d3b" }));
const vegGeo = new Map<string, THREE.BufferGeometry>();
const lobeGeo = (q: number) => {
  const k = "lobe" + q;
  let g = vegGeo.get(k);
  if (!g) { g = new THREE.SphereGeometry(1, [20, 14, 10][q], [14, 10, 7][q]); vegGeo.set(k, g); }
  return g;
};
const trunkGeo = () => {
  let g = vegGeo.get("trunk");
  if (!g) { g = new THREE.CylinderGeometry(0.6, 1, 1, 10, 1, true).translate(0, 0.5, 0); vegGeo.set("trunk", g); }
  return g;
};
/** rounded box (exact: inner box + radius), unit size along x, smooth normals; used for hedges */
const hedgeGeo = () => {
  let g = vegGeo.get("hedge");
  if (!g) {
    g = new THREE.BoxGeometry(1, 1, 1, 18, 10, 10);
    const p = g.attributes.position as THREE.BufferAttribute, n = g.attributes.normal as THREE.BufferAttribute;
    // per-axis rounding radii in unit space (~0.35 m at the ends, ~0.45 m on top / sides at 3.3 x 1.56 x 1.17 m);
    // flat bottom (it sits on the lawn)
    const R = [0.106, 0.29, 0.385], v = new THREE.Vector3(), e = new THREE.Vector3(), q = [0, 0, 0];
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i);
      for (let a = 0; a < 3; a++) {
        const c = v.getComponent(a), lim = a === 1 && c < 0 ? 0.5 : 0.5 - R[a];
        q[a] = THREE.MathUtils.clamp(c, -lim, lim); e.setComponent(a, (c - q[a]) / R[a]);
      }
      const L = e.length();
      if (L < 1e-6) continue;
      e.divideScalar(L);
      p.setXYZ(i, q[0] + e.x * R[0], q[1] + e.y * R[1], q[2] + e.z * R[2]);
      const nn = new THREE.Vector3(e.x / R[0], e.y / R[1], e.z / R[2]).normalize();
      n.setXYZ(i, nn.x, nn.y, nn.z);
    }
    g.translate(0, 0.5, 0);
    vegGeo.set("hedge", g);
  }
  return g;
};
const yawQ = (a: number) => new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), a);
/** half-width of a cartoon plant of kind k and height h (for the sight-line test) */
const vegRad = (k: VegKind, h: number) => (k === "hedge" ? 1.7 : k === "bush" ? 0.85 * h : k === "tall" ? 0.2 * h : k === "cone" ? 0.27 * h : k === "fat" ? 0.44 * h : 0.39 * h);
/** add one cartoon plant to a batch: base at (x, y, z), height h, q = lobe detail (0 near .. 2 far) */
const addVeg = (b: Batch, k: VegKind, x: number, y: number, z: number, h: number, seed: number, q = 0) => {
  const r = rng(Math.abs(Math.floor(seed)) % 200000 + 7), U = (a: number, c: number) => a + (c - a) * r();
  const leaf = leafMat(k === "cone" ? 4 : k === "hedge" ? 1 : Math.floor(r() * 4)), lobe = lobeGeo(q), yaw = r() * 6.28;
  const put = (px: number, py: number, pz: number, rad: number, sy = 0.9) =>
    b.add(lobe, leaf, new THREE.Matrix4().compose(V(x + px, y + py, z + pz), yawQ(r() * 6.28), V(rad, rad * sy, rad)));
  const trunk = (th: number, tr: number) =>
    b.add(trunkGeo(), barkMat(), new THREE.Matrix4().compose(V(x, y - 0.15, z), yawQ(yaw), V(tr, th + 0.15, tr)));
  const ring = (n: number, dist: number, r0: number, r1: number, cy: number, dy: number) => {
    const a0 = r() * 6.28;
    for (let i = 0; i < n; i++) {
      const a = a0 + (i * 6.28) / n + U(-0.35, 0.35), dd = dist * U(0.85, 1.12);
      put(Math.cos(a) * dd, cy + U(-dy, dy), Math.sin(a) * dd, U(r0, r1));
    }
  };
  if (k === "round" || k === "fat") {
    const f = k === "fat";
    trunk((f ? 0.4 : 0.48) * h, 0.055 * h);
    const cy = (f ? 0.58 : 0.64) * h;
    put(0, cy, 0, (f ? 0.29 : 0.26) * h);
    ring(f ? 5 : 4, (f ? 0.22 : 0.18) * h, (f ? 0.19 : 0.17) * h, (f ? 0.23 : 0.21) * h, cy - 0.05 * h, 0.04 * h);
    put(U(-0.05, 0.05) * h, cy + (f ? 0.15 : 0.17) * h, U(-0.05, 0.05) * h, (f ? 0.19 : 0.17) * h);
  } else if (k === "tall") {
    trunk(0.34 * h, 0.045 * h);
    put(0, 0.47 * h, 0, 0.17 * h, 1.3);
    put(U(-0.03, 0.03) * h, 0.65 * h, U(-0.03, 0.03) * h, 0.15 * h, 1.3);
    put(0, 0.82 * h, 0, 0.11 * h, 1.25);
    ring(3, 0.1 * h, 0.1 * h, 0.12 * h, 0.55 * h, 0.06 * h);
  } else if (k === "cone") {
    trunk(0.2 * h, 0.05 * h);
    put(0, 0.3 * h, 0, 0.26 * h, 0.62);
    put(0, 0.5 * h, 0, 0.2 * h, 0.66);
    put(0, 0.68 * h, 0, 0.14 * h, 0.75);
    put(0, 0.84 * h, 0, 0.08 * h, 1.0);
  } else if (k === "bush") {
    put(0, 0.46 * h, 0, 0.5 * h);
    ring(3, 0.42 * h, 0.32 * h, 0.38 * h, 0.32 * h, 0.04 * h);
  } else { // hedge segment, 3.3 m along local x
    b.add(hedgeGeo(), leaf, new THREE.Matrix4().compose(V(x, y - 0.06, z), new THREE.Quaternion(), V(3.3, h + 0.06, Math.max(0.9, h * 0.78))));
  }
};

// ---------------- painted cloth banner (MAT round 3) ----------------
// The Kenney banner is one flat face of the saturated colour atlas: in golden light it kept a uniform, hot red and
// read as pasted on. Ours is a hanging cloth with real folds (smooth normals, so the two-tone light rolls across
// them), a swallow-tail hem, a muted crimson (sat ~-25 %) with an ochre border and a diamond like the tower flags.
const BANNER_COL: Record<string, string> = { "banner-red": "#b8553a", "banner-green": "#4f8a5a" }; // warm red: no purple in shade
const FOLD = 0.27, CLOTH_W = 1.1, CLOTH_H = 2.6; // fold period across the cloth, cloth size (m)
const bannerTex = (col: string) => ctex("bannerHD" + col, 256, 700, (g) => {
  const W = 256, H = 700, base = new THREE.Color(col);
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, "#" + base.clone().offsetHSL(0, 0, 0.04).getHexString()); gr.addColorStop(1, "#" + base.clone().offsetHSL(0, 0, -0.06).getHexString());
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let x = 0; x < W; x++) { // painted fold shading, in phase with the geometry folds
    const s = Math.sin((x / W) * (CLOTH_W / FOLD) * Math.PI * 2);
    g.fillStyle = s > 0 ? `rgba(255,235,215,${0.1 * s})` : `rgba(60,15,15,${-0.12 * s})`; g.fillRect(x, 0, 1, H);
  }
  g.fillStyle = "#" + base.clone().offsetHSL(0, -0.05, -0.12).getHexString(); g.fillRect(0, 0, W, 54); // top hem
  g.strokeStyle = "#d1aa5c"; g.lineWidth = 9; g.strokeRect(20, 66, W - 40, H - 86);                 // ochre border
  g.strokeStyle = "rgba(60,30,20,0.45)"; g.lineWidth = 2; g.strokeRect(14, 60, W - 28, H - 74); g.strokeRect(26, 72, W - 52, H - 98);
  g.fillStyle = "#d1aa5c"; g.fillRect(0, 46, W, 8);
  const cx = W / 2, cy = 250; // emblem: diamond (the tower flags' motif) on a light disc
  g.fillStyle = "#efe2c2"; g.beginPath(); g.arc(cx, cy, 62, 0, Math.PI * 2); g.fill();
  g.strokeStyle = "rgba(60,30,20,0.55)"; g.lineWidth = 3; g.stroke();
  g.fillStyle = "#d1aa5c"; g.beginPath(); g.moveTo(cx, cy - 46); g.lineTo(cx + 34, cy); g.lineTo(cx, cy + 46); g.lineTo(cx - 34, cy); g.closePath(); g.fill();
  g.strokeStyle = "rgba(60,30,20,0.6)"; g.lineWidth = 2.5; g.stroke();
});
const bannerGeo = () => {
  let geo = vegGeo.get("banner");
  if (!geo) {
    const w = CLOTH_W, hh = CLOTH_H, notch = 0.42;
    geo = new THREE.PlaneGeometry(w, hh, 16, 20).translate(0, -hh / 2, 0); // top edge at y = 0
    const p = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), t = -y / hh; // 0 top .. 1 bottom
      p.setY(i, y + notch * (1 - Math.abs(x) / (w / 2)) * t * t);                              // swallow-tail hem
      p.setZ(i, (0.025 + 0.055 * t) * Math.sin((x / FOLD) * Math.PI * 2 + 0.6) + 0.04 * t * t); // folds deepen downwards
    }
    geo.computeVertexNormals();
    vegGeo.set("banner", geo);
  }
  return geo;
};
/** gonfalon on a pole where the Kenney banner plate stood: its plate hung 0.4 x scale beside the placement point,
 *  facing local +-x, so the pole goes there (same framing) and the cloth faces that way */
const bannerProp = (b: Batch, name: string, x0: number, y: number, z0: number, h: number, yaw0: number) => {
  const off = 0.4 * (h / 0.84), x = x0 + Math.cos(yaw0) * off, z = z0 - Math.sin(yaw0) * off, yaw = yaw0 + Math.PI / 2;
  if (inTheWay(x - 0.7, x + 0.7, y, y + h, z - 0.7, z + 0.7, true)) return;
  const col = BANNER_COL[name] ?? "#b4524b";
  const M = (px: number, py: number, pz: number) => new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z).multiply(new THREE.Matrix4().makeTranslation(px, py, pz));
  const pole = lam("bannerPole", () => ({ color: "#6e4b33" })), gold = lam("bannerGold", () => ({ color: "#c9a24e" }));
  b.add(new THREE.CylinderGeometry(0.045, 0.06, h, 10).translate(0, h / 2, 0), pole, M(0, 0, 0));
  b.add(new THREE.SphereGeometry(0.1, 14, 10), gold, M(0, h + 0.06, 0));
  b.add(new THREE.CylinderGeometry(0.03, 0.03, CLOTH_W + 0.2, 8).rotateZ(Math.PI / 2), pole, M(0, h - 0.18, 0.06));
  for (const s of [-1, 1]) b.add(new THREE.SphereGeometry(0.045, 10, 8), gold, M(s * (CLOTH_W / 2 + 0.12), h - 0.18, 0.06));
  b.add(bannerGeo(), lam("bannerHD" + col, () => ({ map: bannerTex(col), side: THREE.DoubleSide })), M(0, h - 0.2, 0.1));
};

// ---------------- Kenney props ----------------
const boxes = new Map<THREE.Object3D, THREE.Box3>();
/** place a Kenney model with its base on y, scaled to height h (left out when it would stand in front of the lens).
 *  Trees, bushes and hedges are drawn as cartoon vegetation, banners as painted cloth instead (MAT pass). */
export const prop = (b: Batch, kit: Kit, name: string, x: number, y: number, z: number, h: number, yaw = 0) => {
  if (name.startsWith("banner")) { bannerProp(b, name, x, y, z, h, yaw); return; }
  const vk = VEG[name];
  if (vk) {
    const rad = vegRad(vk, h);
    if (inTheWay(x - rad, x + rad, y, y + h, z - rad, z + rad, true)) return;
    const d = Math.hypot(x, z);
    addVeg(b, vk, x, y, z, h, x * 92.7 + z * 31.3 + yaw * 1000, d > 200 ? 2 : Math.abs(z) > 45 && d > 60 ? 1 : 0);
    return;
  }
  const o = kit[name];
  if (!o) return;
  let box = boxes.get(o);
  if (!box) { box = new THREE.Box3().setFromObject(o); boxes.set(o, box); }
  const s = h / Math.max(0.01, box.max.y - box.min.y), r = Math.max(box.max.x - box.min.x, box.max.z - box.min.z) * s * 0.5;
  if (inTheWay(x - r, x + r, y, y + h, z - r, z + r, true)) return;
  b.addObject(o, new THREE.Matrix4().compose(V(x, y - box.min.y * s, z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), yaw), V(s, s, s)));
};

/** a Kenney model as its own object (two-tone materials), base at y = 0, scaled to height h (no sight-line test:
 *  used for the CAM agent's FOREGROUND framing objects, which are meant to stand in front of the lens) */
export const kitClone = (kit: Kit, name: string, h: number): THREE.Object3D | null => {
  const vk = VEG[name];
  if (vk) { // cartoon plant as its own object (MAT pass), base at y = 0
    const vb = new Batch(), grp = new THREE.Group();
    addVeg(vb, vk, 0, 0, 0, h, name.length * 977 + h * 131, 0);
    vb.build(grp, false);
    grp.traverse((x) => { const m = x as THREE.Mesh; if (m.isMesh) { m.castShadow = false; m.receiveShadow = true; m.matrixAutoUpdate = true; } });
    return grp;
  }
  const o = kit[name];
  if (!o) return null;
  let box = boxes.get(o);
  if (!box) { box = new THREE.Box3().setFromObject(o); boxes.set(o, box); }
  const c = o.clone(true), s = h / Math.max(0.01, box.max.y - box.min.y);
  c.traverse((x) => {
    const m = x as THREE.Mesh;
    if (m.isMesh) { m.material = toLambert(Array.isArray(m.material) ? m.material[0] : m.material); m.castShadow = false; m.receiveShadow = true; }
  });
  const g = new THREE.Group();
  c.position.y = -box.min.y * s; c.scale.setScalar(s);
  g.add(c);
  return g;
};

// ---------------- houses ----------------
type Style = { wall: string; shutter: string; roof: string; timber?: boolean; brick?: boolean };
// MAT pass: warm ochre / cream / sandstone / salmon walls + one blue-grey (the old pinks, whites and grey-blues read
// lavender: the two-tone shade multiplies by a blue-violet, so a near-neutral albedo turns lilac on every shaded face)
// round 3: saturation -35 % on every wall (neutral warm grey / beige; the salmon became a warm greige)
// round 4: the pale greiges still read lavender-grey in shade -> a muted brick / cream / ochre / terracotta spread
const STYLES: Style[] = [
  { wall: "#ecd9b0", shutter: "#6b4a2c", roof: "#c4654a" },   // cream
  { wall: "#dcae66", shutter: "#3f6a4a", roof: "#b85a42" },   // ochre
  { wall: "#c9805e", shutter: "#5a3b2a", roof: "#c4654a" },   // terracotta plaster
  { wall: "#e8c9a0", shutter: "#3f5a6a", roof: "#b05540" },   // warm sand
  { wall: "#d9a77a", shutter: "#6b4a2c", roof: "#c86a4a" },   // salmon ochre
  { wall: "#f0e2c4", shutter: "#7a3a2c", roof: "#b85a42" },   // limewash
  { wall: "#e2b884", shutter: "#3f6a4a", roof: "#c4654a" },   // straw
  { wall: "#d49470", shutter: "#5a3b2a", roof: "#b05540" },   // pink-terracotta
]
const roofMat = (col: string) => lam("roof" + col, () => ({ map: roofHD(col, col === "#8f97a8"), side: THREE.DoubleSide }));

/** gabled house: front facade (local +z) at width w, depth d, wall height h, ridge along local x (left out if it blocks a shot) */
export const house = (b: Batch, x: number, z: number, yaw: number, w: number, d: number, h: number, si: number, y = D0, force = false) => {
  const across = Math.abs(Math.sin(yaw)) > 0.5, hx = (across ? d : w) / 2 + 0.6, hz = (across ? w : d) / 2 + 0.6;
  if (!force && inTheWay(x - hx, x + hx, y, y + h + d * 0.42 + 1.2, z - hz, z + hz)) return;
  const st = STYLES[si % STYLES.length];
  const m = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z);
  const front = lam(`hf${si}_${w}_${h}`, () => ({ map: facadeHD(`hf${si}_${w}_${h}`, w, h, { ...st, door: true }) }));
  const side = lam(`hs${si}_${h}`, () => ({ map: facadeHD(`hs${si}_${h}`, 8, h, st) }));
  const wall = lam("wall" + st.wall, () => ({ color: st.brick ? "#c8643f" : st.wall }));
  const hw = w / 2, hd = d / 2, rh = d * 0.2, o = 0.45;
  b.add(quad(V(-hw, 0, hd), V(hw, 0, hd), V(hw, h, hd), V(-hw, h, hd)), front, m);
  b.add(quad(V(hw, 0, -hd), V(-hw, 0, -hd), V(-hw, h, -hd), V(hw, h, -hd)), side, m);
  b.add(quad(V(-hw, 0, -hd), V(-hw, 0, hd), V(-hw, h, hd), V(-hw, h, -hd)), side, m);
  b.add(quad(V(hw, 0, hd), V(hw, 0, -hd), V(hw, h, -hd), V(hw, h, hd)), side, m);
  b.add(tri(V(-hw, h, -hd), V(-hw, h, hd), V(-hw, h + rh, 0)), wall, m);
  b.add(tri(V(hw, h, hd), V(hw, h, -hd), V(hw, h + rh, 0)), wall, m);
  const ru = (w + 2 * o) / 4, rv = Math.hypot(hd + o, rh) / 4, rm = roofMat(st.roof);
  b.add(quad(V(-hw - o, h - 0.25, hd + o), V(hw + o, h - 0.25, hd + o), V(hw + o, h + rh, 0), V(-hw - o, h + rh, 0), ru, rv), rm, m);
  b.add(quad(V(hw + o, h - 0.25, -hd - o), V(-hw - o, h - 0.25, -hd - o), V(-hw - o, h + rh, 0), V(hw + o, h + rh, 0), ru, rv), rm, m);
  const cx = hw * 0.45 * (si % 2 ? 1 : -1);
  houseDetail(b, m, w, d, h, rh, cx);
};

// round 4: real 3D relief on every house (was a flat window-textured box): stone plinth, cornice under the eaves,
// window sills + lintel hoods matching facadeHD's window layout, front door step + door hood, chimney cap and pot
const UB = new THREE.BoxGeometry(1, 1, 1);
const trimM = () => lam("trimStone", () => ({ color: "#efe3c8" }));
const capM = () => lam("chimCap", () => ({ color: "#9a8778" }));
const plinthM = () => lam("plinthHD", () => ({ map: stoneHD("copeHD") }));
const ub = (b: Batch, mat: THREE.Material, m: THREE.Matrix4, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) =>
  b.add(UB, mat, m.clone().multiply(new THREE.Matrix4().compose(V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), new THREE.Quaternion(), V(x1 - x0, y1 - y0, z1 - z0))));
const houseDetail = (b: Batch, m: THREE.Matrix4, w: number, d: number, h: number, rh: number, chx: number) => {
  const hw = w / 2, hd = d / 2, tm = trimM(), floors = Math.max(1, Math.floor(h / 2.8));
  b.add(boxGeo(V(-hw - 0.07, -0.05, -hd - 0.07), V(hw + 0.07, 0.45, hd + 0.07), 2), plinthM(), m);          // plinth
  ub(b, tm, m, -hw - 0.12, hw + 0.12, h - 0.52, h - 0.25, hd, hd + 0.17);                                   // cornice front
  ub(b, tm, m, -hw - 0.12, hw + 0.12, h - 0.52, h - 0.25, -hd - 0.17, -hd);                                 // cornice back
  for (const s of [-1, 1]) ub(b, tm, m, s < 0 ? -hw - 0.17 : hw, s < 0 ? -hw : hw + 0.17, h - 0.52, h - 0.25, -hd - 0.12, hd + 0.12);
  // windows: facadeHD puts nWin = floor(width / 2.2) per floor at (i + 0.5) / nWin, sill line fl * 2.8 + 0.9 m
  const wins = (len: number, door: boolean, at: (u: number) => [number, number], out: [number, number]) => {
    const n = Math.max(1, Math.floor(len / 2.2));
    for (let fl = 0; fl < floors; fl++) for (let i = 0; i < n; i++) {
      const [px, pz] = at((i + 0.5) / n), yb = fl * 2.8 + 0.9;
      if (door && fl === 0 && i === Math.floor(n / 2)) {
        const along = (k: number) => [px + out[1] * k, pz - out[0] * k] as const; // along the wall (perpendicular to out)
        const [ax, az] = along(-0.82), [bx, bz] = along(0.82), [cx2, cz2] = along(-0.78), [dx2, dz2] = along(0.78);
        ub(b, plinthM(), m, Math.min(ax, bx, ax + out[0] * 0.5), Math.max(ax, bx, ax + out[0] * 0.5), 0, 0.2, Math.min(az, bz, az + out[1] * 0.5), Math.max(az, bz, az + out[1] * 0.5)); // step
        ub(b, tm, m, Math.min(cx2, dx2, cx2 + out[0] * 0.34), Math.max(cx2, dx2, cx2 + out[0] * 0.34), 2.3, 2.44, Math.min(cz2, dz2, cz2 + out[1] * 0.34), Math.max(cz2, dz2, cz2 + out[1] * 0.34)); // hood
        continue;
      }
      if (fl === 0) continue; // shop fronts: no sill / hood
      for (const [y0, y1, dep, half] of [[yb - 0.12, yb - 0.02, 0.12, 0.48], [yb + 1.04, yb + 1.14, 0.08, 0.45]] as const) {
        const ax = px - out[1] * half, az = pz + out[0] * half, bx = px + out[1] * half, bz = pz - out[0] * half;
        ub(b, tm, m, Math.min(ax, bx, ax + out[0] * dep), Math.max(ax, bx, ax + out[0] * dep), y0, y1, Math.min(az, bz, az + out[1] * dep), Math.max(az, bz, az + out[1] * dep));
      }
    }
  };
  wins(w, true, (u) => [-hw + u * w, hd], [0, 1]);            // front (+z), u from -x to +x
  wins(8, false, (u) => [hw - u * w, -hd], [0, -1]);          // back: side texture (8 m layout) stretched over w
  wins(8, false, (u) => [-hw, -hd + u * d], [-1, 0]);         // left side (-x): side texture is always the 8 m layout
  wins(8, false, (u) => [hw, hd - u * d], [1, 0]);            // right side (+x)
  void chx; void capM;
};

// ---------------- painted extras ----------------
const chapelTex = () => ctex("chapel", 512, 512, (g) => {
  g.fillStyle = "#e9e0cc"; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "rgba(0,0,0,.06)"; for (let y = 0; y < 512; y += 32) g.fillRect(0, y, 512, 2);
  for (const cx of [128, 384]) {
    g.fillStyle = "#33406b"; g.strokeStyle = "rgba(40,30,40,.85)"; g.lineWidth = 6;
    g.beginPath(); g.moveTo(cx - 40, 430); g.lineTo(cx - 40, 190); g.arc(cx, 190, 40, Math.PI, 0); g.lineTo(cx + 40, 430); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "rgba(160,200,255,.35)"; g.fillRect(cx - 30, 200, 16, 220);
    g.strokeStyle = "#d9c9a0"; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, 160); g.lineTo(cx, 430); g.moveTo(cx - 40, 300); g.lineTo(cx + 40, 300); g.stroke();
  }
});
const clockTex = () => ctex("clock", 256, 256, (g) => {
  g.fillStyle = "#f7f1e1"; g.strokeStyle = "#221f2e"; g.lineWidth = 12;
  g.beginPath(); g.arc(128, 128, 112, 0, 7); g.fill(); g.stroke();
  g.lineCap = "round";
  for (let i = 0; i < 12; i++) { const a = (i * Math.PI) / 6; g.lineWidth = 8; g.beginPath(); g.moveTo(128 + 80 * Math.cos(a), 128 + 80 * Math.sin(a)); g.lineTo(128 + 96 * Math.cos(a), 128 + 96 * Math.sin(a)); g.stroke(); }
  g.lineWidth = 12; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 62); g.stroke();
  g.lineWidth = 9; g.beginPath(); g.moveTo(128, 128); g.lineTo(178, 150); g.stroke();
});
/** round 4: St George's cross (England, 1831): white field, red cross (the old red + yellow diamond read as Vietnam's flag) */
export const flagTex = () => ctex("flagStGeorge", 256, 160, (g) => {
  g.fillStyle = "#f4f0e6"; g.fillRect(0, 0, 256, 160);
  g.fillStyle = "#c8323a"; g.fillRect(0, 62, 256, 36); g.fillRect(110, 0, 36, 160);
  g.fillStyle = "rgba(120,100,90,0.10)"; g.fillRect(0, 150, 256, 10); // soft hem shade
});

// ---------------- town ----------------
const inPark = (x: number, z: number) => z < 0 && x > 46 && x < 96 && z > -100 && z < -49;
const inMill = (_x: number, _z: number) => false;
export const inPalace = (x: number, z: number) => z < -32 && z > -60 && x > 9 && x < 51;
const inColos = (x: number, z: number) => Math.hypot((x - COLOS[0]) / (COL_A + 22), (z - COLOS[2]) / (COL_B + 22)) < 1;
const inParis = (x: number, z: number) => Math.abs(x - PARIS[0]) < 60 && Math.abs(z - PARIS[2]) < 60;
const freeOf = (x: number, z: number) => !inPalace(x, z) && !inColos(x, z) && !inParis(x, z);
/** Parliament grounds on the near bank, west of the bridge (no houses or quay trees there) */
export const inParl = (x: number, z: number) => z < -34 && z > -47 && x > -72 && x < -15;
const inChurch = (x: number, z: number) => (z > 0 && x > 10 && x < 38 && z > 46 && z < 84) || (z > 0 && x > 86 && x < 110 && z > 60 && z < 84);

export const buildTown = (root: THREE.Object3D, kit: Kit, rays: Ray[] = []) => {
  const b = new Batch(), r = rng(11);
  sight = rays;
  const pick = <T,>(a: T[]) => a[Math.floor(r() * a.length) % a.length];
  for (const bank of [-1, 1]) {
    const away = bank > 0 ? Math.PI : 0; // fronts face the river
    // riverfront rows, fronts on the quay at |z| = 36.5
    for (const sx of [-1, 1]) {
      let x = 8.5;
      while (x < 134) {
        const w = pick([7, 9]), h = pick([7, 8.4, 9.8]), cx = sx * (x + w / 2), cz = bank * 40.5;
        const si = Math.floor(r() * 8);
        if (!inParl(cx, cz) && freeOf(cx, cz)) house(b, cx, cz, away, w, 8, h, si);
        x += w + (r() < 0.25 ? 2.5 : 0.25);
      }
    }
    // main street, fronts on |x| = 6
    for (const sx of [-1, 1]) {
      let z = 46;
      while (z < 150) {
        const w = pick([7, 9]), h = pick([7, 8.4, 9.8]);
        if (!inChurch(sx * 10, bank * (z + w / 2)) && !inParl(sx * 10, bank * (z + w / 2))) house(b, sx * 10, bank * (z + w / 2), sx < 0 ? Math.PI / 2 : -Math.PI / 2, w, 8, h, Math.floor(r() * 8));
        z += w + (r() < 0.2 ? 3 : 0.3);
      }
    }
    // back rows
    for (const zf of [52, 66, 80, 96]) for (const sx of [-1, 1]) {
      let x = 17 + r() * 4;
      while (x < 124) {
        const w = pick([7, 9]), h = pick([7, 8.4, 9.8]), cx = sx * (x + w / 2), cz = bank * (zf + 4 + r() * 2);
        if (r() > 0.22 && !inPark(cx, cz) && !inMill(cx, cz) && !inChurch(cx, cz) && !inParl(cx, cz) && freeOf(cx, cz)) house(b, cx, cz, away, w, 8, h, Math.floor(r() * 8));
        x += w + 1 + r() * 4;
      }
    }
  }
  // far-bank temple (where the church stood) and the near-bank palace
  temple(b, 15, 33, 58, 80, 1.4, 6.5, 6, -1);
  palace(b);
  romanBridge(b);
  jars(b, JARS);
  fullonica(b);
  tannery(b);
  parisSet(b);
  colosseum(b);
  // hills around the valley
  const hill = new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2);
  const hm = [lam("hillA", () => ({ color: "#78b257" })), lam("hillB", () => ({ color: "#6aa24e" })), lam("hillC", () => ({ color: "#8bbf63" }))];
  ([[-360, 250, 190, 52, 120], [140, 380, 240, 64, 140], [430, 150, 170, 48, 130], [-440, -130, 190, 44, 150], [-90, -390, 250, 58, 140],
    [320, -330, 210, 54, 130], [520, -60, 160, 40, 120], [-560, 60, 200, 46, 140]] as const).forEach(([x, z, sx, sy, sz], i) =>
    b.add(hill, hm[i % 3], new THREE.Matrix4().compose(V(x, D0 - 2, z), new THREE.Quaternion(), V(sx, sy, sz))));
  // trees: quays, gardens, valley, hilltops
  const trees = ["tree_cone", "tree_cone", "tree_fat", "tree_cone", "tree-high-round", "tree_oak"];
  for (const bank of [-1, 1]) for (let x = -130; x <= 130; x += 22) if (Math.abs(x) > 12 && !(bank < 0 && x > -100 && x < 0) && freeOf(x, bank * 33.6)) prop(b, kit, pick(trees), x + r() * 4, D0, bank * 33.6, 7 + r() * 2.5, r() * 6);
  for (let i = 0; i < 140; i++) {
    const x = (r() - 0.5) * 520, z = (r() < 0.5 ? -1 : 1) * (48 + r() * 220);
    if (inPark(x, z) || inMill(x, z) || inChurch(x, z) || inParl(x, z) || Math.abs(x) < 16 || !freeOf(x, z)) continue;
    prop(b, kit, pick(trees), x, D0, z, 7 + r() * 4, r() * 6);
  }
  for (let i = 0; i < 60; i++) {
    const a = r() * Math.PI * 2, d = 230 + r() * 160;
    if (freeOf(Math.cos(a) * d * 1.3, Math.sin(a) * d)) prop(b, kit, pick(["tree_cone", "tree_default", "tree_oak"]), Math.cos(a) * d * 1.3, D0, Math.sin(a) * d, 12 + r() * 6, r() * 6);
  }
  // quay furniture
  for (const bank of [-1, 1]) {
    for (let x = -126; x <= 126; x += 12) if (Math.abs(x) > 5) prop(b, kit, "lantern", x, D0, bank * 31.0, 2.8);
    prop(b, kit, "banner-red", 5.4, D0, bank * 31.6, 3.6, bank > 0 ? Math.PI : 0);
  }
  prop(b, kit, "stall-red", -14, D0, -34, 3.2);
  prop(b, kit, "stall-green", -21.5, D0, -34.4, 3.2, 0.1);
  // round 4: this cart sat blurred in shot 11's bottom-left corner (lens at 14, 10.5, -47) as a grey "mushroom"
  // (bed + handle + wheel); moved 3.5 m along the quay, out of that frame, still dressing the market
  prop(b, kit, "cart", 17.0, D0, -34.0, 2.2, 1.2);
  prop(b, kit, "stall-bench", 20, D0, -32.2, 1.0);
  prop(b, kit, "stall-green", 16, D0, 34, 3.2, Math.PI);
  prop(b, kit, "stall-red", 23.5, D0, 34.3, 3.2, Math.PI);
  prop(b, kit, "cart", -15, D0, 33.6, 2.2, 2.4);

  prop(b, kit, "canoe", -19, 0.02, 27.6, 0.7, 1.5);
  prop(b, kit, "canoe", 31, 0.02, -28.2, 0.7, -1.4);
  for (let i = 0; i < 14; i++) prop(b, kit, "lily_large", (r() - 0.5) * 120, 0.03, (r() < 0.5 ? -1 : 1) * (27.2 + r() * 2.2), 0.08, r() * 6);
  // park around the swing (near bank, x 50..92, z -96..-56)
  for (const [n, x, z, h] of [["tree_oak", 58, -66, 9.5], ["tree_fat", 84, -64, 8], ["tree_detailed", 54, -84, 9], ["tree_default", 88, -86, 9],
    ["tree_oak", 79, -95, 10], ["tree-high-round", 61, -94, 9], ["tree_default", 92, -73, 8.5]] as const) prop(b, kit, n, x, D0, z, h, x);
  for (let x = 50; x < 92; x += 3.2) prop(b, kit, "hedge", x, D0, -57, 1.5);
  for (const [x, z] of [[62, -76], [77, -71], [66, -82], [75, -80], [57, -73]]) prop(b, kit, pick(["plant_bushLarge", "plant_bushDetailed", "plant_bush"]), x, D0, z, 1.3);
  // flowers only (inked grass tufts read as green boxes), and none inside the swing's 4 m circle
  for (let i = 0; i < 26; i++) {
    const f = pick(["flower_redA", "flower_yellowA", "flower_purpleA"]), x = 56 + r() * 30, z = -60 - r() * 32;
    if (Math.hypot(x - 70, z + 75) > 4) prop(b, kit, f, x, D0, z, 0.5);
  }
  prop(b, kit, "stall-bench", 76.5, D0, -79.5, 1.0, Math.PI);
  prop(b, kit, "lantern", 64.5, D0, -71, 2.8);
  for (const hz of HEROES) house(b, hz.x, FRONT_Z - 4, 0, hz.w, 8, hz.h, hz.si, D0, true);
  b.build(root);
  sight = [];
};

// ================= "The Smell That Saved London" additions =================
/** gothic Parliament front: one 6 m bay x 15 m tile (warm sandstone, buttresses, two pointed windows per floor) */
const gothicTex = (key: string, bays = 1, door = false) => {
  const t = ctex(key, 384 * bays, 960, (g, r) => {
    const PX = 64, W = 384 * bays, H = 960;
    g.fillStyle = "#d9bf86"; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 40 * bays; i++) { g.fillStyle = `rgba(${r() > 0.5 ? "255,240,210" : "140,100,60"},0.06)`; g.fillRect(r() * W, r() * H, 20 + r() * 60, 10 + r() * 30); }
    g.fillStyle = "rgba(120,90,50,0.18)"; for (let y = 0; y < H; y += 26) g.fillRect(0, y, W, 2);
    for (let k = 0; k < bays; k++) {
      const x0 = k * 384;
      for (const bx of [0, 380]) { g.fillStyle = "#cdb278"; g.fillRect(x0 + bx - 4, 0, 12, H); g.fillStyle = "rgba(90,60,30,0.35)"; g.fillRect(x0 + bx + 6, 0, 3, H); }
      for (const [y0, y1] of [[H - 3.8 * PX, H - 1.2 * PX], [H - 9.0 * PX, H - 5.3 * PX], [H - 12.7 * PX, H - 10.6 * PX]]) {
        for (const cx of [1.6 * PX, 4.4 * PX]) {
          const w = 1.3 * PX, x = x0 + cx - w / 2;
          g.fillStyle = "#e8d3a0"; g.beginPath(); g.moveTo(x - 6, y1 + 6); g.lineTo(x - 6, y0 + w / 2); g.quadraticCurveTo(x + w / 2, y0 - w * 0.55, x + w + 6, y0 + w / 2); g.lineTo(x + w + 6, y1 + 6); g.closePath(); g.fill();
          g.fillStyle = "#34405e"; g.beginPath(); g.moveTo(x, y1); g.lineTo(x, y0 + w / 2); g.quadraticCurveTo(x + w / 2, y0 - w * 0.45, x + w, y0 + w / 2); g.lineTo(x + w, y1); g.closePath(); g.fill();
          g.fillStyle = "rgba(160,190,230,0.35)"; g.fillRect(x + 5, y0 + w * 0.4, 8, y1 - y0 - w * 0.5);
          g.strokeStyle = "#d9c48e"; g.lineWidth = 4; g.beginPath(); g.moveTo(x + w / 2, y0); g.lineTo(x + w / 2, y1); g.moveTo(x, (y0 + y1) / 2 + 10); g.lineTo(x + w, (y0 + y1) / 2 + 10); g.stroke();
          g.fillStyle = "#c9ad74"; g.fillRect(x - 8, y1, w + 16, 8);
        }
      }
      g.fillStyle = "#c9ad74"; g.fillRect(x0, H - 4.45 * PX, 384, 10); g.fillRect(x0, H - 9.8 * PX, 384, 10);
    }
    g.fillStyle = "#cdb278"; for (let x = 0; x < W; x += 32) g.fillRect(x, 0, 18, 20);
    g.fillStyle = "rgba(90,60,30,0.45)"; g.fillRect(0, 24, W, 4);
    if (door) {
      const cx = W / 2, w = 2.6 * PX, y1 = H, y0 = H - 4.2 * PX;
      g.fillStyle = "#e8d3a0"; g.beginPath(); g.moveTo(cx - w / 2 - 10, y1); g.lineTo(cx - w / 2 - 10, y0 + w / 2); g.quadraticCurveTo(cx, y0 - w * 0.6, cx + w / 2 + 10, y0 + w / 2); g.lineTo(cx + w / 2 + 10, y1); g.fill();
      g.fillStyle = "#4a2a22"; g.beginPath(); g.moveTo(cx - w / 2, y1); g.lineTo(cx - w / 2, y0 + w / 2); g.quadraticCurveTo(cx, y0 - w * 0.5, cx + w / 2, y0 + w / 2); g.lineTo(cx + w / 2, y1); g.fill();
      g.fillStyle = "#1e1418"; g.fillRect(cx - 3, y0 + 20, 6, y1 - y0 - 20);
    }
  });
  t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true;
  return t;
};
const PX0 = -80, PX1 = -14, PZ0 = -58, PZ1 = -38, PH = 15;
const parliament = (b: Batch) => {
  const front = lam("parlFront", () => ({ map: gothicTex("parlFront") }));
  const door = lam("parlDoor", () => ({ map: gothicTex("parlDoor", 1, true) }));
  const stoneM = lam("parlStone", () => ({ color: "#d4b97e" }));
  const slate = lam("parlSlate", () => ({ map: roofHD("#7d8798", true), side: THREE.DoubleSide }));
  const y0 = D0, y1 = D0 + PH, n = (PX1 - PX0) / 6;
  // front in bays: the door bay at x -50..-44 gets its own tile
  for (let k = 0; k < n; k++) {
    const xa = PX0 + k * 6, xb = xa + 6, isDoor = Math.abs(xa + 3 - DOORX) < 1;
    b.add(quad(V(xa, y0, PZ1), V(xb, y0, PZ1), V(xb, y1, PZ1), V(xa, y1, PZ1), 1, 1), isDoor ? door : front);
  }
  b.add(quad(V(PX1, y0, PZ0), V(PX0, y0, PZ0), V(PX0, y1, PZ0), V(PX1, y1, PZ0), n, 1), front);
  b.add(quad(V(PX0, y0, PZ0), V(PX0, y0, PZ1), V(PX0, y1, PZ1), V(PX0, y1, PZ0), 20 / 6, 1), front);
  b.add(quad(V(PX1, y0, PZ1), V(PX1, y0, PZ0), V(PX1, y1, PZ0), V(PX1, y1, PZ1), 20 / 6, 1), front);
  // pitched slate roof + ridge cresting
  b.add(quad(V(PX0, y1, PZ1), V(PX1, y1, PZ1), V(PX1, y1 + 5, (PZ0 + PZ1) / 2), V(PX0, y1 + 5, (PZ0 + PZ1) / 2), 16, 2), slate);
  b.add(quad(V(PX1, y1, PZ0), V(PX0, y1, PZ0), V(PX0, y1 + 5, (PZ0 + PZ1) / 2), V(PX1, y1 + 5, (PZ0 + PZ1) / 2), 16, 2), slate);
  b.add(tri(V(PX0, y1, PZ0), V(PX0, y1, PZ1), V(PX0, y1 + 5, (PZ0 + PZ1) / 2)), stoneM);
  b.add(tri(V(PX1, y1, PZ1), V(PX1, y1, PZ0), V(PX1, y1 + 5, (PZ0 + PZ1) / 2)), stoneM);
  // plinth + string course + pinnacles along the front
  b.add(boxGeo(V(PX0 - 0.1, y0 - 0.05, PZ1 - 0.1), V(PX1 + 0.1, y0 + 0.5, PZ1 + 0.12), 2), plinthM());
  for (let k = 0; k <= n; k++) {
    const x = PX0 + k * 6;
    b.add(boxGeo(V(x - 0.45, y0, PZ1 - 0.2), V(x + 0.45, y1 + 2.2, PZ1 + 0.45), 0), stoneM);
    const cap = new THREE.ConeGeometry(0.62, 2.6, 4); cap.rotateY(Math.PI / 4);
    b.add(cap, slate, new THREE.Matrix4().makeTranslation(x, y1 + 3.5, PZ1 + 0.12));
  }
  // first-floor balcony over the terrace (the MPs lean out here)
  b.add(boxGeo(V(-74, BALCY - 0.28, PZ1), V(-20, BALCY, PZ1 + 1.15), 2), stoneM);
  for (let x = -73.7; x <= -20.2; x += 0.55) b.add(boxGeo(V(x - 0.06, BALCY, PZ1 + 1.0), V(x + 0.06, BALCY + 0.85, PZ1 + 1.12)), stoneM);
  b.add(boxGeo(V(-74, BALCY + 0.85, PZ1 + 0.95), V(-20, BALCY + 1.0, PZ1 + 1.17)), stoneM);
  // clock tower beside the bridge
  const tower = lam("clockTower", () => ({ map: gothicTex("ctower") }));
  const tx0 = -12.5, tx1 = -6.5, tz0 = -47, tz1 = -41, th = 40;
  b.add(quad(V(tx0, y0, tz1), V(tx1, y0, tz1), V(tx1, y0 + th, tz1), V(tx0, y0 + th, tz1), 1, th / 15), tower);
  b.add(quad(V(tx1, y0, tz0), V(tx0, y0, tz0), V(tx0, y0 + th, tz0), V(tx1, y0 + th, tz0), 1, th / 15), tower);
  b.add(quad(V(tx0, y0, tz0), V(tx0, y0, tz1), V(tx0, y0 + th, tz1), V(tx0, y0 + th, tz0), 1, th / 15), tower);
  b.add(quad(V(tx1, y0, tz1), V(tx1, y0, tz0), V(tx1, y0 + th, tz0), V(tx1, y0 + th, tz1), 1, th / 15), tower);
  b.add(boxGeo(V(tx0 - 0.5, y0 + th, tz0 - 0.5), V(tx1 + 0.5, y0 + th + 7, tz1 + 0.5), 2), stoneM);
  const clk = lam("clock", () => ({ map: clockTex(), alphaTest: 0.5 }));
  const cy = y0 + th + 3.5, cxm = (tx0 + tx1) / 2, czm = (tz0 + tz1) / 2;
  b.add(quad(V(cxm - 2.6, cy - 2.6, tz1 + 0.52), V(cxm + 2.6, cy - 2.6, tz1 + 0.52), V(cxm + 2.6, cy + 2.6, tz1 + 0.52), V(cxm - 2.6, cy + 2.6, tz1 + 0.52)), clk);
  b.add(quad(V(tx1 + 0.52, cy - 2.6, czm + 2.6), V(tx1 + 0.52, cy - 2.6, czm - 2.6), V(tx1 + 0.52, cy + 2.6, czm - 2.6), V(tx1 + 0.52, cy + 2.6, czm + 2.6)), clk);
  const spire = new THREE.ConeGeometry(5.2, 14, 4); spire.rotateY(Math.PI / 4);
  b.add(spire, slate, new THREE.Matrix4().makeTranslation(cxm, y0 + th + 7 + 7, czm));
  // great square tower at the far end
  const vx0 = -92, vx1 = -80, vz0 = -58, vz1 = -44, vh = 34;
  b.add(quad(V(vx0, y0, vz1), V(vx1, y0, vz1), V(vx1, y0 + vh, vz1), V(vx0, y0 + vh, vz1), 2, vh / 15), front);
  b.add(quad(V(vx1, y0, vz1), V(vx1, y0, vz0), V(vx1, y0 + vh, vz0), V(vx1, y0 + vh, vz1), 14 / 6, vh / 15), front);
  b.add(quad(V(vx0, y0, vz0), V(vx0, y0, vz1), V(vx0, y0 + vh, vz1), V(vx0, y0 + vh, vz0), 14 / 6, vh / 15), front);
  b.add(boxGeo(V(vx0 - 0.3, y0 + vh, vz0 - 0.3), V(vx1 + 0.3, y0 + vh + 1.2, vz1 + 0.3), 2), stoneM);
  for (const [x, z] of [[vx0, vz0], [vx0, vz1], [vx1, vz0], [vx1, vz1]]) {
    b.add(boxGeo(V(x - 0.7, y0 + vh, z - 0.7), V(x + 0.7, y0 + vh + 4, z + 0.7)), stoneM);
    const c = new THREE.ConeGeometry(1.0, 3.6, 4); c.rotateY(Math.PI / 4);
    b.add(c, slate, new THREE.Matrix4().makeTranslation(x, y0 + vh + 5.8, z));
  }
  // terrace table with papers (shots 6, 10)
  b.add(boxGeo(V(TABLE_X - 2.4, D0 + 0.95, -33.95), V(TABLE_X + 2.4, D0 + 1.05, -33.25)), lam("tableTop", () => ({ color: "#8a5a34" })));
  for (const x of [-2.2, 2.2]) for (const z of [-33.85, -33.35]) b.add(boxGeo(V(TABLE_X + x - 0.05, D0, z - 0.05), V(TABLE_X + x + 0.05, D0 + 0.95, z + 0.05)), lam("tableLeg", () => ({ color: "#6b4226" })));
  for (const [x, w] of [[-1.6, 0.5], [-0.5, 0.42], [0.7, 0.5], [1.7, 0.4]]) b.add(boxGeo(V(TABLE_X + x - w / 2, D0 + 1.05, -33.85), V(TABLE_X + x + w / 2, D0 + 1.07, -33.45)), lam("paper", () => ({ color: "#f3ead6" })));
};
export const DOORX = -47, BALCY = D0 + 4.85, TABLE_X = -40;

/** sewer outfalls in the near river wall (brick ring + dark mouth) */
const outlets = (b: Batch) => {
  const br = lam("outletBrick", () => ({ map: rep(brick(), 2, 1) })), hole = lam("outletHole", () => ({ color: "#1c1416" }));
  for (const [x, y] of [[14, 1.6], [30, 1.6], [52, 1.6], [-24, 1.6], [-62, 1.6], [-110, 1.6]]) {
    const ring = new THREE.CylinderGeometry(0.95, 0.95, 0.9, 20, 1, true); ring.rotateX(Math.PI / 2);
    b.add(ring, br, new THREE.Matrix4().makeTranslation(x, y, -29.75));
    const lip = new THREE.TorusGeometry(0.98, 0.16, 8, 24);
    b.add(lip, br, new THREE.Matrix4().makeTranslation(x, y, -29.3));
    const d = new THREE.CircleGeometry(0.95, 20);
    b.add(d, hole, new THREE.Matrix4().makeTranslation(x, y, -29.95));
  }
};
/** cast-iron street pump (the handle is a separate mesh in world.ts) */
const pumpBase = (b: Batch) => {
  const iron = lam("pumpIron", () => ({ color: "#3f4656" })), stoneM = plinthM();
  const [x, z] = [2.8, -64];
  b.add(boxGeo(V(x - 0.55, D0, z - 0.55), V(x + 0.55, D0 + 0.25, z + 0.55), 2), stoneM);
  b.add(new THREE.CylinderGeometry(0.2, 0.26, 1.7, 14).translate(0, 0.85, 0), iron, new THREE.Matrix4().makeTranslation(x, D0 + 0.25, z));
  b.add(new THREE.SphereGeometry(0.27, 14, 10), iron, new THREE.Matrix4().makeTranslation(x, D0 + 2.05, z));
  b.add(new THREE.CylinderGeometry(0.06, 0.07, 0.55, 10).rotateX(Math.PI / 2 - 0.3).translate(0, 0, 0.25), iron, new THREE.Matrix4().makeTranslation(x, D0 + 1.25, z));
  b.add(boxGeo(V(x - 0.45, D0, z + 0.45), V(x + 0.45, D0 + 0.45, z + 1.05), 2), stoneM);
};
export const pumpHandle = () => {
  const g = new THREE.Group(), iron = lam("pumpIron", () => ({ color: "#3f4656" }));
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 1.1, 8), iron); bar.rotation.z = Math.PI / 2 - 0.5; bar.position.set(0.45, 0.28, 0);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), iron); knob.position.set(0.92, 0.55, 0);
  g.add(bar, knob); g.position.set(2.8, D0 + 1.75, -64);
  g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  return g;
};
/** white drapes soaked in bleach over the first-floor windows (toggled per shot) */
export const curtainsGroup = () => {
  const g = new THREE.Group();
  const tex = ctex("drape", 128, 384, (c) => {
    c.fillStyle = "#f4f1e8"; c.fillRect(0, 0, 128, 384);
    for (let x = 8; x < 128; x += 22) { const gr = c.createLinearGradient(x, 0, x + 22, 0); gr.addColorStop(0, "rgba(150,160,190,0.0)"); gr.addColorStop(0.5, "rgba(150,160,190,0.35)"); gr.addColorStop(1, "rgba(150,160,190,0.0)"); c.fillStyle = gr; c.fillRect(x, 0, 22, 384); }
    c.fillStyle = "rgba(170,190,160,0.25)"; c.fillRect(0, 300, 128, 84);
    c.clearRect(0, 372, 128, 12); for (let x = 0; x < 128; x += 32) { c.fillStyle = "#f4f1e8"; c.beginPath(); c.arc(x + 16, 370, 16, 0, Math.PI); c.fill(); }
  });
  const m = lam("drapeM", () => ({ map: tex, side: THREE.DoubleSide, alphaTest: 0.5 }));
  const geo = new THREE.PlaneGeometry(1.55, 4.1, 1, 6);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) pos.setZ(i, 0.06 * Math.sin((pos.getY(i) + 2) * 2.1));
  geo.computeVertexNormals();
  for (let x = PX0; x < PX1 - 1; x += 6) for (const cx of [1.6, 4.4]) {
    const c = new THREE.Mesh(geo, m); c.position.set(x + cx, D0 + 7.15, PZ1 + 0.06); c.receiveShadow = true; g.add(c);
  }
  return g;
};
/** the new brick sewer under construction on the east quay, with spoil heaps (toggled per shot) */
export const tunnelGroup = () => {
  const g = new THREE.Group();
  const br = lam("tunnelBrick", () => ({ map: rep(brick(), 6, 2), side: THREE.DoubleSide }));
  const dark = lam("tunnelIn", () => ({ color: "#2a1c1e", side: THREE.BackSide }));
  const cyl = new THREE.CylinderGeometry(1.8, 1.8, 14, 40, 1, true); cyl.rotateZ(Math.PI / 2);
  const inner = new THREE.CylinderGeometry(1.55, 1.55, 14.02, 40, 1, true); inner.rotateZ(Math.PI / 2);
  const a = new THREE.Mesh(cyl, br), bIn = new THREE.Mesh(inner, dark);
  for (const m of [a, bIn]) { m.position.set(30, D0 + 0.6, -33.2); m.castShadow = true; m.receiveShadow = true; g.add(m); }
  const ringG = new THREE.TorusGeometry(1.68, 0.14, 8, 40); ringG.rotateY(Math.PI / 2);
  for (const x of [23, 37]) { const r = new THREE.Mesh(ringG, br); r.position.set(x, D0 + 0.6, -33.2); g.add(r); }
  const dirt = lam("spoil", () => ({ color: "#8a6440" }));
  const hill = new THREE.SphereGeometry(1, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2);
  for (const [x, z, sx, sy, sz] of [[21.5, -34.6, 1.8, 1.1, 1.4], [38.6, -35.4, 2.2, 1.4, 1.5], [33.5, -36.2, 1.4, 0.8, 1.0], [25.5, -36.0, 1.2, 0.7, 0.9]])
    { const h = new THREE.Mesh(hill, dirt); h.position.set(x, D0, z); h.scale.set(sx, sy, sz); h.castShadow = true; h.receiveShadow = true; g.add(h); }
  return g;
};

// ================= "Britain Taxed Sunlight" additions =================
export type BrickItem = { h: number; fl: number; i: number; mesh: THREE.Mesh };
/** one brick panel per hero window (scaled up from the sill as it is laid) + plain wall over the windows a new home never had */
export const brickOverlays = () => {
  const g = new THREE.Group(), items: BrickItem[] = [];
  const bm = lam("bricksIn", () => ({ map: rep(brick(), 0.55, 0.8) }));
  const geo = new THREE.PlaneGeometry(1.08, 1.47).translate(0, 0.735, 0);
  HEROES.forEach((hz, h) => {
    const floors = Math.max(1, Math.floor(hz.h / 2.8));
    for (let fl = 0; fl < floors; fl++) for (let i = 0; i < 4; i++) {
      if (fl === 0 && i === 2) continue; // door
      const absent = ABSENT(h, fl, i);
      const m = new THREE.Mesh(geo, absent ? lam("absentWall" + hz.si, () => ({ color: STYLES[hz.si % STYLES.length].wall })) : bm);
      m.position.set(hz.x + WIN_X[i], D0 + fl * 2.8 + 0.9 - 0.09, FRONT_Z + 0.035);
      m.receiveShadow = true;
      if (absent) {
        // shutters too: a wider wall patch
        m.scale.set(2.05, 1.0, 1);
      } else items.push({ h, fl, i, mesh: m });
      g.add(m);
    }
  });
  return { g, items };
};
/** ladder leaning on the first hero house under its first-floor window (hook shot) */
export const ladderGroup = () => {
  const g = new THREE.Group(), wood = lam("ladderWood", () => ({ color: "#9a6a3c" }));
  const x = HEROES[0].x + WIN_X[1], bot = V(0, D0, FRONT_Z + 1.0), top = V(0, D0 + 4.0, FRONT_Z + 0.1);
  for (const dx of [-0.32, 0.32]) {
    const a = bot.clone().setX(x + dx), b2 = top.clone().setX(x + dx), len = a.distanceTo(b2);
    const r = new THREE.Mesh(new THREE.BoxGeometry(0.08, len, 0.08), wood);
    r.position.copy(a).add(b2).multiplyScalar(0.5); r.quaternion.setFromUnitVectors(V(0, 1, 0), b2.clone().sub(a).normalize()); g.add(r);
  }
  for (let k = 1; k < 10; k++) {
    const u = k / 10, p = bot.clone().lerp(top, u);
    const rung = new THREE.Mesh(new THREE.BoxGeometry(0.64, 0.06, 0.06), wood); rung.position.set(x, p.y, p.z); g.add(rung);
  }
  g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  return g;
};
/** a builder's pile of spare bricks beside the third hero house */
export const brickPile = () => {
  const g = new THREE.Group(), r = rng(5);
  const cols = ["#b5543c", "#c4623f", "#a84a36", "#bf5a3a"];
  for (let lv = 0; lv < 4; lv++) for (let k = 0; k < 8 - lv * 2; k++) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.08, 0.12), lam("pileBrick" + (k % 4), () => ({ color: cols[k % 4] })));
    m.position.set(-47.6 + (k % 4) * 0.26 - 0.4 + lv * 0.12 + (r() - 0.5) * 0.04, D0 + 0.04 + lv * 0.085, -35.0 + Math.floor(k / 4) * 0.14 + (r() - 0.5) * 0.03);
    m.rotation.y = (r() - 0.5) * 0.3; m.castShadow = true; m.receiveShadow = true; g.add(m);
  }
  return g;
};
/** the dark room behind the bricked windows: damp plaster, one sealed window leaking light, a table */
export const roomGroup = () => {
  const g = new THREE.Group(); g.position.set(ROOM[0], ROOM[1], ROOM[2]);
  const damp = ctex("dampWall", 512, 512, (c, r) => {
    c.fillStyle = "#b9a98a"; c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 26; i++) { const x = r() * 512, y = 200 + r() * 312, rr = 30 + r() * 80; const gr = c.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(80,100,70,0.45)"); gr.addColorStop(1, "rgba(80,100,70,0)"); c.fillStyle = gr; c.fillRect(0, 0, 512, 512); }
    c.fillStyle = "rgba(60,45,35,0.18)"; for (let y = 0; y < 512; y += 64) c.fillRect(0, y, 512, 2);
  });
  damp.wrapS = damp.wrapT = THREE.RepeatWrapping; damp.repeat.set(2, 1);
  const wallM = lam("dampWallM", () => ({ map: damp, side: THREE.DoubleSide }));
  const floorM = lam("roomFloor", () => ({ map: rep(planksHD(), 1.2, 1.2) }));
  const ceilM = lam("roomCeil", () => ({ color: "#6b5a48", side: THREE.DoubleSide }));
  const W2 = 3.2, D2 = 3.2, H2 = 3.1;
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, ry = 0, rx = 0) => {
    const me = new THREE.Mesh(geo, m); me.position.set(x, y, z); me.rotation.set(rx, ry, 0); me.castShadow = true; me.receiveShadow = true; g.add(me); return me;
  };
  add(new THREE.PlaneGeometry(2 * W2, 2 * D2), floorM, 0, 0.01, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(2 * W2, 2 * D2), ceilM, 0, H2, 0, 0, Math.PI / 2);
  add(new THREE.PlaneGeometry(2 * W2, H2), wallM, 0, H2 / 2, -D2);
  add(new THREE.PlaneGeometry(2 * W2, H2), wallM, 0, H2 / 2, D2, Math.PI);
  add(new THREE.PlaneGeometry(2 * D2, H2), wallM, -W2, H2 / 2, 0, Math.PI / 2);
  add(new THREE.PlaneGeometry(2 * D2, H2), wallM, W2, H2 / 2, 0, -Math.PI / 2);
  // the sealed window: brick panel in a wooden frame, thin bright cracks of daylight
  add(new THREE.BoxGeometry(1.3, 1.6, 0.08), lam("winFrame", () => ({ color: "#6b4226" })), 1.0, 1.75, -D2 + 0.03);
  add(new THREE.PlaneGeometry(1.1, 1.4), lam("bricksRoom", () => ({ map: rep(brick(), 0.55, 0.8) })), 1.0, 1.75, -D2 + 0.08);
  const crack = new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 2.8, 2.0) });
  for (const [x, y, w, hh] of [[0.62, 1.4, 0.02, 0.5], [1.2, 2.1, 0.5, 0.02], [1.38, 1.6, 0.02, 0.4], [0.8, 2.3, 0.3, 0.02]]) {
    const c = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), crack); c.position.set(x, y, -D2 + 0.09); g.add(c);
  }
  // table + bench
  const wood = lam("roomWood", () => ({ color: "#7a4a2a" }));
  add(new THREE.BoxGeometry(1.8, 0.08, 0.9), wood, -0.8, 0.82, -1.4);
  for (const [x, z] of [[-1.6, -1.75], [0, -1.75], [-1.6, -1.05], [0, -1.05]]) add(new THREE.BoxGeometry(0.07, 0.82, 0.07), wood, x, 0.41, z);
  add(new THREE.BoxGeometry(1.6, 0.06, 0.3), wood, -0.8, 0.45, -0.6);
  return g;
};


// ================= "Rome Taxed Pee" additions =================
const marble = () => lam("marble", () => ({ color: "#efe6d4" }));
/** Pompeian hall painted as one backdrop: red panels framed in ochre and black, a marble floor, a bust in a niche,
 *  drawn purple curtains and a hanging oil lamp with a warm glow. No lettering. 512 x 984 = 5.2 m x 5.0 m */
const hallTex = () => ctex("palaceHall", 532, 512, (g) => {
  const W = 532, H = 512, PX = W / 5.2;
  const bg = g.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, "#7a2422"); bg.addColorStop(0.7, "#a3342c"); bg.addColorStop(1, "#8a2a26");
  g.fillStyle = bg; g.fillRect(0, 0, W, H);
  g.fillStyle = "#231816"; g.fillRect(0, 0, W, PX * 0.7); // black frieze
  g.fillStyle = "#d9a441"; g.fillRect(0, PX * 0.7, W, PX * 0.08);
  for (let x = PX * 0.3; x < W; x += PX * 0.55) { g.fillStyle = "#c98a3a"; g.beginPath(); g.arc(x, PX * 0.38, PX * 0.12, 0, 7); g.fill(); }
  // dado + marble floor
  g.fillStyle = "#2a1c1a"; g.fillRect(0, H - PX * 1.3, W, PX * 0.55);
  g.fillStyle = "#d9a441"; g.fillRect(0, H - PX * 1.32, W, PX * 0.06);
  for (let i = 0; i < 12; i++) for (let j = 0; j < 3; j++) { g.fillStyle = (i + j) % 2 ? "#e9dcc0" : "#b8a07a"; g.fillRect(i * W / 12, H - PX * 0.75 + j * PX * 0.25, W / 12 + 1, PX * 0.25 + 1); }
  // panels with ochre frames and thin cream lines
  for (const [x0, x1] of [[0.25, 1.55], [3.65, 4.95]]) {
    g.strokeStyle = "#d9a441"; g.lineWidth = PX * 0.08; g.strokeRect(x0 * PX, PX * 1.1, (x1 - x0) * PX, H - PX * 2.6);
    g.strokeStyle = "rgba(255,240,210,0.5)"; g.lineWidth = 2; g.strokeRect(x0 * PX + PX * 0.14, PX * 1.24, (x1 - x0) * PX - PX * 0.28, H - PX * 2.88);
    g.fillStyle = "#e0b04a"; g.beginPath(); g.ellipse((x0 + x1) / 2 * PX, H / 2 - PX * 0.2, PX * 0.22, PX * 0.3, 0, 0, 7); g.fill(); // small medallion
  }
  // central niche with a marble bust on a pedestal
  const cx = W / 2;
  g.fillStyle = "#5a1c1a"; g.beginPath(); g.moveTo(cx - PX * 0.8, H - PX * 1.3); g.lineTo(cx - PX * 0.8, PX * 1.9); g.arc(cx, PX * 1.9, PX * 0.8, Math.PI, 0); g.lineTo(cx + PX * 0.8, H - PX * 1.3); g.fill();
  g.fillStyle = "#e9e2d2"; g.fillRect(cx - PX * 0.32, H - PX * 2.35, PX * 0.64, PX * 1.05); // pedestal
  g.fillStyle = "#cfc6b4"; g.fillRect(cx - PX * 0.4, H - PX * 2.42, PX * 0.8, PX * 0.12);
  g.fillStyle = "#efe8da"; g.beginPath(); g.ellipse(cx, H - PX * 2.62, PX * 0.42, PX * 0.22, 0, Math.PI, 0); g.fill(); // shoulders
  g.beginPath(); g.ellipse(cx, H - PX * 3.0, PX * 0.24, PX * 0.3, 0, 0, 7); g.fill(); // head
  g.strokeStyle = "#5d9a3e"; g.lineWidth = PX * 0.07; g.beginPath(); g.arc(cx, H - PX * 3.0, PX * 0.25, Math.PI * 1.05, Math.PI * 1.95); g.stroke(); // laurel
  g.strokeStyle = "rgba(60,40,30,0.6)"; g.lineWidth = 2; g.beginPath(); g.ellipse(cx, H - PX * 3.0, PX * 0.24, PX * 0.3, 0, 0, 7); g.stroke();
  // warm lamp glow from a hanging bronze lamp
  const lx = cx + PX * 1.35, ly = PX * 1.9;
  const gl = g.createRadialGradient(lx, ly + PX * 0.2, 0, lx, ly + PX * 0.2, PX * 1.8); gl.addColorStop(0, "rgba(255,210,130,0.75)"); gl.addColorStop(0.35, "rgba(255,170,90,0.3)"); gl.addColorStop(1, "rgba(255,150,80,0)");
  g.fillStyle = gl; g.fillRect(0, 0, W, H);
  g.strokeStyle = "#3a2a1a"; g.lineWidth = 2; g.beginPath(); g.moveTo(lx, PX * 0.78); g.lineTo(lx, ly); g.stroke();
  g.fillStyle = "#b07a3a"; g.beginPath(); g.ellipse(lx, ly + PX * 0.08, PX * 0.26, PX * 0.09, 0, 0, 7); g.fill();
  g.fillStyle = "#ffd25a"; g.beginPath(); g.ellipse(lx + PX * 0.22, ly - PX * 0.02, PX * 0.05, PX * 0.11, 0, 0, 7); g.fill();
  // drawn curtains at both edges (deep purple, gathered with gold cords)
  for (const sd of [-1, 1]) {
    const ex = sd < 0 ? 0 : W, inx = sd < 0 ? PX * 0.75 : W - PX * 0.75;
    g.fillStyle = "#5e2a6a"; g.beginPath(); g.moveTo(ex, 0); g.lineTo(inx, 0); g.quadraticCurveTo(inx - sd * PX * 0.45, H * 0.45, ex + sd * -PX * 0.05 + (inx - ex) * 0.35, H * 0.62);
    g.quadraticCurveTo(inx - sd * PX * 0.1, H * 0.85, inx - sd * PX * 0.15, H); g.lineTo(ex, H); g.fill();
    g.strokeStyle = "rgba(255,200,240,0.18)"; g.lineWidth = 6;
    for (let k = 1; k < 4; k++) { const xx = ex + (inx - ex) * (k / 4); g.beginPath(); g.moveTo(xx, 0); g.lineTo(ex + (inx - ex) * 0.35, H * 0.62); g.stroke(); }
    g.fillStyle = "#d9a441"; g.beginPath(); g.ellipse(ex + (inx - ex) * 0.4, H * 0.62, PX * 0.12, PX * 0.07, 0, 0, 7); g.fill();
  }
});
const hallMat = () => { const k = "palaceHallM"; let m = mats.get(k); if (!m) { m = new THREE.MeshBasicMaterial({ map: hallTex(), color: new THREE.Color(0.92, 0.9, 0.88) }); mats.set(k, m); } return m; };
const travert = () => lam("travert", () => ({ map: stoneHD("travertHD", ["#e8d8b4", "#e2d0a8", "#ecdfbe", "#dccaa2"], "#b8a27c") }));
const terra = () => lam("terraJar", () => ({ color: "#c8724a" }));
const woodM = () => lam("romanWood", () => ({ color: "#8a5a34" }));
const darkM = () => lam("romanDark", () => ({ color: "#2e2226" }));
/** fluted column (tapered cylinder, base + capital), feet at y0 */
const column = (b: Batch, x: number, z: number, y0: number, h: number, r = 0.42) => {
  b.add(new THREE.CylinderGeometry(r * 0.88, r, h, 20).translate(0, h / 2, 0), marble(), new THREE.Matrix4().makeTranslation(x, y0, z));
  b.add(boxGeo(V(x - r * 1.35, y0, z - r * 1.35), V(x + r * 1.35, y0 + 0.28, z + r * 1.35)), marble());
  b.add(boxGeo(V(x - r * 1.3, y0 + h - 0.05, z - r * 1.3), V(x + r * 1.3, y0 + h + 0.3, z + r * 1.3)), marble());
  b.add(new THREE.CylinderGeometry(r * 1.15, r * 0.88, 0.3, 20).translate(0, h - 0.2, 0), marble(), new THREE.Matrix4().makeTranslation(x, y0, z));
};
/** temple: podium x0..x1 between zf (front) and zb, columns along the front, pediment + gabled tile roof (ridge along z).
 *  dir -1: front faces -z (far bank), +1: front faces +z */
export const temple = (b: Batch, x0: number, x1: number, zA: number, zB: number, podH: number, colH: number, nCol: number, dir: number) => {
  const zf = dir > 0 ? Math.max(zA, zB) : Math.min(zA, zB), zb = dir > 0 ? Math.min(zA, zB) : Math.max(zA, zB);
  const y0 = D0 + podH, zc = zf - dir * 1.0, top = y0 + colH + 0.3, ent = 1.1, xm = (x0 + x1) / 2, ph = (x1 - x0) * 0.17;
  b.add(boxGeo(V(x0, D0 - 0.1, Math.min(zf, zb)), V(x1, y0, Math.max(zf, zb)), 2), travert());
  for (let k = 0; k < 3; k++) { const z = zf + dir * (k * 0.55), h = y0 - (k + 1) * (podH / 4); b.add(boxGeo(V(x0 + 2, D0 - 0.1, Math.min(z, z + dir * 0.55)), V(x1 - 2, h, Math.max(z, z + dir * 0.55)), 2), travert()); }
  for (let i = 0; i < nCol; i++) column(b, x0 + 1.0 + (i * (x1 - x0 - 2.0)) / (nCol - 1), zc, y0, colH, 0.42 * Math.min(1, colH / 7));
  // side columns
  const nS = Math.max(2, Math.round(Math.abs(zf - zb) / 4.4));
  for (let i = 1; i < nS; i++) for (const x of [x0 + 1.0, x1 - 1.0]) column(b, x, zc - dir * (i * (Math.abs(zf - zb) - 2.0)) / (nS - 1), y0, colH, 0.42 * Math.min(1, colH / 7));
  // cella (inner hall) with a dark door
  const cz0 = zc - dir * 3.4, cz1 = zb + dir * 1.0;
  b.add(boxGeo(V(x0 + 3.2, y0, Math.min(cz0, cz1)), V(x1 - 3.2, y0 + colH, Math.max(cz0, cz1)), 2), travert());
  const dz = cz0 + dir * 0.02, dw = 2.6;
  // the open hall seen through the doorway: a warm-lit painted interior (unlit card, so the portico shade never greys it)
  b.add(quad(V(xm - dw * dir, y0, dz), V(xm + dw * dir, y0, dz), V(xm + dw * dir, y0 + 5.0, dz), V(xm - dw * dir, y0 + 5.0, dz)), hallMat());
  // door frame: travertine jambs + lintel standing proud of the wall
  for (const sx of [-1, 1]) b.add(boxGeo(V(xm + sx * dw - 0.25, y0, Math.min(dz, dz + dir * 0.3)), V(xm + sx * dw + 0.25, y0 + 5.0, Math.max(dz, dz + dir * 0.3))), marble());
  b.add(boxGeo(V(xm - dw - 0.4, y0 + 5.0, Math.min(dz, dz + dir * 0.35)), V(xm + dw + 0.4, y0 + 5.5, Math.max(dz, dz + dir * 0.35))), marble());
  // entablature + pediment + roof
  b.add(boxGeo(V(x0 - 0.2, y0 + colH + 0.3, Math.min(zf, zb) - 0.2), V(x1 + 0.2, top + ent, Math.max(zf, zb) + 0.2), 2, true), marble());
  const zfe = zf + dir * 0.2, zbe = zb - dir * 0.2, ry = top + ent;
  for (const z of [zfe, zbe]) b.add(dir * (z === zfe ? 1 : -1) > 0 ? tri(V(x0 - 0.2, ry, z), V(x1 + 0.2, ry, z), V(xm, ry + ph, z)) : tri(V(x1 + 0.2, ry, z), V(x0 - 0.2, ry, z), V(xm, ry + ph, z)), marble());
  const inset = zfe + dir * 0.03;
  b.add(dir > 0 ? tri(V(x0 + 1.4, ry + 0.3, inset), V(x1 - 1.4, ry + 0.3, inset), V(xm, ry + ph - 0.5, inset)) : tri(V(x1 - 1.4, ry + 0.3, inset), V(x0 + 1.4, ry + 0.3, inset), V(xm, ry + ph - 0.5, inset)), lam("pedInset", () => ({ color: "#d9cdb4" })));
  const disc = new THREE.CircleGeometry(ph * 0.25, 24); if (dir < 0) disc.rotateY(Math.PI);
  b.add(disc, lam("gilt", () => ({ color: "#e8c45a" })), new THREE.Matrix4().makeTranslation(xm, ry + ph * 0.42, inset + dir * 0.02));
  const rm = roofMat("#c4654a"), o = 0.5, L = Math.abs(zfe - zbe) / 4;
  const zlo = Math.min(zfe, zbe), zhi = Math.max(zfe, zbe);
  b.add(quad(V(x0 - o, ry - 0.05, zlo), V(x0 - o, ry - 0.05, zhi), V(xm, ry + ph, zhi), V(xm, ry + ph, zlo), L, (x1 - x0) / 8), rm);
  b.add(quad(V(x1 + o, ry - 0.05, zhi), V(x1 + o, ry - 0.05, zlo), V(xm, ry + ph, zlo), V(xm, ry + ph, zhi), L, (x1 - x0) / 8), rm);
  if (dir < 0) { /* far-bank temple: quads above are wound for +z fronts; double-sided roof material covers it */ }
};
/** the emperor's palace (temple front) east of the bridge, with the treasury chest on the podium */
const palace = (b: Batch) => {
  temple(b, PAL.x0, PAL.x1, PAL.front, PAL.back, POD - D0, PAL.colH, 8, 1);
  const [cx, cy, cz] = CHEST;
  b.add(boxGeo(V(cx - 0.45, cy, cz - 0.3), V(cx + 0.45, cy + 0.5, cz + 0.3)), woodM());
  b.add(boxGeo(V(cx - 0.4, cy + 0.42, cz - 0.25), V(cx + 0.4, cy + 0.5, cz + 0.25)), darkM()); // dark inside
  for (const x of [-0.45, 0.43]) b.add(boxGeo(V(cx + x, cy, cz - 0.31), V(cx + x + 0.02, cy + 0.5, cz + 0.31)), lam("giltBand", () => ({ color: "#d9a43a" })));
  const lid = boxGeo(V(-0.46, 0, -0.04), V(0.46, 0.62, 0.02));
  b.add(lid, woodM(), new THREE.Matrix4().makeRotationX(-1.15).setPosition(cx, cy + 0.5, cz - 0.3));
  // banners between the front columns
  const red = lam("banner", () => ({ color: "#a8322e", side: THREE.DoubleSide }));
  for (const x of [PAL.x0 + 5.2, PAL.x1 - 5.2]) b.add(quad(V(x - 0.7, POD + 2.2, PAL.colZ + 0.5), V(x + 0.7, POD + 2.2, PAL.colZ + 0.5), V(x + 0.7, POD + 6.4, PAL.colZ + 0.5), V(x - 0.7, POD + 6.4, PAL.colZ + 0.5)), red);
};
/** stone arch bridge over the Tiber where the chain bridge stood */
const romanBridge = (b: Batch) => {
  const sh = new THREE.Shape();
  sh.moveTo(-31, -0.6); sh.lineTo(31, -0.6); sh.lineTo(31, D0 + 0.25); sh.lineTo(-31, D0 + 0.25); sh.closePath();
  for (const zc of [-18, -6, 6, 18]) {
    const hole = new THREE.Path(), r = 4.6;
    hole.moveTo(zc - r, -0.6); hole.lineTo(zc + r, -0.6); hole.lineTo(zc + r, 0.9); hole.absarc(zc, 0.9, r, 0, Math.PI, false); hole.lineTo(zc - r, -0.6);
    sh.holes.push(hole);
  }
  const g = new THREE.ExtrudeGeometry(sh, { depth: 6, bevelEnabled: false });
  g.rotateY(-Math.PI / 2); g.translate(-3, 0, 0);
  const uv = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 0.25, uv.getY(i) * 0.25);
  b.add(g, travert());
  for (const x of [-3, 2.6]) b.add(boxGeo(V(x, D0 + 0.25, -31), V(x + 0.4, D0 + 1.05, 31), 2), travert());
  b.add(boxGeo(V(-2.6, D0 + 0.2, -31), V(2.6, D0 + 0.27, 31), 2), lam("cobbleHDb", () => ({ color: "#b8a88c" })));
};
const jarGeo = (() => {
  const pts = [[0.0, 0], [0.16, 0.0], [0.26, 0.06], [0.33, 0.24], [0.35, 0.44], [0.31, 0.64], [0.21, 0.79], [0.12, 0.86], [0.11, 0.95], [0.15, 0.98], [0.13, 1.0], [0.0, 1.0]]
    .map(([r, y]) => new THREE.Vector2(r, y));
  return new THREE.LatheGeometry(pts, 18);
})();
const handleGeo = (() => { const g = new THREE.TorusGeometry(0.1, 0.022, 6, 12, Math.PI); g.rotateZ(-Math.PI / 2); return g; })();
/** add terracotta jars (static batch or a group) */
export const jars = (b: Batch, list: Jar[]) => list.forEach(([x, y, z, h, lean], i) => {
  const m = new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(lean, i * 1.3, lean * 0.5)), V(h, h, h));
  b.add(jarGeo, terra(), m);
  for (const s of [-1, 1]) b.add(handleGeo, terra(), m.clone().multiply(new THREE.Matrix4().makeTranslation(s * 0.13, 0.8, 0).multiply(new THREE.Matrix4().makeScale(s, 1, 1))));
  const mouth = new THREE.CircleGeometry(0.115, 14); mouth.rotateX(-Math.PI / 2);
  b.add(mouth, darkM(), m.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0.985, 0)));
});
/** toga cloth texture: cream with a coloured border stripe */
const togaTex = (col: string, k: number) => ctex("togaCloth" + k, 128, 160, (g) => {
  g.fillStyle = k % 3 === 2 ? "#f3e7cf" : "#f7f1e2"; g.fillRect(0, 0, 128, 160);
  for (let x = 6; x < 128; x += 16) { g.fillStyle = "rgba(150,140,170,0.16)"; g.fillRect(x, 0, 6, 160); }
  g.fillStyle = col; g.fillRect(0, 138, 128, 12);
});
const fullonica = (b: Batch) => {
  const stoneT = lam("tubStone", () => ({ color: "#d8cbb0", side: THREE.DoubleSide })), liq = lam("tubLiquid", () => ({ color: "#e0c85e" }));
  for (const [x, z] of TUBS) {
    b.add(new THREE.CylinderGeometry(TUB_R, TUB_R * 0.94, TUB_H, 32, 1, true).translate(0, TUB_H / 2, 0), stoneT, new THREE.Matrix4().makeTranslation(x, D0, z));
    const rim = new THREE.TorusGeometry(TUB_R, 0.07, 8, 32); rim.rotateX(Math.PI / 2);
    b.add(rim, stoneT, new THREE.Matrix4().makeTranslation(x, D0 + TUB_H, z));
    const disc = new THREE.CircleGeometry(TUB_R - 0.02, 32); disc.rotateX(-Math.PI / 2);
    b.add(disc, liq, new THREE.Matrix4().makeTranslation(x, D0 + TUB_H - 0.16, z));
  }
  // drying lines with togas between poles along the fullonica front
  const xs = [-47.2, -43.0, -38.8], zl = -35.9, yl = D0 + 2.55;
  for (const x of xs) b.add(boxGeo(V(x - 0.06, D0, zl - 0.06), V(x + 0.06, yl + 0.2, zl + 0.06)), woodM());
  b.add(boxGeo(V(xs[0], yl - 0.02, zl - 0.015), V(xs[2], yl + 0.02, zl + 0.015)), lam("rope", () => ({ color: "#d9c9a0" })));
  const cols = ["#7b3a8c", "#b0503c", "#f7f1e2", "#3f6fb5", "#7b3a8c", "#d9a441"];
  for (let i = 0; i < 6; i++) {
    const x = xs[0] + 0.75 + i * 1.32, g = new THREE.PlaneGeometry(1.15, 1.35, 6, 6);
    const pp = g.attributes.position as THREE.BufferAttribute;
    for (let k = 0; k < pp.count; k++) pp.setZ(k, 0.05 * Math.sin(pp.getX(k) * 6 + i) * (0.675 - pp.getY(k)));
    g.computeVertexNormals();
    b.add(g, lam("toga" + i, () => ({ map: togaTex(cols[i], i), side: THREE.DoubleSide })), new THREE.Matrix4().makeTranslation(x, yl - 0.68, zl + 0.02));
  }
};
const hideTex = (k: number) => ctex("hide" + k, 200, 220, (g, r) => {
  g.fillStyle = k ? "#a8743e" : "#8e5c34";
  g.beginPath();
  for (let i = 0; i <= 16; i++) { const a = (i / 16) * Math.PI * 2, rr = 80 + 18 * Math.sin(i * 2.7 + k) + (i % 4 === 0 ? 22 : 0); const x = 100 + rr * Math.cos(a), y = 110 + rr * 1.05 * Math.sin(a); if (i) g.lineTo(x, y); else g.moveTo(x, y); }
  g.closePath(); g.fill();
  g.strokeStyle = "#4a2e1c"; g.lineWidth = 5; g.stroke();
  for (let i = 0; i < 12; i++) { g.fillStyle = "rgba(60,30,10,0.18)"; g.beginPath(); g.arc(30 + r() * 140, 30 + r() * 160, 6 + r() * 14, 0, 7); g.fill(); }
});
const tannery = (b: Batch) => {
  for (const [x, z, k] of [[-66.4, -35.3, 0], [-62.6, -35.5, 1]] as const) {
    for (const dx of [-0.75, 0.75]) b.add(boxGeo(V(x + dx - 0.06, D0, z - 0.06), V(x + dx + 0.06, D0 + 2.3, z + 0.06)), woodM());
    for (const y of [D0 + 0.5, D0 + 2.2]) b.add(boxGeo(V(x - 0.8, y - 0.05, z - 0.05), V(x + 0.8, y + 0.05, z + 0.05)), woodM());
    b.add(new THREE.PlaneGeometry(1.35, 1.55), lam("hideM" + k, () => ({ map: hideTex(k), alphaTest: 0.5, side: THREE.DoubleSide })), new THREE.Matrix4().makeTranslation(x, D0 + 1.35, z + 0.07));
  }
  b.add(new THREE.CylinderGeometry(0.7, 0.66, 0.7, 28, 1, true).translate(0, 0.35, 0), lam("vatWood", () => ({ color: "#7a4a2a", side: THREE.DoubleSide })), new THREE.Matrix4().makeTranslation(-63.9, D0, -33.7));
  const d = new THREE.CircleGeometry(0.68, 28); d.rotateX(-Math.PI / 2);
  b.add(d, lam("vatLiquid", () => ({ color: "#8a6a2e" })), new THREE.Matrix4().makeTranslation(-63.9, D0 + 0.55, -33.7));
};
/** Haussmann facade for the Paris corner (no lettering): cream stone, tall windows, iron balconies, shop band */
const parisTex = () => ctex("parisFacade", 1536, 1024, (g, r) => {
  const W = 1536, H = 1024, PX = W / 30;
  g.fillStyle = "#eadfc6"; g.fillRect(0, 0, W, H);
  g.fillStyle = "rgba(150,130,100,0.25)"; for (let y = 0; y < H; y += PX * 0.4) g.fillRect(0, y, W, 1.5);
  g.fillStyle = "#2f5a3e"; g.fillRect(0, H - PX * 3.6, W, PX * 3.6 - PX * 0.3); // shop band
  for (let x = PX * 1.2; x < W; x += PX * 4.4) { g.fillStyle = "#9cb8c8"; g.fillRect(x, H - PX * 3.2, PX * 3.2, PX * 2.6); g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x + PX * 0.4, H - PX * 3.1, PX * 0.3, PX * 2.4); }
  g.fillStyle = "#c8323a"; for (let x = PX * 1.0; x < W; x += PX * 4.4) { g.beginPath(); g.moveTo(x, H - PX * 3.6); g.lineTo(x + PX * 3.6, H - PX * 3.6); g.lineTo(x + PX * 3.9, H - PX * 2.9); g.lineTo(x - PX * 0.3, H - PX * 2.9); g.fill(); }
  for (let fl = 0; fl < 3; fl++) for (let x = PX * 1.6; x < W; x += PX * 3.3) {
    const y0 = H - PX * (5.4 + fl * 3.4), wh = PX * 2.3, ww = PX * 1.2;
    g.fillStyle = "#4a5a78"; g.fillRect(x, y0 - wh, ww, wh);
    g.fillStyle = "rgba(255,255,255,0.3)"; g.fillRect(x + ww * 0.2, y0 - wh, ww * 0.12, wh);
    g.strokeStyle = "#f4ead6"; g.lineWidth = PX * 0.12; g.strokeRect(x, y0 - wh, ww, wh);
    g.strokeStyle = "#1e1f26"; g.lineWidth = 3; // iron balcony
    g.strokeRect(x - PX * 0.2, y0 - PX * 0.75, ww + PX * 0.4, PX * 0.75);
    for (let k = 0; k <= 8; k++) { g.beginPath(); g.moveTo(x - PX * 0.2 + (k * (ww + PX * 0.4)) / 8, y0 - PX * 0.75); g.lineTo(x - PX * 0.2 + (k * (ww + PX * 0.4)) / 8, y0); g.stroke(); }
  }
  g.fillStyle = "#4a5a6a"; g.fillRect(0, 0, W, PX * 1.2); // mansard
  void r;
});
const parisSet = (b: Batch) => {
  const [px, py, pz] = PARIS;
  b.add(boxGeo(V(px - 18, py - 0.1, pz - 12), V(px + 18, py + 0.02, pz + 14), 1.2), lam("parisCobble", () => ({ color: "#9a948c" })));
  b.add(boxGeo(V(px - 18, py + 0.02, pz - 3.6), V(px + 18, py + 0.18, pz + 14), 2), lam("parisPave", () => ({ color: "#c9c1b2" })));
  b.add(quad(V(px - 15, py, pz - 5), V(px + 15, py, pz - 5), V(px + 15, py + 20, pz - 5), V(px - 15, py + 20, pz - 5)), lam("parisFac", () => ({ map: parisTex() })));
  for (const sx of [-1, 1]) b.add(quad(V(px + sx * 15, py, sx < 0 ? pz + 12 : pz - 5), V(px + sx * 15, py, sx < 0 ? pz - 5 : pz + 12), V(px + sx * 15, py + 20, sx < 0 ? pz - 5 : pz + 12), V(px + sx * 15, py + 20, sx < 0 ? pz + 12 : pz - 5)), lam("parisFac", () => ({ map: parisTex() })));
  // the green iron urinal (vespasienne): curved screen, central column, little roof, finial lantern
  const green = lam("parisGreen", () => ({ color: "#2f6a4a", side: THREE.DoubleSide })), [ux, uz] = [px - 0.6, pz - 1.6], y = py + 0.18;
  b.add(new THREE.CylinderGeometry(1.0, 1.0, 1.55, 36, 1, true, Math.PI * 0.35, Math.PI * 1.55).translate(0, 0.25 + 0.78, 0), green, new THREE.Matrix4().makeTranslation(ux, y, uz));
  for (let k = 0; k < 9; k++) { const a = Math.PI * 0.35 + (k * Math.PI * 1.55) / 8; b.add(boxGeo(V(-0.04, 0, -0.04), V(0.04, 2.35, 0.04)), green, new THREE.Matrix4().makeTranslation(ux + Math.sin(a) * 1.02, y, uz + Math.cos(a) * 1.02)); }
  b.add(new THREE.CylinderGeometry(0.13, 0.16, 3.3, 14).translate(0, 1.65, 0), green, new THREE.Matrix4().makeTranslation(ux, y, uz));
  const roofG = new THREE.SphereGeometry(1.2, 28, 10, 0, Math.PI * 2, 0, Math.PI * 0.32); b.add(roofG, green, new THREE.Matrix4().compose(V(ux, y + 1.95, uz), new THREE.Quaternion(), V(1, 0.6, 1)));
  b.add(new THREE.SphereGeometry(0.2, 14, 10), lam("parisLamp", () => ({ color: "#f3e6b0" })), new THREE.Matrix4().makeTranslation(ux, y + 3.45, uz));
  // street lamp + bistro table
  b.add(new THREE.CylinderGeometry(0.07, 0.1, 4.2, 10).translate(0, 2.1, 0), lam("ironBlack", () => ({ color: "#2a2b33" })), new THREE.Matrix4().makeTranslation(px + 3.4, y, pz + 1.0));
  b.add(boxGeo(V(px + 3.15, y + 4.1, pz + 0.75), V(px + 3.65, y + 4.7, pz + 1.25)), lam("parisLamp", () => ({ color: "#f3e6b0" })));
  b.add(new THREE.CylinderGeometry(0.45, 0.45, 0.05, 20), lam("bistro", () => ({ color: "#c9c1b2" })), new THREE.Matrix4().makeTranslation(px - 3.6, y + 0.75, pz - 0.6));
  b.add(new THREE.CylinderGeometry(0.04, 0.04, 0.75, 8).translate(0, 0.375, 0), lam("ironBlack", () => ({ color: "#2a2b33" })), new THREE.Matrix4().makeTranslation(px - 3.6, y, pz - 0.6));
};
/** Colosseum under construction: travertine outer ring of arches (full height at the back, ragged and low at the
 *  front), sloped seating, arena sand, timber scaffolding on the low side, a treadwheel crane and stone piles */
const colosTex = () => ctex("colosArches", 256, 1024, (g) => {
  const W = 256, H = 1024, PX = H / 24;
  g.fillStyle = "#e6d3a8"; g.fillRect(0, 0, W, H);
  g.fillStyle = "rgba(120,90,50,0.12)"; for (let y = 0; y < H; y += PX * 0.6) g.fillRect(0, y, W, 2);
  for (let tier = 0; tier < 3; tier++) {
    const yb = H - tier * 8 * PX, top = yb - 6.4 * PX, w = W * 0.56, x = (W - w) / 2;
    g.fillStyle = "#4a3a34"; g.beginPath(); g.moveTo(x, yb - PX * 0.5); g.lineTo(x, top + w / 2); g.arc(W / 2, top + w / 2, w / 2, Math.PI, 0); g.lineTo(x + w, yb - PX * 0.5); g.fill();
    g.fillStyle = "rgba(255,200,150,0.12)"; g.fillRect(x + w * 0.1, top + w * 0.6, w * 0.15, yb - top - w);
    g.fillStyle = "#d7c294"; g.fillRect(0, yb - 8 * PX + PX * 0.2, W, PX * 0.6); // cornice
    g.fillStyle = "#d9c69a"; g.fillRect(4, top, PX * 0.7, yb - top); g.fillRect(W - 4 - PX * 0.7, top, PX * 0.7, yb - top); // half columns
  }
});
const colosseum = (b: Batch) => {
  const [cx, cy, cz] = COLOS, N = 72, outer = lam("colosOuter", () => ({ map: colosTex(), side: THREE.DoubleSide }));
  const hAt = (th: number) => { const s = Math.sin(th); return Math.max(4, Math.round((24 - 18 * Math.max(0, Math.min(1, (s + 0.15) / 0.9))) / 2) * 2); };
  const P = (th: number, k: number): [number, number] => [cx + COL_A * k * Math.cos(th), cz + COL_B * k * Math.sin(th)];
  for (let i = 0; i < N; i++) {
    const t0 = (i / N) * Math.PI * 2, t1 = ((i + 1) / N) * Math.PI * 2, h = hAt((t0 + t1) / 2);
    const [x0, z0] = P(t0, 1), [x1, z1] = P(t1, 1);
    b.add(quad(V(x1, cy, z1), V(x0, cy, z0), V(x0, cy + h, z0), V(x1, cy + h, z1), 1, h / 24), outer);
    const [ix0, iz0] = P(t0, 0.9), [ix1, iz1] = P(t1, 0.9);
    b.add(quad(V(x0, cy + h, z0), V(x1, cy + h, z1), V(ix1, cy + h * 0.92, iz1), V(ix0, cy + h * 0.92, iz0)), travert()); // wall top
    const [ax0, az0] = P(t0, 0.56), [ax1, az1] = P(t1, 0.56);
    b.add(quad(V(ix0, cy + h * 0.92, iz0), V(ix1, cy + h * 0.92, iz1), V(ax1, cy + 3.2, az1), V(ax0, cy + 3.2, az0), 1, 6), lam("seats", () => ({ map: rep(stoneHD("seatsHD", ["#d8c7a0", "#cdb98e", "#e0cfaa", "#c9b388"], "#9e875f"), 1, 1) })));
    const [bx0, bz0] = P(t0, 0.55), [bx1, bz1] = P(t1, 0.55);
    b.add(quad(V(bx1, cy, bz1), V(bx0, cy, bz0), V(bx0, cy + 3.2, bz0), V(bx1, cy + 3.2, bz1)), travert());
    // scaffolding on the low (front) side
    if (Math.sin((t0 + t1) / 2) > 0.1 && i % 2 === 0) {
      const [sx, sz] = P(t0, 1.05);
      b.add(boxGeo(V(sx - 0.08, cy, sz - 0.08), V(sx + 0.08, cy + h + 5, sz + 0.08)), woodM());
      for (let y = 2; y < h + 5; y += 2.4) { const [sx2, sz2] = P(t0 + (2 * Math.PI * 2) / N, 1.05); b.add(boxGeo(V(Math.min(sx, sx2), cy + y - 0.06, Math.min(sz, sz2) - 0.06), V(Math.max(sx, sx2), cy + y + 0.06, Math.max(sz, sz2) + 0.06)), woodM()); }
    }
  }
  const sand = new THREE.CircleGeometry(1, 48); sand.rotateX(-Math.PI / 2);
  b.add(sand, lam("arenaSand", () => ({ color: "#e2c992" })), new THREE.Matrix4().compose(V(cx, cy + 0.05, cz), new THREE.Quaternion(), V(COL_A * 0.56, 1, COL_B * 0.56)));
  b.add(sand, lam("siteDirt", () => ({ color: "#b8956a" })), new THREE.Matrix4().compose(V(cx, cy + 0.03, cz), new THREE.Quaternion(), V(COL_A * 1.6, 1, COL_B * 1.7)));
  // treadwheel crane in front-left + stone block piles
  const [kx, kz] = [cx - 14, cz + COL_B + 7];
  for (const s of [-1, 1]) { const g = boxGeo(V(-0.12, 0, -0.12), V(0.12, 15, 0.12)); b.add(g, woodM(), new THREE.Matrix4().makeRotationZ(s * 0.12).premultiply(new THREE.Matrix4().makeRotationX(-0.35)).setPosition(kx + s * 1.6, cy, kz)); }
  const wheel = new THREE.TorusGeometry(2.0, 0.14, 8, 28); b.add(wheel, woodM(), new THREE.Matrix4().makeTranslation(kx, cy + 2.1, kz + 1.4));
  for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; b.add(boxGeo(V(-0.05, -2, -0.05), V(0.05, 2, 0.05)), woodM(), new THREE.Matrix4().makeRotationZ(a).setPosition(kx, cy + 2.1, kz + 1.4)); }
  for (const [x, z, n] of [[cx + 10, cz + COL_B + 6, 7], [cx - 4, cz + COL_B + 10, 5], [cx + 22, cz + COL_B - 2, 6]] as const)
    for (let k = 0; k < n; k++) b.add(boxGeo(V(x + (k % 3) * 1.3, cy + Math.floor(k / 3) * 0.8, z + (k % 2) * 0.4), V(x + (k % 3) * 1.3 + 1.2, cy + Math.floor(k / 3) * 0.8 + 0.78, z + (k % 2) * 0.4 + 0.9)), travert());
};
export const RING_GROUP = (list: Jar[]) => { const bb = new Batch(), g = new THREE.Group(); jars(bb, list); bb.build(g); return g; };
export type { V3 };
