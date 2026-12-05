// news-image-20261204: copy the pre-drawn broadsheet to the output dir.
// Node 22, standard library only, no network.
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const dest = join(outDir, "entry.png");

const data = readFileSync(src);
if (data.length >= 1048576) {
  throw new Error(`entry.png is ${data.length} bytes, over the 1 MiB limit`);
}
const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!data.subarray(0, 8).equals(pngSig)) {
  throw new Error("entry.png is not a PNG");
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dest);
const written = readFileSync(dest);
if (!written.equals(data)) {
  throw new Error("copy mismatch: output bytes differ from entry.png");
}
console.log(`wrote ${dest} (${width}x${height}, ${written.length} bytes)`);
