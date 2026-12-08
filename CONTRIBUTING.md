# Contributing

## Adding a lint check
1. Add the check name and severity to `CHECKS` and `SEVERITY` in `scripts/test_lint.py`.
2. Compute the finding inside `lint()` from the parsed tree. Keep it on the ast, not on regex over source text.
3. Add the rule to `SKILL.md` and, if it needs guidance, to `references/edge-cases.md` or `references/framework-notes.md`.
4. Check the samples:
   ```sh
   python -I scripts/test_lint.py scripts/examples/test_parse_duration.py
   python -I scripts/test_lint.py scripts/examples/test_bad_sample.py
   ```
   The good sample must score 100. The bad sample must keep its FAIL lines.

## Adding a framework
Add the detection rule to the table in `references/framework-notes.md` and one example of the naming and assertion style. Do not add a second runner to the lint unless the lint can read that language's test syntax reliably.

## Style
Plain words. No em or en dashes. Sample tests use invented functions (`parse_duration`), never code from a client project.
