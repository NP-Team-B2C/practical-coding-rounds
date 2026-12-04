// Run the level tests in tests/ against your class.
//
//   node runTests.ts        (Node 22.18 or later runs TypeScript directly)
//   npx tsx runTests.ts     (older Node versions)
//   node runTests.ts 2      (only tests/level2.txt)
//
// Each test line is one call: `op arg1 arg2 ... -> expected`. A line without `->` is a call whose
// result is not checked. `## name` starts a new test case with a fresh object. Operation names map
// to camelCase methods (set_with_ttl -> setWithTtl) and argument types come from api.txt. Results
// are compared as text: null is `null`, booleans are `true`/`false`. You don't need to edit this file.
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

type Step = { line: number; op: string; args: string[]; expected: string | null; text: string };
type Case = { name: string; steps: Step[] };
type Subject = Record<string, unknown>;

const HERE = dirname(fileURLToPath(import.meta.url));

function readCfg(): Record<string, string> {
  const cfg: Record<string, string> = {};
  for (const raw of readFileSync(join(HERE, "harness.cfg"), "utf8").split("\n")) {
    const line = raw.trim();
    if (line && !line.startsWith("#") && line.includes("=")) {
      const at = line.indexOf("=");
      cfg[line.slice(0, at).trim()] = line.slice(at + 1).trim();
    }
  }
  return cfg;
}

function readApi(): Record<string, string[]> {
  const api: Record<string, string[]> = {};
  for (const raw of readFileSync(join(HERE, "api.txt"), "utf8").split("\n")) {
    const line = raw.split("#")[0].trim();
    if (line) {
      const at = line.indexOf(":");
      api[line.slice(0, at).trim()] = line.slice(at + 1).trim().split(/\s+/).filter(Boolean);
    }
  }
  return api;
}

function parseTests(text: string): Case[] {
  const cases: Case[] = [];
  let current: Case | null = null;
  text.split("\n").forEach((raw, index) => {
    const line = raw.trim();
    if (!line || (line.startsWith("#") && !line.startsWith("## "))) return;
    if (line.startsWith("## ")) {
      current = { name: line.slice(3).trim(), steps: [] };
      cases.push(current);
      return;
    }
    if (current === null) {
      current = { name: "(unnamed)", steps: [] };
      cases.push(current);
    }
    let call = line;
    let expected: string | null = null;
    if (line.endsWith(" ->")) {
      call = line.slice(0, -3);
      expected = "";
    } else if (line.includes(" -> ")) {
      const at = line.indexOf(" -> ");
      call = line.slice(0, at);
      expected = line.slice(at + 4).trim();
    }
    const parts = call.split(/\s+/);
    current.steps.push({ line: index + 1, op: parts[0], args: parts.slice(1), expected, text: line });
  });
  return cases;
}

const camel = (op: string): string => op.replace(/_([a-z0-9])/g, (_m, c: string) => c.toUpperCase());

function fmt(value: unknown): string {
  if (value === null || value === undefined) return "null";
  if (typeof value === "boolean") return value ? "true" : "false";
  return String(value);
}

function runCase(Cls: new () => Subject, api: Record<string, string[]>, testCase: Case): string | null {
  const subject = new Cls();
  for (const step of testCase.steps) {
    const where = `line ${step.line}: ${step.text}`;
    const name = camel(step.op);
    const method = subject[name];
    if (typeof method !== "function") return `${where}\n        method ${name}() not found (not written yet?)`;
    const types = api[step.op];
    if (!types || types.length !== step.args.length) {
      return `${where}\n        api.txt has no matching signature for ${step.op}`;
    }
    const args = step.args.map((arg, i) => (types[i] === "int" ? Number.parseInt(arg, 10) : arg));
    let result: unknown;
    try {
      result = (method as (...a: unknown[]) => unknown).apply(subject, args);
    } catch (error) {
      const message = error instanceof Error ? `${error.name}: ${error.message}` : String(error);
      return `${where}\n        threw ${message}`;
    }
    if (step.expected !== null && fmt(result) !== step.expected) {
      return `${where}\n        expected '${step.expected}', got '${fmt(result)}'`;
    }
  }
  return null;
}

const cfg = readCfg();
const api = readApi();
const mod = (await import(pathToFileURL(join(HERE, cfg.file)).href)) as Record<string, unknown>;
const Cls = mod[cfg.class] as new () => Subject;
if (typeof Cls !== "function") {
  console.error(`${cfg.file} must export class ${cfg.class}`);
  process.exit(1);
}
let files = readdirSync(join(HERE, "tests")).filter((f) => /^level\d+\.txt$/.test(f)).sort();
if (process.argv[2]) files = files.filter((f) => f === `level${process.argv[2]}.txt`);
let total = 0;
let passedTotal = 0;
for (const file of files) {
  const cases = parseTests(readFileSync(join(HERE, "tests", file), "utf8"));
  let passed = 0;
  console.log(file);
  for (const testCase of cases) {
    const failure = runCase(Cls, api, testCase);
    if (failure === null) {
      passed += 1;
      console.log(`  PASS  ${testCase.name}`);
    } else {
      console.log(`  FAIL  ${testCase.name}\n        ${failure}`);
    }
  }
  console.log(`${file.replace(".txt", "")}: ${passed}/${cases.length} cases passed\n`);
  total += cases.length;
  passedTotal += passed;
}
console.log(`TOTAL: ${passedTotal}/${total} cases passed`);
process.exit(passedTotal === total && total > 0 ? 0 : 1);
