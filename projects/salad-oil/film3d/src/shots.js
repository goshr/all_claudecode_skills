import * as THREE from 'three';
import { person, CAST } from './cast.js';
import { cam, place } from './anim.js';
export const DURATION = 2; export const CAPTIONS = []; export const FADES = [];
const STAND = { lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0] };
function lineup({ makeStage }) {
  const scene = makeStage({ shadowSize: 5 });
  const keys = Object.keys(CAST); const ex = ['smug', 'neutral', 'shock', 'happy', 'neutral', 'worried', 'shock', 'neutral'];
  keys.forEach((k, i) => { const h = person(k); h.setPose(STAND); h.setExpr(ex[i]); h.root.position.set((i % 4 - 1.5) * 0.75, 0, i < 4 ? 0 : -1.4); scene.add(h.root); });
  const c = cam(40);
  return { scene, camera: c, update(t) { place(c, [0, 1.5, 5.2], [0, 1.0, -0.6]); } };
}
function faces({ makeStage }) {
  const scene = makeStage({ shadowSize: 5 });
  const hs = Object.keys(CAST).map((k, i) => { const h = person(k); h.setPose(STAND); h.setExpr('neutral'); h.root.position.set((i % 4 - 1.5) * 0.5, 0, i < 4 ? 0 : -0.9); scene.add(h.root); return h; });
  const c = cam(24);
  return { scene, camera: c, update() { place(c, [0, 1.75, 3.0], [0, 1.55, -0.4]); } };
}
export const SHOTS = [{ start: 0, end: 1, build: lineup }, { start: 1, end: 2, build: faces }];
