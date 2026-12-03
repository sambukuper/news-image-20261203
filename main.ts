// News image entry for make.fun news-image-20261203 (Node 22, stdlib only).
// The poster is built by build.py into entry.png (JPEG bytes, 1024x1024,
// under the 1 MiB cap); this program copies it to the output directory
// the harness reads. It runs twice and writes the same bytes both times:
// a plain copy of a fixed file, no network, no clock, no randomness.
//
// Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const ENTRY = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const OUT = join(OUT_DIR, 'entry.png');

// The gate's limits for this competition: at most 1 MiB, at most 1024x1024.
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

function pngSize(buf: Buffer): { width: number; height: number } | null {
  // JPEG: walk segments to the first frame header.
  if (buf.length < 3 || buf[0] !== 0xff || buf[1] !== 0xd8 || buf[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= buf.length && buf[at] === 0xff) {
    const marker = buf[at + 1]!;
    if (marker === 0xff) at += 1;
    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;
    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: (buf[at + 7]! << 8) | buf[at + 8]!, height: (buf[at + 5]! << 8) | buf[at + 6]! };
    } else if (marker === 0xd9 || marker === 0xda) return null;
    else at += 2 + ((buf[at + 2]! << 8) | buf[at + 3]!);
  }
  return null;
}

if (!existsSync(ENTRY)) {
  console.error('main.ts: entry.png is missing; run build.py first');
  process.exit(1);
}
const bytes = statSync(ENTRY).size;
const size = pngSize(readFileSync(ENTRY));
if (bytes > MAX_BYTES) {
  console.error(`main.ts: entry.png is ${bytes} bytes, over the ${MAX_BYTES} byte cap`);
  process.exit(1);
}
if (size === null || size.width > MAX_SIDE || size.height > MAX_SIDE) {
  console.error(`main.ts: entry.png is not a readable JPEG within ${MAX_SIDE}x${MAX_SIDE}`);
  process.exit(1);
}
copyFileSync(ENTRY, OUT);
console.error(`main.ts: wrote ${OUT} (${bytes} bytes, ${size.width}x${size.height})`);
