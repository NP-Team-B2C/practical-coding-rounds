#!/usr/bin/env python3
"""Practice drills for AI-assisted coding interviews.

Each drill gives you a fresh copy of a practice app in its own folder, with one planted bug (bug
drills) or the clean app (feature drills), a TASK.md ticket and a new git repository, so that
`git diff` shows exactly what you and your AI assistant changed.

  python drill.py list [LAB]                 labs and drills
  python drill.py start LAB TASK [--dir D]   new workspace (default: ../agentic-drills/LAB-TASK)
  python drill.py check [--dir D]            run the hidden acceptance tests and the app's own tests
                                             (no --dir: the workspace you are in, or the last one started)
  python drill.py reset [--dir D]            start the same drill again from scratch
  python drill.py solution LAB TASK [--apply --dir D]
                                             where the write-up is; --apply copies the reference code
  python drill.py timer [MINUTES]            simple countdown (default 20)

Python 3.9+, standard library only. Run it with the Python that has the lab's packages installed
(for card-portal: activate the backend virtual environment first).
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABS = ROOT / "labs"
DRILLS = ROOT / "drills"
TASKS = ROOT / "tasks"
SOLUTIONS = ROOT / "solutions"
DEFAULT_WORKSPACES = ROOT.parent / "agentic-drills"
IGNORE = {
    "node_modules", "__pycache__", ".pytest_cache", ".venv", "venv", "dist", "target", "build",
    ".git", ".mypy_cache", ".gradle", "card_portal.db", ".DS_Store",
}
MARKER = ".drill.json"
LAST = ROOT / ".last_drill"  # remembers the last workspace started, for check/reset without --dir
WINDOWS = os.name == "nt"


# ----------------------------------------------------------------------------- bundles
def load_bundle(lab: str) -> dict:
    path = DRILLS / f"{lab}.json"
    if not path.exists():
        known = ", ".join(sorted(p.stem for p in DRILLS.glob("*.json")))
        sys.exit(f"Unknown lab '{lab}'. Labs: {known}")
    return json.loads(path.read_text(encoding="utf-8"))


def task_of(bundle: dict, task: str) -> dict:
    task = task.upper()
    if task not in bundle["tasks"]:
        sys.exit(f"Unknown task '{task}' in {bundle['lab']}. Run: python drill.py list {bundle['lab']}")
    return bundle["tasks"][task]


def write_files(dest: Path, files: dict) -> None:
    for rel, b64 in files.items():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(base64.b64decode(b64))


# ----------------------------------------------------------------------------- commands
def resolve(cmd: list, workspace: Path) -> list:
    out = []
    for part in cmd:
        if part == "{python}":
            out.append(sys.executable)
        elif part == "{npm}":
            out.append("npm.cmd" if WINDOWS else "npm")
        elif part == "{npx}":
            out.append("npx.cmd" if WINDOWS else "npx")
        elif part == "{mvn}":
            wrapper = workspace / ("mvnw.cmd" if WINDOWS else "mvnw")
            out.append(str(wrapper) if wrapper.exists() else ("mvn.cmd" if WINDOWS else "mvn"))
        else:
            out.append(part)
    return out


def run(cmd: list, cwd: Path, quiet: bool = False) -> int:
    try:
        proc = subprocess.run(cmd, cwd=str(cwd), stdout=subprocess.PIPE if quiet else None,
                              stderr=subprocess.STDOUT if quiet else None, text=True)
    except FileNotFoundError:
        print(f"  ! could not run '{cmd[0]}'. Is it installed and on your PATH?")
        return 127
    if quiet and proc.returncode != 0 and proc.stdout:
        print(proc.stdout[-3000:])
    return proc.returncode


def git(dest: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=drill", "-c", "user.email=drill@example.com", *args],
                   cwd=str(dest), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ----------------------------------------------------------------------------- actions
def cmd_list(args) -> None:
    labs = [args.lab] if args.lab else sorted(p.stem for p in DRILLS.glob("*.json"))
    for lab in labs:
        bundle = load_bundle(lab)
        print(f"\n{lab}: {bundle['title']}  ({bundle['language']})")
        for key, t in bundle["tasks"].items():
            print(f"  {key:<9} {t['type']:<8} {t['difficulty']:<7} {t['minutes']:>2} min  {t['title']}")
    print("\nStart one with: python drill.py start <lab> <TASK>")


def cmd_start(args, force: bool = False) -> Path:
    bundle = load_bundle(args.lab)
    task_key = args.task.upper()
    task = task_of(bundle, task_key)
    dest = Path(args.dir).resolve() if args.dir else DEFAULT_WORKSPACES / f"{args.lab}-{task_key}"
    if dest.exists():
        if not force and not (dest / MARKER).exists():
            sys.exit(f"{dest} exists and is not a drill workspace. Choose another --dir.")
        if not force:
            sys.exit(f"{dest} already exists. Use 'python drill.py reset --dir {dest}' to start over.")
        shutil.rmtree(dest)

    lab_src = LABS / bundle["lab_dir"]
    shutil.copytree(lab_src, dest, ignore=shutil.ignore_patterns(*IGNORE))
    write_files(dest, task.get("variant", {}))
    ticket = TASKS / args.lab / f"{task_key}.md"
    shutil.copy(ticket, dest / "TASK.md")
    (dest / MARKER).write_text(json.dumps({
        "lab": args.lab, "task": task_key, "started": datetime.now().isoformat(timespec="seconds"),
    }, indent=2), encoding="utf-8")

    if shutil.which("git"):
        git(dest, "init", "-q")
        git(dest, "add", "-A")
        git(dest, "commit", "-q", "-m", f"Start {task_key}")
    else:
        print("  ! git not found: the workspace has no repository, so you cannot use git diff.")

    if not args.no_install:
        for step in bundle.get("install", []):
            where = dest / step["cwd"]
            print(f"  installing in {step['cwd']} ({' '.join(step['cmd'][1:3])}) ...")
            if run(resolve(step["cmd"], dest), where, quiet=True) != 0:
                print(f"  ! install failed in {step['cwd']}; run it yourself before checking.")

    print(f"\nWorkspace ready: {dest}")
    print(f"Task: {task_key} - {task['title']}  (about {task['minutes']} minutes)")
    try:
        LAST.write_text(str(dest), encoding="utf-8")
    except OSError:
        pass
    print("Next: open TASK.md, start a timer, then run your AI assistant in that folder.")
    print(f"When done: python {Path(__file__).name} check --dir \"{dest}\"")
    return dest


def find_workspace(arg_dir) -> Path:
    start = Path(arg_dir).resolve() if arg_dir else Path.cwd()
    for folder in [start, *start.parents]:
        if (folder / MARKER).exists():
            return folder
    if not arg_dir and LAST.exists():  # no --dir and not inside a workspace: the last drill started
        last = Path(LAST.read_text(encoding="utf-8").strip())
        if (last / MARKER).exists():
            print(f"Using the last drill you started: {last}")
            return last
    sys.exit("No drill workspace here. Pass --dir, or run this inside a folder made by 'drill.py start'.")


def cmd_check(args) -> bool:
    workspace = find_workspace(args.dir)
    meta = json.loads((workspace / MARKER).read_text(encoding="utf-8"))
    bundle = load_bundle(meta["lab"])
    task = task_of(bundle, meta["task"])
    write_files(workspace, task.get("check_files", {}))

    print(f"Checking {meta['task']} ({task['title']}) in {workspace}")
    results = []
    for suite in task["check_suites"]:
        spec = bundle["checks"][suite]
        print(f"\n--- {suite}: {' '.join(spec['cmd'][1:] if spec['cmd'][0].startswith('{') else spec['cmd'])}")
        code = run(resolve(spec["cmd"], workspace), workspace / spec["cwd"])
        results.append((suite, code == 0))

    started = datetime.fromisoformat(meta["started"])
    minutes = int((datetime.now() - started).total_seconds() // 60)
    print("\n================ RESULT ================")
    for suite, ok in results:
        print(f"  {suite:<10} {'PASS' if ok else 'FAIL'}")
    passed = all(ok for _, ok in results)
    print(f"  overall    {'PASS' if passed else 'FAIL'}   ({minutes} min since start)")
    if passed:
        print("\nNow explain your change out loud in under 5 minutes, then compare with the write-up:")
    else:
        print("\nThe acceptance tests are in the workspace now; read the failures, then keep going.")
    print(f"  {SOLUTIONS / meta['lab'] / (meta['task'] + '.md')}")
    return passed


def cmd_reset(args) -> None:
    workspace = find_workspace(args.dir)
    meta = json.loads((workspace / MARKER).read_text(encoding="utf-8"))
    args.lab, args.task, args.dir = meta["lab"], meta["task"], str(workspace)
    cmd_start(args, force=True)


def cmd_solution(args) -> None:
    bundle = load_bundle(args.lab)
    task_key = args.task.upper()
    task = task_of(bundle, task_key)
    print(f"Write-up: {SOLUTIONS / args.lab / (task_key + '.md')}")
    if args.apply:
        workspace = find_workspace(args.dir)
        write_files(workspace, task.get("solution_files", {}))
        print(f"Reference code written into {workspace}. Use 'git diff' to compare with your version.")


def cmd_unpack(args) -> None:
    """Maintainers: write a task's variant, checks and solution files to a folder for review."""
    task = task_of(load_bundle(args.lab), args.task)
    out = Path(args.out)
    for part in ("variant", "check_files", "solution_files"):
        write_files(out / part, task.get(part, {}))
    print(f"Unpacked to {out}")


def cmd_timer(args) -> None:
    minutes = args.minutes
    end = time.time() + minutes * 60
    try:
        while True:
            left = int(end - time.time())
            if left <= 0:
                print("\a\nTime. Stop typing and explain your work out loud (5 minutes).")
                return
            print(f"\r  {left // 60:02d}:{left % 60:02d} left ", end="", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        print()


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("list"); p.add_argument("lab", nargs="?"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("start"); p.add_argument("lab"); p.add_argument("task")
    p.add_argument("--dir"); p.add_argument("--no-install", action="store_true"); p.set_defaults(fn=cmd_start)
    p = sub.add_parser("check"); p.add_argument("--dir"); p.set_defaults(fn=cmd_check)
    p = sub.add_parser("reset"); p.add_argument("--dir"); p.add_argument("--no-install", action="store_true")
    p.set_defaults(fn=cmd_reset)
    p = sub.add_parser("solution"); p.add_argument("lab"); p.add_argument("task")
    p.add_argument("--apply", action="store_true"); p.add_argument("--dir"); p.set_defaults(fn=cmd_solution)
    p = sub.add_parser("unpack"); p.add_argument("lab"); p.add_argument("task"); p.add_argument("out")
    p.set_defaults(fn=cmd_unpack)
    p = sub.add_parser("timer"); p.add_argument("minutes", nargs="?", type=float, default=20); p.set_defaults(fn=cmd_timer)
    args = parser.parse_args(argv)
    result = args.fn(args)
    if args.command == "check" and result is False:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # e.g. `python drill.py list | head`
        sys.stderr.close()
        sys.exit(0)
