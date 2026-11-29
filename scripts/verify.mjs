import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

import { apply, Config } from '../lib/index.js';
import { COMPONENTS } from '../plugins/dsh-creative-taste-suite/lib/specs.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const pkg = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'));
assert.equal(pkg.name, 'dsh-creative-taste-showcase');
assert.equal(pkg.version, '2.0.0');
assert.equal(pkg.dsh.bundle.patch, './cordis.patch.yml');
assert.deepEqual(pkg.dsh.client, { platform: 'web', immediately: true });

const patch = readFileSync(join(ROOT, 'cordis.patch.yml'), 'utf8');
assert.equal((patch.match(/- id:/g) || []).length, 1);
assert.match(patch, new RegExp(`name: '${pkg.name}'`));

const client = readFileSync(join(ROOT, 'client', 'index.js'), 'utf8');
assert.match(client, /plugins\.row\.config/);
assert.match(client, /PACKAGE \+ '#' \+ ROW/);
assert.match(client, /form\.mutate/);
assert.doesNotMatch(client, /plugins\.bundle\.config/);
assert.match(client, /configForms/);
assert.match(client, /whileServed/);
assert.match(client, /formRef: scopeHolder/);
assert.match(client, /settingsScope/);
assert.match(client, /form\.subscribe/);
assert.match(client, /form\.mutate/);
assert.doesNotMatch(client, /exports\.inject = \[[^\]]*configForms/);

const read = (v) => (v && typeof v.get === 'function' ? v.get() : v);
const defaults = typeof Config === 'function' ? Config({}) : {};
for (const c of COMPONENTS) {
  assert.equal(read(defaults[c.id]?.enabled), true);
  for (const f of c.fields) assert.equal(read(defaults[c.id]?.[f.key]), f.default);
}

let registered = [];
const cleanups = [];
const ctx = {
  skills: { register(skill) { registered.push(skill); return () => cleanups.push(1); } },
  effect(factory) { const dispose = factory(); if (dispose) cleanups.push(dispose); },
};
apply(ctx, defaults);
assert.equal(registered.length, 6);
assert.deepEqual(registered.map((s) => s.name).sort(), COMPONENTS.map((c) => c.skill).sort());

registered = [];
const off = {};
for (const c of COMPONENTS) off[c.id] = { enabled: c.id === 'creative-pixel-art-taste' };
off['creative-pixel-art-taste'].paletteLimit = 12;
apply(ctx, off);
assert.equal(registered.length, 1);
assert.equal(registered[0].name, 'pixel-art-taste');
assert.match(registered[0].content, /有限色板上限（色）：12/);
assert.equal(cleanups.length, 7);

console.log('ok: dsh-ops style row config, nested Config, six sections, toggle and injection verified');
