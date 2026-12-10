// The 1932 Western Australian wheat farm, all code-built: red-dirt road, wire fences, standing wheat rows, stubble
// paddock, gum trees, farmhouse with verandah + tank + windpump, shed, a 1930s truck, Lewis guns, a pile of spent
// casings, the verandah table (whole / smashed), and the sandstone wall with the coat of arms (CREST).
import * as THREE from "three";
import { Batch, boxGeo, V, lam } from "./build";
import { ctex, rep, rng, stoneHD } from "./paint";
import { twoTone } from "./shade";
import { Pen, crestPaint } from "./toon";
import { D0, FENCE_Z, FARM_GAP, FLOOR, TABLE, CREST, CREST_Z, PILE, GUN_H } from "./story";

const TAU = Math.PI * 2;
const M4 = (x: number, y: number, z: number, ry = 0, sx = 1, sy = 1, sz = 1, rx = 0, rz = 0) =>
  new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, "YXZ")), V(sx, sy, sz));
const mat = (key: string, col: string) => lam(key, () => ({ color: col }));

// ---------------- painted textures ----------------
const stubbleTex = () => ctex("stubbleHD", 1024, 1024, (g, r) => {
  g.fillStyle = "#d9b366"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 26; i++) {
    const x = r() * 1024, y = r() * 1024, rad = 80 + r() * 200, gr = g.createRadialGradient(x, y, 0, x, y, rad);
    const c = r() > 0.5 ? "232,200,128" : "196,152,84";
    gr.addColorStop(0, `rgba(${c},0.45)`); gr.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
  }
  g.lineCap = "round";
  for (let row = 0; row < 32; row++) for (let i = 0; i < 70; i++) { // stubble in drill rows
    const x = r() * 1024, y = row * 32 + 8 + r() * 6, h = 6 + r() * 8;
    g.strokeStyle = r() < 0.5 ? "rgba(246,222,150,0.8)" : "rgba(170,126,62,0.6)"; g.lineWidth = 2.2;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 4, y - h); g.stroke();
  }
});
const dirtTex = () => ctex("redDirtHD", 1024, 1024, (g, r) => {
  g.fillStyle = "#c27a4c"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 40; i++) {
    const x = r() * 1024, y = r() * 1024, rad = 40 + r() * 140, gr = g.createRadialGradient(x, y, 0, x, y, rad);
    const c = r() > 0.5 ? "214,146,98" : "168,98,60";
    gr.addColorStop(0, `rgba(${c},0.5)`); gr.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
  }
  for (let i = 0; i < 900; i++) { g.fillStyle = r() < 0.5 ? "rgba(120,66,40,0.5)" : "rgba(232,176,128,0.6)"; g.beginPath(); g.arc(r() * 1024, r() * 1024, 1 + r() * 3, 0, TAU); g.fill(); }
});
/** road: dirt with two darker wheel ruts along u */
const roadTex = () => ctex("roadHD", 1024, 512, (g, r) => {
  g.drawImage(dirtTex().image as HTMLCanvasElement, 0, 0, 1024, 512);
  for (const v of [150, 362]) {
    const gr = g.createLinearGradient(0, v - 40, 0, v + 40);
    gr.addColorStop(0, "rgba(140,78,46,0)"); gr.addColorStop(0.5, "rgba(140,78,46,0.55)"); gr.addColorStop(1, "rgba(140,78,46,0)");
    g.fillStyle = gr; g.fillRect(0, v - 40, 1024, 80);
  }
  for (let i = 0; i < 60; i++) { g.strokeStyle = "rgba(240,190,140,0.35)"; g.lineWidth = 3; const y = r() * 512; g.beginPath(); g.moveTo(r() * 1024, y); g.lineTo(r() * 1024, y + (r() - 0.5) * 6); g.stroke(); }
});
const vergeTex = () => ctex("vergeHD", 1024, 1024, (g, r) => {
  g.fillStyle = "#c9b27a"; g.fillRect(0, 0, 1024, 1024);
  g.lineCap = "round";
  for (let i = 0; i < 2600; i++) {
    const x = r() * 1024, y = r() * 1024, h = 8 + r() * 14;
    g.strokeStyle = r() < 0.4 ? "rgba(236,214,150,0.7)" : r() < 0.7 ? "rgba(150,140,80,0.55)" : "rgba(170,120,70,0.5)"; g.lineWidth = 2;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 8, y - h); g.stroke();
  }
});
/** wheat: ears in rows across the ridge (u = around the ridge, v = along it) */
const wheatTex = () => ctex("wheatHD", 512, 512, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 512, 0);
  gr.addColorStop(0, "#c8963e"); gr.addColorStop(0.5, "#ecc46a"); gr.addColorStop(1, "#c8963e");
  g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 1700; i++) {
    const x = r() * 512, y = r() * 512, l = 10 + r() * 10;
    g.fillStyle = r() < 0.55 ? "rgba(250,224,150,0.85)" : "rgba(168,118,48,0.7)";
    g.beginPath(); g.ellipse(x, y, l * 0.5, 3, 0, 0, TAU); g.fill();
  }
});
/** crop top: dense golden ears with soft gaps (seen from above / at a glance) */
export const WHEAT_H = 0.62;
const earsTex = () => ctex("wheatEars", 1024, 1024, (g, r) => {
  g.fillStyle = "#c99a44"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 30; i++) {
    const x = r() * 1024, y = r() * 1024, rad = 60 + r() * 160, gr = g.createRadialGradient(x, y, 0, x, y, rad);
    const c = r() > 0.5 ? "240,206,120" : "176,128,58";
    gr.addColorStop(0, `rgba(${c},0.45)`); gr.addColorStop(1, `rgba(${c},0)`);
    for (const ox of [-1024, 0, 1024]) for (const oy of [-1024, 0, 1024]) { g.save(); g.translate(ox, oy); g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2); g.restore(); }
  }
  for (let i = 0; i < 5200; i++) {
    const x = r() * 1024, y = r() * 1024, a = -0.5 + (r() - 0.5) * 0.9, l = 9 + r() * 8, lt = r();
    g.fillStyle = lt < 0.5 ? "rgba(250,226,150,0.9)" : lt < 0.8 ? "rgba(226,180,92,0.9)" : "rgba(150,104,44,0.8)";
    g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.ellipse(0, 0, l, 3.4, 0, 0, TAU); g.fill(); g.restore();
  }
});
/** crop edge: stalks with a ragged row of ears on top (alpha) on a 512 x 256 tile; v = 0 soil .. 1 top */
const stalkTex = () => ctex("wheatStalks", 512, 256, (g, r) => {
  g.clearRect(0, 0, 512, 256);
  const top = 44;
  const gr = g.createLinearGradient(0, top, 0, 256);
  gr.addColorStop(0, "#e8bd62"); gr.addColorStop(0.6, "#c2903e"); gr.addColorStop(1, "#8a6230");
  g.fillStyle = gr; g.fillRect(0, top + 16, 512, 256 - top - 16);
  g.lineCap = "round";
  for (let i = 0; i < 260; i++) { const x = r() * 512; g.strokeStyle = r() < 0.5 ? "rgba(250,220,140,0.6)" : "rgba(120,80,30,0.45)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x, 256); g.lineTo(x + (r() - 0.5) * 10, top + 20); g.stroke(); }
  for (let i = 0; i < 120; i++) {
    const x = (i / 120) * 512 + (r() - 0.5) * 4, y = top + 8 + r() * 26, a = (r() - 0.5) * 0.5;
    g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = r() < 0.6 ? "#f2cf78" : "#d9a650"; g.beginPath(); g.ellipse(0, 0, 5, 16, 0, 0, TAU); g.fill();
    g.strokeStyle = "rgba(120,80,30,0.7)"; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, -16); g.lineTo(0, -30); g.stroke();
    g.restore();
  }
});
const ironTex = (key: string, base: string, rust = 0.2) => ctex(key, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 16) {
    const gr = g.createLinearGradient(x, 0, x + 16, 0);
    gr.addColorStop(0, "rgba(255,255,255,0.22)"); gr.addColorStop(0.5, "rgba(0,0,0,0.12)"); gr.addColorStop(1, "rgba(255,255,255,0.22)");
    g.fillStyle = gr; g.fillRect(x, 0, 16, 512);
  }
  for (let i = 0; i < 18 * rust; i++) { const x = r() * 512, y = r() * 512, rad = 20 + r() * 50, c = g.createRadialGradient(x, y, 0, x, y, rad); c.addColorStop(0, "rgba(160,84,48,0.45)"); c.addColorStop(1, "rgba(160,84,48,0)"); g.fillStyle = c; g.fillRect(x - rad, y - rad, 2 * rad, 2 * rad); }
});
const boardsTex = () => ctex("weatherboard", 512, 512, (g) => {
  g.fillStyle = "#f0e4c4"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 32) { g.fillStyle = "rgba(150,120,80,0.35)"; g.fillRect(0, y + 27, 512, 5); g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(0, y, 512, 4); }
});
/** farmhouse front (12 x 3 m): boards, two sash windows with green frames, a central door */
const frontTex = () => ctex("farmFront", 1536, 384, (g) => {
  for (let x = 0; x < 1536; x += 512) g.drawImage(boardsTex().image as HTMLCanvasElement, x, 0, 512, 384);
  const win = (cx: number) => {
    g.fillStyle = "#3f6a4a"; g.fillRect(cx - 78, 80, 156, 200);
    g.fillStyle = "#6f8fc0"; g.fillRect(cx - 64, 94, 128, 172);
    g.fillStyle = "#9fb8e0"; g.beginPath(); g.moveTo(cx - 50, 100); g.lineTo(cx - 20, 100); g.lineTo(cx - 60, 170); g.fill();
    g.fillStyle = "#f4efe2"; g.fillRect(cx - 64, 176, 128, 8); g.fillRect(cx - 4, 94, 8, 172);
    g.fillStyle = "#e9e0c8"; g.fillRect(cx - 50, 100, 30, 70);
  };
  win(300); win(1236);
  g.fillStyle = "#3f6a4a"; g.fillRect(708, 60, 120, 324);
  g.fillStyle = "#5d3a28"; g.fillRect(722, 74, 92, 310);
  g.fillStyle = "#e2b84a"; g.beginPath(); g.arc(796, 240, 7, 0, TAU); g.fill();
});
const sandTex = () => stoneHD("sandstoneHD", ["#e6c896", "#dcbc88", "#ecd2a4", "#d4b27c"], "#b8966a");

// ---------------- pieces ----------------
const SPH = new THREE.SphereGeometry(1, 18, 12);
const cyl = (r0: number, r1: number, h: number, n = 12) => new THREE.CylinderGeometry(r0, r1, h, n);
/** cylinder between two points */
const rod = (b: Batch, a: THREE.Vector3, c: THREE.Vector3, r: number, m: THREE.Material, n = 8) => {
  const g = cyl(r, r, a.distanceTo(c), n);
  b.add(g, m, new THREE.Matrix4().compose(a.clone().add(c).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), c.clone().sub(a).normalize()), V(1, 1, 1)));
};
const LEAVES = ["#7f9a6e", "#71905f", "#8aa67a", "#6d8a62"];
/** eucalyptus: pale trunk that forks, open umbrella of flattened grey-green lobes */
export const gumTree = (b: Batch, x: number, z: number, h: number, seed: number, y = D0) => {
  const r = rng(seed * 13 + 5), bark = mat("gumBark", "#e4dacb"), leaf = mat("gumLeaf" + (seed % 4), LEAVES[seed % 4]);
  const fork = V(x, y + h * 0.45, z);
  rod(b, V(x, y - 0.2, z), fork, 0.042 * h, bark, 10);
  const tips: THREE.Vector3[] = [];
  for (let k = 0; k < 3; k++) {
    const a = r() * TAU, tip = V(x + Math.cos(a) * h * (0.18 + 0.12 * r()), y + h * (0.68 + 0.14 * r()), z + Math.sin(a) * h * (0.18 + 0.12 * r()));
    rod(b, fork, tip, 0.022 * h, bark, 8); tips.push(tip);
  }
  for (const tp of tips) for (let k = 0; k < 3; k++) {
    const rad = h * (0.13 + 0.07 * r());
    b.add(SPH, leaf, M4(tp.x + (r() - 0.5) * h * 0.25, tp.y + (r() - 0.2) * h * 0.08, tp.z + (r() - 0.5) * h * 0.25, r() * 6, rad * 1.2, rad * 0.62, rad));
  }
};
/** rounded ridge (capsule half in the ground) used for wheat rows */
const RIDGE = (() => { const g = new THREE.CapsuleGeometry(0.5, 1, 4, 12); g.rotateZ(Math.PI / 2); return g; })();

export type Gun = { root: THREE.Group; pivot: THREE.Group };
/** Lewis gun, muzzle along +x: finned shroud, pan magazine on top, wooden butt; bipod optional */
export const lewisGun = (bipod: boolean): Gun => {
  const root = new THREE.Group(), pivot = new THREE.Group();
  const dark = twoTone(new THREE.MeshPhongMaterial({ color: "#3a3e46", specular: "#777", shininess: 40 }), 0.15), wood = mat("gunWood", "#8a5a34"), pan = mat("gunPan", "#2e3138");
  const add = (g: THREE.BufferGeometry, m: THREE.Material, mx: THREE.Matrix4, to: THREE.Object3D = pivot) => { const o = new THREE.Mesh(g, m); o.applyMatrix4(mx); o.castShadow = true; o.receiveShadow = true; to.add(o); };
  add(cyl(0.075, 0.075, 0.72, 14), dark, M4(0.72, 0, 0, 0, 1, 1, 1, 0, Math.PI / 2));
  for (let k = 0; k < 6; k++) add(cyl(0.085, 0.085, 0.02, 14), dark, M4(0.42 + k * 0.11, 0, 0, 0, 1, 1, 1, 0, Math.PI / 2));
  add(cyl(0.028, 0.028, 0.22, 8), dark, M4(1.18, 0, 0, 0, 1, 1, 1, 0, Math.PI / 2));
  add(new THREE.BoxGeometry(0.46, 0.13, 0.1), dark, M4(0.14, 0, 0));
  add(cyl(0.21, 0.21, 0.07, 22), pan, M4(0.18, 0.1, 0));
  add(cyl(0.05, 0.05, 0.08, 10), dark, M4(0.18, 0.15, 0));
  add(new THREE.BoxGeometry(0.5, 0.12, 0.07), wood, M4(-0.3, -0.04, 0, 0, 1, 1, 1, 0, 0.12));
  add(new THREE.BoxGeometry(0.06, 0.14, 0.05), wood, M4(-0.04, -0.12, 0, 0, 1, 1, 1, 0, -0.3));
  pivot.position.y = GUN_H;
  root.add(pivot);
  if (bipod) for (const s of [-1, 1]) {
    const leg = new THREE.Mesh(cyl(0.018, 0.018, 0.62, 6), dark);
    leg.position.set(0.85, GUN_H / 2, s * 0.17); leg.rotation.set(s * 0.32, 0, 0.35); leg.castShadow = true; root.add(leg);
  }
  return { root, pivot };
};

export type Truck = { root: THREE.Group; body: THREE.Group; wheels: THREE.Object3D[]; gun: Gun };
/** 1930s flat-bed truck, length along +x (front), width z; gun on a pintle in the tray */
export const truck = (): Truck => {
  const root = new THREE.Group(), body = new THREE.Group();
  const green = mat("truckGreen", "#4c6a4e"), black = mat("truckBlack", "#2c2c32"), boards = mat("trayWood", "#a8784a"), chrome = mat("chrome", "#c9ccd2"), glass = mat("glassT", "#7f9cc6");
  const add = (g: THREE.BufferGeometry, m: THREE.Material, mx: THREE.Matrix4, to: THREE.Object3D = body) => { const o = new THREE.Mesh(g, m); o.applyMatrix4(mx); o.castShadow = true; o.receiveShadow = true; to.add(o); return o; };
  const box = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: THREE.Material) => add(boxGeo(V(x0, y0, z0), V(x1, y1, z1), 0, true), m, new THREE.Matrix4());
  box(-2.6, 0.55, -0.7, 2.4, 0.72, 0.7, black); // chassis
  box(1.3, 0.72, -0.56, 2.5, 1.42, 0.56, green); // bonnet
  box(2.48, 0.78, -0.48, 2.56, 1.38, 0.48, chrome); // grille
  for (let k = 0; k < 7; k++) box(2.555, 0.82, -0.42 + k * 0.14, 2.565, 1.34, -0.38 + k * 0.14, black);
  box(0.2, 0.72, -0.82, 1.3, 1.38, 0.82, green); // cab lower + doors
  box(0.2, 2.06, -0.86, 1.36, 2.16, 0.86, green); // cab roof
  for (const [x, z] of [[0.24, -0.78], [0.24, 0.78], [1.26, -0.78], [1.26, 0.78]]) box(x - 0.05, 1.38, z - 0.05, x + 0.05, 2.06, z + 0.05, green);
  box(0.2, 1.38, -0.82, 0.3, 2.06, 0.82, green); // back wall
  box(1.24, 1.42, -0.74, 1.27, 2.0, 0.74, glass); // windscreen
  for (const s of [-1, 1]) {
    box(1.25, 0.98, s * 0.72 - (s > 0 ? 0 : 0.34), 2.3, 1.06, s * 0.72 + (s > 0 ? 0.34 : 0), black); // front mudguard
    box(0.2, 0.6, s * 0.86 - 0.12, 1.3, 0.66, s * 0.86 + 0.12, black); // running board
    add(cyl(0.11, 0.09, 0.14, 12), chrome, M4(2.45, 1.2, s * 0.62, 0, 1, 1, 1, 0, Math.PI / 2)); // headlamp
  }
  box(-2.6, 1.0, -0.95, 0.15, 1.08, 0.95, boards); // tray floor
  for (const s of [-1, 1]) box(-2.6, 1.08, s * 0.95 - 0.04, 0.15, 1.45, s * 0.95 + 0.04, boards);
  box(-2.64, 1.08, -0.95, -2.56, 1.45, 0.95, boards);
  box(-0.98, 1.08, -0.05, -0.88, 1.85, 0.05, black); // pintle post
  const wheels: THREE.Object3D[] = [];
  for (const x of [1.75, -1.7]) for (const s of [-1, 1]) {
    const w = new THREE.Group(); w.position.set(x, 0.45, s * 0.9);
    add(cyl(0.45, 0.45, 0.26, 20), black, M4(0, 0, 0, 0, 1, 1, 1, Math.PI / 2), w);
    add(cyl(0.22, 0.22, 0.28, 12), mat("hub", "#b04a3a"), M4(0, 0, 0, 0, 1, 1, 1, Math.PI / 2), w);
    for (let k = 0; k < 3; k++) add(new THREE.BoxGeometry(0.06, 0.4, 0.27), mat("hub", "#b04a3a"), M4(0, 0, 0, 0, 1, 1, 1, 0, (k * Math.PI) / 3), w);
    body.add(w); wheels.push(w);
  }
  const gun = lewisGun(false);
  gun.root.position.set(-0.93, 1.85 - GUN_H, 0);
  body.add(gun.root);
  root.add(body);
  return { root, body, wheels, gun };
};

export type Table = { whole: THREE.Group; broken: THREE.Group };
export const verandahTable = (): Table => {
  const wood = mat("tableWood", "#9a6a40"), plate = mat("plate", "#f4f1ea"), mug = mat("mug", "#4a74b0");
  const mk = (g: THREE.BufferGeometry, m: THREE.Material, mx: THREE.Matrix4, to: THREE.Group) => { const o = new THREE.Mesh(g, m); o.applyMatrix4(mx); o.castShadow = true; o.receiveShadow = true; to.add(o); };
  const whole = new THREE.Group(), broken = new THREE.Group();
  mk(new THREE.BoxGeometry(1.4, 0.07, 0.8), wood, M4(0, 0.76, 0), whole);
  for (const [x, z] of [[-0.62, -0.32], [0.62, -0.32], [-0.62, 0.32], [0.62, 0.32]]) mk(new THREE.BoxGeometry(0.07, 0.74, 0.07), wood, M4(x, 0.37, z), whole);
  mk(cyl(0.16, 0.13, 0.03, 18), plate, M4(-0.25, 0.81, 0.05), whole);
  mk(cyl(0.06, 0.06, 0.13, 12), mug, M4(0.35, 0.86, -0.1), whole);
  for (const s of [-1, 1]) {
    mk(new THREE.BoxGeometry(0.7, 0.07, 0.8), wood, M4(s * 0.3, 0.32, 0, 0, 1, 1, 1, 0, s * 0.75), broken);
    mk(new THREE.BoxGeometry(0.07, 0.74, 0.07), wood, M4(s * 0.75, 0.28, -0.3, 0, 1, 1, 1, 0.2, s * 0.9), broken);
    mk(new THREE.BoxGeometry(0.07, 0.74, 0.07), wood, M4(s * 0.68, 0.22, 0.32, 0, 1, 1, 1, -0.3, s * 1.1), broken);
  }
  mk(cyl(0.16, 0.13, 0.03, 18), plate, M4(-0.9, 0.02, 0.4, 0, 1, 1, 1, 0.1, 0), broken);
  mk(cyl(0.06, 0.06, 0.13, 12), mug, M4(0.95, 0.06, 0.5, 0, 1, 1, 1, Math.PI / 2, 0), broken);
  whole.position.set(...TABLE); broken.position.set(...TABLE);
  return { whole, broken };
};

/** pile of spent brass casings; scale it (0..1) to grow it */
export const casingPile = () => {
  const g = new THREE.Group(), brass = new THREE.MeshBasicMaterial({ color: "#d9a43c" }), brassHi = new THREE.MeshBasicMaterial({ color: "#f6cf6a" });
  const cone = new THREE.Mesh(new THREE.ConeGeometry(1.2, 0.75, 28, 1, true), brass); cone.position.y = 0.37; cone.castShadow = cone.receiveShadow = true; g.add(cone);
  const r = rng(77), n = 520, im = new THREE.InstancedMesh(cyl(0.03, 0.03, 0.12, 8), brassHi, n), m = new THREE.Matrix4();
  for (let i = 0; i < n; i++) {
    const a = r() * TAU, d = Math.sqrt(r()) * 1.55, h = Math.max(0, 0.75 * (1 - d / 1.2));
    m.compose(V(Math.cos(a) * d, h + 0.02, Math.sin(a) * d), new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 3, r() * 3, Math.PI / 2 + (r() - 0.5))), V(1, 1, 1));
    im.setMatrixAt(i, m);
  }
  im.castShadow = true; im.receiveShadow = true; g.add(im);
  g.position.set(...PILE);
  return g;
};

// ---------------- the static farm ----------------
export type Farm = { fan: THREE.Group };
export const buildFarm = (root: THREE.Object3D): Farm => {
  const b = new Batch(), r = rng(31);
  const ground = lam("stubble", () => ({ map: rep(stubbleTex(), 1, 1) }));
  const quadUp = (x0: number, x1: number, z0: number, z1: number, tile: number, dy = 0) => {
    const y = D0 + dy, g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute([x0, y, z1, x1, y, z1, x1, y, z0, x0, y, z1, x1, y, z0, x0, y, z0], 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(Array(6).fill([0, 1, 0]).flat(), 3));
    const u0 = x0 / tile, u1 = x1 / tile, v0 = -z1 / tile, v1 = -z0 / tile;
    g.setAttribute("uv", new THREE.Float32BufferAttribute([u0, v0, u1, v0, u1, v1, u0, v0, u1, v1, u0, v1], 2));
    return g;
  };
  b.add(quadUp(-1200, 1200, -1200, 1200, 14), ground);
  b.add(quadUp(-900, 900, -2.7, 2.7, 8, 0.012), lam("road", () => ({ map: roadTex() })));
  const verge = lam("verge", () => ({ map: vergeTex() }));
  b.add(quadUp(-900, 900, 2.7, FENCE_Z + 0.6, 7, 0.008), verge);
  b.add(quadUp(-900, 900, -FENCE_Z - 0.6, -2.7, 7, 0.008), verge);
  const dirt = lam("yardDirt", () => ({ map: dirtTex() }));
  b.add(quadUp(10, 54, -42, -9.2, 9, 0.01), dirt);
  // ---- fences: posts every 3 m, three wires ----
  const post = mat("post", "#8a7866"), wire = mat("wire", "#5a5a60");
  const runs: [number, number, number][] = [[-400, 400, FENCE_Z], [-400, FARM_GAP[0], -FENCE_Z], [FARM_GAP[1], 400, -FENCE_Z]];
  for (const [x0, x1, z] of runs) {
    for (let x = x0; x <= x1; x += 3) b.add(boxGeo(V(x - 0.06, D0 - 0.1, z - 0.06), V(x + 0.06, D0 + 1.25, z + 0.06)), post);
    for (const h of [0.45, 0.8, 1.12]) b.add(boxGeo(V(x0, D0 + h, z - 0.012), V(x1, D0 + h + 0.024, z + 0.012)), wire);
  }
  for (const x of FARM_GAP) b.add(boxGeo(V(x - 0.14, D0 - 0.1, -FENCE_Z - 0.14), V(x + 0.14, D0 + 1.6, -FENCE_Z + 0.14)), mat("gatePost", "#7a6656"));
  // ---- farmhouse ----
  const [fx, , fz] = [32, 0, -24];
  const boards = lam("boards", () => ({ map: rep(boardsTex(), 1, 1) }));
  const stump = mat("stump", "#7a6a5a");
  b.add(boxGeo(V(25.8, D0, -28.2), V(38.2, FLOOR, -17.4)), stump);
  // walls: front gets the painted front, others boards
  const W0 = 26, W1 = 38, Z0 = -28, Z1 = -20.5, H = 3.0;
  const front = new THREE.Mesh(new THREE.PlaneGeometry(W1 - W0, H), lam("farmFront", () => ({ map: frontTex() })));
  front.position.set(fx, FLOOR + H / 2, Z1 + 0.005); front.castShadow = front.receiveShadow = true; root.add(front);
  b.add(boxGeo(V(W0, FLOOR, Z0), V(W1, FLOOR + H, Z1), 3), boards);
  // gable roof along x, corrugated iron
  const iron = lam("iron", () => ({ map: rep(ironTex("ironHD", "#a7aeb4", 0.4), 3, 1) }));
  const ry = FLOOR + H, rTop = ry + 2.1, ez0 = Z0 - 0.5, ez1 = Z1 + 0.5, zc = (Z0 + Z1) / 2;
  const slope = (zA: number, zB: number) => {
    const g = new THREE.BufferGeometry(), x0 = W0 - 0.5, x1 = W1 + 0.5;
    const pts = [[x0, ry - 0.15, zA], [x1, ry - 0.15, zA], [x1, rTop, zc], [x0, rTop, zc]];
    const idx = zA > zc ? [0, 1, 2, 0, 2, 3] : [1, 0, 3, 1, 3, 2];
    g.setAttribute("position", new THREE.Float32BufferAttribute(idx.flatMap((i) => pts[i]), 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(idx.flatMap((i) => [pts[i][0] / 4, i < 2 ? 0 : 1]), 2));
    g.computeVertexNormals(); return g;
  };
  b.add(slope(ez1, 0), iron); b.add(slope(ez0, 0), iron);
  for (const x of [W0, W1]) {
    const g = new THREE.BufferGeometry(), s = x === W0 ? -1 : 1;
    const pts = s > 0 ? [[x, ry, Z1], [x, ry, Z0], [x, rTop - 0.1, zc]] : [[x, ry, Z0], [x, ry, Z1], [x, rTop - 0.1, zc]];
    g.setAttribute("position", new THREE.Float32BufferAttribute(pts.flat(), 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 2, 0, 1, 0.6], 2)); g.computeVertexNormals();
    b.add(g, boards);
  }
  // verandah: deck, posts, skillion roof, steps
  const deck = mat("deck", "#a87c56"), white = mat("trimWhite", "#f2efe6");
  b.add(boxGeo(V(W0 - 0.2, FLOOR - 0.12, Z1), V(W1 + 0.2, FLOOR, -17.3)), deck);
  for (const x of [26.1, 29.3, 34.7, 37.9]) b.add(boxGeo(V(x - 0.07, FLOOR, -17.55), V(x + 0.07, FLOOR + 2.55, -17.41)), white);
  const vr = new THREE.BufferGeometry(), vpts = [[W0 - 0.3, FLOOR + 2.9, Z1], [W1 + 0.3, FLOOR + 2.9, Z1], [W1 + 0.3, FLOOR + 2.5, -17.0], [W0 - 0.3, FLOOR + 2.5, -17.0]];
  vr.setAttribute("position", new THREE.Float32BufferAttribute([0, 2, 1, 0, 3, 2].flatMap((i) => vpts[i]), 3));
  vr.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 3, 1, 3, 0, 0, 0, 0, 1, 3, 1], 2)); vr.computeVertexNormals();
  b.add(vr, lam("ironV", () => ({ map: rep(ironTex("ironVHD", "#b8a27a", 0.2), 3, 1), side: THREE.DoubleSide })));
  b.add(boxGeo(V(W0 - 0.3, FLOOR + 2.42, -17.1), V(W1 + 0.3, FLOOR + 2.55, -16.95)), white);
  for (let k = 0; k < 3; k++) b.add(boxGeo(V(31.2, D0, -17.3 + k * 0.3), V(32.8, FLOOR - k * 0.12, -17.0 + k * 0.3)), deck);
  b.add(boxGeo(V(35.6, ry - 0.5, -26.4), V(36.4, rTop + 0.9, -25.6)), mat("chimney", "#a85a44"));
  // tank on a stand
  const tank = lam("tank", () => ({ map: rep(ironTex("tankHD", "#b4bac0", 0.3), 4, 1) }));
  b.add(boxGeo(V(38.9, D0, -23.1), V(41.1, D0 + 0.8, -20.9)), stump);
  b.add(cyl(1.15, 1.15, 2.1, 24), tank, M4(40, D0 + 0.8 + 1.05, -22));
  b.add(cyl(1.2, 0.2, 0.4, 24), tank, M4(40, D0 + 3.05, -22));
  // shed
  const shedM = lam("shed", () => ({ map: rep(ironTex("shedHD", "#a8584a", 0.6), 2, 1) }));
  b.add(boxGeo(V(12, D0, -36), V(20, D0 + 3.2, -34)), shedM);
  for (const x of [12, 20]) b.add(boxGeo(V(x - 0.1, D0, -36), V(x + 0.1, D0 + 3.2, -29.5)), shedM);
  b.add(boxGeo(V(11.6, D0 + 3.2, -36.4), V(20.4, D0 + 3.4, -29.2)), iron);
  // windpump: tapered lattice tower
  const wp = V(47, D0, -33), steel = mat("pumpSteel", "#8a8e96"), ht = 9;
  for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) rod(b, V(wp.x + sx * 1.3, D0, wp.z + sz * 1.3), V(wp.x + sx * 0.22, D0 + ht, wp.z + sz * 0.22), 0.05, steel);
  for (let k = 1; k < 5; k++) {
    const y0 = (k - 1) * ht / 4, y1 = k * ht / 4, w0 = 1.3 - 1.08 * (y0 / ht), w1 = 1.3 - 1.08 * (y1 / ht);
    for (const [ax, az, bx, bz] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) rod(b, V(wp.x + ax * w0, D0 + y0, wp.z + az * w0), V(wp.x + bx * w1, D0 + y1, wp.z + bz * w1), 0.025, steel, 6);
  }
  b.add(boxGeo(V(wp.x - 0.35, D0 + ht, wp.z - 0.35), V(wp.x + 0.35, D0 + ht + 0.3, wp.z + 0.35)), steel);
  b.add(boxGeo(V(wp.x - 0.05, D0 + ht + 0.2, wp.z - 2.6), V(wp.x + 0.05, D0 + ht + 1.0, wp.z - 0.4)), mat("vane", "#d8d2c4"));
  const fan = new THREE.Group(); fan.position.set(wp.x, D0 + ht + 0.6, wp.z + 0.45);
  const blade = mat("blade", "#e8e2d4");
  for (let k = 0; k < 14; k++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.22, 1.5, 0.03), blade); m.position.set(Math.sin((k / 14) * TAU) * 1.0, Math.cos((k / 14) * TAU) * 1.0, 0); m.rotation.z = -(k / 14) * TAU; m.rotation.y = 0.35; m.castShadow = true; fan.add(m); }
  fan.add(new THREE.Mesh(cyl(0.18, 0.18, 0.3, 12), steel).rotateX(Math.PI / 2));
  root.add(fan);
  // ---- standing wheat: wavy crop top + stalk edges (alpha-cut ears on the rim) ----
  const top = lam("wheatTop", () => ({ map: earsTex() }));
  const edge = lam("wheatEdge", () => ({ map: stalkTex(), alphaTest: 0.5, side: THREE.DoubleSide }));
  const hAt = (x: number, z: number) => WHEAT_H + 0.07 * Math.sin(x * 0.35 + z * 0.21) + 0.05 * Math.sin(x * 1.3 + 2) * Math.cos(z * 1.1) + 0.03 * Math.sin(x * 3.1 + z * 2.7);
  const field = (x0: number, x1: number, z0: number, z1: number) => {
    const nx = Math.ceil((x1 - x0) / 1.2), nz = Math.ceil((z1 - z0) / 1.2), pos: number[] = [], uv: number[] = [], idx: number[] = [];
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) {
      const x = x0 + ((x1 - x0) * i) / nx, z = z0 + ((z1 - z0) * j) / nz;
      pos.push(x, D0 + hAt(x, z), z); uv.push(x / 3.2, -z / 3.2);
    }
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, c = a + nx + 1; idx.push(a, c, a + 1, a + 1, c, c + 1); }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
    g.computeVertexNormals();
    b.add(g, top);
    // rim strips: bottom at the soil, top 0.18 m above the crop surface (ears cut by the alpha)
    const strip = (ax: number, az: number, bx: number, bz: number) => {
      const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / 1.0)), p: number[] = [], u: number[] = [], ix: number[] = [];
      for (let k = 0; k <= n; k++) {
        const x = ax + ((bx - ax) * k) / n, z = az + ((bz - az) * k) / n, s = (Math.hypot(x - ax, z - az)) / 2.2;
        p.push(x, D0 - 0.05, z, x, D0 + hAt(x, z) + 0.2, z); u.push(s, 0, s, 1);
      }
      for (let k = 0; k < n; k++) { const a = 2 * k; ix.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
      const sg = new THREE.BufferGeometry();
      sg.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); sg.setAttribute("uv", new THREE.Float32BufferAttribute(u, 2)); sg.setIndex(ix);
      sg.computeVertexNormals();
      b.add(sg, edge);
    };
    strip(x0, z1, x1, z1); strip(x1, z0, x0, z0); strip(x0, z0, x0, z1); strip(x1, z1, x1, z0);
  };
  field(-130, 9, -85, -10); field(55, 140, -85, -10); field(9, 55, -85, -44);
  field(-120, 120, 62, 110);
  // ---- gum trees along the road and in the paddocks ----
  const GUMS: [number, number, number][] = [[-34, -12.5, 9], [-58, -11, 10], [61, 11, 9.5], [74, -12, 11], [-96, 11.5, 10], [112, -10.5, 9],
    [28, -46, 12], [6, -40, 10], [52, -44, 11], [-46, 64, 10], [70, 58, 12], [-150, -12, 11], [160, 12, 10], [-20, 92, 9], [24, 110, 11],
    [-80, -60, 12], [90, -70, 10], [140, 40, 9], [-130, 45, 11], [-12, 48, 8]];
  GUMS.forEach(([x, z, h], i) => gumTree(b, x, z, h, i + 3));
  // ---- far scrub line on the horizon ----
  const scrub = mat("scrub", "#6b7a52");
  for (let i = 0; i < 160; i++) {
    const a = (i / 160) * TAU + r() * 0.02, d = 380 + r() * 90, rad = 7 + r() * 9;
    b.add(SPH, scrub, M4(Math.cos(a) * d, D0 + rad * 0.15, Math.sin(a) * d, 0, rad * 1.6, rad * 0.55, rad));
  }
  // ---- the coat of arms wall (CREST, far north) ----
  const [cx, , cz] = CREST;
  b.add(quadUp(cx - 40, cx + 40, cz - 30, cz + 30, 6, 0.015), mat("lawn", "#8db45e"));
  b.add(quadUp(cx - 2.5, cx + 2.5, CREST_Z, cz + 30, 3, 0.02), mat("path", "#d8c7a6"));
  const sand = lam("sandstone", () => ({ map: rep(sandTex(), 4, 2) }));
  b.add(boxGeo(V(cx - 17, D0, CREST_Z - 4), V(cx + 17, D0 + 11, CREST_Z), 4), sand);
  b.add(boxGeo(V(cx - 14, D0 + 8.6, CREST_Z - 0.2), V(cx + 14, D0 + 9.8, CREST_Z + 1.4), 4), sand);
  for (const x of [-11, -7, -3.6, 3.6, 7, 11]) {
    b.add(cyl(0.48, 0.55, 8.2, 18), sand, M4(cx + x, D0 + 4.35, CREST_Z + 0.75));
    b.add(boxGeo(V(cx + x - 0.7, D0 + 8.2, CREST_Z + 0.05), V(cx + x + 0.7, D0 + 8.6, CREST_Z + 1.45)), sand);
    b.add(boxGeo(V(cx + x - 0.7, D0, CREST_Z + 0.05), V(cx + x + 0.7, D0 + 0.3, CREST_Z + 1.45)), sand);
  }
  for (let k = 0; k < 3; k++) b.add(boxGeo(V(cx - 5 - k * 0.3, D0, CREST_Z + 1.4 + k * 0.35), V(cx + 5 + k * 0.3, D0 + 0.45 - k * 0.15, CREST_Z + 1.75 + k * 0.35)), sand);
  b.add(boxGeo(V(cx - 1.4, D0, CREST_Z - 0.05), V(cx + 1.4, D0 + 2.8, CREST_Z + 0.06)), mat("door", "#5a3a28"));
  gumTree(b, cx - 22, cz + 6, 11, 41); gumTree(b, cx + 23, cz + 4, 12, 42);
  const crestMat = new THREE.MeshLambertMaterial({ map: ctex("crestArt", 1600, 1200, (g) => crestPaint(new Pen(g))), alphaTest: 0.5, transparent: false });
  const crest = new THREE.Mesh(new THREE.PlaneGeometry(6.6, 4.95), twoTone(crestMat, 0.6));
  crest.position.set(cx, D0 + 5.35, CREST_Z + 0.06); crest.receiveShadow = true; root.add(crest);
  b.build(root);
  return { fan };
};
