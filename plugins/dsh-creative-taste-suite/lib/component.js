import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import Schema from "@deepseek-ai/schemastery";

const SKILLS_ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", ".dsh", "skills");
const SOURCE = "dsh-creative-taste-suite";

function parseFrontmatter(text) {
  const normalized = text.replace(/^\uFEFF/, "").replace(/\r\n/g, "\n");
  const lines = normalized.split("\n");
  if (lines[0]?.trim() !== "---") return { data: {}, body: normalized.trim() };
  let end = -1;
  for (let index = 1; index < lines.length; index += 1) {
    if (lines[index].trim() === "---") { end = index; break; }
  }
  if (end === -1) throw new Error("SKILL.md has an unterminated frontmatter block");
  const data = {};
  for (const rawLine of lines.slice(1, end)) {
    const match = rawLine.match(/^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$/);
    if (!match) continue;
    let value = match[2].trim();
    if ((value.startsWith('"') && value.endsWith('"')) || (value.startsWith("'") && value.endsWith("'"))) {
      value = value.slice(1, -1);
    }
    data[match[1]] = value;
  }
  return { data, body: lines.slice(end + 1).join("\n").trim() };
}

function render(value) {
  if (typeof value === "string") return value.length ? value : "（未指定，沿用技能文档默认）";
  if (typeof value === "number") return String(value);
  return JSON.stringify(value);
}

function settingsSection(spec, config) {
  const lines = [
    `## 用户自定义设置 · ${spec.title}`,
    "",
    "以下数值由插件设置页注入，**优先级高于本技能文档中的示例默认值**；冲突时以本节为准。",
    "",
  ];
  for (const field of spec.fields) {
    const value = config?.[field.key] ?? field.default;
    lines.push(`- ${field.label}：${render(value)}`);
  }
  return `\n\n---\n\n${lines.join("\n")}\n`;
}

function readSkill(spec, config) {
  const dir = join(SKILLS_ROOT, spec.skill);
  const file = join(dir, "SKILL.md");
  const missing = [file, join(dir, "references")].filter((path) => !existsSync(path));
  if (missing.length) throw new Error(`${spec.skill} is incomplete; missing: ${missing.join(", ")}`);
  const { data, body } = parseFrontmatter(readFileSync(file, "utf8"));
  return {
    name: data.name?.trim() || spec.skill,
    description: data.description?.trim() || "",
    content: body + settingsSection(spec, config),
    source: SOURCE,
    metadata: {
      version: data.version?.trim() || "1.0.0",
      author: data.author?.trim() || "",
      component: spec.id,
    },
    resourceBase: { kind: "directory", path: dir },
  };
}

export function defineComponent(spec) {
  const readField = (value) => (value && typeof value.get === "function" ? value.get() : value);
  const shape = {};
  for (const field of spec.fields) {
    const schema = field.type === "number"
      ? Schema.number().default(field.default)
      : Schema.string().default(field.default);
    // DSH only projects volatile fields into the settings form.
    shape[field.key] = typeof schema.volatile === "function" ? schema.volatile() : schema;
  }
  const Config = Schema.object(shape).default({});
  return {
    name: spec.id,
    inject: ["skills"],
    Config,
    apply(ctx, config = {}) {
      const settings = {};
      for (const field of spec.fields) {
        settings[field.key] = readField(config?.[field.key]) ?? field.default;
      }
      const skill = readSkill(spec, settings);
      const disposer = ctx.skills.register(skill);
      ctx.effect(() => disposer, `creative-taste-suite: register ${skill.name}`);
    },
  };
}
