// Static scenery: merged batches (one mesh per material), box-section strands rebuilt along a path every frame
// (chains, rails), and the town on both banks: gabled houses with painted facades, church, mill + chimneys, quay,
// hills and CC0 Kenney props (trees, lanterns, stalls, hedges).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { D0, HEROES, FRONT_Z, WIN_X, ABSENT, ROOM } from "./story";
import { brick, rng, ctex, rep, facadeHD, roofHD, stoneHD, planksHD } from "./paint";
import { OFFICE, DESK, SEWER, FARM, CLASS, HEAP } from "./story";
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
type VegKind = "round" | "fat" | "tall" | "cone" | "bush" | "hedge" | "palm";
const VEG: Record<string, VegKind> = {
  tree_oak: "round", tree_default: "round", tree_detailed: "round", tree_fat: "fat", "tree-high-round": "palm", tree: "palm", palm: "palm",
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
const vegRad = (k: VegKind, h: number) => (k === "palm" ? 0.3 * h : k === "hedge" ? 1.7 : k === "bush" ? 0.85 * h : k === "tall" ? 0.2 * h : k === "cone" ? 0.27 * h : k === "fat" ? 0.44 * h : 0.39 * h);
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
  if (k === "palm") {
    // slender leaning trunk in 4 segments, crown of 8 drooping fronds (stretched lobes)
    const lean = U(-0.12, 0.12), lz = U(-0.08, 0.08), th = 0.78 * h;
    for (let s = 0; s < 4; s++) {
      const y0 = (s / 4) * th, off = (s / 4) ** 1.6 * th;
      b.add(trunkGeo(), barkMat(), new THREE.Matrix4().compose(V(x + lean * off, y + y0 - 0.1, z + lz * off), yawQ(yaw), V(0.035 * h * (1 - s * 0.12), th / 4 + 0.15, 0.035 * h * (1 - s * 0.12))));
    }
    const cx = x + lean * th, cz = z + lz * th, cy = y + th;
    const fl = leafMat(Math.floor(r() * 4));
    for (let i = 0; i < 8; i++) {
      const a = yaw + (i / 8) * Math.PI * 2 + U(-0.2, 0.2), L = U(0.2, 0.26) * h, droop = U(0.25, 0.5);
      const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -a, -droop, "YXZ"));
      const off = V(Math.cos(a) * L * 0.85, -Math.sin(droop) * L * 0.7, Math.sin(a) * L * 0.85);
      b.add(lobe, fl, new THREE.Matrix4().compose(V(cx + off.x, cy + off.y, cz + off.z), q, V(L, 0.05 * h, 0.075 * h)));
    }
    put(cx - x, th - 0.02 * h, cz - z, 0.06 * h, 1);
  } else if (k === "round" || k === "fat") {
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
  { wall: "#ecc65e", shutter: "#2f6a43", roof: "#b0553a" },   // colonial yellow
  { wall: "#e6b04f", shutter: "#3f7a4a", roof: "#a24a35" },   // ochre
  { wall: "#efdcae", shutter: "#2f6a43", roof: "#b8644f" },   // cream
  { wall: "#e8bd6a", shutter: "#2f5f6a", roof: "#a24a35" },   // warm ochre
  { wall: "#f0cf7a", shutter: "#3f7a4a", roof: "#b0553a" },   // straw yellow
  { wall: "#e2a86a", shutter: "#2f6a43", roof: "#9a4632" },   // apricot
  { wall: "#efd9a0", shutter: "#4f8a5a", roof: "#b8644f" },   // pale yellow
  { wall: "#e6c27a", shutter: "#2f5f6a", roof: "#a24a35" },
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
  const hw = w / 2, hd = d / 2, rh = d * 0.42, o = 0.35;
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
  b.add(boxGeo(V(cx - 0.4, h + rh * 0.3, -hd * 0.35 - 0.4), V(cx + 0.4, h + rh + 1.1, -hd * 0.35 + 0.4), 2), lam("chim", () => ({ map: rep(brick(), 1, 1) })), m);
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
      for (const [y0, y1, dep, half] of [[yb - 0.2, yb - 0.08, 0.14, 0.6], [yb + 1.33, yb + 1.43, 0.08, 0.55]] as const) {
        const ax = px - out[1] * half, az = pz + out[0] * half, bx = px + out[1] * half, bz = pz - out[0] * half;
        ub(b, tm, m, Math.min(ax, bx, ax + out[0] * dep), Math.max(ax, bx, ax + out[0] * dep), y0, y1, Math.min(az, bz, az + out[1] * dep), Math.max(az, bz, az + out[1] * dep));
      }
    }
  };
  wins(w, true, (u) => [-hw + u * w, hd], [0, 1]);            // front (+z), u from -x to +x
  wins(8, false, (u) => [hw - u * w, -hd], [0, -1]);          // back: side texture (8 m layout) stretched over w
  wins(8, false, (u) => [-hw, -hd + u * d], [-1, 0]);         // left side (-x): side texture is always the 8 m layout
  wins(8, false, (u) => [hw, hd - u * d], [1, 0]);            // right side (+x)
  // chimney cap + pot
  const cz = -hd * 0.35, top = h + rh + 1.1;
  ub(b, capM(), m, chx - 0.52, chx + 0.52, top, top + 0.16, cz - 0.52, cz + 0.52);
  b.add(new THREE.CylinderGeometry(0.13, 0.16, 0.42, 10).translate(0, 0.21, 0), lam("chimPot", () => ({ color: "#b8684a" })), m.clone().multiply(new THREE.Matrix4().makeTranslation(chx, top + 0.16, cz)));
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
export const flagTex = () => ctex("flagFR", 256, 160, (g) => {
  g.fillStyle = "#2b4f9e"; g.fillRect(0, 0, 86, 160);
  g.fillStyle = "#f4f0e6"; g.fillRect(86, 0, 85, 160);
  g.fillStyle = "#d23b3b"; g.fillRect(171, 0, 85, 160);
  g.fillStyle = "rgba(120,100,90,0.10)"; g.fillRect(0, 150, 256, 10);
});

// ---------------- town ----------------
const inPark = (x: number, z: number) => z < 0 && x > 46 && x < 96 && z > -100 && z < -49;
const inMill = (x: number, z: number) => z < 0 && x > -66 && x < -14 && z > -90 && z < -54;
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
        if (!inParl(cx, cz) && !(bank < 0 && cx > -70 && cx < -16)) house(b, cx, cz, away, w, 8, h, si);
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
        if (r() > 0.22 && !inPark(cx, cz) && !inMill(cx, cz) && !inChurch(cx, cz) && !inParl(cx, cz)) house(b, cx, cz, away, w, 8, h, Math.floor(r() * 8));
        x += w + 1 + r() * 4;
      }
    }
  }
  // church on the far bank: nave, tower, spire, clock
  const ch = lam("chapel", () => ({ map: chapelTex() })), st = lam("towerstone", () => ({ map: stoneHD("tstoneHD") })); // 2048 canvas at its own repeat 0.5 (paint.ts)
  b.add(boxGeo(V(18.5, D0, 57), V(29.5, D0 + 9, 80), 6), ch);
  const sl = roofMat("#8f97a8");
  b.add(quad(V(18.1, D0 + 8.8, 57), V(18.1, D0 + 8.8, 80.4), V(24, D0 + 13.5, 80.4), V(24, D0 + 13.5, 57), 6, 2), sl);
  b.add(quad(V(29.9, D0 + 8.8, 80.4), V(29.9, D0 + 8.8, 57), V(24, D0 + 13.5, 57), V(24, D0 + 13.5, 80.4), 6, 2), sl);
  b.add(tri(V(18.5, D0 + 9, 80), V(29.5, D0 + 9, 80), V(24, D0 + 13.5, 80)), st);
  b.add(boxGeo(V(21.4, D0, 51.6), V(26.6, D0 + 19, 57), 4), st);
  b.add(boxGeo(V(21.1, D0 + 18.6, 51.3), V(26.9, D0 + 19.4, 57.3), 4), st);
  const spire = new THREE.ConeGeometry(4.0, 13, 4, 1);
  spire.rotateY(Math.PI / 4);
  b.add(spire, sl, new THREE.Matrix4().makeTranslation(24, D0 + 19.4 + 6.5, 54.3));
  b.add(tri(V(29.5, D0 + 9, 57), V(18.5, D0 + 9, 57), V(24, D0 + 13.5, 57)), st);
  b.add(quad(V(25.1, D0 + 12.4, 51.55), V(22.9, D0 + 12.4, 51.55), V(22.9, D0 + 14.6, 51.55), V(25.1, D0 + 14.6, 51.55)), lam("clock", () => ({ map: clockTex(), alphaTest: 0.5 })));
  // mill (near bank) + chimneys with smoke handled in the world
  const mill = lam("mill", () => ({ map: facadeHD("mill", 30, 13, { wall: "#b5543c", shutter: "#3b3f52", brick: true }) }));
  const millS = lam("mills", () => ({ map: facadeHD("mills", 12, 13, { wall: "#b5543c", shutter: "#3b3f52", brick: true }) }));
  b.add(quad(V(-58, D0, -70), V(-28, D0, -70), V(-28, D0 + 13, -70), V(-58, D0 + 13, -70)), mill);
  b.add(quad(V(-28, D0, -82), V(-58, D0, -82), V(-58, D0 + 13, -82), V(-28, D0 + 13, -82)), mill);
  b.add(quad(V(-58, D0, -82), V(-58, D0, -70), V(-58, D0 + 13, -70), V(-58, D0 + 13, -82)), millS);
  b.add(quad(V(-28, D0, -70), V(-28, D0, -82), V(-28, D0 + 13, -82), V(-28, D0 + 13, -70)), millS);
  b.add(quad(V(-58.4, D0 + 12.8, -69.6), V(-27.6, D0 + 12.8, -69.6), V(-27.6, D0 + 16.5, -76), V(-58.4, D0 + 16.5, -76), 8, 2), sl);
  b.add(quad(V(-27.6, D0 + 12.8, -82.4), V(-58.4, D0 + 12.8, -82.4), V(-58.4, D0 + 16.5, -76), V(-27.6, D0 + 16.5, -76), 8, 2), sl);
  b.add(tri(V(-58, D0 + 13, -82), V(-58, D0 + 13, -70), V(-58, D0 + 16.5, -76)), millS);
  b.add(tri(V(-28, D0 + 13, -70), V(-28, D0 + 13, -82), V(-28, D0 + 16.5, -76)), millS);
  const chim = lam("chimney", () => ({ map: rep(brick(), 2, 8) })), soot = lam("soot", () => ({ color: "#4a3442" }));
  for (const [x, z, hh] of [[-22, -77, 30], [-80, 93, 24]] as const) {
    b.add(new THREE.CylinderGeometry(0.95, 1.35, hh, 14, 1, true), chim, new THREE.Matrix4().makeTranslation(x, D0 + hh / 2, z));
    b.add(new THREE.CylinderGeometry(1.15, 1.1, 1.3, 14), soot, new THREE.Matrix4().makeTranslation(x, D0 + hh + 0.3, z));
  }
  house(b, -80, 100, Math.PI, 16, 10, 9.8, 7);
  // hills around the valley
  const hill = new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2);
  const hm = [lam("hillA", () => ({ color: "#78b257" })), lam("hillB", () => ({ color: "#6aa24e" })), lam("hillC", () => ({ color: "#8bbf63" }))];
  ([[-360, 250, 190, 52, 120], [140, 380, 240, 64, 140], [430, 150, 170, 48, 130], [-440, -130, 190, 44, 150], [-90, -390, 250, 58, 140],
    [320, -330, 210, 54, 130], [520, -60, 160, 40, 120], [-560, 60, 200, 46, 140]] as const).forEach(([x, z, sx, sy, sz], i) =>
    b.add(hill, hm[i % 3], new THREE.Matrix4().compose(V(x, D0 - 2, z), new THREE.Quaternion(), V(sx, sy, sz))));
  // trees: quays, gardens, valley, hilltops
  const trees = ["tree", "tree", "tree_fat", "tree-high-round", "tree_default", "tree"];
  for (const bank of [-1, 1]) for (let x = -130; x <= 130; x += 22) if (Math.abs(x) > 12 && !(bank < 0 && x > -100 && x < 0)) prop(b, kit, pick(trees), x + r() * 4, D0, bank * 33.6, 7 + r() * 2.5, r() * 6);
  for (let i = 0; i < 140; i++) {
    const x = (r() - 0.5) * 520, z = (r() < 0.5 ? -1 : 1) * (48 + r() * 220);
    if (inPark(x, z) || inMill(x, z) || inChurch(x, z) || inParl(x, z) || Math.abs(x) < 16) continue;
    prop(b, kit, pick(trees), x, D0, z, 7 + r() * 4, r() * 6);
  }
  for (let i = 0; i < 60; i++) {
    const a = r() * Math.PI * 2, d = 230 + r() * 160;
    prop(b, kit, pick(["tree_cone", "tree_default", "tree_oak"]), Math.cos(a) * d * 1.3, D0, Math.sin(a) * d, 12 + r() * 6, r() * 6);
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
  prop(b, kit, "windmill", 98, D0, 72, 16, -0.6);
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
  office(b); desk(b); farmSet(b); classSet(b); streetDressing(b);
  b.build(root);
  // the sewer casts no shadow on itself: the sun falls through the tube, so lit / shaded bricks model the arch
  const sb = new Batch(); sewerSet(sb); sb.build(root, false);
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


// ================= "Why Hanoi Had Rats With No Tails" additions =================
/** colonial municipal office front: ochre stucco, white arcade of three arches, two floors of tall shuttered windows */
const officeTex = () => ctex("officeFront", 1100, 980, (g, r) => {
  const PX = 100, W = 1100, H = 980, m = (v: number) => v * PX;
  g.fillStyle = "#e6b84f"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 70; i++) { g.fillStyle = `rgba(${r() > 0.5 ? "255,245,210" : "150,100,40"},0.06)`; g.fillRect(r() * W, r() * H, 30 + r() * 80, 15 + r() * 40); }
  // rusticated ground floor + arcade
  g.fillStyle = "#efe2c0"; g.fillRect(0, H - m(3.7), W, m(3.7));
  g.fillStyle = "rgba(120,90,50,0.25)"; for (let y = H - m(3.7); y < H; y += m(0.42)) g.fillRect(0, y, W, 3);
  for (const cx of [m(2.2), m(5.5), m(8.8)]) {
    const w = m(2.1), top = H - m(3.3);
    g.fillStyle = "#3a2a26"; g.beginPath(); g.moveTo(cx - w / 2, H); g.lineTo(cx - w / 2, top + w / 2); g.arc(cx, top + w / 2, w / 2, Math.PI, 0); g.lineTo(cx + w / 2, H); g.closePath(); g.fill();
    g.strokeStyle = "#fbf5e6"; g.lineWidth = m(0.14); g.stroke();
    g.fillStyle = "rgba(255,220,150,0.18)"; g.fillRect(cx - w / 2 + 10, top + w / 2, 14, H - top - w / 2); // warm interior light
    g.fillStyle = "#f2e6c8"; g.beginPath(); g.moveTo(cx - 14, top - 6); g.lineTo(cx + 14, top - 6); g.lineTo(cx + 9, top + 22); g.lineTo(cx - 9, top + 22); g.fill(); // keystone
  }
  // string course + upper floors
  for (const y of [H - m(3.75), H - m(6.65), H - m(9.45)]) { g.fillStyle = "#f7efda"; g.fillRect(0, y - m(0.12), W, m(0.22)); g.fillStyle = "rgba(90,60,30,0.35)"; g.fillRect(0, y + m(0.1), W, 3); }
  for (const [y0, hh] of [[H - m(6.2), m(1.9)], [H - m(9.0), m(1.7)]]) for (let i = 0; i < 5; i++) {
    const cx = m(1.1 + i * 2.2), w = m(0.9);
    for (const sx of [cx - w / 2 - m(0.5), cx + w / 2 + m(0.04)]) { g.fillStyle = "#2f6a43"; g.fillRect(sx, y0, m(0.46), hh); g.fillStyle = "rgba(0,0,0,0.22)"; for (let ly = y0 + 8; ly < y0 + hh; ly += 8) g.fillRect(sx + 4, ly, m(0.46) - 8, 2); }
    g.fillStyle = "#fbf5e6"; g.fillRect(cx - w / 2 - 8, y0 - 8, w + 16, hh + 16);
    const gl = g.createLinearGradient(0, y0, 0, y0 + hh); gl.addColorStop(0, "#8d9cdb"); gl.addColorStop(1, "#5761a8");
    g.fillStyle = gl; g.fillRect(cx - w / 2, y0, w, hh);
    g.fillStyle = "#fbf5e6"; g.fillRect(cx - 3, y0, 6, hh); g.fillRect(cx - w / 2, y0 + hh * 0.4, w, 5);
    g.fillStyle = "#f7efda"; g.fillRect(cx - w / 2 - 14, y0 - 30, w + 28, 16); // hood
  }
  // balustrade over the arcade
  g.fillStyle = "#f7efda"; for (let x = 8; x < W; x += 22) g.fillRect(x, H - m(4.35), 10, m(0.55));
  g.fillRect(0, H - m(4.42), W, 10);
  // cornice
  g.fillStyle = "#f7efda"; g.fillRect(0, 0, W, m(0.35)); g.fillStyle = "rgba(90,60,30,0.4)"; g.fillRect(0, m(0.35), W, 4);
});
const office = (b: Batch) => {
  const { x, w, h } = OFFICE, x0 = x - w / 2, x1 = x + w / 2, zf = -36.5, zb = -44.5;
  const front = lam("officeFront", () => ({ map: officeTex() }));
  const side = lam("officeSide", () => ({ map: facadeHD("officeSide", 8, h, { wall: "#e6b84f", shutter: "#2f6a43" }) }));
  const white = lam("officeTrim", () => ({ color: "#f5ecd6" }));
  b.add(quad(V(x0, D0, zf), V(x1, D0, zf), V(x1, D0 + h, zf), V(x0, D0 + h, zf)), front);
  b.add(quad(V(x1, D0, zb), V(x0, D0, zb), V(x0, D0 + h, zb), V(x1, D0 + h, zb)), side);
  b.add(quad(V(x0, D0, zb), V(x0, D0, zf), V(x0, D0 + h, zf), V(x0, D0 + h, zb)), side);
  b.add(quad(V(x1, D0, zf), V(x1, D0, zb), V(x1, D0 + h, zb), V(x1, D0 + h, zf)), side);
  b.add(boxGeo(V(x0 - 0.1, D0 + h, zb - 0.1), V(x1 + 0.1, D0 + h + 0.25, zf + 0.25)), white);           // roof slab + cornice
  for (let xx = x0 + 0.2; xx < x1; xx += 0.5) b.add(boxGeo(V(xx - 0.07, D0 + h + 0.25, zf + 0.02), V(xx + 0.07, D0 + h + 0.95, zf + 0.18)), white); // parapet balusters
  b.add(boxGeo(V(x0 - 0.1, D0 + h + 0.95, zf - 0.02), V(x1 + 0.1, D0 + h + 1.1, zf + 0.22)), white);
  // central pediment
  b.add(tri(V(x - 3, D0 + h + 1.1, zf + 0.1), V(x + 3, D0 + h + 1.1, zf + 0.1), V(x, D0 + h + 2.6, zf + 0.1)), white);
  // pilasters between the arches, steps
  for (const px of [-5.3, -1.75, 1.75, 5.3]) b.add(boxGeo(V(x + px - 0.22, D0, zf), V(x + px + 0.22, D0 + 3.6, zf + 0.22)), white);
  for (let s = 0; s < 3; s++) b.add(boxGeo(V(x0 + 0.4, D0, zf), V(x1 - 0.4, D0 + 0.15 * (s + 1), zf + 1.3 - s * 0.4)), lam("stepStone", () => ({ map: stoneHD("copeHD") })));
  // flag pole on the pediment
  b.add(new THREE.CylinderGeometry(0.06, 0.07, 4.2, 10).translate(0, 2.1, 0), lam("flagPole", () => ({ color: "#f2efe6" })), new THREE.Matrix4().makeTranslation(x, D0 + h + 2.5, zf - 0.3));
  b.add(new THREE.PlaneGeometry(1.8, 1.1).translate(0.9, 0, 0), lam("flagFRm", () => ({ map: flagTex(), side: THREE.DoubleSide })), new THREE.Matrix4().makeTranslation(x + 0.06, D0 + h + 6.0, zf - 0.3));
};
/** the bounty desk in front of the office: table, ledger, coin stacks, a basket */
const desk = (b: Batch) => {
  const [x, , z] = DESK, wood = lam("deskWood", () => ({ color: "#8a5a34" })), dark = lam("deskDark", () => ({ color: "#6b4226" }));
  b.add(boxGeo(V(x - 1.1, D0 + 0.74, z - 0.4), V(x + 1.1, D0 + 0.82, z + 0.4)), wood);
  b.add(boxGeo(V(x - 1.05, D0 + 0.12, z - 0.36), V(x + 1.05, D0 + 0.74, z - 0.3)), dark); // modesty panel (customer side faces +z: panel at the back is hidden)
  for (const dx of [-1.0, 1.0]) for (const dz of [-0.32, 0.32]) b.add(boxGeo(V(x + dx - 0.05, D0, z + dz - 0.05), V(x + dx + 0.05, D0 + 0.74, z + dz + 0.05)), dark);
  b.add(boxGeo(V(x - 0.75, D0 + 0.82, z - 0.22), V(x - 0.15, D0 + 0.86, z + 0.18)), lam("ledger", () => ({ color: "#f3ead6" })));
  b.add(boxGeo(V(x - 0.76, D0 + 0.82, z - 0.23), V(x - 0.45, D0 + 0.865, z + 0.19)), lam("ledgerCover", () => ({ color: "#7a2a2a" })));
  const gold = lam("coinGold", () => ({ color: "#f2c84b" }));
  for (const [dx, n] of [[0.15, 5], [0.32, 3], [0.25, 7]] as const) b.add(new THREE.CylinderGeometry(0.06, 0.06, 0.018 * n, 14).translate(0, 0.009 * n, 0), gold, new THREE.Matrix4().makeTranslation(x + dx, D0 + 0.82, z + (dx > 0.2 ? 0.12 : -0.1)));
  b.add(new THREE.CylinderGeometry(0.28, 0.22, 0.3, 16, 1, true).translate(0, 0.15, 0), lam("basketWeave", () => ({ map: weaveTex(), side: THREE.DoubleSide })), new THREE.Matrix4().makeTranslation(x + 0.75, D0 + 0.82, z));
};
const weaveTex = () => ctex("weave", 256, 128, (g) => {
  g.fillStyle = "#b8874a"; g.fillRect(0, 0, 256, 128);
  for (let y = 0; y < 128; y += 16) for (let x = 0; x < 256; x += 32) { g.fillStyle = (x / 32 + y / 16) % 2 ? "#a3743c" : "#c99a58"; g.fillRect(x, y, 30, 14); }
});
const slatTex = () => ctex("bambooSlats", 256, 256, (g) => {
  g.fillStyle = "rgba(0,0,0,0)"; g.clearRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 42) { g.fillStyle = "#c9a35a"; g.fillRect(x, 0, 26, 256); g.fillStyle = "rgba(120,90,40,0.5)"; for (let y = 30; y < 256; y += 70) g.fillRect(x, y, 26, 5); g.fillStyle = "rgba(255,240,190,0.35)"; g.fillRect(x + 4, 0, 5, 256); }
  g.fillStyle = "#b08a48"; g.fillRect(0, 0, 256, 18); g.fillRect(0, 238, 256, 18);
});
/** inside the new sewer: a brick tube along x with two walkways and a dark channel, rib arches, wall lamps */
const sewerSet = (b: Batch) => {
  const [sx, , sz] = SEWER, L = 34, R = 2.5, cy = D0 + 1.0;
  const br = lam("sewerBrick", () => ({ map: rep(brick(), 10, 3), side: THREE.BackSide }));
  const tube = new THREE.CylinderGeometry(R, R, L, 48, 1, true); tube.rotateZ(Math.PI / 2);
  b.add(tube, br, new THREE.Matrix4().makeTranslation(sx, cy, sz));
  const ledge = lam("sewerLedge", () => ({ map: stoneHD("copeHD") }));
  for (const s of [-1, 1]) b.add(boxGeo(V(sx - L / 2, D0 - 1.4, sz + s * 0.75 - (s < 0 ? 1.6 : 0)), V(sx + L / 2, D0, sz + s * 0.75 + (s > 0 ? 1.6 : 0)), 2), ledge);
  b.add(quad(V(sx - L / 2, D0 - 0.3, sz + 0.75), V(sx + L / 2, D0 - 0.3, sz + 0.75), V(sx + L / 2, D0 - 0.3, sz - 0.75), V(sx - L / 2, D0 - 0.3, sz - 0.75), 8, 1), lam("sewerWater", () => ({ color: "#3a4a52" })));
  const rib = lam("sewerRib", () => ({ map: rep(brick(), 2, 0.3), side: THREE.DoubleSide }));
  for (let x = -L / 2 + 2; x < L / 2; x += 4) { const tg = new THREE.TorusGeometry(R - 0.08, 0.14, 8, 40); tg.rotateY(Math.PI / 2); b.add(tg, rib, new THREE.Matrix4().makeTranslation(sx + x, cy, sz)); }
  const endM = lam("sewerEnd", () => ({ color: "#140e10", side: THREE.DoubleSide }));
  for (const s of [-1, 1]) { const c = new THREE.CircleGeometry(R, 32); c.rotateY(s * Math.PI / 2); b.add(c, endM, new THREE.Matrix4().makeTranslation(sx + s * (L / 2 - 0.01), cy, sz)); }
  // ladder up to a manhole shaft (light falls in there: see the cast glow) + crates on the walkway
  const iron = lam("ladderIron", () => ({ color: "#4a4440" }));
  for (const dz of [-0.25, 0.25]) b.add(boxGeo(V(sx + 4 - 0.04, D0, sz - 2.1 + dz - 0.04), V(sx + 4 + 0.04, D0 + 3.2, sz - 2.1 + dz + 0.04)), iron);
  for (let k = 1; k < 9; k++) b.add(boxGeo(V(sx + 4 - 0.03, D0 + k * 0.35, sz - 2.38), V(sx + 4 + 0.03, D0 + k * 0.35 + 0.05, sz - 1.82)), iron);
  const crate = lam("sewerCrate", () => ({ map: rep(planksHD(), 0.5, 0.5) }));
  b.add(boxGeo(V(sx - 1.2, D0, sz - 2.0), V(sx - 0.5, D0 + 0.5, sz - 1.35)), crate);
  b.add(boxGeo(V(sx - 6.2, D0, sz + 1.4), V(sx - 5.4, D0 + 0.6, sz + 2.1)), crate);
  b.add(boxGeo(V(sx + 7.0, D0, sz + 1.3), V(sx + 7.7, D0 + 0.45, sz + 2.0)), crate);
};
/** a rat farm on the city edge: bamboo crates on the grass, a thatched shed, a bamboo fence */
const farmSet = (b: Batch) => {
  const [fx, , fz] = FARM;
  const slat = lam("bambooCrate", () => ({ map: slatTex(), alphaTest: 0.5, side: THREE.DoubleSide }));
  const inside = lam("crateInside", () => ({ color: "#3a2a22" }));
  const top = lam("crateTop", () => ({ color: "#b08a48" }));
  ([[-1.3, 0.2], [0.1, 0.0], [1.5, 0.3], [-0.6, -1.4], [0.9, -1.3], [-2.0, -1.2]] as const).forEach(([dx, dz], i) => {
    const x = fx + dx, z = fz + dz, w = 1.1, hh = 0.85 + (i % 2) * 0.1;
    b.add(boxGeo(V(x - w / 2 + 0.06, D0, z - 0.4), V(x + w / 2 - 0.06, D0 + hh - 0.05, z + 0.34)), inside);
    b.add(boxGeo(V(x - w / 2, D0, z - 0.42), V(x + w / 2, D0 + hh, z + 0.42)), slat);
    b.add(boxGeo(V(x - w / 2 - 0.03, D0 + hh, z - 0.44), V(x + w / 2 + 0.03, D0 + hh + 0.05, z - 0.36)), top);
  });
  const thatch = lam("thatch", () => ({ color: "#c9a85e", side: THREE.DoubleSide })), mud = lam("mudWall", () => ({ color: "#b48a5e" }));
  b.add(boxGeo(V(fx - 3.4, D0, fz - 5.4), V(fx + 0.6, D0 + 2.2, fz - 3.0)), mud);
  const roof = new THREE.ConeGeometry(3.4, 1.8, 4); roof.rotateY(Math.PI / 4); roof.scale(1, 1, 0.75);
  b.add(roof, thatch, new THREE.Matrix4().makeTranslation(fx - 1.4, D0 + 3.1, fz - 4.2));
  const bam = lam("bambooPole", () => ({ color: "#b89a52" }));
  for (let x = -5; x <= 5; x += 0.5) b.add(new THREE.CylinderGeometry(0.04, 0.04, 1.3, 6).translate(0, 0.65, 0), bam, new THREE.Matrix4().makeTranslation(fx + x, D0, fz - 2.6));
  for (const y of [0.45, 1.05]) b.add(boxGeo(V(fx - 5, D0 + y, fz - 2.63), V(fx + 5, D0 + y + 0.05, fz - 2.57)), bam);
  b.add(quadUpS(fx - 6, fx + 6, fz - 6, fz + 4, D0 + 0.01), lam("farmDirt", () => ({ color: "#b8956a" })));
};
/** the economist's classroom: back wall with a chalkboard (coin -> rat -> more rats), side walls, desk, ceiling that lets the sun through */
const chalkTex = () => ctex("chalkboard", 1024, 512, (g) => {
  g.fillStyle = "#2f4a3a"; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = "rgba(255,255,255,0.05)"; for (let i = 0; i < 30; i++) g.fillRect((i * 97) % 1024, (i * 61) % 512, 120, 30);
  g.strokeStyle = "#f4f1e6"; g.fillStyle = "#f4f1e6"; g.lineWidth = 9; g.lineCap = "round"; g.lineJoin = "round";
  const rat = (x: number, y: number, s: number) => {
    g.beginPath(); g.ellipse(x, y, 46 * s, 26 * s, 0, 0, 7); g.stroke();
    g.beginPath(); g.ellipse(x + 50 * s, y - 10 * s, 24 * s, 18 * s, 0, 0, 7); g.stroke();
    g.beginPath(); g.arc(x + 40 * s, y - 32 * s, 12 * s, 0, 7); g.stroke();
    g.beginPath(); g.moveTo(x - 46 * s, y); g.quadraticCurveTo(x - 90 * s, y - 10 * s, x - 100 * s, y - 50 * s); g.stroke();
  };
  const arrow = (x0: number, x1: number, y: number) => { g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.moveTo(x1 - 26, y - 22); g.lineTo(x1, y); g.lineTo(x1 - 26, y + 22); g.stroke(); };
  g.beginPath(); g.arc(150, 230, 70, 0, 7); g.stroke(); g.beginPath(); g.arc(150, 230, 44, 0, 7); g.stroke(); // coin
  arrow(250, 360, 230);
  rat(470, 240, 1.1);
  arrow(570, 680, 230);
  rat(800, 170, 0.75); rat(900, 270, 0.75); rat(780, 330, 0.75); rat(920, 400, 0.6);
  g.lineWidth = 6; g.beginPath(); g.moveTo(80, 440); g.quadraticCurveTo(500, 470, 960, 440); g.stroke(); // underline
  g.strokeStyle = "#8a5a34"; g.lineWidth = 34; g.strokeRect(0, 0, 1024, 512);
});
const classSet = (b: Batch) => {
  const [cx, , cz] = CLASS, wall = lam("classWall", () => ({ color: "#efdfb8", side: THREE.DoubleSide })), H = 3.8;
  b.add(quadUpS(cx - 5, cx + 5, cz - 3.4, cz + 6, D0 + 0.01), lam("classFloor", () => ({ map: rep(planksHD(), 2, 2) })));
  b.add(quad(V(cx - 5, D0, cz - 3.2), V(cx + 5, D0, cz - 3.2), V(cx + 5, D0 + H, cz - 3.2), V(cx - 5, D0 + H, cz - 3.2), 1, 1), wall);
  for (const s of [-1, 1]) b.add(quad(V(cx + s * 4.2, D0, cz + 6), V(cx + s * 4.2, D0, cz - 3.2), V(cx + s * 4.2, D0 + H, cz - 3.2), V(cx + s * 4.2, D0 + H, cz + 6), 1, 1), wall);
  b.add(boxGeo(V(cx - 5, D0, cz - 3.2), V(cx + 5, D0 + 0.9, cz - 3.12)), lam("classDado", () => ({ color: "#8a5a34" })));
  b.add(quad(V(cx - 1.7, D0 + 1.2, cz - 3.1), V(cx + 1.7, D0 + 1.2, cz - 3.1), V(cx + 1.7, D0 + 2.9, cz - 3.1), V(cx - 1.7, D0 + 2.9, cz - 3.1), 1, 1), lam("chalkM", () => ({ map: chalkTex() })));
  b.add(boxGeo(V(cx - 1.7, D0 + 1.12, cz - 3.12), V(cx + 1.7, D0 + 1.2, cz - 2.98)), lam("chalkLedge", () => ({ color: "#8a5a34" })));
  // window on the left wall (bright sky panel)
  b.add(quad(V(cx - 4.18, D0 + 1.2, cz + 0.8), V(cx - 4.18, D0 + 1.2, cz - 1.0), V(cx - 4.18, D0 + 3.0, cz - 1.0), V(cx - 4.18, D0 + 3.0, cz + 0.8), 1, 1), lam("classWin", () => ({ color: "#a9c8ec" })));
  const wood = lam("econDesk", () => ({ color: "#7a4a2a" }));
  const dx = cx + 0.55, dz = cz - 0.85;
  b.add(boxGeo(V(dx - 0.8, D0 + 0.74, dz - 0.38), V(dx + 0.8, D0 + 0.82, dz + 0.38)), wood);
  b.add(boxGeo(V(dx - 0.78, D0, dz - 0.36), V(dx + 0.78, D0 + 0.74, dz + 0.36)), lam("econDeskFront", () => ({ map: rep(planksHD(), 0.6, 0.4) })));
  b.add(boxGeo(V(dx - 0.6, D0 + 0.82, dz - 0.2), V(dx - 0.1, D0 + 0.95, dz + 0.15)), lam("books", () => ({ color: "#8c3b4a" })));
  b.add(boxGeo(V(dx - 0.58, D0 + 0.95, dz - 0.18), V(dx - 0.14, D0 + 1.04, dz + 0.12)), lam("books2", () => ({ color: "#3f6fb5" })));
};
/** baskets, sacks and crates along the colonial street (market life) */
const streetDressing = (b: Batch) => {
  const sack = lam("sack", () => ({ color: "#cdb48a" })), bask = lam("basketWeave", () => ({ map: weaveTex(), side: THREE.DoubleSide }));
  const sph = new THREE.SphereGeometry(1, 16, 10);
  for (const [x, z, s] of [[-33.9, -35.6, 0.42], [-34.6, -35.8, 0.36], [-29.2, -35.7, 0.4], [-56.5, -35.7, 0.42], [-19.0, -35.6, 0.38]] as const)
    b.add(sph, sack, new THREE.Matrix4().compose(V(x, D0 + s * 0.75, z), new THREE.Quaternion(), V(s, s * 0.85, s * 0.9)));
  for (const [x, z] of [[-30.4, -35.5], [-23.8, -35.6], [-60.0, -35.6]] as const)
    b.add(new THREE.CylinderGeometry(0.34, 0.26, 0.4, 16).translate(0, 0.2, 0), bask, new THREE.Matrix4().makeTranslation(x, D0, z));
};
/** flat ground quad (two triangles) facing up at height y */
const quadUpS = (x0: number, x1: number, z0: number, z1: number, y: number) => quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), (x1 - x0) / 4, (z1 - z0) / 4);
/** the heap of 20,000 rats: a dark mound the rat cards are piled on (toggled per shot) */
export const heapGroup = () => {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), lam("heapFur", () => ({ color: "#6e6662" })));
  m.position.set(HEAP[0], D0, HEAP[2]); m.scale.set(1.25, 0.75, 0.85); m.castShadow = true; m.receiveShadow = true; g.add(m);
  return g;
};
