import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const [tag, directory] = process.argv.slice(2);
assert.match(tag ?? '', /^v\d+\.\d+\.\d+$/);
assert.ok(directory, 'Pass the signed release asset directory.');
const art = JSON.parse(readFileSync(new URL('../docs/art-review-stage.json', import.meta.url), 'utf8'));
assert.equal(art.approved, true, 'Art review must be approved before publishing.');

const record = JSON.parse(readFileSync(new URL(`../docs/acceptance/${tag}.json`, import.meta.url), 'utf8'));
assert.equal(record.version, tag);
const assets = {
  'macos-arm64': 'KuroPet-macos-arm64.dmg',
  'windows-10-x64': 'KuroPet-windows-x64-setup.exe',
  'windows-11-x64': 'KuroPet-windows-x64-setup.exe',
};
for (const [platform, filename] of Object.entries(assets)) {
  const item = record.platforms?.[platform];
  assert.equal(item?.result, 'passed', `Missing native acceptance for ${platform}`);
  assert.ok(item.osVersion?.trim() && item.evidence?.trim(), `Missing evidence for ${platform}`);
  assert.match(item.artifactSha256 ?? '', /^[0-9a-f]{64}$/i);
  const digest = createHash('sha256').update(readFileSync(join(directory, filename))).digest('hex');
  assert.equal(digest, item.artifactSha256.toLowerCase(), `Acceptance SHA-256 mismatch for ${platform}`);
}
