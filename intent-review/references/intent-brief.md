# Intent brief

The brief states what the product should be. All subagents measure the project against it. It must not tell them where you suspect gaps or excess.

## How to write it

1. Write facts from the sources. After each statement, give the source in brackets, for example `[README.md#goals]` or `[user, 2026-12-19]`.
2. Use the statements of people and documents as sources. Do not derive a goal, a user, or a need from the code. If you do, each feature that exists justifies itself.
3. Use issues only if the user agreed to it. Then use an issue only if the user or a maintainer wrote it or accepted it. A label, a milestone, or a comment of a maintainer can show the acceptance. A request from a different person is not the intent of the project. Write the content that you use into the brief, because the subagents do not read the issues.
4. Keep the words of the sources for goals, constraints, and limits. Do not make a statement stronger or weaker than the source.
5. Mark each statement that has no source as `[assumption]`. The report repeats each assumption.
6. When two sources contradict each other, write the two statements and the precedence rule that resolves them. If no rule resolves them, ask the user. If the user is not available, write the two statements, mark the item `[unresolved]`, and continue.
7. Do not write suspected problems or opinions about the project.
8. Keep the brief short. One or two pages are sufficient for most projects.

## Questions for the user

Many projects do not write down their intent. If the sources do not answer these questions, ask the user. Ask only the questions that are open:

1. Which problem does the project solve, and for whom?
2. What can these people do when the project is successful?
3. What must the project not become?
4. How large is it: how many users, how much data, who operates it, and who maintains it?
5. In which stage is it now, and what must be possible at the end of this stage?

## Template

```markdown
# Intent brief

## Revision

- Project: <name>
- Path: <path of the project>
- Revision: <commit>, <changes that are not committed: yes or no>
- Date of the review: <date>

## Goal

- Problem: <the problem that the project solves, and for whom> [source]
- Intended outcome: <what is different for the users when the project is successful> [source]

## Users and tasks

| User                     | Tasks, the primary tasks first                  | Result that the user needs | Source   |
| ------------------------ | ----------------------------------------------- | -------------------------- | -------- |
| <type of user or system> | <the tasks that the project must make possible> | <the end of the task>      | [source] |

## Stage and scale

- Stage: <for example prototype, first release, or established product, and what must be possible at the end of this stage> [source]
- Scale: <number of users, quantity of data, and expected growth> [source]
- Operation and maintenance: <who operates and maintains it, for example one person in their free time> [source]

## Constraints

Rules that the product must obey. Include a quality only when it decides what the product is, for example "works without a network connection".

- <constraint> [source]

## Non-goals

- <what the project does not try to be or do> [source]

## Planned work

Capabilities that a source puts into a later stage.

- <capability>, <stage> [source]

## Sources and precedence

| Document | Type                                                               | Status                         |
| -------- | ------------------------------------------------------------------ | ------------------------------ |
| <path>   | <vision, roadmap, requirement, decision record, or accepted issue> | <accepted, proposed, replaced> |

<Which source wins when two sources disagree. For example: the statements of the user win over the README, and the goal wins over a single requirement.>

## Assumptions and unresolved items

- <statement> [assumption] or [unresolved]

## Scope of this review

- Questions: <is the intent clear, is something missing, is something too much>
- Areas: <all, or the areas in scope>
- Not in scope: <exclusions and the reason>
- Issues: <used, because the user agreed, or not used>
```
