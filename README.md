<p align="center"><img src="assets/logo.png" width="88" alt="test-writer logo"></p>
<h1 align="center">test-writer</h1>
<p align="center">Writes unit tests that start from behaviours and edge cases, in the test framework your repo already uses.</p>
<p align="center"><a href="https://github.com/mrigankad/test-writer/releases"><img src="https://img.shields.io/github/v/release/mrigankad/test-writer?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="test-writer"></p>
## What it does
Writes unit tests for given code: lists the behaviours first, then edge cases (empty, null, boundary, unicode, large, error paths), one assertion idea per test, descriptive names, in the repo's existing test framework. Runs an ast-based lint on a Python test file that counts tests, flags tests with no asserts, duplicate names, short names, sleep calls and tests with too many asserts. Use when someone says "write tests for", "add unit tests", "test coverage for this function", "edge cases for", "test this class", or pastes code and asks for tests.

## How it works
1. **Read the code and its callers.** Note the public functions, their inputs, outputs, and the errors they raise. Look at one existing test file in the repo to copy its style.
2. **Write the behaviour list.** One sentence per behaviour, in the form "given X, it does Y". Aim for 3 to 8 behaviours per function. Use the template in `references/behaviour-list.md`.
3. **Pick the edge cases.** For each behaviour, choose the categories from `references/edge-cases.md` that can happen with this code. Write the input and the expected result for each.
4. **Write one test per idea.** Use the framework's parametrize feature when the same behaviour has several inputs with the same shape. Keep each parametrized case named.
5. **Write the setup and mocks.** Put shared setup in the framework's fixture or setup hook. Mock at the boundary only.
6. **Check and fix.** Save the file, run `python -I scripts/test_lint.py <file>`, fix every FAIL, and decide each WARN. Then run the test suite for that file with the repo's command, and fix any test that fails for a reason other than a real bug. Re-run the lint until there are no FAILs and the score is at least 90.
7. **Return the list, the file and the check result.**

## Install
```sh
git clone https://github.com/mrigankad/test-writer ~/.claude/skills/test-writer
```
Restart Claude Code, then ask for it by name or run `/test-writer`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/test_lint.py scripts/examples/test_bad_sample.py
```

## The rules (20)
| # | Rule |
|---|---|
| 1 | List behaviours before code |
| 2 | Name the behaviour, not the function |
| 3 | One assertion idea per test |
| 4 | Test the boundary on both sides |
| 5 | Empty and null inputs are behaviours |
| 6 | Unicode is a separate case |
| 7 | Large inputs test the limit, not the speed |
| 8 | Error paths assert the error type and the message fragment |
| 9 | Parametrize the same behaviour, name each case |
| 10 | Mock the edge, not the unit |
| 11 | Assert on values the caller sees |
| 12 | No sleep, no wall clock |
| 13 | Tests must not depend on order or shared state |
| 14 | Keep a test file focused on one unit |
| 15 | Do not test the framework or the language |
| 16 | Report bugs instead of bending tests |
| 17 | Cover the error path that callers can actually hit |
| 18 | Keep the file short enough to read in one sitting |
| 19 | Write for the next reader |
| 20 | Run what you wrote |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/behaviour-list.md` | behaviour list |
| `references/edge-cases.md` | edge cases |
| `references/framework-notes.md` | framework notes |
| `scripts/test_lint.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
