import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import { COMPONENTS } from "../lib/specs.js";
import { defineComponent } from "../lib/component.js";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const PACKAGE = "@local/dsh-creative-taste-suite";

const packageJson = JSON.parse(readFileSync(join(ROOT, "package.json"), "utf8"));
assert.equal(packageJson.name, PACKAGE);
assert.equal(packageJson.version, "2.0.0");
assert.equal(packageJson.dsh.bundle.patch, "./cordis.patch.yml");
assert.deepEqual(packageJson.dsh, { bundle: { patch: "./cordis.patch.yml" } });
assert.equal(packageJson.exports["./client"], undefined);
assert.equal(packageJson.dependencies["@deepseek-ai/schemastery"], "3.19.0");

const patch = readFileSync(join(ROOT, "cordis.patch.yml"), "utf8");
for (const spec of COMPONENTS) {
  assert.match(patch, new RegExp(`id: ${spec.id}`));
  assert.match(patch, new RegExp(`name: '${PACKAGE}/${spec.subpath}'`));
  assert.equal(packageJson.exports[`./${spec.subpath}`], `./lib/${spec.subpath}/index.js`);
  assert.ok(existsSync(join(ROOT, "lib", spec.subpath, "locale", "zh.json")));
  assert.ok(existsSync(join(ROOT, "lib", spec.subpath, "locale", "en.json")));
}
assert.equal((patch.match(/- id:/g) || []).length, 6);

for (const locale of ["en", "zh"]) {
  const meta = JSON.parse(readFileSync(join(ROOT, "locale", `${locale}.json`), "utf8")).meta;
  assert.ok(meta.title.length > 0);
  assert.ok(meta.description.length > 0);
}
assert.match(readFileSync(join(ROOT, "icon.svg"), "utf8"), /<svg\b/);

let registered = [];
let cleanupCount = 0;
const cleanups = [];
const ctx = {
  skills: {
    register(skill) {
      registered.push(skill);
      return () => { cleanupCount += 1; };
    },
  },
  effect(factory) { cleanups.push(factory()); },
};

const readField = (value) => (value && typeof value.get === "function" ? value.get() : value);

for (const spec of COMPONENTS) {
  const component = defineComponent(spec);
  const defaults = typeof component.Config === "function" ? component.Config({}) : {};
  for (const field of spec.fields) assert.equal(readField(defaults[field.key]), field.default, `${spec.id}.${field.key}`);
  component.apply(ctx, defaults);
}
assert.equal(registered.length, 6);
assert.deepEqual(registered.map((skill) => skill.name).sort(), COMPONENTS.map((c) => c.skill).sort());
for (const skill of registered) {
  assert.ok(skill.content.includes("用户自定义设置"));
  assert.equal(skill.source, "dsh-creative-taste-suite");
  assert.ok(existsSync(skill.resourceBase.path));
}

registered = [];
const custom = defineComponent(COMPONENTS[1]);
custom.apply(ctx, { paletteLimit: 12, extraRules: "只用冷色阴影" });
assert.equal(registered.length, 1);
assert.match(registered[0].content, /有限色板上限（色）：12/);
assert.match(registered[0].content, /只用冷色阴影/);
assert.equal(cleanups.length, 7);
for (const cleanup of cleanups) cleanup();
assert.equal(cleanupCount, 7);

console.log(`ok: ${COMPONENTS.length} rows, ${readdirSync(join(ROOT, ".dsh", "skills")).length} skills, forms and settings verified`);
