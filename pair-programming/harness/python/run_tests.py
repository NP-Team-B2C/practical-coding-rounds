#!/usr/bin/env python3
"""Run the level tests in tests/ against your class.

    python run_tests.py          # every level in tests/
    python run_tests.py 2        # only tests/level2.txt

Each test line is one call: `op arg1 arg2 ... -> expected`. A line without `->` is a call whose
result is not checked. `## name` starts a new test case with a fresh object. The argument types
come from api.txt. Results are compared as text: None is `null`, booleans are `true`/`false`.
You don't need to edit this file.
"""
import importlib
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_cfg():
    cfg = {}
    for line in (HERE / "harness.cfg").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            cfg[key.strip()] = value.strip()
    return cfg


def read_api():
    api = {}
    for line in (HERE / "api.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            name, types = line.split(":", 1)
            api[name.strip()] = types.split()
    return api


def parse_tests(path):
    cases, current = [], None
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or (line.startswith("#") and not line.startswith("## ")):
            continue
        if line.startswith("## "):
            current = {"name": line[3:].strip(), "steps": []}
            cases.append(current)
            continue
        if current is None:
            current = {"name": "(unnamed)", "steps": []}
            cases.append(current)
        if line.endswith(" ->"):
            call, expected = line[:-3], ""
        elif " -> " in line:
            call, expected = line.split(" -> ", 1)
        else:
            call, expected = line, None
        parts = call.split()
        current["steps"].append({"line": number, "op": parts[0], "args": parts[1:],
                                 "expected": None if expected is None else expected.strip(),
                                 "text": line})
    return cases


def fmt(value):
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    return str(value)


def convert(args, types):
    out = []
    for arg, kind in zip(args, types):
        out.append(int(arg) if kind == "int" else arg)
    return out


def run_case(cls, api, case):
    subject = cls()
    for step in case["steps"]:
        where = f"line {step['line']}: {step['text']}"
        method = getattr(subject, step["op"], None)
        if method is None:
            return f"{where}\n        method {step['op']}() not found (not written yet?)"
        types = api.get(step["op"])
        if types is None or len(types) != len(step["args"]):
            return f"{where}\n        api.txt has no matching signature for {step['op']}"
        try:
            result = method(*convert(step["args"], types))
        except NotImplementedError:
            return f"{where}\n        {step['op']}() is not implemented yet"
        except Exception as exc:  # show the error and stop this case
            frame = traceback.extract_tb(exc.__traceback__)[-1]
            return (f"{where}\n        raised {type(exc).__name__}: {exc} "
                    f"({Path(frame.filename).name}:{frame.lineno})")
        if step["expected"] is not None and fmt(result) != step["expected"]:
            return f"{where}\n        expected {step['expected']!r}, got {fmt(result)!r}"
    return None


def main():
    cfg, api = read_cfg(), read_api()
    sys.path.insert(0, str(HERE))
    module = importlib.import_module(cfg["module"])
    cls = getattr(module, cfg["class"])
    files = sorted((HERE / "tests").glob("level*.txt"))
    if len(sys.argv) > 1:
        files = [f for f in files if f.stem == f"level{sys.argv[1]}"]
    total = passed_total = 0
    for path in files:
        cases = parse_tests(path)
        passed = 0
        print(path.name)
        for case in cases:
            failure = run_case(cls, api, case)
            if failure is None:
                passed += 1
                print(f"  PASS  {case['name']}")
            else:
                print(f"  FAIL  {case['name']}\n        {failure}")
        print(f"{path.stem}: {passed}/{len(cases)} cases passed\n")
        total += len(cases)
        passed_total += passed
    print(f"TOTAL: {passed_total}/{total} cases passed")
    sys.exit(0 if passed_total == total and total else 1)


if __name__ == "__main__":
    main()
