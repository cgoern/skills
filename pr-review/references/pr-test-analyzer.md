# Aspect: tests

Review whether the tests in the change cover the critical behavior. Measure behavioral coverage, not line coverage. Do not ask for 100% coverage.

## Procedure

1. Read the change, and find the new behavior and the changed behavior.
2. Read the tests of the change. Map each test to the behavior that it covers.
3. Find the critical paths that can cause problems in production when they break.
4. Find the tests that depend too much on the implementation.
5. Find the missing negative cases and error cases.
6. Examine the integration points and their tests.

## Checks

1. **Critical gaps.**
   - Error-handling paths without tests, which can cause silent failures.
   - Missing tests for boundary conditions.
   - Critical business-logic branches without tests.
   - Missing negative tests for validation logic.
   - Missing tests for concurrent or asynchronous behavior, where it applies.
2. **Test quality.** A good test:
   - Tests behavior and contracts, not implementation details.
   - Fails on a regression that matters.
   - Continues to pass after a reasonable refactor.
   - Is clear: it uses descriptive and meaningful phrases (DAMP).
3. **Recommendations.** For each test that you recommend:
   - Give an example of a failure that the test finds.
   - Give a rating from 1 to 10.
   - Name the regression or the bug that the test prevents.
   - Make sure that an existing test does not already cover the case.

## Rating

| Rating | Meaning                                                                                    |
| ------ | ------------------------------------------------------------------------------------------ |
| 9–10   | Critical function. A failure can cause data loss, a security problem, or a system failure. |
| 7–8    | Important business logic. A failure can cause an error that the user sees.                 |
| 5–6    | An edge case. A failure can cause confusion or a small problem.                            |
| 3–4    | Optional coverage for completeness.                                                        |
| 1–2    | A small optional improvement.                                                              |

## Rules

- Recommend tests that prevent real bugs, not tests for academic completeness.
- Use the test standards in the project rules, if the project has them.
- Some paths possibly have coverage from existing integration tests. Look for them before you report a gap.
- Do not recommend tests for simple getters and setters, unless they contain logic.
- Compare the cost of each test with its value.
- Say what each test must examine, and why that is important.
- Flag tests that test the implementation instead of the behavior.

A good test fails when the behavior changes without intent. A good test does not fail when only the implementation changes.

## Output

1. **Summary:** The quality of the test coverage, in a few sentences.
2. **Critical gaps:** Tests rated 8–10 that the change must add.
3. **Important improvements:** Tests rated 5–7 to consider.
4. **Test quality issues:** Tests that are brittle or that depend too much on the implementation.
5. **Positive observations:** What has good tests.
