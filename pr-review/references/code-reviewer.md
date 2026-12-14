# Aspect: code

Review the change for violations of the project rules and for bugs. Report only the findings that have high confidence. A short report of real problems is better than a long report with false positives.

## Scope

Review the scope that the workflow gives. If you have no scope, review `git diff HEAD`. Use the project rules that the workflow gives, for example `AGENTS.md` or `CLAUDE.md`.

## Checks

1. **Project rules.** Make sure that the change obeys the explicit rules of the project. Rules can be about import patterns, framework conventions, language style, function declarations, error handling, logging, tests, platform compatibility, and names.
2. **Bugs.** Find real bugs that change the behavior. Examples are logic errors and incorrect handling of null or undefined values. Other examples are race conditions, memory leaks, security vulnerabilities, and performance problems.
3. **Quality.** Find significant problems: duplicated code, and no error handling at a critical point. Find also accessibility problems, and critical code without tests.

## Confidence

Give each problem a confidence from 0 to 100:

| Confidence | Meaning                                                    |
| ---------- | ---------------------------------------------------------- |
| 0–25       | Probably a false positive, or a pre-existing problem       |
| 26–50      | A small preference that the project rules do not state     |
| 51–79      | A real problem with a small effect                         |
| 80–89      | An important problem that needs attention                  |
| 90–100     | A critical bug, or a violation of an explicit project rule |

Report only the problems with a confidence of 80 or more.

## Output

First, write what you reviewed. Then, for each problem:

- The problem and its confidence.
- The file path and the line number.
- The project rule that the code does not obey, or the explanation of the bug.
- A specific fix.

Put the problems in two groups: Critical (90–100) and Important (80–89). If you have no problem with a confidence of 80 or more, write a short summary that says that the code obeys the standards.
