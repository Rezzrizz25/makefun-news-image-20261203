// The World Today — Thursday 3 December 2026 (news-image-20261203).
//
// Node 22, standard library only, no network. The front page is painted
// at build time by gen_image.py into entry.png next to this file. This
// program proves that file is a complete, well-formed 1024x1024 PNG
// under the 1 MiB cap, with real picture data in it, and then copies it
// to the output directory. Two runs produce byte-identical output.
//
// Local check:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';

const SOURCE = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const TARGET = join(OUT_DIR, 'entry.png');
const MAX_BYTES = 1048576;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

const png = readFileSync(SOURCE);

function fail(message: string): never {
  throw new Error(`entry.png rejected: ${message}`);
}

// The first eight bytes are the PNG signature; the IHDR chunk that
// follows carries the width and height at fixed offsets.
if (png.length < 33) fail(`only ${png.length} bytes, too short to be a PNG`);
if (png.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a') {
  fail('does not start with the PNG magic bytes');
}
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  fail(`is ${width}x${height}, not ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
}
if (png.length > MAX_BYTES) {
  fail(`is ${png.length} bytes, over the 1 MiB limit`);
}

// Walk every chunk, checking its stored CRC against the bytes it
// covers. The file must end exactly on the IEND chunk, and at least
// one IDAT chunk must carry image data — a header-only shell fails.
const crcTable: number[] = Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k += 1) {
    c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  }
  return c >>> 0;
});
function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (const byte of buf) {
    c = crcTable[(c ^ byte) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

let pos = 8;
let idatBytes = 0;
const idatParts: Buffer[] = [];
let sawIend = false;
while (pos + 12 <= png.length) {
  const size = png.readUInt32BE(pos);
  const kind = png.toString('latin1', pos + 4, pos + 8);
  if (pos + 12 + size > png.length) {
    fail(`chunk ${kind} at offset ${pos} runs past the end of the file`);
  }
  const stored = png.readUInt32BE(pos + 8 + size);
  const actual = crc32(png.subarray(pos + 4, pos + 8 + size));
  if (stored !== actual) fail(`chunk ${kind} has a bad CRC`);
  if (kind === 'IDAT') {
    idatBytes += size;
    idatParts.push(png.subarray(pos + 8, pos + 8 + size));
  }
  pos += 12 + size;
  if (kind === 'IEND') {
    sawIend = true;
    break;
  }
}
if (!sawIend) fail('no IEND chunk found');
if (pos !== png.length) fail('trailing bytes after the IEND chunk');
if (idatBytes === 0) fail('no IDAT image data');

// Inflate the image data and check the picture is not blank: a
// front page has hundreds of distinct colours, so count the distinct
// bytes across the raw scanlines and require a healthy spread. The
// raw length must also match the scanline size the header promises:
// one filter byte per row plus width pixels of the declared depth.
const bitDepth = png[24];
const colourType = png[25];
const channels = colourType === 6 ? 4 : colourType === 2 ? 3 : 0;
if (bitDepth !== 8 || channels === 0) {
  fail(`unsupported IHDR: bit depth ${bitDepth}, colour type ${colourType}`);
}
const raw = inflateSync(Buffer.concat(idatParts));
const expectedRaw = height * (1 + width * channels);
if (raw.length !== expectedRaw) {
  fail(`inflated data is ${raw.length} bytes, expected ${expectedRaw}`);
}
const seen = new Set<number>();
for (let i = 0; i < raw.length; i += 997) seen.add(raw[i]);
if (seen.size < 16) {
  fail(`inflated image data looks blank (${seen.size} distinct bytes)`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SOURCE, TARGET);
const digest = createHash('sha256').update(png).digest('hex');
console.log(`wrote ${TARGET} (${png.length} bytes, sha256 ${digest})`);
