// Screenshots of an Unscrew model as the game draws it, for judging how a model looks (docs/UNSCREW-MODEL-QUALITY.md).
//   npm run unscrew:shot -- carrier                      levels 1 to 4 (different palettes), no screws, into shots/
//   npm run unscrew:shot -- carrier --screws --levels 1,7 --zoom --out /tmp/x
// It opens the model inspector in a headless browser on its own server, so `npm run dev` needn't be running.
// --zoom also takes a closer shot of each level; --phone takes one level as a phone shows it, HUD and all.
import { createRequire } from "node:module";
import { mkdir } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./serve.mjs";

const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");

const args = process.argv.slice(2);
const flag = (f) => args.includes(f);
const opt = (f, d) => (args.includes(f) ? args[args.indexOf(f) + 1] : d);
const model = args.find((a) => !a.startsWith("--") && !args[args.indexOf(a) - 1]?.match(/^--(levels|out)$/))?.replace(/^real:/, ""); // "real:carrier" works too
if (!model) {
  console.log("usage: npm run unscrew:shot -- <model, e.g. carrier> [--levels 1,2,3,4] [--screws] [--zoom] [--phone] [--out dir]");
  process.exit(1);
}
const levels = opt("--levels", "1,2,3,4").split(",");
const out = opt("--out", join(ROOT, "shots"));
await mkdir(out, { recursive: true });
const tag = model.replace(/[^a-z0-9]+/gi, "-");

const server = await startServer({ dir: ROOT, port: 0, host: "127.0.0.1" });
const url = `http://127.0.0.1:${server.address().port}/games/unscrew/index.html?models=${encodeURIComponent(model)}`;
const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const files = [];
try {
  const page = await browser.newPage({ viewport: { width: 1400, height: 1000 } });
  page.on("pageerror", (e) => console.log("page error:", e.message));
  await page.goto(url);
  await page.waitForTimeout(9000); // models load on first use
  if (!flag("--screws")) await page.getByLabel("Screws").uncheck();
  const clip = { x: 330, y: 120, width: 1060, height: 820 }; // the model, beside the inspector's panel
  for (const lv of levels) {
    await page.evaluate((l) => {
      const i = document.querySelector('input[type="number"]');
      i.value = l;
      i.dispatchEvent(new Event("input", { bubbles: true }));
      i.dispatchEvent(new Event("change", { bubbles: true }));
    }, lv);
    await page.waitForTimeout(3500);
    files.push(join(out, `${tag}-level${lv}.png`));
    await page.screenshot({ path: files.at(-1), clip });
    if (flag("--zoom")) {
      await page.mouse.move(820, 560);
      await page.mouse.wheel(0, -900);
      await page.waitForTimeout(1500);
      files.push(join(out, `${tag}-level${lv}-zoom.png`));
      await page.screenshot({ path: files.at(-1), clip });
      await page.keyboard.press("Escape");
    }
  }
  if (flag("--phone")) {
    const ctx = await browser.newContext({ ...devices["iPhone 13"] });
    const ph = await ctx.newPage();
    await ph.goto(url);
    await ph.waitForTimeout(9000);
    await ph.getByText("Play this level").click();
    await ph.waitForTimeout(5000);
    files.push(join(out, `${tag}-phone.png`));
    await ph.screenshot({ path: files.at(-1) });
  }
} finally {
  await browser.close();
  server.close();
}
console.log(files.join("\n"));
