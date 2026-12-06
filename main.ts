// news-image-20261207: copy the pre-rendered front page to the output dir.
//
// The page is rendered locally by render.py (Python + PIL) from news.json
// into entry.png, which ships in this repository. This program only copies
// that file to $MAKEFUN_OUTPUT_DIR/entry.png. No rendering, no fonts,
// no network, no writes into the repository.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");

if (!existsSync(src)) {
  throw new Error("entry.png is missing from the repository");
}
mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);
console.log("wrote " + dst);
