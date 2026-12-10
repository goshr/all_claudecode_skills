// Toon Shorts still renderer: bundles once, then renders the listed frames as JPEGs.
// usage: node scripts/toon-stills.mjs <outPrefix> <frame,frame,...> [scale]
// env:   COMP (composition id, required), REMOTION_TMP (temp folder on a big drive),
//        CHROME (browser path, optional), STILL_TIMEOUT (ms per still, default 600000)
import fs from "node:fs";
if (process.env.REMOTION_TMP) {
  fs.mkdirSync(process.env.REMOTION_TMP, { recursive: true });
  process.env.TEMP = process.env.TMP = process.env.TMPDIR = process.env.REMOTION_TMP;
}
const { bundle } = await import("@remotion/bundler");
const { renderStill, selectComposition } = await import("@remotion/renderer");
const path = await import("node:path");
const [prefix, frames, scale = "0.5"] = process.argv.slice(2);
if (!prefix || !frames || !process.env.COMP) {
  console.error("usage: COMP=<Comp> node scripts/toon-stills.mjs <outPrefix> <f1,f2,...> [scale]");
  process.exit(2);
}
const browserExecutable = process.env.CHROME || null;
const chromiumOptions = { gl: process.env.TOON_GL || "angle" };
const timeoutInMilliseconds = Number(process.env.STILL_TIMEOUT || 600000);
fs.mkdirSync(path.dirname(path.resolve(prefix)), { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
const composition = await selectComposition({ serveUrl, id: process.env.COMP, browserExecutable, chromiumOptions });
const onBrowserLog = (l) => { if (l.type === "error") console.log("[browser error]", l.text.slice(0, 300)); };
for (const f of frames.split(",").map(Number).filter((x) => Number.isFinite(x))) {
  const t0 = Date.now();
  const frame = Math.max(0, Math.min(composition.durationInFrames - 1, f));
  await renderStill({ composition, serveUrl, frame, output: `${prefix}${f}.jpg`, imageFormat: "jpeg", jpegQuality: 88,
    scale: Number(scale), browserExecutable, chromiumOptions, timeoutInMilliseconds, onBrowserLog });
  console.log("still", f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
// the bundle copies public/ into the temp folder; remove our own bundle folders so the drive does not fill up
if (process.env.REMOTION_TMP) {
  for (const d of fs.readdirSync(process.env.REMOTION_TMP)) {
    if (d.startsWith("remotion-webpack-bundle-")) {
      try { fs.rmSync(path.join(process.env.REMOTION_TMP, d), { recursive: true, force: true }); } catch {}
    }
  }
}
