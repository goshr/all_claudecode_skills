// Frame-safety check for the IRS short: projects every character (waist to hat) and every prop card through the shot
// camera on every 2nd frame and lists anything that leaves the 9:16 frame or is cut by its edge.
// run: npx esbuild scripts/irs_check.ts --bundle --platform=node --outfile=/tmp/irs_check.cjs --log-level=error && node /tmp/irs_check.cjs
(globalThis as any).document = { createElement: () => ({ width: 2, height: 2, getContext: () => null }) };
import * as THREE from "three";
const { TOTAL, SHOTS, camAt, layersAt } = await import("../src/videos/irs/story");
const { stage } = await import("../src/videos/irs/cast");
const SKIP = /^(\d+x\d+\|)?(blob|coin|burst|puff|bigburst|stars|note|ring)/;
const cam = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 2000);
const v = new THREE.Vector3();
const bad = new Map<string, { a: number; b: number; worst: number; edge: string }>();
for (let f = 0; f < TOTAL; f += 2) {
  const id = layersAt(f).slice(-1)[0].id, c = camAt(id, f);
  cam.fov = c.fov; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0);
  const st = stage(id, f / 30, { bounce: 0, drop: 0, snap: 0, collapsed: false }, { pos: cam.position, right });
  const items: [string, number, number, number, number, number, number][] = []; // name, x, y0, y1, z, half-width, scale
  for (const p of st.places) items.push([`person ${p.key.split("|")[1] ?? ""}`, p.x, p.y + 0.85 * (p.scale ?? 1), p.y + 2.0 * (p.scale ?? 1), p.z, 0.27 * (p.scale ?? 1), 1]);
  for (const x of st.fx) if (!SKIP.test(x.key) && !x.flat) items.push([`prop ${x.key.split("|").slice(0, 2).join(" ")}`, x.x, x.y - x.h / 2, x.y + x.h / 2, x.z, x.w / 2, 1]);
  for (const [name, x, y0, y1, z, hw] of items) {
    let mx = 0, edge = "", nb = 0;
    for (const sx of [-1, 1]) for (const yy of [y0, y1]) {
      v.set(x + right.x * hw * sx, yy, z + right.z * hw * sx).project(cam);
      if (v.z > 1) { nb++; continue; }
      for (const [o, e] of [[v.x - 1, "right"], [-1 - v.x, "left"], [v.y - 1, "top"], [-1 - v.y, "bottom"]] as [number, string][])
        if (o > mx) { mx = o; edge = e; }
    }
    if (nb === 4) continue; // wholly behind the lens: not on screen
    if (nb) { mx = 9; edge = "behind"; }
    if (mx > 0.01) {
      const k = `shot ${id} ${name.replace(/[\d.]+$/, "").replace(/ [\d.]+$/, "")} (${edge})`, r = bad.get(k);
      if (r) { r.b = f; r.worst = Math.max(r.worst, mx); } else bad.set(k, { a: f, b: f, worst: mx, edge });
    }
  }
}
if (!bad.size) console.log(`OK: nothing leaves the frame (${TOTAL} frames, ${SHOTS.length} shots)`);
for (const [k, r] of bad) console.log(`${k}: frames ${r.a}-${r.b}, up to ${(r.worst * 50).toFixed(0)}% of the frame half outside`);
