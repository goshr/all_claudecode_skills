// "She Turned $180 Into $7 Million" — Grace Groner. Timed to voice.wav (57.51 s) + 0.5 s tail, 30 fps.
// Word times come from work/words.json (faster-whisper). Every shot below is one or two narration phrases.
export const FPS = 30, TOTAL = 1740, DECK = 0;
const F = (s) => Math.round(s * 30);
export const SHOTS = [
  { id: 'street', a: 0, b: 76, light: 'day' },
  { id: 'window', a: 77, b: 203, light: 'golden' },
  { id: 'living', a: 204, b: 245, light: 'room' },
  { id: 'cottage', a: 246, b: 320, light: 'day' },
  { id: 'rummage', a: 321, b: 385, light: 'day' },
  { id: 'board', a: 386, b: 472, light: 'room' },
  { id: 'kiosk', a: 473, b: 535, light: 'day' },
  { id: 'ballroom', a: 536, b: 605, light: 'room' },
  { id: 'family', a: 606, b: 700, light: 'room' },
  { id: 'bank', a: 701, b: 781, light: 'room' },
  { id: 'counter', a: 782, b: 866, light: 'room' },
  { id: 'desktop', a: 867, b: 928, light: 'room' },
  { id: 'office', a: 929, b: 1012, light: 'room' },
  { id: 'bedroom', a: 1013, b: 1066, light: 'room' },
  { id: 'history', a: 1067, b: 1241, light: 'room' },
  { id: 'kitchen', a: 1242, b: 1330, light: 'room' },
  { id: 'night', a: 1331, b: 1403, light: 'night' },
  { id: 'will', a: 1404, b: 1451, light: 'room' },
  { id: 'cake', a: 1452, b: 1501, light: 'room' },
  { id: 'campus', a: 1502, b: 1630, light: 'golden' },
  { id: 'reading', a: 1631, b: 1739, light: 'room' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
const RX = (i) => 300 + 40 * i, RZ = 600;
const KIO = 74, RUM = 42, COL = 118;

// ---------- lights ----------
export const LIGHTS = {
  day: { az: 70, el: 48, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.2, sun: '#fff1dc', sunI: 2.4, fog: '#cadcf0', fogNear: 60, fogFar: 700,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, waterDeep: '#2c6c8c', waterShal: '#5aaec4', glint: '#effaff', vig: 0.2, shadowExt: 14 },
  golden: { az: 60, el: 16, sky: '#a898c8', ground: '#6a4c40', hemi: 1.1, sun: '#ffbe7c', sunI: 2.6, fog: '#f0c09a', fogNear: 60, fogFar: 600,
    skyTop: '#6f78b8', skyHor: '#ffc88a', sunDisc: '#fff0c8', sunSize: 0.003, sat: 1.12, gain: '#fff4e6', waterDeep: '#3d5a86', waterShal: '#d99a6e', glint: '#ffe2a8', vig: 0.24, shadowExt: 16 },
  room: { az: 100, el: 58, sky: '#fff2dc', ground: '#a88a6a', hemi: 1.35, sun: '#fff0d8', sunI: 1.7, fog: '#e8d8c0', fogNear: 80, fogFar: 900,
    skyTop: '#e8d8c0', skyHor: '#e8d8c0', sat: 1.08, waterDeep: '#000', waterShal: '#000', glint: '#fff', vig: 0.24, shadowExt: 7 },
  night: { az: 150, el: 40, sky: '#6a78b8', ground: '#4a3a3a', hemi: 0.95, sun: '#ffc888', sunI: 1.3, fog: '#30304a', fogNear: 80, fogFar: 900,
    skyTop: '#20244a', skyHor: '#30304a', sat: 1.05, gain: '#e8e8ff', waterDeep: '#000', waterShal: '#000', glint: '#fff', vig: 0.34, shadowExt: 6 },
};
export const lightFor = (S, f) => ({ ...LIGHTS[S.light] });

// ---------- cameras: {f, pos, look, fov, roll} smootherstep glides, every hold creeps ----------
const R = (i, x, y, z) => [RX(i) + x, y, RZ + z];
const CAMS = {
  street: [
    { f: 0, pos: [-4.6, 1.55, -3.9], look: [-4.2, 1.3, 0.2], fov: 38 },
    { f: 76, pos: [-0.6, 1.75, -4.9], look: [0.1, 1.25, 1.2], fov: 42 },
  ],
  window: [
    { f: 77, pos: [-17.9, 1.9, -3.75], look: [-17.9, 1.86, -6], fov: 40 },
    { f: 132, pos: [-17.9, 1.88, -4.05], look: [-17.9, 1.86, -6], fov: 38 },
    { f: 172, pos: [-16.2, 2.2, 5.6], look: [-16.2, 1.9, -5], fov: 44, ease: 'smooth' },
    { f: 203, pos: [-16.2, 2.15, 5.2], look: [-16.2, 1.85, -5], fov: 43 },
  ],
  living: [
    { f: 204, pos: R(0, 0.5, 1.6, 4.2), look: R(0, 0, 1.4, 0.6), fov: 40 },
    { f: 245, pos: R(0, 0.1, 1.6, 3.5), look: R(0, 0, 1.4, 0.6), fov: 39 },
  ],
  cottage: [
    { f: 246, pos: [-15.2, 6.0, 7.5], look: [-16, 3.6, -9], fov: 44 },
    { f: 320, pos: [-15.0, 1.8, 4.4], look: [-15.6, 1.35, -1.2], fov: 40 },
  ],
  rummage: [
    { f: 321, pos: [RUM + 1.7, 1.85, 4.6], look: [RUM + 2.0, 1.45, -2.4], fov: 44 },
    { f: 385, pos: [RUM + 2.1, 1.8, 3.6], look: [RUM + 2.0, 1.5, -2.2], fov: 42 },
  ],
  board: [
    { f: 386, pos: R(1, 0, 2.4, 6.0), look: R(1, 0, 2.6, -2.4), fov: 44 },
    { f: 418, pos: R(1, 0, 2.45, 5.7), look: R(1, 0, 2.65, -2.4), fov: 44 },
    { f: 440, pos: R(1, 0, 3.2, 3.7), look: R(1, 0, 3.3, -2.4), fov: 44 },
    { f: 472, pos: R(1, 0, 3.25, 3.3), look: R(1, 0, 3.3, -2.4), fov: 43 },
  ],
  kiosk: [
    { f: 473, pos: [KIO + 0.1, 1.75, 2.4], look: [KIO + 0.5, 1.45, -1.9], fov: 40 },
    { f: 535, pos: [KIO + 0.5, 1.7, 0.9], look: [KIO + 0.6, 1.5, -1.9], fov: 39 },
  ],
  ballroom: [
    { f: 536, pos: R(2, -1.3, 1.7, 4.0), look: R(2, 0.2, 1.4, 0.6), fov: 40 },
    { f: 605, pos: R(2, 1.0, 1.6, 3.6), look: R(2, 0.2, 1.45, 0.6), fov: 38 },
  ],
  family: [
    { f: 606, pos: R(3, -3.0, 2.1, 4.4), look: R(3, -3.1, 1.6, -1.6), fov: 42 },
    { f: 640, pos: R(3, -2.9, 2.1, 4.2), look: R(3, -3.1, 1.7, -1.6), fov: 41 },
    { f: 668, pos: R(3, 3.0, 1.6, 3.8), look: R(3, 3.2, 1.15, -0.2), fov: 40 },
    { f: 700, pos: R(3, 3.1, 1.55, 3.3), look: R(3, 3.2, 1.15, -0.2), fov: 39 },
  ],
  bank: [
    { f: 701, pos: R(4, -0.9, 1.7, 5.6), look: R(4, -0.6, 1.45, 0.2), fov: 44 },
    { f: 734, pos: R(4, -0.4, 1.75, 5.2), look: R(4, -0.3, 1.5, 0.2), fov: 43 },
    { f: 756, pos: R(4, 0, 5.9, 2.8), look: R(4, 0, 6.3, -2.7), fov: 38 },
    { f: 781, pos: R(4, 0, 6.0, 2.4), look: R(4, 0, 6.3, -2.7), fov: 37 },
  ],
  counter: [
    { f: 782, pos: R(4, 0.4, 1.85, 4.2), look: R(4, -0.3, 1.6, -0.3), fov: 44 },
    { f: 866, pos: R(4, 0.6, 1.8, 3.7), look: R(4, -0.25, 1.65, -0.3), fov: 43 },
  ],
  desktop: [
    { f: 867, pos: R(12, 0, 6.6, 0.01), look: R(12, 0, 1.15, 0), fov: 40, upZ: 1 },
    { f: 928, pos: R(12, 0, 5.9, 0.01), look: R(12, 0, 1.15, 0), fov: 40, upZ: 1, roll: 4 },
  ],
  office: [
    { f: 929, pos: R(5, -4.6, 1.85, 3.4), look: R(5, -5.0, 1.5, -1.8), fov: 44 },
    { f: 958, pos: R(5, -4.4, 1.85, 3.3), look: R(5, -4.9, 1.5, -1.8), fov: 44 },
    { f: 1012, pos: R(5, 0.9, 1.8, 4.0), look: R(5, 0.2, 1.45, -1.0), fov: 42 },
  ],
  bedroom: [
    { f: 1013, pos: R(6, -1.3, 1.85, 4.8), look: R(6, -1.5, 1.45, -1.2), fov: 44 },
    { f: 1066, pos: R(6, -1.5, 1.8, 4.1), look: R(6, -1.6, 1.5, -1.2), fov: 43 },
  ],
  history: [], // built below (tracks Grace)
  kitchen: [
    { f: 1242, pos: R(8, -0.4, 2.1, 4.2), look: R(8, -0.8, 1.5, -0.6), fov: 44 },
    { f: 1330, pos: R(8, -0.6, 2.0, 3.4), look: R(8, -0.8, 1.55, -0.6), fov: 42 },
  ],
  night: [
    { f: 1331, pos: R(9, 0.4, 1.65, 3.4), look: R(9, 0, 1.2, -1.1), fov: 40 },
    { f: 1403, pos: R(9, 0.1, 1.55, 2.0), look: R(9, 0, 1.25, -1.1), fov: 38, roll: -2 },
  ],
  will: [
    { f: 1404, pos: R(10, 0.3, 1.8, 5.4), look: R(10, 0.4, 1.45, -0.6), fov: 44 },
    { f: 1451, pos: R(10, 0.5, 1.75, 4.8), look: R(10, 0.45, 1.45, -0.6), fov: 43 },
  ],
  cake: [
    { f: 1452, pos: R(11, 0, 2.15, 2.4), look: R(11, 0, 1.75, -0.8), fov: 38 },
    { f: 1501, pos: R(11, 0, 2.05, 1.6), look: R(11, 0, 1.8, -0.8), fov: 36 },
  ],
  campus: [
    { f: 1502, pos: [COL, 3.2, 7.0], look: [COL, 9.5, -24], fov: 44 },
    { f: 1560, pos: [COL, 2.0, 3.6], look: [COL, 2.4, -10], fov: 44 },
    { f: 1630, pos: [COL, 1.8, 3.0], look: [COL, 1.6, -5], fov: 44 },
  ],
  reading: [
    { f: 1631, pos: R(10, 0.3, 1.85, 7.4), look: R(10, 0.3, 1.5, 0.4), fov: 44 },
    { f: 1690, pos: R(10, 0.3, 1.85, 7.0), look: R(10, 0.3, 1.5, 0.4), fov: 44 },
    { f: 1739, pos: R(10, 0.3, 1.8, 6.2), look: R(10, 0.3, 1.55, 0.4), fov: 43 },
  ],
};
// Grace's walk past the decades (history hall): x along the wall, papers at -9, -1.5, 6 (room-local)
const HIST = [[1067, -5.4], [F(36.06), -3.95], [F(37.04), -0.85], [F(38.5), 2.5], [F(40.0), 4.4], [1241, 5.4]];
const histX = (f) => { if (f <= HIST[0][0]) return HIST[0][1]; for (let i = 0; i < HIST.length - 1; i++) if (f <= HIST[i + 1][0]) return lerp(HIST[i][1], HIST[i + 1][1], (f - HIST[i][0]) / (HIST[i + 1][0] - HIST[i][0])); return HIST[HIST.length - 1][1]; };
const histXs = (f) => { let s = 0; for (let k = -6; k <= 6; k++) s += histX(f + k); return s / 13; }; // smoothed
const KICKS = [{ f: F(17.14), a: 0.03 }, { f: F(19.1), a: 0.03 }, { f: F(20.95), a: 0.03 }, { f: F(56.52), a: 0.035 }];
const keyCam = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t), upZ: a.upZ };
  }
};
export const camAt = (f) => {
  const S = shotAt(f);
  let c;
  if (S.id === 'history') { const x = histXs(f); c = { pos: R(7, x + 0.6, 1.9, 6.2), look: R(7, x + 0.6, 2.15, -0.6), fov: 44, roll: 0 }; }
  else c = keyCam(CAMS[S.id], f);
  c.fov *= 1 - 0.00015 * (f - S.a); // creep
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  c.flash = 0;
  if (f >= 701 && f < 707) c.flash = (1 - (f - 701) / 6) * 0.7;       // time jump back to 1935
  if (f >= 1242 && f < 1246) c.flash = (1 - (f - 1242) / 4) * 0.35;
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  const focusOn = { street: [GX(f), 1.6, -0.3], window: f < 150 ? [-17.9, 1.86, -5.9] : [-16, 1.6, -0.4], living: R(0, 0, 1.6, 0.6), rummage: [RUM + 2.6, 1.6, -1.6], board: f < 425 ? R(1, 0, 1.6, 0.6) : R(1, 0, 3.3, -2.45),
    kiosk: [KIO + 0.6, 1.6, -1.9], ballroom: R(2, 0.2, 1.6, 0.6), family: f < 650 ? R(3, -3.2, 1.6, -1.6) : R(3, 3.2, 1.2, -0.2), bank: f < 740 ? R(4, -0.6, 1.6, 0.8) : R(4, 0, 6.3, -2.7),
    counter: R(4, -0.4, 1.6, 0.6), office: f < 970 ? R(5, -5, 1.6, -2.2) : R(5, 0.4, 1.4, -1.25), bedroom: R(6, -0.9, 1.6, -0.5), history: R(7, histXs(f), 1.6, -0.7), kitchen: R(8, -0.6, 1.6, -1.1),
    night: R(9, 0, 1.3, -1.1), will: R(10, -0.25, 1.6, 0.3), cake: R(11, 0, 1.85, -0.8), campus: [COL, 1.6, studZ(f)], reading: R(10, 0.3, 1.6, 0) }[S.id];
  if (!focusOn || S.id === 'desktop' || S.id === 'cottage') return { focus: 10, cinf: 0 };
  return { focus: dist(C.pos, focusOn), cinf: S.id === 'campus' && f < 1560 ? 0 : 7 };
};

// ---------- world state ----------
export const worldAt = (f) => {
  const S = shotAt(f), W = {};
  // three Abbott shares drop onto the desk
  if (S.id === 'desktop') W.certs = [[29.32, -0.3, -0.55, 0.12], [29.55, 0.35, 0.05, -0.1], [29.8, -0.15, 0.7, 0.05]].map(([t, x, z, ry]) => {
    const k = ramp(f, F(t), F(t) + 8); if (k <= 0) return null; return { x: x, y: 1.17 + (1 - easeOut(k)) * 3.5 + (k >= 1 ? 0.01 : 0) + 0.001 * x, z: z, ry: ry + (1 - k) * 0.6, s: 0.62 };
  }).filter(Boolean);
  // every dividend straight back in
  W.coins = S.id === 'kitchen' ? Math.floor(clamp((f - F(41.9)) / 3, 0, 14)) : 0;
  W.stack = S.id === 'kitchen' ? Math.floor(clamp((f - F(43.0)) / 3 + (f >= F(43.0) ? 1 : 0), 0, 8)) : 0;
  W.papers = [36.06, 37.04, 38.5].map((t) => S.id === 'history' ? back(ramp(f, F(t) - 4, F(t) + 5)) : 0);
  W.windowGlow = S.id === 'window' ? 1.0 + 0.05 * Math.sin(f * 0.3) : 1;
  return W;
};

// ---------- actors ----------
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const idle = (f, seed) => ({ bob: q(0.006 * Math.sin((f + seed * 11) * 0.11), 3), tilt: q(1.2 * Math.sin((f + seed * 7) * 0.05), 1), headTilt: q(1.5 * Math.sin((f + seed * 5) * 0.037 + 1), 1) });
const talkE = (f, base = 'smile') => (Math.floor(f / 4) % 2 ? 'talk' : base);
const A = (T, who, o, pos, extra = {}) => ({ key: who + JSON.stringify(o), draw: (p) => T.romanFront(p, who, o), x: pos[0], y: pos[1], z: pos[2], ...extra });
const GX = (f) => lerp(-4.6, -0.7, smooth(ramp(f, 0, 76)) * 0.4 + ramp(f, 0, 76) * 0.6);
const studZ = (f) => lerp(-12, -3.2, smooth(ramp(f, 1505, 1590)));
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const P = (who, seed, o, pos, extra) => out.push(A(T, who, { seed, blink: blinkAt(f, seed), ...idle(f, seed), ...o }, pos, extra));
  switch (S.id) {
    case 'street': {
      const step = q((f / 16) % 1);
      P('graceOld', 3, { expr: f > 60 ? 'smug' : 'smile', step, facing: -1, look: -0.3, L: 'hang', R: 'hang' }, [GX(f), 0, -0.3]);
      const pol = q(Math.sin(f * 0.35), 1);
      P('hal', 5, { expr: 'smug', L: 'reach', lift: 0.3 + pol * 0.1, R: 'hip', facing: 1, look: 0.5 }, [1.25, 0, 2.5]);
      break;
    }
    case 'window': {
      if (f > 150) {
        const sh = f > F(5.55);
        P('hal', 5, { expr: sh ? 'shock' : 'worried', L: sh ? 'cheek' : 'hang', R: sh ? 'cheek' : 'hip', facing: 1, look: 0.3 }, [-17.3, 0, -0.4]);
        P('bev', 6, { expr: sh ? 'wow' : 'worried', L: sh ? 'up' : 'hang', R: sh ? 'temple' : 'hang', swirl: q(f * 0.3 % 6.28, 1), facing: -1, look: -0.3 }, [-15.0, 0, -0.4]);
      }
      break;
    }
    case 'living': {
      P('graceOld', 3, { expr: f > F(7.0) ? 'happy' : 'smile', R: 'wave', wv: q(f * 0.5, 1), L: 'hang' }, R(0, 0, 0, 0.6));
      break;
    }
    case 'cottage': {
      const x = lerp(-13.4, -15.6, smooth(ramp(f, 246, 312)) * 0.3 + ramp(f, 246, 312) * 0.7);
      P('graceOld', 3, { expr: 'smile', step: f < 312 ? q((f / 16) % 1) : 0, facing: 1, look: 0.3, R: 'belly' }, [x, 0, -0.3]);
      break;
    }
    case 'rummage': {
      P('bev', 6, { expr: f < F(11.6) ? talkE(f) : 'grin', L: 'hang', R: 'point', facing: 1, look: 0.5 }, [RUM + 1.3, 0, -3.9]);
      const up = f > F(11.55);
      P('graceOld', 3, { expr: f > F(11.85) ? 'happy' : 'smile', L: up ? 'up' : 'belly', R: up ? 'up' : 'belly', facing: -1, look: -0.2 }, [RUM + 2.7, 0, -1.6]);
      break;
    }
    case 'board': {
      if (f > 428) break;
      P('hal', 5, { expr: f < F(14.9) ? talkE(f, 'stern') : 'stern', L: 'hang', R: 'point', facing: 1, look: 0.6 }, R(1, -0.8, 0, 0.6));
      P('bev', 6, { expr: 'worried', L: 'temple', R: 'hang', swirl: q(f * 0.3 % 6.28, 1), facing: -1, look: -0.5 }, R(1, 0.8, 0, 0.6));
      break;
    }
    case 'kiosk': {
      const no = f >= F(17.2);
      P('vinnie', 7, { expr: no ? 'sad' : 'grin', L: no ? 'hang' : 'hip', R: no ? 'hang' : 'up', facing: -1, look: no ? 0 : -0.3, headTilt: no ? -6 : q(4 * Math.sin(f * 0.4), 1) }, [KIO + 0.6, 0, -1.9]);
      break;
    }
    case 'ballroom': {
      const no = f >= F(19.15);
      P('reggie', 8, { expr: no ? 'shock' : f < F(18.9) ? talkE(f, 'smug') : 'smug', L: 'hip', R: no ? 'cheek' : 'point', facing: 1, look: 0.4 }, R(2, 0.2, 0, 0.6));
      break;
    }
    case 'family': {
      P('graceKid', 9, { expr: 'sad', L: 'belly', R: 'belly', look: 0.2, headTilt: -5 }, R(3, 3.2, 0, -0.2), { s: 0.74 });
      break;
    }
    case 'bank': {
      const x = lerp(-2.3, -0.55, smooth(ramp(f, 701, 740)));
      P('graceYoung', 10, { expr: 'smile', step: f < 740 ? q((f / 15) % 1) : 0, facing: -1, look: -0.3 }, R(4, x, 0, 0.8));
      P('pratt', 11, { expr: 'neutral', facing: 1, look: 0.3 }, R(4, 0, 0.5, -1.35));
      break;
    }
    case 'counter': {
      const give = f > F(26.3) && f < F(27.6);
      P('pratt', 11, { expr: f > F(27.35) ? 'grin' : f < F(26.9) ? talkE(f, 'neutral') : 'neutral', L: f > F(26.9) && f < F(27.5) ? 'reach' : 'hang', lift: 0, facing: 1, look: 0.5 }, R(4, 0, 0.5, -1.35));
      P('graceYoung', 10, { expr: 'smile', L: 'hang', R: give ? 'reach' : 'hang', lift: 0, facing: -1, look: -0.5 }, R(4, -0.5, 0, 0.6));
      break;
    }
    case 'office': {
      const tp = Math.floor(f / 3) % 2;
      P('graceYoung', 10, { expr: f > F(32.8) ? 'happy' : 'smile', L: 'belly', R: 'belly', bob: tp ? 0.004 : 0, look: 0 }, R(5, 0.4, -0.12, -1.25));
      P('lund', 12, { expr: 'squint', L: 'hang', R: 'up', facing: 1, look: 0.4 }, R(5, -5.0, 0, -2.2));
      break;
    }
    case 'bedroom': {
      const placed = f >= F(34.6);
      P('graceYoung', 10, { expr: placed ? 'smug' : 'smile', L: placed ? 'reach' : 'belly', lift: 0, R: placed ? 'hip' : 'belly', facing: -1, look: -0.6 }, R(6, -1.05, 0, -0.5));
      break;
    }
    case 'history': {
      const x = histX(f), old = x > 1.6;
      P(old ? 'graceOld' : 'graceYoung', old ? 3 : 10, { expr: old ? 'smile' : 'smug', step: q((f / 13) % 1), facing: -1, look: -0.4 }, R(7, x, 0, -0.7));
      break;
    }
    case 'kitchen': {
      const nod = f > F(43.0) ? q(5 * Math.sin(f * 0.35), 1) : 0;
      P('graceOld', 3, { expr: f > F(43.4) ? 'smug' : 'smile', L: 'hang', R: 'hang', look: -0.3, headTilt: nod }, R(8, -0.6, 0, -1.1));
      break;
    }
    case 'night': {
      const sip = f > F(45.2) && f < F(46.2);
      P('graceOld', 3, { expr: sip ? 'smile_closed' : 'smile', L: 'belly', R: sip ? 'lift' : 'belly', look: 0.2 }, R(9, 0, -0.32, -1.05));
      break;
    }
    case 'will': {
      const k = smooth(ramp(f, F(47.1), F(47.6)));
      P('lawyer', 13, { expr: f > F(47.65) ? 'wow' : 'neutral', L: 'hang', R: 'hang', facing: -1, look: -0.5 }, R(10, 1.05, 0, -1.95));
      P('graceOld', 3, { expr: 'smile', L: 'hang', R: k > 0.05 ? 'reach' : 'hang', lift: 0, facing: 1, look: 0.5 }, R(10, -0.25, 0, 0.3));
      break;
    }
    case 'campus': {
      const z = studZ(f), walking = f < 1590, wow = f > F(52.42), toss = f > F(53.1);
      const st = walking ? q((f / 14) % 1) : 0;
      [['maya', 20, -0.85], ['leo', 21, 0], ['sofia', 22, 0.85]].forEach(([who, sd, dx]) =>
        P(who, sd, { expr: wow ? 'wow' : f > F(51.5) ? 'happy' : 'smile', step: st, L: toss ? 'up' : 'hang', R: toss ? 'up' : 'hang', look: 0 }, [COL + dx, 0, z]));
      break;
    }
    case 'reading': {
      const sh = f >= F(56.5);
      P('lawyer', 13, { expr: f < F(56.3) ? talkE(f, 'neutral') : 'stern', L: 'belly', R: 'belly', look: 0 }, R(10, 0.3, 0, 0.2));
      P('hal', 5, { expr: sh ? 'shock' : 'neutral', L: sh ? 'cheek' : 'hang', R: sh ? 'cheek' : 'hip', facing: 1, look: 0.4 }, R(10, -0.75, 0, 1.0));
      P('bev', 6, { expr: sh ? 'wow' : 'neutral', L: sh ? 'cheek' : 'hang', R: sh ? 'cheek' : 'hang', facing: -1, look: -0.4 }, R(10, 1.35, 0, 1.0));
      break;
    }
  }
  return out;
};

// ---------- props + effects as 2D cards (design canvas 600x1000, card height 2.25 m * s) ----------
const INK = '#241726';
const fill = (g, c) => { g.fillStyle = c; g.fill(); g.lineWidth = 12; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); };
const rr = (g, x, y, w, h, r = 14) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
const txt = (g, s, x, y, size, c = INK, stroke = 0) => { g.font = `900 ${size}px "Arial Black", Arial`; g.textAlign = 'center'; g.textBaseline = 'middle'; if (stroke) { g.lineWidth = stroke; g.strokeStyle = INK; g.lineJoin = 'round'; g.strokeText(s, x, y); } g.fillStyle = c; g.fillText(s, x, y); };
const D = {
  money: (p) => { const g = p.g; for (let s = 0; s < 3; s++) for (let k = 0; k < 4; k++) { rr(g, 130 + s * 120, 640 - k * 42, 110, 44, 6); fill(g, '#7cbf68'); g.fillStyle = '#d9efc8'; g.fillRect(170 + s * 120, 652 - k * 42, 30, 20); } },
  photoGrace: (p) => { const g = p.g; rr(g, 150, 300, 300, 380, 10); fill(g, '#c9963e'); rr(g, 180, 330, 240, 280, 6); fill(g, '#e9e2d2'); g.beginPath(); g.ellipse(300, 440, 70, 82, 0, 0, 7); fill(g, '#f6dcc8'); g.beginPath(); g.ellipse(300, 365, 76, 34, 0, 0, 7); fill(g, '#f3f1ee'); txt(g, 'GRACE', 300, 645, 44); },
  note: (txtS, w = 440, c = '#f6e07a', size = 64) => (p) => { const g = p.g; rr(g, 300 - w / 2, 420, w, 160, 8); fill(g, c); txt(g, txtS, 300, 500, size); g.beginPath(); g.arc(300, 432, 14, 0, 7); fill(g, '#c8302c'); },
  card: (label, kind) => (p) => { const g = p.g; rr(g, 130, 320, 340, 300, 10); fill(g, '#faf6ec'); g.beginPath(); g.arc(300, 334, 14, 0, 7); fill(g, '#c8302c');
    if (kind === 'ticket') { rr(g, 190, 380, 220, 110, 8); fill(g, '#f2c845'); txt(g, '7 7 7', 300, 436, 52, '#b8282b'); }
    if (kind === 'hat') { rr(g, 245, 370, 110, 100, 6); fill(g, '#2e2a36'); rr(g, 210, 465, 180, 22, 8); fill(g, '#2e2a36'); g.beginPath(); g.arc(300, 520, 22, 0, 7); fill(g, '#f4f0ff'); }
    if (kind === 'chest') { rr(g, 210, 410, 180, 100, 8); fill(g, '#a8743e'); for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(240 + i * 40, 400, 16, 0, 7); fill(g, '#e0b040'); } }
    txt(g, label, 300, 575, label.length > 10 ? 30 : 38); },
  xstamp: (p) => { const g = p.g; g.lineCap = 'round'; for (const [a, b, c, d] of [[160, 360, 440, 640], [440, 360, 160, 640]]) { g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.lineWidth = 86; g.strokeStyle = INK; g.stroke(); g.lineWidth = 62; g.strokeStyle = '#e0302c'; g.stroke(); } },
  qmark: (p) => { txt(p.g, '?', 300, 500, 330, '#f2c845', 26); },
  ticket: (p) => { const g = p.g; rr(g, 170, 420, 260, 150, 10); fill(g, '#f2c845'); txt(g, 'LUCKY 7', 300, 470, 40, '#b8282b'); txt(g, '7 7 7', 300, 530, 40, INK); },
  ring: (p) => { const g = p.g; rr(g, 220, 480, 160, 110, 12); fill(g, '#b8283a'); rr(g, 220, 430, 160, 60, 12); fill(g, '#d83a4c'); g.beginPath(); g.arc(300, 440, 40, 0, 7); g.lineWidth = 28; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = '#f2d060'; g.stroke(); g.beginPath(); g.arc(300, 398, 16, 0, 7); fill(g, '#cfefff'); },
  parents: (p) => { const g = p.g; rr(g, 160, 380, 280, 230, 10); fill(g, '#8a5a36'); rr(g, 188, 408, 224, 174, 6); fill(g, '#d8ccb8'); for (const [x, c] of [[255, '#6a6a7a'], [345, '#9a7a8a']]) { g.beginPath(); g.ellipse(x, 470, 34, 40, 0, 0, 7); fill(g, '#efe2d2'); rr(g, x - 40, 515, 80, 67, 8); fill(g, c); } },
  grocery: (p) => { const g = p.g; g.beginPath(); g.moveTo(220, 440); g.lineTo(380, 440); g.lineTo(395, 640); g.lineTo(205, 640); g.closePath(); fill(g, '#c9a06a'); for (const [x, c] of [[250, '#7ab04a'], [300, '#e8d060'], [345, '#e07a5a']]) { g.beginPath(); g.ellipse(x, 430, 34, 30, 0, 0, 7); fill(g, c); } },
  cardigan: (p) => { const g = p.g; g.beginPath(); g.moveTo(200, 360); g.lineTo(400, 360); g.lineTo(470, 460); g.lineTo(430, 480); g.lineTo(410, 440); g.lineTo(410, 620); g.lineTo(190, 620); g.lineTo(190, 440); g.lineTo(170, 480); g.lineTo(130, 460); g.closePath(); fill(g, '#5aa0c8'); for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(300, 410 + i * 50, 9, 0, 7); fill(g, '#f6efe2'); } },
  flask: (p) => { const g = p.g; g.beginPath(); g.moveTo(275, 380); g.lineTo(325, 380); g.lineTo(325, 450); g.lineTo(390, 600); g.lineTo(210, 600); g.lineTo(275, 450); g.closePath(); fill(g, '#dff4f6'); g.beginPath(); g.moveTo(240, 530); g.lineTo(360, 530); g.lineTo(390, 600); g.lineTo(210, 600); g.closePath(); g.fillStyle = '#6ad0a8'; g.fill(); },
  box: (p) => { const g = p.g; rr(g, 170, 430, 260, 170, 10); fill(g, '#7a4a2c'); rr(g, 160, 400, 280, 50, 10); fill(g, '#9a6a3e'); rr(g, 270, 440, 60, 50, 6); fill(g, '#e0b040'); txt(g, 'ABBOTT', 300, 545, 38, '#f2e2c0'); },
  coin: (p) => { const g = p.g; g.beginPath(); g.arc(300, 500, 90, 0, 7); fill(g, '#f0c040'); txt(g, '$', 300, 504, 110, '#a87a20'); },
  cup: (p) => { const g = p.g; rr(g, 230, 440, 140, 120, 18); fill(g, '#f6f0e6'); g.beginPath(); g.arc(380, 490, 30, -1.4, 1.4); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.ellipse(300, 445, 62, 14, 0, 0, 7); fill(g, '#8a5a36'); },
  envelope: (p) => { const g = p.g; rr(g, 140, 400, 320, 200, 8); fill(g, '#f6efd8'); g.beginPath(); g.moveTo(140, 400); g.lineTo(300, 510); g.lineTo(460, 400); g.lineWidth = 10; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.arc(300, 510, 26, 0, 7); fill(g, '#c8302c'); txt(g, 'MY WILL', 300, 570, 40); },
  will: (p) => { const g = p.g; rr(g, 170, 300, 260, 340, 8); fill(g, '#fbf7ec'); txt(g, 'LAST WILL', 300, 350, 34); for (let i = 0; i < 7; i++) { g.fillStyle = '#b8b2a6'; g.fillRect(200, 390 + i * 30, i % 2 ? 170 : 200, 10); } },
  candle: (ch) => (p) => { txt(p.g, ch, 300, 640, 300, '#7ab8e8', 22); p.g.fillStyle = INK; p.g.fillRect(294, 440, 12, 60); },
  flame: (p) => { const g = p.g; g.beginPath(); g.moveTo(300, 380); g.bezierCurveTo(360, 450, 350, 520, 300, 530); g.bezierCurveTo(250, 520, 240, 450, 300, 380); fill(g, '#ffb830'); g.beginPath(); g.ellipse(300, 490, 16, 28, 0, 0, 7); g.fillStyle = '#fff4c0'; g.fill(); },
  mortar: (p) => { const g = p.g; g.beginPath(); g.moveTo(300, 430); g.lineTo(450, 480); g.lineTo(300, 530); g.lineTo(150, 480); g.closePath(); fill(g, '#24222a'); rr(g, 230, 500, 140, 60, 8); fill(g, '#24222a'); g.beginPath(); g.moveTo(300, 480); g.lineTo(420, 560); g.lineWidth = 8; g.strokeStyle = '#f2c845'; g.stroke(); },
};
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1] - 1.07 * s, z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  const pop = (t0, dur = 8) => back(ramp(f, F(t0), F(t0) + dur));
  switch (S.id) {
    case 'street': out.push(FX('cloth', (p) => { rr(p.g, 240, 450, 120, 90, 20); fill(p.g, '#f2d060'); }, [1.0 + 0.08 * Math.sin(f * 0.35), 1.25, 2.95], 0.14)); break;
    case 'window': if (f > F(5.55)) for (const [x, i] of [[-17.3, 0], [-15.0, 1]]) { const k = pop(5.6 + i * 0.1); if (k > 0) out.push(FX('q', D.qmark, [x + 0.35, 2.75 + 0.03 * Math.sin(f * 0.3 + i), -0.3], 0.35 * k)); } break;
    case 'cottage': out.push(FX('groc', D.grocery, [lerp(-13.4, -15.6, smooth(ramp(f, 246, 312)) * 0.3 + ramp(f, 246, 312) * 0.7) + 0.32, 1.0, -0.15], 0.38)); break;
    case 'rummage': { const up = smooth(ramp(f, F(11.55), F(11.85))); out.push(FX('cardi', D.cardigan, [RUM + 2.7, lerp(1.0, 2.05, up), -1.4], 0.42));
      if (f > F(11.9)) for (let i = 0; i < 3; i++) { const t = q(((f - F(11.9)) / 20 + i / 3) % 1); out.push(FX('st' + t, (p) => T.fxStars(p, t), [RUM + 2.7 + (i - 1) * 0.5, 2.6, -1.3], 0.35)); } break; }
    case 'board': {
      const z = RZ - 2.45;
      out.push(FX('note7m', D.note('$7,000,000 ?', 470, '#f6e07a', 56), [RX(1), 4.5, z], 0.95));
      out.push(FX('photoG', D.photoGrace, [RX(1), 3.65, z], 0.85));
      [[14.4, -0.88, 'LOTTERY?', 'ticket'], [14.7, 0, 'RICH HUSBAND?', 'hat'], [15.0, 0.88, 'FAMILY MONEY?', 'chest']].forEach(([t, dx, l, k]) => { const s = pop(t); if (s > 0) out.push(FX('c' + k, D.card(l, k), [RX(1) + dx, 2.72, z + 0.01 * dx], 0.78 * s)); });
      break;
    }
    case 'kiosk': { const no = f >= F(17.2); out.push(FX('ticket', D.ticket, [KIO + 0.6 - 0.62, no ? 1.0 : 2.35 + 0.05 * Math.sin(f * 0.4), -1.7], 0.36));
      const k = pop(17.14, 6); if (k > 0) out.push(FX('x', D.xstamp, [KIO + 0.0, no ? 1.05 : 2.35, -1.5], 0.42 * (2 - k))); break; }
    case 'ballroom': { const no = f >= F(19.15); out.push(FX('ring', D.ring, [RX(2) + 0.2 - 0.75, no ? 1.45 : 1.55, RZ + 0.8], 0.3));
      const k = pop(19.1, 6); if (k > 0) out.push(FX('x', D.xstamp, [RX(2) - 0.55, 1.55, RZ + 0.9], 0.4 * (2 - k))); break; }
    case 'family': { const k = pop(20.95, 6); if (k > 0) out.push(FX('x', D.xstamp, [RX(3) - 3.2, 2.2, RZ - 1.0], 0.75 * (2 - k)));
      out.push(FX('parents', D.parents, [RX(3) + 3.2, 0.95, RZ - 0.05], 0.3));
      if (f < 660) for (let i = 0; i < 4; i++) { const t = ((f * 0.03 + i * 0.25) % 1); out.push(FX('coin', D.coin, [RX(3) - 3.8 + i * 0.4, 1.7 + t * 0.8, RZ - 1.3], 0.12, { alpha: Math.sin(t * Math.PI) })); } break; }
    case 'counter': { const k = smooth(ramp(f, F(26.8), F(27.3))); if (f < F(27.5)) out.push(FX('bills', D.money, [lerp(RX(4) - 0.3, RX(4) + 0.0, k), 1.5 + 0.25 * Math.sin(k * Math.PI), RZ + lerp(0.75, -0.9, k)], 0.28)); break; }
    case 'office': break;
    case 'bedroom': { const k = smooth(ramp(f, F(34.0), F(34.6))); out.push(FX('box', D.box, [lerp(RX(6) - 1.4, RX(6) - 2.3, k), lerp(1.2, 1.9, k), RZ + lerp(-0.3, -1.9, k)], 0.58)); break; }
    case 'kitchen': for (let i = 0; i < 7; i++) { const t0 = F(41.9) + i * 3, k = (f - t0) / 12; if (k > 0 && k < 1) out.push(FX('coin', D.coin, [RX(8) - 1.4 + ((i % 3) - 1) * 0.1, 3.2 - 2.1 * k * k, RZ - 0.5], 0.13)); } break;
    case 'night': { const sip = f > F(45.2) && f < F(46.2); out.push(FX('cup', D.cup, [RX(9) + 0.3, sip ? 1.35 : 1.0, RZ - 0.8], 0.16)); break; }
    case 'will': { const k = smooth(ramp(f, F(47.1), F(47.6))); out.push(FX('env', D.envelope, [lerp(RX(10) - 0.15, RX(10) + 0.7, k), lerp(1.45, 1.38, k), RZ + lerp(0.5, -0.7, k)], 0.3)); break; }
    case 'cake': {
      [-0.25, 0, 0.25].forEach((dx, i) => {
        out.push(FX('cand' + '100'[i], D.candle('100'[i]), [RX(11) + dx, 2.0, RZ - 0.75], 0.2));
        if (f < F(49.35)) out.push(FX('flame', D.flame, [RX(11) + dx, 2.24 + 0.01 * Math.sin(f * 0.9 + i), RZ - 0.7], 0.11 * (1 + 0.06 * Math.sin(f * 1.3 + i))));
        else { const t = q(ramp(f, F(49.35), F(49.35) + 22)); if (t < 1) out.push(FX('puff' + t, (p) => T.fxPuff(p, t), [RX(11) + dx, 2.3 + t * 0.4, RZ - 0.7], 0.22)); }
      }); break;
    }
    case 'campus': {
      const z = studZ(f);
      if (f > F(51.5)) for (let i = 0; i < 5; i++) { const t = q(((f - F(51.5)) / 24 + i / 5) % 1); out.push(FX('st' + t, (p) => T.fxStars(p, t), [COL - 2 + i, 2.7 + (i % 2) * 0.5, z - 0.4], 0.4)); }
      [-0.85, 0, 0.85].forEach((dx, i) => { const t = (f - F(53.2)) / 30; const y = t < 0 ? 1.15 : 2.6 + 4.5 * t - 3.5 * t * t; out.push(FX('mb', D.mortar, [COL + dx + (t > 0 ? (i - 1) * t * 0.6 : 0.35), y, z + 0.1], 0.3, { roll: t > 0 ? q(t * 6 * (i - 1 || 1), 1) : 0 })); });
      break;
    }
    case 'reading': {
      out.push(FX('will', D.will, [RX(10) + 0.3, 1.25, RZ + 0.35], 0.32));
      if (f >= F(56.6)) for (const [dx, i] of [[-0.75, 0], [1.35, 1]]) { const k = pop(56.6 + i * 0.08); out.push(FX('q', D.qmark, [RX(10) + dx + 0.4, 2.75, RZ + 1.0], 0.3 * k)); }
      break;
    }
  }
  return out;
};
