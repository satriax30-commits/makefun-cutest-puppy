// Draw the Cutest Puppy — entry program.
//
// Reads the bundled puppy picture (assets/entry.png, next to this file),
// validates it is a whole 1024x1024 PNG under the 1 MiB gate, and writes
// a byte-identical copy to /output/entry.png.
//
// Deterministic: stdlib only, no network, no clock, no randomness.
// The bundled picture itself was drawn with code (Python + Pillow) and is
// shipped as a finished asset; this program only validates and copies it.
// Output path may be overridden with argv[2] for local testing.
import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "assets", "entry.png");

// Optional output override: `node main.ts --out /some/dir/entry.png`.
// Without it the entry lands at /output/entry.png, or at
// <argv[2]>/entry.png when a positional directory is given instead.
const outFlag = process.argv.indexOf("--out");
const outPath =
  outFlag >= 0 && process.argv[outFlag + 1]
    ? resolve(process.argv[outFlag + 1])
    : join(resolve(process.argv[2] ?? "/output"), "entry.png");
const outDir = dirname(outPath);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

// Self-check: read the file we just wrote back from disk and re-validate
// every gate from scratch, so a truncated or corrupted write can never
// slip through silently. Each check fails with its own message, and the
// passing checks are logged one by one for a readable audit trail.
function verifyWrittenPng(path: string, expected: Buffer): {
  width: number;
  height: number;
  size: number;
  sha256: string;
} {
  if (!existsSync(path)) fail(`verification failed: nothing was written at ${path}`);
  const data = readFileSync(path);
  if (data.length > MAX_BYTES) {
    fail(`verification failed: written file is ${data.length} bytes, over the ${MAX_BYTES} byte gate`);
  }
  if (data.length < 33 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("verification failed: written file is not a PNG (bad magic bytes)");
  }
  if (data.readUInt32BE(8) !== 13 || data.toString("latin1", 12, 16) !== "IHDR") {
    fail("verification failed: written file has no IHDR chunk where expected");
  }
  const w = data.readUInt32BE(16);
  const h = data.readUInt32BE(20);
  if (w !== EXPECTED_WIDTH || h !== EXPECTED_HEIGHT) {
    fail(`verification failed: written file is ${w}x${h}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
  }
  const digest = createHash("sha256").update(data).digest("hex");
  const sourceDigest = createHash("sha256").update(expected).digest("hex");
  if (digest !== sourceDigest) {
    fail(`verification failed: written sha256 ${digest} does not match source sha256 ${sourceDigest}`);
  }
  console.log("verify: magic bytes ok");
  console.log("verify: IHDR chunk ok");
  console.log(`verify: dimensions ${w}x${h} ok`);
  console.log(`verify: size ${data.length} bytes ok (gate ${MAX_BYTES})`);
  console.log(`verify: sha256 ${digest} matches source`);
  return { width: w, height: h, size: data.length, sha256: digest };
}

if (!existsSync(sourcePath)) fail(`source image not found: ${sourcePath}`);

const bytes = readFileSync(sourcePath);
if (bytes.length > MAX_BYTES) {
  fail(`source image is ${bytes.length} bytes, over the ${MAX_BYTES} byte gate`);
}
if (bytes.length < 33 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("source image is not a PNG (bad magic bytes)");
}
if (bytes.readUInt32BE(8) !== 13 || bytes.toString("latin1", 12, 16) !== "IHDR") {
  fail("source image has no IHDR chunk where expected");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  fail(`source image is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(sourcePath, outPath);

const checked = verifyWrittenPng(outPath, bytes);
const written = statSync(outPath);
if (written.size !== checked.size) {
  fail(`written file size ${written.size} does not match verified size ${checked.size}`);
}

console.log(`sha256=${checked.sha256}`);
console.log(`dimensions=${checked.width}x${checked.height}`);
console.log(`bytes=${checked.size}`);
console.log(`output=${outPath}`);
