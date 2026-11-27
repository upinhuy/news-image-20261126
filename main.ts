// news-image-20261126 — copy the committed entry.png to the output directory.
// Entry contract (see kit RULES.txt): the program writes one image summing up
// the world news of Thursday 26 November 2026 (UTC) to /output/entry.png.
// The image is drawn offline by draw.py, committed as entry.png, and only
// copied here. Pure Node standard library only: no rendering at runtime,
// no network, no child processes, no environment secrets. The copy is
// byte-identical on every run, so both grader runs produce the same file.
import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dest = join(outDir, "entry.png");

const data = readFileSync(source);
if (!data.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG file");
}
if (data.length > MAX_BYTES) {
  throw new Error(`entry.png is ${data.length} bytes, over the 1 MiB limit`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, dest);

// Verify the copy: re-read the destination and confirm it is byte-identical
// to the committed image, so a partial or corrupted write is never silent.
const written = readFileSync(dest);
if (!written.equals(data)) {
  throw new Error("copied entry.png differs from the committed entry.png");
}
const sha256 = createHash("sha256").update(written).digest("hex");
console.log(`wrote ${dest} (${written.length} bytes, sha256 ${sha256})`);
