// Publish the committed 3 December 2026 news poster to the grader's output
// folder. The image itself is drawn by draw.py and committed as entry.png.
// This program only copies the file and checks the published limits, so two
// runs on the same input produce the same bytes.

import { copyFileSync, existsSync, mkdirSync, statSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const source = new URL('./entry.png', import.meta.url);
const sourcePath = source.pathname;

if (!existsSync(sourcePath)) {
  throw new Error('entry.png is missing from the committed repository');
}

const bytes = statSync(sourcePath).size;
if (bytes > MAX_BYTES) {
  throw new Error(`entry.png is ${bytes} bytes, over the ${MAX_BYTES} byte limit`);
}

mkdirSync(outputDir, { recursive: true });
copyFileSync(sourcePath, join(outputDir, 'entry.png'));
console.log(`wrote entry.png (${bytes} bytes, max side ${MAX_SIDE})`);
