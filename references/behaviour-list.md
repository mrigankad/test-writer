# Behaviour list template

Write this list before any test code. It is short, it is reviewed, and every test maps to one line of it.

## Template

```
Unit: <module or class name>, <function or method>
Public inputs: <types and allowed ranges>
Public outputs: <return value, saved state, calls at the boundary>
Errors the caller can see: <exception types and when>

Behaviours
B1. Given <input or state>, it <result>.
B2. Given <input or state>, it <result>.
...

Open questions
Q1. <what the code does that the spec does not say, and the answer you assumed>
```

Rules for each line:
- Start with "Given" and name the input or the state. Then say what happens. One promise per line.
- Use the words the code's docs or callers use. Do not use internal names unless they are public.
- Keep to 3 to 8 behaviours per function. More than eight usually means the function does two jobs.
- Every open question either gets an answer from the code or from the caller, or stays open and is named in the report.

## Worked example

Unit: `durations.parse_duration`
Public inputs: a string in one of three forms: seconds ("90"), minutes and seconds ("1:30"), or hours, minutes and seconds ("1:02:03").
Public outputs: an integer number of seconds.
Errors the caller can see: `ValueError` for any other form, including negative values.

Behaviours
B1. Given a plain number of seconds, it returns that number as an integer.
B2. Given minutes and seconds, it returns minutes times 60 plus seconds.
B3. Given hours, minutes and seconds, it returns the total seconds.
B4. Given an empty string, it returns 0.
B5. Given a negative value, it raises `ValueError`.
B6. Given non-ASCII digits, it raises `ValueError` instead of converting them.
B7. Given the largest supported value "99:59:59", it returns 359999.

Open questions
Q1. Does "90:00" (seconds over 59 in the middle position) count as 90 minutes? Assumed: no, it is an error, because the code checks each field is below 60. Confirm with the owner.

## Turning the list into test names

| Behaviour | Test name |
|---|---|
| B1 | `test_parse_duration_returns_seconds_for_plain_number` |
| B2 | `test_parse_duration_adds_minutes_and_seconds` |
| B4 | `test_parse_duration_treats_empty_string_as_zero` |
| B5 | `test_parse_duration_rejects_negative_values` |
| B6 | `test_parse_duration_rejects_non_ascii_digits` |
| B7 | `test_parse_duration_accepts_largest_supported_value` |

Each name is a promise. If the test fails, the name says which promise broke.

## Mapping check

Before the test file is written, check:
- Every behaviour line has at least one test.
- Every test maps to a behaviour line or to an edge case from the edge-case table.
- No test is left over. A test with no behaviour line is either a missing behaviour (add the line) or a test of an internal (delete it).
