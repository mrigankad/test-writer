# Edge-case checklist

Walk each behaviour through these categories. Skip a category only when the input type makes it impossible, and write that reason down. Each question below produces either a test or a stated reason not to test it.

## Empty

- Empty string, empty list, empty dict, empty set. What is returned: an empty result, a default, or an error?
- Whitespace only (`"   "`, `"\n"`). Is it empty or invalid?
- Zero-length file, zero rows from the database, zero items in the cart.

Example test: `test_average_returns_none_for_empty_list`

## Null and missing

- `None` where the type allows it. Does the function accept it, reject it, or treat it as a default?
- A key missing from a dict, a field absent from a JSON body, an optional argument left out.
- `NaN` and infinity for numbers. Many functions silently return `NaN`.

Example test: `test_discount_treats_missing_coupon_as_no_discount`

## Boundary

- The smallest and largest allowed values, and one step outside each.
- Off-by-one points: the first element, the last element, length exactly equal to the limit.
- Times at midnight, the first day of the month, the last second of a leap year, the change to daylight saving time.
- Integer overflow for the language used (Python is unbounded, JavaScript numbers lose precision above 2^53, Go and Java wrap or overflow).

Example test: `test_is_adult_true_at_exactly_eighteen`

## Unicode and text

- Accented characters in a composed and a decomposed form (`é` as one code point and as `e` plus a combining accent).
- Emoji, including multi-code-point emoji (family, flags, skin tones) when length or slicing matters.
- Right-to-left text and mixed-direction strings when the code displays or truncates.
- Case mapping where the rule differs by language (Turkish dotted i, German sharp s).
- Whitespace variants: non-breaking space, zero-width space, tabs.
- Very long single words in a field with a length limit.

Example test: `test_truncate_keeps_whole_emoji_at_the_limit`

## Large

- The largest supported input size, from the spec or the schema limit.
- A collection with many items, for example 10,000 rows, to catch quadratic behaviour in a unit test only when the time limit is small.
- A long string at the limit of the database column.

Keep large tests fast. If the test takes more than about a second, move it to a performance suite.

## Error paths

- Each error the code raises, with the input that causes it.
- Errors from collaborators at the boundary: a network timeout, a 500 response, a closed connection, a permission denied. Does the code retry, wrap, or pass the error on?
- Partial failure: the first of two writes succeeds and the second fails. Is the state rolled back?
- Invalid types passed on purpose: a string for an integer, a list where a single value is expected.

Example test: `test_save_rolls_back_when_second_write_fails`

## Ordering and repetition

- Input already sorted, reverse sorted, and all equal values.
- Duplicate items: is the first kept, the last kept, or both?
- Calling the same operation twice (idempotence) when the code claims it.

## Concurrency and time

Unit tests seldom cover these. Mark them "not covered: needs an integration test" unless the code has a clear lock or clock injection point. Use a fake clock for time-based logic.

## Quick question list per function

1. What is the smallest valid input? The largest?
2. What does an empty or missing value do?
3. What happens with one more and one less than each limit?
4. Does any text get stored, compared or cut? Which characters break it?
5. Which errors does the caller handle, and how does the code raise them?
6. Does calling it twice change the result?
7. Which collaborator fails in a way the unit has to survive?

Answer each question in the behaviour list. The answers become tests or reasons.
