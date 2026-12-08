#!/usr/bin/env python3
"""Lint a Python test file with the ast module.

Usage:
    python test_lint.py test_module.py [more.py ...] [--min-words 3] [--max-asserts 5]

Checks:
    test_count       the file defines at least one test (module-level test_*
                     functions, or test_* methods in a Test* class)
    no_asserts       [FAIL] a test has no assert statement, assert* call,
                     pytest.raises or pytest.warns
    duplicate_names  [FAIL] two tests share a name in the same scope; Python
                     keeps only the last one, so the first never runs
    short_names      [WARN] a test name has fewer than --min-words words after
                     the leading "test"
    sleep_calls      [FAIL] sleep() is called in a test; tests should wait on
                     a condition or use a fake clock
    too_many_asserts [WARN] a test has more than --max-asserts assertions;
                     split it so each test checks one behaviour

Each check prints OK, WARN or FAIL with line numbers. Score is
(OK + 0.5 * WARN) / 6 * 100 per file. A file that does not parse scores 0.
The exit code is always 0.
"""
import argparse
import ast
import re
import sys

CHECKS = ["test_count", "no_asserts", "duplicate_names", "short_names",
          "sleep_calls", "too_many_asserts"]
SEVERITY = {"test_count": "FAIL", "no_asserts": "FAIL", "duplicate_names": "FAIL",
            "short_names": "WARN", "sleep_calls": "FAIL", "too_many_asserts": "WARN"}
ASSERT_RAISES = {"raises", "warns", "deprecated_call"}


def is_test_class(node):
    if node.name.startswith("Test"):
        return True
    for base in node.bases:
        name = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", "")
        if name.endswith("TestCase"):
            return True
    return False


def collect_tests(tree):
    """Yield (scope, function node). Scope is '' for module level, else the class name."""
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            yield "", node
        elif isinstance(node, ast.ClassDef) and is_test_class(node):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test"):
                    yield node.name, item


def count_asserts(func):
    n = 0
    for node in ast.walk(func):
        if isinstance(node, ast.Assert):
            n += 1
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Attribute) and (f.attr.startswith("assert") or f.attr in ASSERT_RAISES):
                n += 1
            elif isinstance(f, ast.Name) and f.id in ASSERT_RAISES:
                n += 1
    return n


def is_sleep(call):
    f = call.func
    return (isinstance(f, ast.Attribute) and f.attr == "sleep") or \
           (isinstance(f, ast.Name) and f.id == "sleep")


def name_words(name):
    parts = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", name)
    if parts and parts[0].lower() == "test":
        parts = parts[1:]
    return parts


def lint(source, min_words, max_asserts):
    tree = ast.parse(source)
    found = {c: [] for c in CHECKS}
    tests = list(collect_tests(tree))

    if tests:
        found["test_count"].append((0, "%d tests found" % len(tests)))
    else:
        found["test_count"].append((1, "no test functions found (expected test_* functions or Test* classes)"))

    seen = {}
    for scope, func in tests:
        key = (scope, func.name)
        if key in seen:
            found["duplicate_names"].append((func.lineno,
                                             "%s redefined (first at line %d); the first one never runs"
                                             % (func.name, seen[key])))
        else:
            seen[key] = func.lineno

        n = count_asserts(func)
        if n == 0:
            found["no_asserts"].append((func.lineno, "%s has no assertion" % func.name))
        if n > max_asserts:
            found["too_many_asserts"].append((func.lineno,
                                              "%s has %d assertions (limit %d)" % (func.name, n, max_asserts)))

        words = name_words(func.name)
        if len(words) < min_words:
            found["short_names"].append((func.lineno,
                                         "%s has %d word(s); use a name that says the behaviour"
                                         % (func.name, len(words))))

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and is_sleep(node):
            found["sleep_calls"].append((node.lineno, "sleep() in a test; wait on a condition instead"))

    return found


def report(path, source, min_words, max_asserts):
    print("== %s" % path)
    try:
        found = lint(source, min_words, max_asserts)
    except SyntaxError as exc:
        print("FAIL  syntax error at line %s: %s" % (exc.lineno, exc.msg))
        print("Summary: 0 OK, 0 WARN, 1 FAIL")
        print("Score: 0/100")
        return 0
    ok = warn = fail = 0
    for name in CHECKS:
        items = sorted(set(found[name]))
        if name == "test_count":
            if items and items[0][0] == 0:
                ok += 1
                print("OK    test_count: %s" % items[0][1])
            else:
                fail += 1
                print("FAIL  test_count line %d: %s" % (items[0][0], items[0][1]))
            continue
        if not items:
            ok += 1
            print("OK    %s" % name)
            continue
        if SEVERITY[name] == "FAIL":
            fail += 1
        else:
            warn += 1
        for line, msg in items:
            print("%-5s %s line %d: %s" % (SEVERITY[name], name, line, msg))
    score = round((ok + 0.5 * warn) / len(CHECKS) * 100)
    print("Summary: %d OK, %d WARN, %d FAIL" % (ok, warn, fail))
    print("Score: %d/100" % score)
    return score


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint Python test files with ast.")
    ap.add_argument("files", nargs="+", help="test files to lint")
    ap.add_argument("--min-words", type=int, default=3, help="minimum words in a test name (default 3)")
    ap.add_argument("--max-asserts", type=int, default=5, help="maximum assertions per test (default 5)")
    args = ap.parse_args(argv)
    for path in args.files:
        try:
            with open(path, encoding="utf-8") as fh:
                source = fh.read()
        except OSError as exc:
            print("FAIL  cannot read %s: %s" % (path, exc))
            print("Score: 0/100")
            continue
        report(path, source, args.min_words, args.max_asserts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
