import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, LIGHTS, lightFor, actorsAt, worldAt, fxAt } from './story.js';

const SC = +(new URLSearchParams(location.search).get('s') || 1); const W = 1080 * SC, H = 1920 * SC;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.08, 1500);
const rx = (a) => a * Math.PI / 180;

// ---------- materials ----------
const grad = (() => { const d = new Uint8Array([90, 90, 90, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 2, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (opts) => new THREE.MeshToonMaterial({ gradientMap: grad, ...opts });
const texM = (c, rx_ = 1, ry_ = 1, color = '#ffffff') => toon({ map: P.tex(c, rx_, ry_), color });
const M = {
  plank: texM(P.planks(1), 1, 6), beam: texM(P.beam(2), 1, 2), beamDark: texM(P.beam(3, [28, 36, 30]), 1, 2),
  rot: texM(P.rotten(4), 1, 1), rotB: texM(P.rotten(14), 1, 1),
  stone: texM(P.stone(4), 1, 1), stoneMoss: texM(P.mossy(P.stone(4), 5, 1.2), 1, 1),
  grass: texM(P.grass(6), 40, 40), dirt: texM(P.dirt(7), 6, 30), plaster: texM(P.plaster(8), 1, 1), plaster2: texM(P.plaster(18, 28), 1, 1),
  roof: texM(P.roof(9), 2, 2), marble: texM(P.marble(10), 1, 1), marbleTop: toon({ color: '#ece2cf' }),
  trunk: toon({ color: '#6a4a32' }), cypress: toon({ color: '#3f6b36' }), pine: toon({ color: '#5c8a3c' }), bush: toon({ color: '#6c9a42' }),
  hill: toon({ color: '#7aa64c' }), hillFar: toon({ color: '#86ad60' }), mount: toon({ color: '#8fa7b8' }), snow: toon({ color: '#f4f6fa' }),
  iron: toon({ color: '#5c5a57' }), bronze: toon({ color: '#b08a4a' }), wood: toon({ color: '#7a5434' }), door: toon({ color: '#5a3a24' }),
  window: toon({ color: '#2b2430' }), red: toon({ color: '#b8282b' }),
};
M.banner = new THREE.MeshToonMaterial({ gradientMap: grad, map: P.tex(P.banner()), alphaTest: 0.5, side: THREE.DoubleSide });
// helmet
const helmetIn = P.tex(P.helmetInside()); helmetIn.wrapS = helmetIn.wrapT = THREE.ClampToEdgeWrapping;
M.helmIn = new THREE.MeshToonMaterial({ gradientMap: grad, map: helmetIn, side: THREE.BackSide });
M.helmOut = toon({ color: '#8f8a7e' });

// ---------- ink / normal-depth contract ----------
const NOINK = 'noink'; // userData flag: never outlined (cards, fx, water handled specially)
const ndMat = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vN = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`,
  side: THREE.DoubleSide,
});
const cardNd = (map) => new THREE.ShaderMaterial({
  uniforms: { map: { value: map } },
  vertexShader: `varying vec2 vUv; varying float vD; void main(){ vUv=uv; vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying float vD; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.,0.,0.,vD); }`,
  side: THREE.DoubleSide,
});
const waterNd = new THREE.ShaderMaterial({
  vertexShader: `varying float vD; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `varying float vD; void main(){ gl_FragColor=vec4(.5,1.,.5,vD); }`,
});

// ---------- helpers ----------
const add = (geo, mat, x = 0, y = 0, z = 0, parent = scene, opts = {}) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = opts.cast ?? true; m.receiveShadow = true; parent.add(m); return m;
};
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const uvScale = (geo, su, sv) => { const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * su, uv.getY(i) * sv); return geo; };
/** box with world-scaled UVs per face (texel density 1 tile per `t` metres) */
const tbox = (w, h, d, t = 2) => {
  const g = box(w, h, d), uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; uv.setXY(i, uv.getX(i) * dims[f][0] / t, uv.getY(i) * dims[f][1] / t); }
  return g;
};

// ---------- sky ----------
const skyU = { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3() }, sunCol: { value: new THREE.Color() }, sunSize: { value: 0 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 16), new THREE.ShaderMaterial({
  uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform vec3 top, hor, sunDir, sunCol; uniform float sunSize; varying vec3 vP;
    void main(){ float h = clamp(vP.y,0.,1.); vec3 c = mix(hor, top, pow(h, .55)); if(vP.y<0.) c = hor;
      float s = dot(normalize(vP), normalize(sunDir)); c += sunCol * (smoothstep(1.-sunSize, 1.-sunSize*.6, s) + .35*pow(max(s,0.), 24.)*step(.001,sunSize));
      gl_FragColor = vec4(c,1.); }`,
}));
sky.userData.sky = true; scene.add(sky);

// ---------- lights ----------
const hemi = new THREE.HemisphereLight('#ffffff', '#ffffff', 1); scene.add(hemi);
const sun = new THREE.DirectionalLight('#ffffff', 2); sun.castShadow = true;
sun.shadow.mapSize.set(2048 * SC, 2048 * SC); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2;
scene.add(sun); scene.add(sun.target);
scene.fog = new THREE.Fog('#ffffff', 40, 600);

// ---------- world (Grace Groner sets) ----------
import * as P2 from './paint2.js';
const DECK = 0;
const world = new THREE.Group(); scene.add(world);
const col = (c) => toon({ color: c });
const tm = (c, rx_ = 1, ry_ = 1, color = '#ffffff') => toon({ map: P.tex(c, rx_, ry_), color });
const signMat = (c) => { const t = P.tex(c); t.colorSpace = THREE.SRGBColorSpace; return toon({ map: t }); };
const glowMat = (c) => { const t = P.tex(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshBasicMaterial({ map: t, fog: false }); };
/** textured plane facing +z (rotY to turn). Text reads correctly from the front. */
const plane = (w, h, mat, x, y, z, parent = world, rotY = 0) => { const m = add(new THREE.PlaneGeometry(w, h), mat, x, y, z, parent, { cast: false }); m.rotation.y = rotY; return m; };
const sign = (w, h, bg, lines, x, y, z, parent = world, rotY = 0, opts = {}) => {
  const k = 256; const c = P2.sign(Math.round(w * k), Math.round(h * k), bg, lines.map(([t, s, cl, o]) => [t, s * k, cl, o]), opts);
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rotY; parent.add(g);
  add(box(w + 0.08, h + 0.08, 0.08), col('#3a2a20'), 0, 0, -0.05, g); plane(w, h, signMat(c), 0, 0, 0.002, g); return g;
};
const MW = {
  grass: (() => { const m = M.grass.clone(); m.map = M.grass.map.clone(); m.map.repeat.set(60, 60); m.map.needsUpdate = true; return m; })(),
  asphalt: tm(P2.asphalt(), 30, 3), walk: col('#d8cfbd'), curb: col('#bdb3a2'), white: col('#f6f2ea'), line: col('#f0d66a'),
  brick: tm(P2.brick(), 4, 2), cork: tm(P2.cork(), 1, 1), checker: tm(P2.checker(), 6, 5), books: tm(P2.books(), 1, 1),
  wood: col('#8a5a36'), woodD: col('#5c3a22'), woodL: col('#b88a5a'), brass: col('#d6a845'), dark: col('#2b2430'), glass: col('#9fc8e0'),
  red: col('#b83a33'), pink: col('#f3b6c6'), cream: col('#f3e6cc'), gold: col('#e0b040'),
};
// ======================= TOWN (x -40..140, z -30..20) =======================
const ground = add(new THREE.PlaneGeometry(800, 800), MW.grass, 60, 0, 0, world, { cast: false }); ground.rotation.x = -Math.PI / 2;
const road = add(new THREE.PlaneGeometry(400, 7), MW.asphalt, 60, 0.02, 4.5, world, { cast: false }); road.rotation.x = -Math.PI / 2;
for (let x = -120; x < 260; x += 6) { const l = add(new THREE.PlaneGeometry(2.6, 0.18), MW.line, x, 0.03, 4.5, world, { cast: false }); l.rotation.x = -Math.PI / 2; }
add(tbox(400, 0.16, 2.1, 1), MW.walk, 60, 0.08, -0.05, world, { cast: false });
add(tbox(400, 0.2, 0.25, 1), MW.curb, 60, 0.1, 1.0, world, { cast: false });
add(tbox(400, 0.16, 2.1, 1), MW.walk, 60, 0.08, 9.1, world, { cast: false });
const gable = (w, d, h, mat) => { const s = new THREE.Shape(); s.moveTo(-w / 2 - 0.4, 0); s.lineTo(w / 2 + 0.4, 0); s.lineTo(0, h); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: d + 0.8, bevelEnabled: false }); g.translate(0, 0, -(d + 0.8) / 2); return new THREE.Mesh(g, mat); };
const usHouse = (x, z, w, d, h, wall, roofC, door, o = {}) => {
  const g = new THREE.Group(); g.position.set(x, 0, z); world.add(g);
  add(tbox(w, h, d, 2), toon({ map: M.plaster.map, color: wall }), 0, h / 2, 0, g);
  for (let i = 1; i < 7; i++) add(box(w + 0.02, 0.05, d + 0.02), col(new THREE.Color(wall).multiplyScalar(0.86).getStyle()), 0, i * h / 7, 0, g, { cast: false });
  const r = gable(w, d, h * 0.55, [col(roofC), toon({ map: M.roof.map, color: roofC })]); r.position.y = h; r.castShadow = true; g.add(r);
  add(box(1.1, 2.4, 0.12), col(door), o.doorX ?? 0, 1.2, d / 2 + 0.06, g);
  add(box(0.12, 0.12, 0.06), MW.brass, (o.doorX ?? 0) + 0.38, 1.2, d / 2 + 0.14, g);
  add(box(1.9, 0.25, 0.9), MW.walk, o.doorX ?? 0, 0.12, d / 2 + 0.45, g);
  for (const wx of (o.windows || [-w * 0.3, w * 0.3])) {
    add(box(1.5, 1.6, 0.1), MW.white, wx, h * 0.55, d / 2 + 0.05, g, { cast: false });
    add(box(1.25, 1.35, 0.1), MW.glass, wx, h * 0.55, d / 2 + 0.08, g, { cast: false }).visible = o.glowAt !== wx;
    if (o.glowAt !== wx) add(box(0.08, 1.35, 0.12), MW.white, wx, h * 0.55, d / 2 + 0.1, g, { cast: false });
    add(box(1.7, 0.14, 0.3), MW.white, wx, h * 0.55 - 0.85, d / 2 + 0.15, g, { cast: false });
  }
  return g;
};
const tree = (x, z, h = 5, s = 1) => { const g = new THREE.Group(); g.position.set(x, 0, z); world.add(g); add(new THREE.CylinderGeometry(0.22 * s, 0.3 * s, h, 7), M.trunk, 0, h / 2, 0, g); const c = add(new THREE.SphereGeometry(1, 14, 10), M.pine, 0, h + 0.4, 0, g); c.scale.set(2.4 * s, 2.0 * s, 2.4 * s); add(new THREE.SphereGeometry(1, 12, 8), M.bush, 1.0 * s, h - 0.6, 0.6, g).scale.set(1.5 * s, 1.3 * s, 1.5 * s); return g; };
const bush = (x, z, s = 1) => add(new THREE.SphereGeometry(0.8 * s, 12, 8), M.bush, x, 0.35 * s, z, world).scale.set(1.3, 0.8, 1);
const fence = (x0, x1, z) => { for (let x = x0; x <= x1; x += 0.45) { add(box(0.14, 0.95, 0.05), MW.white, x, 0.48, z, world); } add(box(x1 - x0 + 0.3, 0.1, 0.06), MW.white, (x0 + x1) / 2, 0.7, z - 0.04, world); add(box(x1 - x0 + 0.3, 0.1, 0.06), MW.white, (x0 + x1) / 2, 0.3, z - 0.04, world); };
// Grace's one-bedroom cottage (x = -16)
const cottage = usHouse(-16, -9, 7, 6, 3.4, '#f4efe4', '#6e5a5a', '#4f7fa8', { windows: [-1.9, 1.9], glowAt: -1.9 });
const winMoney = plane(1.25, 1.35, glowMat(P2.windowMoney()), -16 - 1.9, 3.4 * 0.55, -9 + 3 + 0.12);
fence(-22, -17.2, -2.2); fence(-14.8, -10, -2.2);
add(box(1.6, 0.12, 4.6), MW.walk, -16, 0.07, -3.9, world, { cast: false }); // path to door
add(box(0.12, 1.1, 0.12), MW.woodD, -12.5, 0.55, -2.0, world);
add(tbox(0.7, 0.45, 0.4, 1), col('#4f7fa8'), -12.5, 1.25, -2.0, world);
sign(0.62, 0.16, '#f6f0e2', [['GRONER', 0.1, '#2a1e1a']], -12.5, 1.25, -1.78, world, 0, { bw: 3 });
// neighbours
usHouse(-4, -10, 9, 7, 4.6, '#f2d68a', '#8a4a3a', '#7a3a2e');
usHouse(8, -10, 8, 7, 4.4, '#bcd6e0', '#4a5a7a', '#a8343a');
usHouse(-28, -10, 8, 7, 4.2, '#e8c4b0', '#6a4a4a', '#3f6a4a');
usHouse(19, -11, 8, 7, 4.8, '#e0e6c8', '#5a6a4a', '#5a3a24');
for (const [x, z, h] of [[-22, -4, 4.6], [-9.5, -5, 5.2], [2.2, -4.4, 5.5], [13.6, -5, 4.8], [-34, -4, 5], [26, -4.5, 5.2]]) tree(x, z, h);
for (const [x, z] of [[-19, -6.4], [-13, -6.4], [-7.5, -6.2], [-0.8, -6.3], [5, -6.3], [11, -6.3]]) bush(x, z);
// red car parked at the curb in front of Hal's house
const car = new THREE.Group(); car.position.set(-1.6, 0, 2.3); world.add(car);
add(tbox(4.4, 0.85, 1.9, 1), col('#c8302c'), 0, 0.75, 0, car);
add(tbox(2.5, 0.75, 1.7, 1), col('#c8302c'), -0.2, 1.5, 0, car);
for (const s of [-1, 1]) add(box(1.05, 0.55, 0.02), col('#2e3a4a'), -0.2 + s * 0.6, 1.52, 0.86, car);
add(box(0.25, 0.2, 0.05), col('#fff4c0'), 2.2, 0.85, 0.7, car); add(box(0.25, 0.2, 0.05), col('#fff4c0'), 2.2, 0.85, -0.7, car);
add(box(4.5, 0.18, 1.95), MW.white, 0, 0.42, 0, car);
for (const [x, z] of [[-1.4, 0.95], [1.4, 0.95], [-1.4, -0.95], [1.4, -0.95]]) { const w = add(new THREE.CylinderGeometry(0.42, 0.42, 0.3, 18), col('#222026'), x, 0.42, z, car); w.rotation.x = Math.PI / 2; add(new THREE.CylinderGeometry(0.2, 0.2, 0.32, 12), col('#c9c9cc'), x, 0.42, z, car).rotation.x = Math.PI / 2; }
// far side of the street (behind camera in most shots)
for (const [x, c] of [[-20, '#e9d8c0'], [-6, '#c8dcc8'], [8, '#f0c8c0'], [22, '#d8d0e8']]) { const h = usHouse(x, 17, 8, 7, 4.4, c, '#5a5060', '#6a4a3a'); h.rotation.y = Math.PI; }
// rummage sale (x = 42)
const RUM = 42;
usHouse(RUM, -11, 15, 7, 5.2, '#efe2cc', '#7a5a50', '#8a3a2e', { windows: [-5, -2.5, 2.5, 5] });
sign(4.6, 1.0, '#f6efdc', [['RUMMAGE SALE', 0.55, '#b83a33']], RUM, 4.6, -7.4);
for (const tx of [RUM - 2.2, RUM + 1.6]) {
  add(tbox(3.2, 0.1, 1.2, 1), MW.woodL, tx, 1.0, -3.2, world); for (const sx of [-1.4, 1.4]) for (const sz of [-0.5, 0.5]) add(box(0.08, 1.0, 0.08), MW.woodD, tx + sx, 0.5, -3.2 + sz, world);
  add(box(3.2, 0.85, 0.04), col('#f4efe2'), tx, 0.62, -2.62, world);
  ['#9cc0e0', '#e8a898', '#d8d890', '#b8a0d8', '#e07a7a'].forEach((cc, i) => { for (let j = 0; j < 2; j++) add(box(0.5, 0.12, 0.45), col(cc), tx - 1.2 + i * 0.6, 1.11 + j * 0.12, -3.2, world); });
}
sign(0.7, 0.5, '#fffaf0', [['25¢', 0.3, '#b83a33']], RUM + 3.4, 1.55, -2.9); add(box(0.05, 0.6, 0.05), MW.woodD, RUM + 3.4, 1.05, -2.95, world);
{ const rack = new THREE.Group(); rack.position.set(RUM + 5.6, 0, -3.6); world.add(rack);
  for (const s of [-1, 1]) add(new THREE.CylinderGeometry(0.04, 0.04, 2.1, 8), col('#7a7a80'), s * 1.1, 1.05, 0, rack);
  add(new THREE.CylinderGeometry(0.04, 0.04, 2.3, 8), col('#7a7a80'), 0, 2.08, 0, rack).rotation.z = Math.PI / 2;
  ['#c85a5a', '#5a8ab0', '#e0b860', '#7aa060'].forEach((cc, i) => add(tbox(0.45, 1.2, 0.2, 1), col(cc), -0.75 + i * 0.5, 1.4, 0, rack)); }
for (let i = 0; i < 9; i++) { const f = add(new THREE.ConeGeometry(0.22, 0.4, 3), col(['#e07a6a', '#f0c860', '#6aa0d0'][i % 3]), RUM - 4 + i, 3.9 - Math.sin(i / 8 * Math.PI) * 0.4, -7.3, world); f.rotation.x = Math.PI; }
tree(RUM - 9, -6, 5.6); tree(RUM + 9.5, -6.5, 5);
// lottery kiosk (x = 74)
const KIO = 74;
usHouse(KIO, -12, 16, 6, 6, '#d99a7a', '#5a4a4a', '#5a3a24', { windows: [-5, 5] });
{ const k = new THREE.Group(); k.position.set(KIO, 0, -4.2); world.add(k);
  add(tbox(4.2, 3.0, 2.4, 1), col('#3f8a6a'), 0, 1.5, 0, k);
  add(box(3.2, 1.3, 0.1), col('#2a2f36'), 0, 1.95, 1.22, k);
  add(tbox(4.4, 0.12, 0.7, 1), MW.woodL, 0, 1.22, 1.45, k);
  for (let i = 0; i < 6; i++) add(box(0.78, 0.12, 1.1), col(i % 2 ? '#f0d060' : '#f8f4e8'), -2 + i * 0.8, 3.2, 1.3, k).rotation.x = 0.35;
  sign(3.0, 0.8, '#f2c845', [['LOTTERY', 0.55, '#b8282b']], 0, 3.95, 0.4, k);
  ['#f2c845', '#e57a7a', '#7ac0e5', '#f2c845', '#e57a7a'].forEach((cc, i) => sign(0.45, 0.6, cc, [['7', 0.3, '#b8282b']], -1.4 + i * 0.7, 0.75, 1.23, k, 0, { bw: 4 }));
}
tree(KIO - 8, -5, 5); tree(KIO + 8, -5.5, 5.4);
// college (x = 118)
const COL = 118;
{ const c = new THREE.Group(); c.position.set(COL, 0, -24); world.add(c);
  add(tbox(24, 9, 8, 2), MW.brick, 0, 4.5, 0, c);
  const r = gable(24, 8, 3, [col('#5a4a4a'), toon({ map: M.roof.map, color: '#6a5050' })]); r.position.y = 9; c.add(r);
  add(tbox(5, 15, 5, 2), MW.brick, 0, 7.5, 0.5, c); const sp = add(new THREE.ConeGeometry(3.8, 4, 4), col('#4a3a3a'), 0, 17, 0.5, c); sp.rotation.y = Math.PI / 4;
  add(new THREE.CylinderGeometry(1.3, 1.3, 0.12, 32), MW.white, 0, 12.5, 3.05, c).rotation.x = Math.PI / 2;
  add(box(0.12, 0.9, 0.05), MW.dark, 0, 12.8, 3.15, c); add(box(0.7, 0.12, 0.05), MW.dark, 0.3, 12.5, 3.15, c);
  for (const wx of [-9, -5.5, 5.5, 9]) for (const wy of [3, 6.5]) { add(box(1.8, 2.2, 0.1), MW.white, wx, wy, 4.05, c); add(box(1.5, 1.9, 0.1), MW.glass, wx, wy, 4.1, c); }
  add(box(3, 4, 0.2), col('#5a3a24'), 0, 2, 3.1, c);
  for (let i = 0; i < 4; i++) add(box(7 - i * 0.6, 0.25, 1.2), MW.walk, 0, 0.12 + i * 0.25 * 0, 4.6 + i * 0.4, c, { cast: false });
}
add(box(3.2, 0.06, 22), MW.walk, COL, 0.04, -9, world, { cast: false });
for (const s of [-1, 1]) { add(tbox(1.1, 4.2, 1.1, 1.5), MW.brick, COL + s * 3.6, 2.1, -6, world); add(box(1.4, 0.35, 1.4), MW.cream, COL + s * 3.6, 4.35, -6, world); }
{ const arch = add(new THREE.TorusGeometry(3.6, 0.1, 8, 40, Math.PI), col('#2a2a30'), COL, 4.2, -6, world); }
sign(3.4, 0.8, '#f6efdc', [['COLLEGE', 0.5, '#8a2a2a']], COL, 6.4, -5.95);
for (const [x, z] of [[-10, -12], [10, -12], [-13, -4], [13, -4], [-8, -18], [8, -18]]) tree(COL + x, z, 6);
fence(COL - 16, COL - 5, -6.2); fence(COL + 5, COL + 16, -6.2);

// ======================= INTERIORS (x = 300 + 40*i, z = 0) =======================
const ROOMS = {};
const room = (i, o) => {
  const ox = 300 + 40 * i, g = new THREE.Group(); g.position.set(ox, 0, 600); world.add(g);
  const w = o.w || 12, d = o.d || 10, h = o.h || 6.5;
  add(tbox(w + 2, 0.2, d + 6, 2), o.floor || toon({ map: M.plank.map, color: '#d8b48a' }), 0, -0.1, d / 2 - 3, g, { cast: false });
  add(tbox(w, h, 0.3, 3), o.wall, 0, h / 2, -3, g, { cast: false });
  for (const s of [-1, 1]) add(tbox(0.3, h, d + 3, 3), o.wall, s * w / 2, h / 2, d / 2 - 3, g, { cast: false });
  if (o.wains) { add(tbox(w, 1.3, 0.12, 2), o.wains, 0, 0.65, -2.8, g); for (const s of [-1, 1]) add(tbox(0.12, 1.3, d + 3, 2), o.wains, s * (w / 2 - 0.16), 0.65, d / 2 - 3, g); add(box(w, 0.1, 0.18), MW.woodD, 0, 1.32, -2.76, g); }
  add(box(w, 0.18, 0.12), MW.woodD, 0, h - 0.1, -2.8, g);
  ROOMS[o.name] = g; g.userData.ox = ox; return g;
};
const wp = (bg, dot, kind, rx_ = 3, ry_ = 2) => tm(P2.wallpaper(bg, dot, kind), rx_, ry_);
const framePic = (g, kind, x, y, z, w = 1.2, h = 0.96) => plane(w, h, signMat(P2.frameArt(kind)), x, y, z, g);
const rug = (g, x, z, rx_, rz, c) => { const r = add(new THREE.CylinderGeometry(1, 1, 0.03, 40), col(c), x, 0.02, z, g, { cast: false }); r.scale.set(rx_, 1, rz); };
const table = (g, x, z, w, d, h, mat = MW.wood) => { add(tbox(w, 0.12, d, 1), mat, x, h, z, g); for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(box(0.12, h, 0.12), MW.woodD, x + sx * (w / 2 - 0.15), h / 2, z + sz * (d / 2 - 0.15), g); };
const lampF = (g, x, z, warm = '#ffe2a0') => { add(new THREE.CylinderGeometry(0.05, 0.05, 2.4, 8), MW.dark, x, 1.2, z, g); add(new THREE.CylinderGeometry(0.3, 0.45, 0.5, 16, 1, true), col(warm), x, 2.5, z, g); add(new THREE.CylinderGeometry(0.35, 0.35, 0.05, 16), MW.dark, x, 0.03, z, g); };
const plant = (g, x, z) => { add(new THREE.CylinderGeometry(0.28, 0.22, 0.5, 12), col('#c46a3a'), x, 0.25, z, g); for (let i = 0; i < 5; i++) { const l = add(new THREE.SphereGeometry(0.35, 8, 6), M.bush, x + Math.cos(i * 1.3) * 0.2, 0.75 + (i % 2) * 0.25, z + Math.sin(i * 1.3) * 0.2, g); l.scale.set(0.6, 1.2, 0.6); } };
const winBright = (g, x, y, w, h) => { add(box(w + 0.2, h + 0.2, 0.1), MW.white, x, y, -2.8, g); plane(w, h, glowMat(P2.brightWindow()), x, y, -2.74, g); add(box(0.08, h, 0.12), MW.white, x, y, -2.72, g); add(box(w, 0.08, 0.12), MW.white, x, y, -2.72, g); };
const curtainP = (g, x, y, h, c) => add(tbox(0.7, h, 0.15, 1), col(c), x, y, -2.66, g);

// 0 living room (meet Grace)
{ const g = room(0, { name: 'living', wall: wp('#a8c4a6', '#e9dcc8', 'flowers'), wains: col('#8a5a3a') });
  framePic(g, 'flowers', -3.4, 3.4, -2.84); framePic(g, 'landscape', 3.2, 3.6, -2.84, 1.5, 1.1); framePic(g, 'portrait', 3.6, 2.2, -2.84, 0.8, 0.7);
  add(tbox(3.6, 0.55, 1.1, 1), col('#c98a6a'), -0.2, 0.55, -2.1, g); add(tbox(3.6, 1.0, 0.3, 1), col('#c98a6a'), -0.2, 1.1, -2.55, g); for (const s of [-1, 1]) add(tbox(0.3, 0.8, 1.1, 1), col('#b87a5a'), -0.2 + s * 1.8, 0.75, -2.1, g);
  lampF(g, 2.6, -2.2); plant(g, -3.6, -2.0); rug(g, 0, 0.4, 3.2, 1.6, '#4f8a7a'); }
// 1 evidence board room
{ const g = room(1, { name: 'board', wall: wp('#7a6a82', '#8f80a0', 'stripes'), wains: col('#4a3a40') });
  add(tbox(4.6, 3.3, 0.2, 2), MW.woodD, 0, 3.4, -2.7, g); add(tbox(4.3, 3.0, 0.1, 2), MW.cork, 0, 3.4, -2.58, g); }
// 2 ballroom
{ const g = room(2, { name: 'ballroom', wall: wp('#efd2b4', '#f8e8d2', 'stripes'), wains: col('#a8343a'), floor: toon({ map: M.marble.map, color: '#e9d9c4' }) });
  for (const x of [-3.2, 3.2]) add(new THREE.CylinderGeometry(0.35, 0.42, 6.2, 16), col('#f6efe2'), x, 3.1, -2.3, g);
  for (const x of [-5.2, 5.2]) add(tbox(1.4, 6.2, 0.4, 1), col('#9a2a34'), x, 3.1, -2.4, g);
  for (let i = 0; i < 9; i++) add(new THREE.SphereGeometry(0.12, 8, 6), col('#fff2c0'), -1 + (i % 5) * 0.5, 5.6 - Math.floor(i / 5) * 0.3, -1.5, g);
  rug(g, 0, 0.5, 3.5, 2.2, '#a8343a'); }
// 3 family fortune
{ const g = room(3, { name: 'family', wall: wp('#b4b4c2', '#a2a2b0', 'stripes'), wains: col('#6a6a78') });
  add(tbox(5.8, 6.4, 0.1, 3), wp('#e0c07a', '#f0d898', 'flowers'), -3.1, 3.2, -2.7, g);
  winBright(g, 3.4, 3.4, 1.8, 2.2);
  const ch = new THREE.Group(); ch.position.set(-3.2, 0, -1.6); g.add(ch);
  add(tbox(2.0, 1.1, 1.1, 1), col('#9a6a3a'), 0, 0.55, 0, ch); const lid = add(new THREE.CylinderGeometry(0.55, 0.55, 2.0, 16, 1, false, 0, Math.PI), col('#a8743e'), 0, 1.1, 0, ch); lid.rotation.z = Math.PI / 2; lid.rotation.y = Math.PI / 2;
  for (const x of [-0.8, 0, 0.8]) add(box(0.14, 1.7, 1.15), MW.gold, x, 0.95, 0, ch);
  for (let i = 0; i < 7; i++) add(new THREE.CylinderGeometry(0.12, 0.12, 0.04, 14), MW.gold, -0.6 + i * 0.2, 1.68 + (i % 2) * 0.05, 0.1, ch);
  sign(2.8, 0.7, '#f6efdc', [['FAMILY FORTUNE', 0.32, '#5a3a24']], -3.2, 3.6, -2.6, g); }
// 4 bank 1935
{ const g = room(4, { name: 'bank', wall: toon({ map: M.plaster.map, color: '#e0caa0' }), wains: col('#6a4a2e'), h: 9 });
  const cal = new THREE.Group(); cal.position.set(0, 6.4, -2.7); g.add(cal); add(box(2.2, 2.6, 0.08), col('#3a2a20'), 0, 0, -0.05, cal); plane(2.1, 2.5, signMat(P2.calendar()), 0, 0, 0.01, cal);
  sign(4.2, 0.7, '#3a2a20', [['STOCKS & BONDS', 0.38, '#e8c070']], 0, 4.4, -2.65, g, 0, { borderCol: '#c9963e', bw: 8 });
  add(tbox(10, 1.4, 1.0, 1), MW.woodD, 0, 0.7, -0.6, g); add(tbox(10.2, 0.14, 1.2, 1), MW.woodL, 0, 1.47, -0.6, g);
  for (let x = -4.9; x <= 4.9; x += 0.3) if (Math.abs(x) > 0.75) add(new THREE.CylinderGeometry(0.025, 0.025, 1.6, 6), MW.brass, x, 2.35, -0.95, g);
  add(box(10, 0.1, 0.1), MW.brass, 0, 3.15, -0.95, g); add(box(1.6, 0.1, 0.1), MW.brass, 0, 2.3, -0.95, g);
  for (let x = -4.5; x <= 4.5; x += 1.5) add(box(1.2, 0.8, 0.04), col('#5a3a24'), x, 0.7, -0.08, g); }
// 5 Abbott office
{ const g = room(5, { name: 'office', wall: toon({ map: M.plaster.map, color: '#c8d4bc' }), wains: col('#7a6450'), w: 16 });
  for (const x of [-5, 0, 5]) winBright(g, x, 3.6, 2.4, 2.6);
  sign(5.2, 0.7, '#283a32', [['ABBOTT LABORATORIES', 0.34, '#f0d89a']], 0, 5.75, -2.65, g, 0, { borderCol: '#c9a85a', bw: 8 });
  table(g, 0, -0.6, 2.4, 1.1, 1.05); add(tbox(2.4, 0.9, 0.06, 1), MW.wood, 0, 0.55, -0.06, g);
  const tw = new THREE.Group(); tw.position.set(-0.55, 1.12, -0.6); g.add(tw); add(tbox(0.8, 0.28, 0.55, 1), MW.dark, 0, 0.14, 0, tw); add(box(0.72, 0.3, 0.06), col('#f8f4e8'), 0, 0.42, -0.2, tw); for (let i = 0; i < 8; i++) add(new THREE.CylinderGeometry(0.03, 0.03, 0.03, 8), col('#e8e0d0'), -0.28 + i * 0.08, 0.3, 0.15, tw);
  sign(0.9, 0.22, '#f0d89a', [['SECRETARY', 0.12, '#283a32']], 0, 0.82, 0.0, g, 0, { bw: 3 });
  table(g, -5.4, -1.4, 2.2, 1.0, 1.05); table(g, 5.4, -1.4, 2.2, 1.0, 1.05);
  for (const x of [-7.4, 7.4]) { add(tbox(0.9, 2.2, 0.8, 1), col('#7a8a7a'), x, 1.1, -2.2, g); for (let k = 0; k < 3; k++) add(box(0.7, 0.55, 0.04), col('#8a9a8a'), x, 0.5 + k * 0.68, -1.78, g); }
  add(new THREE.CylinderGeometry(0.09, 0.14, 0.3, 10), col('#9ae0c8'), -5.0, 1.27, -1.3, g); }
// 6 bedroom
{ const g = room(6, { name: 'bedroom', wall: wp('#c4b4d4', '#e4d8ea', 'flowers'), wains: col('#8a6a8a') });
  const dr = new THREE.Group(); dr.position.set(-2.4, 0, -2.1); g.add(dr); add(tbox(2.6, 1.6, 1.0, 1), col('#9a6a42'), 0, 0.8, 0, dr);
  for (let k = 0; k < 3; k++) { add(box(2.3, 0.42, 0.04), col('#b07a4c'), 0, 0.32 + k * 0.48, 0.52, dr); add(new THREE.SphereGeometry(0.06, 8, 6), MW.brass, 0, 0.32 + k * 0.48, 0.56, dr); }
  framePic(g, 'landscape', 2.4, 3.6, -2.84, 1.6, 1.2); plant(g, -3.4, -1.8); }
// 7 history hall (long)
{ const g = room(7, { name: 'history', wall: toon({ map: M.plaster.map, color: '#e8dcc0' }), wains: col('#7a5038'), w: 34 }); }
// 8 kitchen
{ const g = room(8, { name: 'kitchen', wall: toon({ map: M.plaster.map, color: '#f2dc9a' }), wains: col('#7aaa9a'), floor: MW.checker });
  winBright(g, 0, 3.6, 2.6, 2.0); curtainP(g, -1.6, 3.6, 2.4, '#e07a6a'); curtainP(g, 1.6, 3.6, 2.4, '#e07a6a');
  table(g, -0.6, -0.6, 3.6, 1.4, 1.05, col('#c08a5a'));
  const jar = add(new THREE.CylinderGeometry(0.38, 0.38, 0.9, 24), new THREE.MeshToonMaterial({ gradientMap: grad, color: '#cfeaf2', transparent: true, opacity: 0.55 }), -1.4, 1.56, -0.5, g);
  add(new THREE.CylinderGeometry(0.4, 0.4, 0.12, 24), col('#b8943e'), -1.4, 2.07, -0.5, g);
  plane(0.62, 0.3, signMat(P2.jarLabel()), -1.4, 1.5, -0.11, g);
  ROOMS.kitchen.userData.coins = []; for (let i = 0; i < 14; i++) { const c = add(new THREE.CylinderGeometry(0.1, 0.1, 0.03, 14), MW.gold, -1.4 + ((i * 7) % 5 - 2) * 0.06, 1.13 + i * 0.022, -0.5 + ((i * 3) % 5 - 2) * 0.05, g); c.visible = false; ROOMS.kitchen.userData.coins.push(c); }
  ROOMS.kitchen.userData.stack = []; for (let i = 0; i < 8; i++) { const s = add(box(0.7, 0.05, 0.5), signMat(P2.certificate()), 0.3, 1.14 + i * 0.055, -0.5, g); s.rotation.y = (i % 3 - 1) * 0.08; s.visible = false; ROOMS.kitchen.userData.stack.push(s); } }
// 9 night room
{ const g = room(9, { name: 'night', wall: wp('#4a5480', '#5c6898', 'flowers'), wains: col('#3a3444') });
  add(box(2.2, 2.6, 0.1), MW.white, 2.6, 3.6, -2.8, g); plane(2.0, 2.4, glowMat(P2.moonWindow()), 2.6, 3.6, -2.74, g);
  lampF(g, -2.6, -1.8, '#ffd480');
  const ch = new THREE.Group(); ch.position.set(0, 0, -1.2); g.add(ch); ROOMS.night.userData.chair = ch;
  add(tbox(1.9, 0.55, 1.2, 1), col('#b8343e'), 0, 0.5, 0, ch); add(tbox(1.9, 1.7, 0.35, 1), col('#a82e38'), 0, 1.3, -0.55, ch);
  for (const s of [-1, 1]) add(tbox(0.35, 0.95, 1.2, 1), col('#c43e48'), s * 0.95, 0.72, 0, ch);
  rug(g, 0, 0.6, 3, 1.4, '#7a3a3a'); }
// 10 lawyer office
{ const g = room(10, { name: 'lawyer', wall: toon({ map: M.plaster.map, color: '#b08860' }), wains: col('#5a3a24'), w: 14 });
  add(tbox(6, 4.2, 0.4, 2), MW.books, 2.8, 2.6, -2.6, g);
  add(box(2.4, 2.8, 0.1), MW.white, -3.6, 3.6, -2.8, g); plane(2.2, 2.6, glowMat(P2.brightWindow()), -3.6, 3.6, -2.74, g);
  curtainP(g, -5.0, 3.6, 3.2, '#7a2a34'); curtainP(g, -2.2, 3.6, 3.2, '#7a2a34');
  const desk = new THREE.Group(); desk.position.set(0.8, 0, -1.2); g.add(desk); ROOMS.lawyer.userData.desk = desk;
  add(tbox(3.4, 1.1, 1.3, 1), col('#6a4026'), 0, 0.55, 0, desk); add(tbox(3.6, 0.1, 1.45, 1), col('#7a4c2e'), 0, 1.15, 0, desk);
  add(new THREE.CylinderGeometry(0.07, 0.07, 0.4, 8), MW.brass, 1.3, 1.4, -0.2, desk); add(new THREE.ConeGeometry(0.25, 0.25, 12, 1, true), col('#3f7a4a'), 1.3, 1.65, -0.2, desk);
  rug(g, 0, 1.2, 3.6, 1.4, '#3f6a5a'); }
// 11 cake
{ const g = room(11, { name: 'cake', wall: wp('#c4a8c0', '#d8c0d4', 'stripes'), wains: col('#7a5a78') });
  table(g, 0, -0.8, 3.4, 1.4, 1.05); add(tbox(3.6, 0.5, 1.6, 1), col('#f6f0e6'), 0, 0.92, -0.8, g);
  add(new THREE.CylinderGeometry(0.75, 0.75, 0.06, 32), col('#f8f4ee'), 0, 1.2, -0.8, g);
  add(new THREE.CylinderGeometry(0.62, 0.62, 0.55, 32), col('#f3b6c6'), 0, 1.5, -0.8, g); add(new THREE.CylinderGeometry(0.64, 0.64, 0.08, 32), col('#fff8f2'), 0, 1.79, -0.8, g);
  for (let i = 0; i < 12; i++) add(new THREE.SphereGeometry(0.06, 8, 6), MW.white, Math.cos(i / 12 * 6.283) * 0.6, 1.8, -0.8 + Math.sin(i / 12 * 6.283) * 0.6, g); }
// 12 desk top (seen from above)
{ const g = room(12, { name: 'desktop', wall: col('#6a4a30'), floor: col('#6a4a30') });
  add(tbox(8, 0.3, 10, 2), toon({ map: M.plank.map, color: '#c08a5a' }), 0, 1.0, 0, g);
  add(tbox(1.6, 0.04, 2.0, 1), col('#f6efd8'), -2.4, 1.17, -2.6, g); add(new THREE.CylinderGeometry(0.06, 0.06, 1.8, 8), col('#3a3a44'), 2.6, 1.2, -2.6, g).rotation.z = Math.PI / 2;
  add(new THREE.CylinderGeometry(0.45, 0.4, 0.5, 20), col('#f4f0e6'), 2.6, 1.4, 3.2, g);
  ROOMS.desktop.userData.certs = [0, 1, 2].map(() => { const c = add(box(1.7, 0.02, 1.17), [col('#f6efd8'), col('#f6efd8'), signMat(P2.certificate()), col('#f6efd8'), col('#f6efd8'), col('#f6efd8')], 0, 1.2, 0, g); c.visible = false; return c; }); }
// history newspapers + pillar
{ const g = ROOMS.history; ROOMS.history.userData.papers = [['DEPRESSION', '1929', -3.2], ['WORLD WAR II', '1941', -0.1], ['MARKET CRASH', '1987', 3.2]].map(([h, y, x]) => {
    const n = plane(1.6, 2.05, signMat(P2.newspaper(h, y)), x, 3.6, -2.7, g); n.userData.x = x; return n; });
  add(new THREE.CylinderGeometry(0.55, 0.6, 6.5, 18), col('#f2ead8'), 1.6, 3.25, 1.6, g); }
const GL = { DECK };

const clouds = [];
{ const r = P.rng(90);
  for (let i = 0; i < 14; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400; const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200); T.fxCloud(pen, i + 1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.667), new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 650 + r() * 250; m.position.set(60 + Math.cos(a) * d, 120 + r() * 160, Math.sin(a) * d); m.scale.setScalar(160 + r() * 140);
    m.userData.ndSkip = true; m.renderOrder = -1; scene.add(m); clouds.push(m);
  } }
for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, d = 260; const h = add(new THREE.SphereGeometry(60, 20, 10), i % 2 ? M.hill : M.hillFar, 60 + Math.cos(a) * d, -14, Math.sin(a) * d, world, { cast: false }); h.scale.y = 0.45; }

// ---------- cards ----------
const CW = 1200 * SC, CH = 2000 * SC, CM = 2.25; // canvas px, card height in metres (design 600x1000 -> 2.25 m)
const cardGeo = new THREE.PlaneGeometry(CM * 0.6, CM); cardGeo.translate(0, CM / 2 - CM * 0.025, 0);
const blobTex = P.tex(P.radial('20,14,30', 0.6));
class Card {
  constructor(scale = 1) {
    [this.c, this.g] = (() => { const c = document.createElement('canvas'); c.width = CW; c.height = CH; return [c, c.getContext('2d')]; })();
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 4;
    this.mat = new THREE.MeshBasicMaterial({ map: this.t, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, fog: true });
    this.mesh = new THREE.Mesh(cardGeo, this.mat); this.mesh.userData.nd = cardNd(this.t); this.mesh.castShadow = true;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.t, alphaTest: 0.5 });
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, fog: true }));
    this.blob.rotation.x = -Math.PI / 2; this.blob.userData.ndSkip = true; this.blob.renderOrder = 1;
    scene.add(this.mesh); scene.add(this.blob); this.key = ''; this.mesh.visible = this.blob.visible = false;
  }
  draw(key, fn) {
    if (key === this.key) return; this.key = key;
    const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH); g.setTransform(CW / 600, 0, 0, CH / 1000, 0, 0);
    const p = new T.Pen(g); fn(p); this.t.needsUpdate = true;
  }
}
const cards = []; const getCard = (i) => cards[i] || (cards[i] = new Card());

// ---------- render targets & post ----------
const rtColor = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType });
const rtNd = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const rtInk = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsGeo = new THREE.PlaneGeometry(2, 2);
const fs = (mat) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(fsGeo, mat)); return s; };
const inkU = { col: { value: rtColor.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, px: { value: 1.6 }, fogCol: { value: new THREE.Color() },
  sat: { value: 1.08 }, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, vig: { value: 0.22 }, flash: { value: 0 } };
const inkScene = fs(new THREE.ShaderMaterial({ uniforms: inkU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D col, nd; uniform vec2 res; uniform float px, sat, vig, flash; uniform vec3 fogCol, lift, gain; varying vec2 vUv;
  float edgeAt(vec2 uv, float r){
    vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01) return 0.; float d = c.a; vec3 n = c.rgb*2.-1.;
    float e = 0.; float rr = r * clamp(7./d, .62, 1.25);
    for (int i=0;i<16;i++){ float a = float(i)*.785398 + (i>7 ? .39 : 0.); float k = i>7 ? .5 : 1.;
      vec2 o = vec2(cos(a), sin(a))*rr*k/res; vec4 s = texture2D(nd, uv+o);
      float ds = s.a; bool card = dot(s.rgb,s.rgb) < .01;
      if (card && ds > 0.) continue;            // character cards: never outlined by the world ink
      if (card) ds = 1e4;                        // sky
      vec3 ns = s.rgb*2.-1.;
      e = max(e, smoothstep(.006, .02, (ds - d)/d));                           // depth jump, near side only
      if (!card && abs(ds-d)/d < .06) e = max(e, smoothstep(.88, .72, dot(n, ns)) * .9); // crease
    }
    return e * (1. - smoothstep(140., 520., d)*.8);
  }
  void main(){
    vec3 c = texture2D(col, vUv).rgb;
    float e = edgeAt(vUv, px);
    c = mix(c, vec3(.012,.01,.014), e);
    if (flash < -0.5) c = vec3(e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
    c = c*gain + lift;
    vec2 q = vUv-.5; c *= 1. - vig*dot(q*vec2(1.,.75), q*vec2(1.,.75))*2.2;
    c = mix(c, vec3(1.), flash);
    gl_FragColor = vec4(c,1.); }` }));
const dofU = { src: { value: rtInk.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, focus: { value: 5 }, cinf: { value: 0 }, near: { value: 1 } };
const dofScene = fs(new THREE.ShaderMaterial({ uniforms: dofU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D src, nd; uniform vec2 res; uniform float focus, cinf, near; varying vec2 vUv;
  float coc(vec2 uv){ float d = texture2D(nd, uv).a; if (d <= 0.) d = 2000.; float k = 1. - focus/d; return k > 0. ? cinf*k : min(-k*cinf*near, cinf*1.4); }
  void main(){
    float c0 = coc(vUv);
    if (cinf < .5 || c0 < .6) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    vec3 acc = vec3(0.); float wsum = 0.;
    for (int i=0;i<48;i++){ float fi = float(i); float r = sqrt((fi+.5)/48.); float a = fi*2.39996;
      vec2 o = vec2(cos(a), sin(a))*r*c0/res; float cs = coc(vUv+o);
      float w = smoothstep(r*c0-1.5, r*c0+.5, cs + .5);
      acc += texture2D(src, vUv+o).rgb*w; wsum += w; }
    gl_FragColor = linearToOutputTexel(vec4(acc/max(wsum,1e-3), 1.)); }` }));
// final copy with sRGB handled by the renderer output (we render to screen with linear->sRGB in the shader chunk)
dofScene.children[0].material.toneMapped = false;

// ---------- per-frame state ----------
const tmpV = new THREE.Vector3();
function applyLight(L, f) {
  hemi.color.set(L.sky); hemi.groundColor.set(L.ground); hemi.intensity = L.hemi;
  sun.color.set(L.sun); sun.intensity = L.sunI;
  scene.fog.color.set(L.fog); scene.fog.near = L.fogNear; scene.fog.far = L.fogFar;
  skyU.top.value.set(L.skyTop); skyU.hor.value.set(L.skyHor); skyU.sunCol.value.set(L.sunDisc || '#000'); skyU.sunSize.value = L.sunSize || 0;
  inkU.sat.value = L.sat; inkU.gain.value.set(L.gain || '#ffffff'); inkU.lift.value.set(L.lift || '#000000');
  // no water in this world
}
function placeSun(L, focus) {
  // sun direction from azimuth/elevation in world space
  const az = rx(L.az), el = rx(L.el); tmpV.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  skyU.sunDir.value.copy(tmpV);
  sun.position.copy(focus).addScaledVector(tmpV, 80); sun.target.position.copy(focus);
  const ext = L.shadowExt || 30, sc = sun.shadow.camera; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 200; sc.updateProjectionMatrix();
}

function worldState(S, f) {
  const R = ROOMS;
  R.desktop.userData.certs.forEach((c, i) => { const s = (S.certs || [])[i]; c.visible = !!s; if (s) { c.position.set(s.x, s.y, s.z); c.rotation.set(0, s.ry || 0, 0); c.scale.setScalar(s.s || 1); } });
  R.kitchen.userData.coins.forEach((c, i) => { c.visible = i < (S.coins || 0); });
  R.kitchen.userData.stack.forEach((c, i) => { c.visible = i < (S.stack || 0); });
  R.history.userData.papers.forEach((n, i) => { const k = (S.papers || [1, 1, 1])[i]; n.visible = k > 0.01; n.scale.setScalar(Math.max(0.01, k)); });
  winMoney.material.color.setScalar(S.windowGlow ?? 1);
}
function drawActors(list, cam) {
  cards.forEach((c) => { c.mesh.visible = c.blob.visible = false; });
  list.forEach((a, i) => {
    const c = getCard(i);
    c.draw(a.key, a.draw);
    c.mesh.visible = true; c.mesh.position.set(a.x, a.y, a.z);
    const s = a.s || 1; c.mesh.scale.set(s * (a.flip ? -1 : 1), s, s);
    c.mesh.rotation.set(0, Math.atan2(cam.position.x - a.x, cam.position.z - a.z) + (a.yaw || 0), a.roll || 0);
    c.mat.color.set(a.tint || '#ffffff'); c.mat.opacity = a.alpha ?? 1;
    c.mesh.castShadow = a.shadow !== false;
    c.mesh.renderOrder = a.order || 2;
    if (a.blob !== false && a.y < (a.ground ?? DECK) + 0.5) { c.blob.visible = true; c.blob.position.set(a.x, (a.ground ?? DECK) + 0.02, a.z); c.blob.scale.set(0.95 * s, 0.6 * s, 1); }
  });
}
const swapForNd = (on) => {
  scene.traverse((o) => {
    if (!o.isMesh) return;
    if (on) {
      o.userData.mat0 = o.material;
      if (o.userData.ndSkip) { o.userData.vis0 = o.visible; o.visible = false; return; }
      if (o === sky || o.userData.sky) { o.userData.vis0 = o.visible; o.visible = false; return; }
      o.material = o.userData.nd || ndMat;
    } else {
      o.material = o.userData.mat0; if (o.userData.vis0 !== undefined) { o.visible = o.userData.vis0; delete o.userData.vis0; }
    }
  });
};
window.renderFrame = (f) => {
  const S = shotAt(f), L = lightFor(S, f), C = camAt(f);
  applyLight(L, f);
  camera.position.set(...C.pos); camera.up.set(0, 1, 0);
  if (C.upZ) camera.up.set(0, 0, -1);
  camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0));
  camera.fov = C.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const W_ = worldAt(f); worldState(W_, f);
  placeSun(L, new THREE.Vector3(...(C.shadowAt || C.look)));
  drawActors([...actorsAt(f, T), ...fxAt(f, T)], camera);
  sky.position.copy(camera.position);
  for (const c of clouds) c.quaternion.copy(camera.quaternion);
  renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  const D = dofAt(f);
  inkU.px.value = 2.5 * SC; inkU.flash.value = window.DEBUG_E ? -1 : (C.flash || 0); inkU.vig.value = L.vig ?? 0.22;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf * SC; dofU.near.value = D.near ?? 1;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
  return true;
};
window.TOTAL = TOTAL;
window.ready = true;
