import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
let factory;
globalThis.window = { __ModuleLoader__: { load(entry) { factory = entry.factory; } } };
globalThis.document = { createElement: () => ({ dataset: {}, remove() {} }), head: { append() {} } };
vm.runInThisContext(readFileSync(join(ROOT, 'client/index.js'), 'utf8'), { filename: 'client.js' });
assert.equal(typeof factory, 'function');

const React = {
  useState: (v) => [typeof v === 'function' ? v() : v, () => {}],
  useEffect: (fn) => { if (typeof fn === 'function') fn(); },
  useReducer: (fn, init) => [init, () => {}],
  useRef: (v) => ({ current: v }),
};
const require = (id) => { if (id === 'react') return React; throw new Error('unexpected require ' + id); };
const exports = factory(require);
assert.deepEqual(exports.inject, ['slots', 'locale']);

const scope = {
  getSnapshot: () => ({ status: 'ready', value: {}, writable: true, revision: 1 }),
  subscribe: () => () => {},
  mutate: async () => true,
};
let slot;
const ctx = {
  effect(fn) { if (typeof fn === 'function') fn(); },
  locale: { register: () => () => {} },
  slots: { inject(name, cb) { cb(); }, register(opts) { slot = opts; return () => {}; } },
  inject(names, cb) {
    if (names.includes('configForms')) cb({ configForms: {
      get: (ns) => (ns === 'creative-taste-suite' ? scope : undefined),
      whileServed: (names2, register) => { register(new Set(['creative-taste-suite'])); return () => {}; },
    } });
    if (names.includes('settingsScope')) cb({ settingsScope: { bind: () => scope } });
  },
};
exports.apply(ctx);
assert.equal(slot.key, 'dsh-creative-taste-showcase#creative-taste-suite');
const props = slot.inject();
assert.equal(props.formRef.current, scope);
console.log('ok: slot key, soft injection and late scope binding verified');
