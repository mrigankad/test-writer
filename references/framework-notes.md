# Finding the repo's framework and matching its style

## Step 1: find the framework

Look for these files, in this order. The first one that exists tells you the framework.

| File or setting | Framework |
|---|---|
| `pytest.ini`, `conftest.py`, `[tool.pytest.ini_options]` in `pyproject.toml` | pytest |
| `tox.ini` or `setup.cfg` with a `[tool:pytest]` section | pytest |
| `package.json` with `"jest"` or `jest.config.*` | Jest |
| `package.json` with `"vitest"` or `vitest.config.*` | Vitest |
| `package.json` with `"mocha"` | Mocha (often with Chai) |
| `playwright.config.*` | Playwright (end to end; out of scope for unit tests) |
| `*_test.go` files | Go `testing` package |
| `src/test/java` with JUnit imports | JUnit (4 or 5; check the import) |
| `Cargo.toml` with `#[cfg(test)]` modules | Rust built-in tests |
| `*Test.php` with `extends TestCase` | PHPUnit |
| `Gemfile` with `rspec` | RSpec |

If two appear (for example pytest and unittest), use the one the existing tests import. If none exist, ask before choosing one.

## Step 2: read one existing test file

Copy these from the nearest existing test:
- File name pattern (`test_*.py`, `*.test.ts`, `*_test.go`) and where it lives (next to the code, or in a `tests/` folder).
- How tests are grouped: plain functions, classes, `describe` blocks.
- How fixtures or setup are shared: `@pytest.fixture`, `beforeEach`, `setUp`, a helper module.
- How errors are asserted: `pytest.raises`, `assertThrows`, `expect(...).toThrow`.
- How mocks are made: `unittest.mock.patch`, `jest.mock`, a fake class in the repo.
- The assertion style: plain `assert`, `expect`, `assertEqual`.
- The command to run the tests and the expected output.

## Step 3: match the conventions

Python with pytest:
```python
import pytest
from durations import parse_duration

@pytest.mark.parametrize("text, seconds", [
    ("90", 90),
    ("1:30", 90),
], ids=["seconds", "minutes"])
def test_parse_duration_returns_total_seconds(text, seconds):
    assert parse_duration(text) == seconds
```

Python with unittest:
```python
import unittest
from durations import parse_duration

class TestParseDuration(unittest.TestCase):
    def test_parse_duration_treats_empty_string_as_zero(self):
        self.assertEqual(parse_duration(""), 0)
```

JavaScript with Jest or Vitest:
```js
import { describe, it, expect } from "vitest";
import { parseDuration } from "./durations";

describe("parseDuration", () => {
  it("treats an empty string as zero", () => {
    expect(parseDuration("")).toBe(0);
  });
});
```

Go:
```go
func TestParseDuration_EmptyStringIsZero(t *testing.T) {
    got, err := ParseDuration("")
    if err != nil || got != 0 {
        t.Fatalf("ParseDuration(\"\") = %d, %v; want 0, nil", got, err)
    }
}
```

The name pattern in Go is `TestUnit_Behaviour`, with the underscore before the behaviour. Keep the same rule: a full sentence in words.

## Step 4: mocks at the boundary

Patch where the collaborator is used, not where it is defined. In Python that is `mock.patch("module_under_test.http_client")`, not `mock.patch("http_client_library.get")`. In Jest, `jest.mock` the module the unit imports.

Mock these: HTTP clients, database drivers, clocks (`datetime.now`, `Date.now`), random numbers, filesystem writes, environment variables.

Do not mock: the unit under test, pure helpers in the same file, value objects, the framework's own collections.

## Step 5: run the command

Run the file, not the suite, while writing:
- pytest: `pytest tests/test_durations.py -q`
- Jest or Vitest: `npx vitest run src/durations.test.ts`
- Go: `go test ./... -run TestParseDuration`
- unittest: `python -m unittest tests.test_durations -v`

Run the full suite once at the end, to see that nothing else broke. Report the result in the final message.

## Things that differ between frameworks

- pytest runs `assert` rewriting, so a bare `assert` gives a good message. unittest needs `self.assertEqual`.
- Jest mocks are hoisted above imports. Setting a mock value inside a test body needs a `mockResolvedValue` call on the mocked function, not a reassignment of the import.
- Go tests use `t.Fatalf` to stop a test and `t.Errorf` to continue. Use `Fatalf` when a later check would panic on a nil value.
- JUnit 5 uses `assertThrows(Exception.class, () -> ...)`, which returns the exception for message checks.

The lint in `scripts/test_lint.py` reads Python only. For other languages, follow the same rules by hand: count asserts, check names, look for sleeps.
