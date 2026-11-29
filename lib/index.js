/** Single-row DSH bundle shaped like dsh-ops: nested Config, row config page. */
import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import Schema from "@deepseek-ai/schemastery";
import { COMPONENTS } from "../plugins/dsh-creative-taste-suite/lib/specs.js";

export const name = "creative-taste-suite";
export const inject = ["skills"];

const SKILLS_ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "plugins", "dsh-creative-taste-suite", ".dsh", "skills");
const SOURCE = "dsh-creative-taste-suite";

const fieldSchema = (field) => {
  const schema = field.type === "number"
    ? Schema.number().default(field.default)
    : Schema.string().default(field.default);
  return typeof schema.volatile === "function" ? schema.volatile() : schema;
};

const shape = {};
for (const component of COMPONENTS) {
  const section = { enabled: Schema.boolean().default(true) };
  for (const field of component.fields) section[field.key] = fieldSchema(field);
  shape[component.id] = Schema.object(section).default({});
}
export const Config = Schema.object(shape).default({});

function parseFrontmatter(text) {
  const normalized = text.replace(/^\uFEFF/, "").replace(/\r\n/g, "\n");
  const lines = normalized.split("\n");
  if (lines[0]?.trim() !== "---") return { data: {}, body: normalized.trim() };
  let end = -1;
  for (let i = 1; i < lines.length; i += 1) {
    if (lines[i].trim() === "---") { end = i; break; }
  }
  if (end === -1) throw new Error("SKILL.md has an unterminated frontmatter block");
  const data = {};
  for (const raw of lines.slice(1, end)) {
    const m = raw.match(/^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$/);
    if (!m) continue;
    let value = m[2].trim();
    if ((value.startsWith('"') && value.endsWith('"')) || (value.startsWith("'") && value.endsWith("'"))) {
      value = value.slice(1, -1);
    }
    data[m[1]] = value;
  }
  return { data, body: lines.slice(end + 1).join("\n").trim() };
}

const readField = (value) => (value && typeof value.get === "function" ? value.get() : value);

function render(value) {
  if (typeof value === "string") return value.length ? value : "（未指定，沿用技能文档默认）";
  if (typeof value === "number") return String(value);
  return JSON.stringify(value);
}

function registerComponent(ctx, component, config) {
  const section = config?.[component.id] ?? {};
  const settings = {};
  for (const field of component.fields) settings[field.key] = readField(section[field.key]) ?? field.default;

  const dir = join(SKILLS_ROOT, component.skill);
  const file = join(dir, "SKILL.md");
  const missing = [file, join(dir, "references")].filter((p) => !existsSync(p));
  if (missing.length) throw new Error(`${component.skill} is incomplete; missing: ${missing.join(", ")}`);

  const { data, body } = parseFrontmatter(readFileSync(file, "utf8"));
  const lines = [
    `## 用户自定义设置 · ${component.title}`, "",
    "以下数值由插件设置页注入，**优先级高于本技能文档中的示例默认值**；冲突时以本节为准。", "",
  ];
  for (const field of component.fields) lines.push(`- ${field.label}：${render(settings[field.key])}`);

  const skill = {
    name: data.name?.trim() || component.skill,
    description: data.description?.trim() || "",
    content: `${body}\n\n---\n\n${lines.join("\n")}\n`,
    source: SOURCE,
    metadata: { version: data.version?.trim() || "1.0.0", author: data.author?.trim() || "", component: component.id },
    resourceBase: { kind: "directory", path: dir },
  };
  const disposer = ctx.skills.register(skill);
  ctx.effect(() => disposer, `${name}: register ${skill.name}`);
}

export function apply(ctx, config = {}) {
  for (const component of COMPONENTS) {
    if (readField(config?.[component.id]?.enabled) === false) continue;
    registerComponent(ctx, component, config);
  }
}
