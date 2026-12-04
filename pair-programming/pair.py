#!/usr/bin/env python3
"""Practice pair programming interviews with progressive problems and katas.

Each session gets its own workspace with the brief for level 1, a starter file in your language
and that level's tests. When level 1 is done, `next` reveals level 2 (a new part of the brief and
new tests), the way an interviewer adds requirements during a pairing round.

  python pair.py list                                  problems, katas and languages
  python pair.py start PROBLEM --lang LANG [--dir D]   new workspace (default: ../pairing-workspaces/PROBLEM-LANG)
  python pair.py check [--dir D] [--level N]           run the tests for the levels revealed so far
  python pair.py next [--dir D] [--force]              reveal the next level (brief and tests)
  python pair.py status [--dir D]                      problem, language, level and time per level
  python pair.py reset --yes [--dir D]                 put the starter file back (your file is backed up)
  python pair.py solution [--dir D] [--copy]           where the reference solution is (--copy: into the workspace)
  python pair.py timer [MINUTES]                       simple countdown (default 45)
  python pair.py selftest [PROBLEM] [--lang LANG]      check every reference solution against every level

Without --dir, check, next, status, reset and solution use the workspace you are in, or else the
last one you started. LANG is python, typescript, java or go (py, ts and golang work too).
Python 3.9+, standard library only. TypeScript needs Node.js (22.18 or later runs it directly;
older versions fall back to npx tsx), Java needs JDK 17+, Go needs Go 1.21+.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HARNESS = ROOT / "harness"
CATALOG_DIRS = [ROOT / "problems", ROOT / "katas" / "refactoring"]
DEFAULT_WORKSPACES = ROOT.parent / "pairing-workspaces"
STATE = ".pair.json"
LAST = ROOT / ".last_session"
LANGS = {"python": "python", "py": "python", "typescript": "typescript", "ts": "typescript",
         "java": "java", "go": "go", "golang": "go"}
HARNESS_FILES = {
    "python": ["run_tests.py"],
    "typescript": ["runTests.ts", "package.json", "tsconfig.json"],
    "java": ["RunTests.java"],
    "go": ["run_tests.go", "go.mod"],
}


# ----------------------------------------------------------------------------- catalog
def catalog():
    items = {}
    for base in CATALOG_DIRS:
        if base.exists():
            for meta in sorted(base.glob("*/problem.json")):
                info = json.loads(meta.read_text(encoding="utf-8"))
                info["id"] = meta.parent.name
                info["path"] = meta.parent
                items[info["id"]] = info
    return items


def problem(pid):
    items = catalog()
    if pid not in items:
        sys.exit(f"Unknown problem '{pid}'. Run: python pair.py list")
    return items[pid]


def lang_of(name):
    lang = LANGS.get(name.lower())
    if lang is None:
        sys.exit(f"Unknown language '{name}'. Use python, typescript, java or go.")
    return lang


# ----------------------------------------------------------------------------- workspaces
def find_workspace(dir_arg):
    if dir_arg:
        ws = Path(dir_arg).expanduser().resolve()
    else:
        here = Path.cwd().resolve()
        ws = next((p for p in [here, *here.parents] if (p / STATE).exists()), None)
        if ws is None and LAST.exists():
            ws = Path(LAST.read_text(encoding="utf-8").strip())
        if ws is None:
            sys.exit("No workspace found. Start one with: python pair.py start PROBLEM --lang LANG")
    if not (ws / STATE).exists():
        sys.exit(f"{ws} is not a pairing workspace (no {STATE}).")
    return ws


def load_state(ws):
    return json.loads((ws / STATE).read_text(encoding="utf-8"))


def save_state(ws, state):
    (ws / STATE).write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def write_spec(ws, info, level):
    levels = info["path"] / "levels"
    parts = [(levels / "intro.md").read_text(encoding="utf-8").rstrip()]
    for n in range(1, level + 1):
        parts.append((levels / f"level{n}.md").read_text(encoding="utf-8").rstrip())
    if level < info["levels"]:
        parts.append(f"_Level {level + 1} arrives when you run `python pair.py next`, the way an "
                     "interviewer adds requirements once a level works._")
    (ws / "SPEC.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")


def harness_cfg(info, lang):
    files = info["files"]
    lines = [f"class={info['class']}"]
    if lang == "python":
        lines.append(f"module={Path(files['python']).stem}")
    if lang == "typescript":
        lines.append(f"file={files['typescript']}")
    return "\n".join(lines) + "\n"


def copy_lang_files(src_dir, ws):
    for f in sorted(src_dir.iterdir()):
        if f.is_file():
            shutil.copy2(f, ws / f.name)


def build_workspace(info, lang, ws, level, source="starter"):
    ws.mkdir(parents=True, exist_ok=True)
    for name in HARNESS_FILES[lang]:
        shutil.copy2(HARNESS / lang / name, ws / name)
    copy_lang_files(info["path"] / source / lang, ws)
    shutil.copy2(info["path"] / "api.txt", ws / "api.txt")
    (ws / "harness.cfg").write_text(harness_cfg(info, lang), encoding="utf-8")
    (ws / "tests").mkdir(exist_ok=True)
    for n in range(1, level + 1):
        shutil.copy2(info["path"] / "tests" / f"level{n}.txt", ws / "tests" / f"level{n}.txt")
    write_spec(ws, info, level)


# ----------------------------------------------------------------------------- running tests
def node_version():
    node = shutil.which("node")
    if not node:
        return None
    out = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip()
    m = re.match(r"v(\d+)\.(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else None


def require(tool, hint):
    path = shutil.which(tool)
    if not path:
        sys.exit(f"'{tool}' was not found on your PATH. {hint}")
    return path


def test_commands(ws, lang, level=None):
    extra = [str(level)] if level else []
    if lang == "python":
        return [[sys.executable, "run_tests.py", *extra]]
    if lang == "typescript":
        version = node_version()
        if version is None:
            sys.exit("Node.js was not found. Install Node.js 22.18 or later (https://nodejs.org).")
        if version >= (22, 18):
            return [[shutil.which("node"), "runTests.ts", *extra]]
        local = ws / "node_modules" / ".bin" / ("tsx.cmd" if os.name == "nt" else "tsx")
        if local.exists():
            return [[str(local), "runTests.ts", *extra]]
        return [[require("npx", "Install Node.js."), "--yes", "tsx", "runTests.ts", *extra]]
    if lang == "java":
        javac = require("javac", "Install a JDK, version 17 or later.")
        java = require("java", "Install a JDK, version 17 or later.")
        sources = sorted(str(p.name) for p in ws.glob("*.java"))
        return [[javac, "-d", ".build", *sources], [java, "-cp", ".build", "RunTests", *extra]]
    if lang == "go":
        return [[require("go", "Install Go 1.21 or later (https://go.dev/dl)."), "run", ".", *extra]]
    raise ValueError(lang)


def run_tests(ws, lang, level=None, quiet=False):
    for cmd in test_commands(ws, lang, level):
        proc = subprocess.run(cmd, cwd=ws, capture_output=True, text=True)
        output = (proc.stdout or "") + (proc.stderr or "")
        if not quiet:
            print(output.rstrip())
        if proc.returncode != 0:
            return False, output
    return True, output


# ----------------------------------------------------------------------------- commands
def cmd_list(_args):
    items = catalog()
    print("Progressive problems (python pair.py start PROBLEM --lang LANG):\n")
    for pid, info in items.items():
        if info["kind"] == "progressive":
            print(f"  {pid:<18} {info['levels']} levels  {info['summary']}")
    print("\nRefactoring katas (same commands):\n")
    for pid, info in items.items():
        if info["kind"] == "refactoring":
            print(f"  {pid:<18} {info['levels']} levels  {info['summary']}")
    tdd = sorted(p.name for p in (ROOT / "katas" / "tdd").glob("*") if p.is_dir())
    if tdd:
        print("\nTDD katas (no starter: read katas/tdd/NAME/README.md and write the tests first):\n")
        for name in tdd:
            print(f"  {name}")
    print("\nLanguages: python, typescript, java, go")


def cmd_start(args):
    info = problem(args.problem)
    lang = lang_of(args.lang)
    ws = Path(args.dir).expanduser().resolve() if args.dir else DEFAULT_WORKSPACES / f"{info['id']}-{lang}"
    if ws.exists() and any(ws.iterdir()):
        sys.exit(f"{ws} already exists. Use --dir for a new folder, or delete it to start again.")
    build_workspace(info, lang, ws, 1)
    shutil.copy2(ROOT / "templates" / "NOTES.md", ws / "NOTES.md")
    now = datetime.now().isoformat(timespec="seconds")
    save_state(ws, {"problem": info["id"], "lang": lang, "level": 1, "started": now,
                    "revealed": {"1": now}})
    LAST.write_text(str(ws), encoding="utf-8")
    your_file = info["files"][lang]
    print(f"Workspace ready: {ws}\n")
    print(f"  SPEC.md        the brief (level 1 of {info['levels']})")
    print(f"  {your_file:<14} your code")
    print(f"  tests/         level 1 tests (read them: they are examples too)")
    print(f"  NOTES.md       scratch pad for questions, assumptions and test ideas\n")
    print("Next: read SPEC.md out loud, ask your partner your questions, plan, then code.")
    print("Run the tests:  python pair.py check      Reveal level 2:  python pair.py next")


def cmd_check(args):
    ws = find_workspace(args.dir)
    state = load_state(ws)
    ok, _ = run_tests(ws, state["lang"], args.level)
    if ok and not args.level and state["level"] < problem(state["problem"])["levels"]:
        print("\nAll revealed levels pass. When you and your partner are ready: python pair.py next")
    sys.exit(0 if ok else 1)


def cmd_next(args):
    ws = find_workspace(args.dir)
    state = load_state(ws)
    info = problem(state["problem"])
    if state["level"] >= info["levels"]:
        sys.exit(f"All {info['levels']} levels are already revealed.")
    if not args.force:
        ok, _ = run_tests(ws, state["lang"], quiet=True)
        if not ok:
            sys.exit(f"Level {state['level']} tests do not all pass yet (python pair.py check). "
                     "In an interview you would usually finish the level or agree with the "
                     "interviewer to move on. To move on anyway: python pair.py next --force")
    level = state["level"] + 1
    shutil.copy2(info["path"] / "tests" / f"level{level}.txt", ws / "tests" / f"level{level}.txt")
    write_spec(ws, info, level)
    state["level"] = level
    state["revealed"][str(level)] = datetime.now().isoformat(timespec="seconds")
    save_state(ws, state)
    print(f"Level {level} revealed. Read the new section at the end of SPEC.md and the new "
          f"tests/level{level}.txt.")
    print("Tip: say what changes in your design before you touch the code.")


def cmd_status(args):
    ws = find_workspace(args.dir)
    state = load_state(ws)
    info = problem(state["problem"])
    print(f"{info['title']} ({state['problem']}) in {state['lang']}, level {state['level']} of "
          f"{info['levels']}\nWorkspace: {ws}")
    times = sorted((int(k), datetime.fromisoformat(v)) for k, v in state["revealed"].items())
    for i, (level, start) in enumerate(times):
        end = times[i + 1][1] if i + 1 < len(times) else datetime.now()
        minutes = (end - start).total_seconds() / 60
        label = "so far" if i + 1 == len(times) else ""
        print(f"  level {level}: {minutes:5.1f} min {label}")


def cmd_reset(args):
    ws = find_workspace(args.dir)
    state = load_state(ws)
    info = problem(state["problem"])
    if not args.yes:
        sys.exit("This puts the starter file back. Your current file is backed up to .backup/. "
                 "Run again with --yes.")
    backup = ws / ".backup" / datetime.now().strftime("%Y%m%d-%H%M%S")
    backup.mkdir(parents=True)
    for f in (info["path"] / "starter" / state["lang"]).iterdir():
        if (ws / f.name).exists():
            shutil.copy2(ws / f.name, backup / f.name)
        shutil.copy2(f, ws / f.name)
    print(f"Starter restored. Your previous code is in {backup}")


def cmd_solution(args):
    ws = find_workspace(args.dir)
    state = load_state(ws)
    info = problem(state["problem"])
    src = info["path"] / "solution" / state["lang"]
    print(f"Reference solution (all levels): {src}")
    notes = info["path"] / "INTERVIEWER_NOTES.md"
    if notes.exists():
        print(f"Interviewer notes and discussion questions: {notes}")
    if args.copy:
        dest = ws / "reference"
        dest.mkdir(exist_ok=True)
        copy_lang_files(src, dest)
        print(f"Copied to {dest}. Compare it with your code, for example: diff -u reference/{info['files'][state['lang']]} {info['files'][state['lang']]}")


def cmd_timer(args):
    total = int(args.minutes * 60)
    print(f"Timer: {args.minutes:g} minutes. Ctrl+C to stop.")
    try:
        for left in range(total, -1, -1):
            if left % 60 == 0 or left <= 10:
                print(f"  {left // 60:02d}:{left % 60:02d} left", flush=True)
            time.sleep(1) if left else None
    except KeyboardInterrupt:
        print("\nStopped.")
        return
    print("Time. Summarise where you are, what works, what you would do next.\a")


def cmd_selftest(args):
    items = catalog()
    pids = [args.problem] if args.problem else list(items)
    langs = [lang_of(args.lang)] if args.lang else ["python", "typescript", "java", "go"]
    failures = 0
    for pid in pids:
        info = items[pid] if pid in items else problem(pid)
        for lang in langs:
            tool = {"python": "python3", "typescript": "node", "java": "javac", "go": "go"}[lang]
            if lang != "python" and not shutil.which(tool):
                print(f"  SKIP  {pid:<18} {lang:<10} ({tool} not installed)")
                continue
            with tempfile.TemporaryDirectory() as tmp:
                ws = Path(tmp) / "ws"
                build_workspace(info, lang, ws, info["levels"], source="solution")
                ok, output = run_tests(ws, lang, quiet=True)
            summary = next((l for l in output.splitlines() if l.startswith("TOTAL")), output[-300:])
            print(f"  {'PASS' if ok else 'FAIL'}  {pid:<18} {lang:<10} {summary}")
            failures += not ok
    sys.exit(1 if failures else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    p = sub.add_parser("start")
    p.add_argument("problem")
    p.add_argument("--lang", required=True)
    p.add_argument("--dir")
    p = sub.add_parser("check")
    p.add_argument("--dir")
    p.add_argument("--level", type=int)
    p = sub.add_parser("next")
    p.add_argument("--dir")
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("status")
    p.add_argument("--dir")
    p = sub.add_parser("reset")
    p.add_argument("--dir")
    p.add_argument("--yes", action="store_true")
    p = sub.add_parser("solution")
    p.add_argument("--dir")
    p.add_argument("--copy", action="store_true")
    p = sub.add_parser("timer")
    p.add_argument("minutes", nargs="?", type=float, default=45)
    p = sub.add_parser("selftest")
    p.add_argument("problem", nargs="?")
    p.add_argument("--lang")
    args = parser.parse_args()
    {"list": cmd_list, "start": cmd_start, "check": cmd_check, "next": cmd_next,
     "status": cmd_status, "reset": cmd_reset, "solution": cmd_solution, "timer": cmd_timer,
     "selftest": cmd_selftest}[args.command](args)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)
