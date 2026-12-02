// Render one scene of scenes.html to numbered PNGs by seeking its GSAP timeline frame by frame.
//
// usage: node render.mjs <scene> <seconds> <outdir> [--alpha] [--scale 2] [--fps 25] [--query "k=v&k2=v2"]
//   --alpha   transparent background (for layers composited over a plate)
//   --scale 2 render at 3840x2160 (for the 4K screen plate)
//   --query   extra URL parameters passed to scenes.html (e.g. "quad=...&plate=plate.png")
// Chrome: set CHROME_PATH, or it tries /usr/bin/chromium.
import puppeteer from "puppeteer-core";
import { mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const [scene, secs, outdir] = args;
if (!scene || !secs || !outdir) {
  console.error("usage: node render.mjs <scene> <seconds> <outdir> [--alpha] [--scale 2] [--fps 25] [--query ...]");
  process.exit(2);
}
const flag = (name, dflt) => {
  const i = args.indexOf(name);
  return i < 0 ? dflt : args[i + 1];
};
const alpha = args.includes("--alpha");
const scale = Number(flag("--scale", 1));
const fps = Number(flag("--fps", 25));
const extra = flag("--query", "");

mkdirSync(resolve(outdir), { recursive: true });
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || "/usr/bin/chromium",
  // file:// fetches (wordmark.svg, the plate) are blocked without the second flag
  args: ["--no-sandbox", "--allow-file-access-from-files", "--font-render-hinting=none"],
  protocolTimeout: 120000,
});
const page = await browser.newPage();
page.on("pageerror", (e) => console.error("page error:", e.message));
await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: scale });

const url = new URL(pathToFileURL(join(HERE, "scenes.html")));
url.searchParams.set("scene", scene);
if (alpha) url.searchParams.set("alpha", "1");
for (const [k, v] of new URLSearchParams(extra)) url.searchParams.set(k, v);
await page.goto(url.href);
await page.waitForFunction("window.ready === true", { polling: 100, timeout: 60000 });
// Return a plain value from every evaluate: returning the GSAP timeline hangs on serialisation.
await page.evaluate(() => document.fonts.ready.then(() => true));

const n = Math.round(Number(secs) * fps);
for (let i = 0; i < n; i++) {
  await page.evaluate((t) => window.seek(t), i / fps);
  await page.screenshot({ path: join(resolve(outdir), `${String(i).padStart(4, "0")}.png`), omitBackground: alpha });
}
await browser.close();
console.log(`${scene}: ${n} frames -> ${outdir}`);
