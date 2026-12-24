// Entry courier for the make.fun "1 Prompt Art" X-video bounty (Node 22, stdlib only).
// The entry is the X post itself: a native video about 1 Prompt Art, posted from a
// public account, its text carrying "#1PromptArt https://1prompt.art" and one of the
// account's make.fun play codes. This program only hands POST.json to the gate:
// it validates the post address, then copies the file byte for byte to /output.
// Nothing written here about the post is scored; the house reads the post on X.
//
// Outside the grader: mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

function fail(message: string): never {
  console.error(`invalid POST.json: ${message}`);
  process.exit(1);
}

const raw = readFileSync(join(BOT_DIR, 'POST.json'), 'utf8');

let parsed: unknown;
try {
  parsed = JSON.parse(raw);
} catch {
  fail('not valid JSON');
}

if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
  fail('expected a JSON object like {"url": "https://x.com/<handle>/status/<id>"}');
}

const record = parsed as Record<string, unknown>;
const extraKeys = Object.keys(record).filter((key) => key !== 'url');
if (extraKeys.length > 0) {
  fail(`unexpected top-level key(s): ${extraKeys.join(', ')}`);
}

const url = record.url;
if (typeof url !== 'string') {
  fail('missing string field "url"');
}

if (url.includes('<handle>') || url.includes('<id>')) {
  fail('placeholder address still present — swap in the real post first');
}

const match = url.match(
  /^https:\/\/(?:www\.|mobile\.)?(?:x\.com|twitter\.com)\/([A-Za-z0-9_]{1,15})\/status\/(\d+)(?:[?#].*)?$/,
);
if (!match) {
  fail(`url is not an X post address: ${url}`);
}

// X route names are not accounts, and a real status id is a long snowflake.
const RESERVED_HANDLES = new Set(['home', 'explore', 'search', 'notifications', 'messages', 'i', 'intent', 'share']);
if (RESERVED_HANDLES.has(match[1].toLowerCase())) {
  fail(`"${match[1]}" is an X route, not an account handle`);
}
if (match[2].length < 10 || /^0+$/.test(match[2])) {
  fail(`status id ${match[2]} does not look like a real post id`);
}

mkdirSync(OUTPUT_DIR, { recursive: true });
copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
console.log(`delivered post address @${match[1]}/status/${match[2]}`);
