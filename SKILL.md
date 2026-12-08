---
name: test-writer
description: |
  Writes unit tests for given code: lists the behaviours first, then edge cases (empty, null, boundary, unicode, large, error paths), one assertion idea per test, descriptive names, in the repo's existing test framework.
  Runs an ast-based lint on a Python test file that counts tests, flags tests with no asserts, duplicate names, short names, sleep calls and tests with too many asserts.
  Use when someone says "write tests for", "add unit tests", "test coverage for this function", "edge cases for", "test this class", or pastes code and asks for tests.
metadata:
  version: "1.0.0"
---

# Test writer

## Why it exists
Tests written straight from the code tend to repeat the implementation: one test per branch, named after the function, asserting whatever the function returns. They pass, and they miss the behaviour a caller depends on. This skill makes the behaviours the unit of work. Each behaviour gets a plain sentence, then the edge cases that could break it, then one test per idea. The result reads like a specification and still fails when the behaviour changes.

Two things separate useful tests from a coverage number:
- **A named behaviour for every test.** The name says what the code promises, in words a reviewer can check.
- **One idea per test.** A failing test should point at one broken promise, not a list of five.

## Working rules
- Use the repo's framework and conventions. Find them first (see `references/framework-notes.md`). Do not add a new test library, runner or fixture style.
- Test public behaviour only: return values, raised errors, saved state, calls to collaborators at the boundary. Never assert on private helpers, internal attributes or the order of private calls.
- Mock only what sits outside the unit: network, clock, filesystem, third-party services. Do not mock the unit itself or its pure helpers.
- List behaviours before writing any test code. The list is the review point.
- Edge cases come from the categories in `references/edge-cases.md`: empty, null, boundary, unicode, large, error paths. Keep the ones the code can actually hit.
- A behaviour with no edge case that could break it is still listed. Write "no edge case found" next to it, so the reader knows it was checked.
- Each test has one assertion idea. Several `assert` lines for one idea are fine. Several ideas are not.
- Names describe the behaviour in full words, for example `test_parse_duration_rejects_negative_values`. No numbers as names, no `test1`, no function name alone.
- No sleeps. Use a fake clock, an injected time, or a poll with a timeout set in the test.
- Tests are deterministic: no real network, no shared global state, no reliance on test order.
- Read the function's docstring and its callers before deciding what it promises. The docstring is a claim to test, and a caller's error handling shows what matters.
- Do not change the code under test to make a test pass. If the code is wrong, report the bug with the failing input.
- Match the file's existing style even where this skill would choose differently. Consistency inside a repo matters more than a preferred pattern.
- Keep test data small and visible in the test. A reader should see the input without opening another file.
- Use real types for inputs (a real date, a real decimal), not strings that the code would parse, unless the parsing is the behaviour under test.
- A test that needs more than three fixtures is usually testing too much. Split the behaviour or cut the setup.

## How to work
1. **Read the code and its callers.** Note the public functions, their inputs, outputs, and the errors they raise. Look at one existing test file in the repo to copy its style.
2. **Write the behaviour list.** One sentence per behaviour, in the form "given X, it does Y". Aim for 3 to 8 behaviours per function. Use the template in `references/behaviour-list.md`.
3. **Pick the edge cases.** For each behaviour, choose the categories from `references/edge-cases.md` that can happen with this code. Write the input and the expected result for each.
4. **Write one test per idea.** Use the framework's parametrize feature when the same behaviour has several inputs with the same shape. Keep each parametrized case named.
5. **Write the setup and mocks.** Put shared setup in the framework's fixture or setup hook. Mock at the boundary only.
6. **Check and fix.** Save the file, run `python -I scripts/test_lint.py <file>`, fix every FAIL, and decide each WARN. Then run the test suite for that file with the repo's command, and fix any test that fails for a reason other than a real bug. Re-run the lint until there are no FAILs and the score is at least 90.
7. **Return the list, the file and the check result.**

## Output spec
A short report, in this order:
- **Behaviours**: the numbered list from step 2.
- **Edge cases covered**: a table of behaviour, category, and test name.
- **Not covered**: edge cases left out, with the reason (for example, "concurrent writes: needs an integration test").
- **Test file**: the path and the framework used.
- **Check**: the lint score and any WARN kept, with the reason.

The behaviour list is the part the reviewer reads first, so it comes first. Keep the rest of the report to what they need to act on.

## 1. List behaviours before code
Before: a file with `test_function_1` to `test_function_9`, written top to bottom from the implementation.
After: a list of six behaviours with one sentence each, then six tests whose names match them.

## 2. Name the behaviour, not the function
Before: `def test_parse(): ...`
After: `def test_parse_duration_treats_empty_string_as_zero(): ...`
A name of two words says nothing. Aim for at least three words after the `test` prefix. The lint warns below that.

## 3. One assertion idea per test
Before: one test checks the return value, the log line, the database row and the exception message.
After: four tests, each with one idea. Setup is shared through a fixture so the duplication stays small.

## 4. Test the boundary on both sides
Before: `assert is_adult(18)` and nothing else.
After: `is_adult(17)` is False, `is_adult(18)` is True. If the rule is "at least 18", the test names say so.

## 5. Empty and null inputs are behaviours
Before: no test for an empty list because "the loop handles it".
After: `test_total_is_zero_for_empty_cart`, and a separate test for `None` if the signature allows it. Decide what null means: an error, a default, or a no-op. Write that down.

## 6. Unicode is a separate case
Text functions break on combining characters, right-to-left text, emoji, and characters outside ASCII. Add one test with a realistic non-ASCII value and check length, case, sorting or slicing as the code uses them.

## 7. Large inputs test the limit, not the speed
Use the largest size the code claims to support, not an arbitrary huge number. A test that takes more than a second in the unit suite belongs in a performance suite.

## 8. Error paths assert the error type and the message fragment
Before: `with pytest.raises(Exception): ...`
After: `with pytest.raises(ValueError, match="negative"): ...`
Catching the base class hides the wrong error. Match a stable fragment of the message, not the whole string.

## 9. Parametrize the same behaviour, name each case
Before: six copies of one test with different numbers.
After: one parametrized test with a `ids` list that names each input, such as `"empty"`, `"single_digit"`, `"leading_zero"`.

## 10. Mock the edge, not the unit
Before: the test patches the function's own helper and asserts it was called.
After: the test patches the HTTP client at the boundary and asserts the request body, and the output is checked as a value.

## 11. Assert on values the caller sees
Before: `assert mock_repo.save.called`
After: `assert saved_order.status == "paid"` on the object the repository received, or on the stored row in a test database.

## 12. No sleep, no wall clock
Before: `time.sleep(2)` then `assert job.done`
After: a fake clock that the test advances, or a poll with a timeout: `wait_until(lambda: job.done, timeout=1.0)`. Sleeps make the suite slow and flaky.

## 13. Tests must not depend on order or shared state
Each test builds the data it reads. A module-level list that one test mutates will fail when the runner shuffles order. Reset global state in a fixture.

## 14. Keep a test file focused on one unit
One file per module under test, named after it. A file that tests three modules is hard to read and hard to fix when one of them changes.

## 15. Do not test the framework or the language
Do not write a test that checks `list.append` works or that a dataclass stores its fields. Test the code's own rules.

## 16. Report bugs instead of bending tests
If an edge case reveals that the code is wrong, leave the test failing or mark it with the framework's expected-failure marker, name the input, and say what the right result would be. Do not change the expected value to match the bug.

## 17. Cover the error path that callers can actually hit
Look at the callers. If the caller checks for a particular error, test that error. If nothing catches an error, the test still checks that it is raised, but say why it matters.

## 18. Keep the file short enough to read in one sitting
Aim for under 200 lines for a unit file. If it grows past that, split by behaviour group, not by function.

## 19. Write for the next reader
Each test name is a sentence a reviewer can agree or disagree with. If a reviewer cannot tell what the test promises from its name and first line, rename it.

## 20. Run what you wrote
A test file that was never run is not done. Run it with the repo's command, fix what fails for test reasons, and report any failure caused by a real bug.

## When not to act
- The code has no public surface yet (only private helpers). Ask which behaviour is meant to be public before writing tests against internals.
- The request is for an end-to-end or browser test. Use a different skill or ask for the test layer.
- The repo has no test framework and no test command. Propose the framework the stack already uses, and ask before adding a dependency.
- The code is generated or a thin wrapper around one library call. Test the adapter's mapping only, and say the library itself is not tested here.
- The test would need production credentials, a live third-party account or customer data. Write the test against a fake and say the live check is a separate step.
- The user asks for a coverage number. Explain that behaviour tests are the target and offer to list the uncovered behaviours instead.
- The code is a script with side effects at import time (it sends mail, writes files, calls an API when loaded). Refactor is the user's call; test the pure functions it contains and say the rest is untested.

## What to return
- The behaviour list, the edge-case table and the test file path.
- The lint score, for example "Score: 100/100", and any WARN kept with one sentence on why.
- The test command that was run and its result (passed, failed, or not run and why).
- Any bug found, with the input that shows it.
- The behaviours that could not be tested without a change to the code, and the change that would make them testable.
- The number of tests written, and how many of them were added to an existing file versus a new one.

## References
- `references/behaviour-list.md`: the template for the behaviour list, with a worked example.
- `references/edge-cases.md`: the edge-case categories, with a checklist of questions per category.
- `references/framework-notes.md`: how to find the repo's framework and conventions, and the Python, JavaScript and Go equivalents for the same patterns.
- `scripts/test_lint.py`: ast-based lint for Python test files. Run `python -I scripts/test_lint.py test_file.py`. Samples are in `scripts/examples/`.
