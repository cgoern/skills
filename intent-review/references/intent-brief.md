# Intent brief

The brief is the only content that all subagents share. It tells them what the project must do, so that each subagent can measure defects against the same goal. It must not tell them where you suspect defects.

## How to write it

1. Write facts from the sources. After each statement, give the source in brackets, for example `[README.md#goals]` or `[user, 2026-12-19]`.
2. Keep the words of the sources for goals, constraints, and limits. Do not make a rule stronger or weaker than the source.
3. Mark each statement that has no source as `[assumption]`. The report repeats each assumption.
4. When two sources contradict each other, write both and the precedence rule that resolves them. If no rule resolves them, ask the user. If the user is not available, write both, mark the item `[unresolved]`, and continue. The goal coverage reviewer examines it.
5. Do not write suspected defects, opinions about the quality of the project, or areas to examine closely.
6. Keep the brief short. Two pages are sufficient for most projects. The subagents read the sources for details.

## Template

```markdown
# Intent brief

## Revision

- Project: <name>
- Path: <path of the project>
- Revision: <commit>, <changes that are not committed: yes or no>
- Date of the review: <date>

## Goal

<One paragraph: what the project must do, and for whom.> [source]

## Users and primary tasks

| User                     | Primary tasks                                   | Source   |
| ------------------------ | ----------------------------------------------- | -------- |
| <type of user or system> | <the tasks that the project must make possible> | [source] |

## Quality attributes, ranked

Rank 1 wins when two attributes conflict.

| Rank | Attribute                     | Scenario and measure                                         | Source   |
| ---- | ----------------------------- | ------------------------------------------------------------ | -------- |
| 1    | <for example, data integrity> | <for example, a crash at any step loses no confirmed change> | [source] |

## Constraints

Rules that the project must obey, with no exception. Examples are licenses, permitted dependencies, platforms, standards, regulations, and limits of resources.

- <constraint> [source]

## Non-goals

- <what the project does not try to do> [source]

## Specification inventory

| Document | Type                                                                         | Status                         | Covers  |
| -------- | ---------------------------------------------------------------------------- | ------------------------------ | ------- |
| <path>   | <decision record, design document, requirement, issue, API contract, schema> | <accepted, proposed, replaced> | <topic> |

## Precedence

<Which source wins when two sources disagree. For example: an accepted decision record wins over the README. A newer accepted record wins over an older one. The acceptance criteria of an issue win over its design notes.>

## Glossary

| Term | Meaning in this project | Source |
| ---- | ----------------------- | ------ |

## Assumptions and unresolved items

- <statement> [assumption] or [unresolved]

## Scope of this review

- Levels: <goal, specification, structure, code>
- Areas: <all, or the components and documents in scope>
- Not in scope: <exclusions and the reason>
```

## Quality attributes

A quality attribute is useful to a reviewer only with a scenario and a measure. Write each one as: a stimulus, the conditions, the expected response, and a measure. Examples:

- **Data integrity:** the process stops at any step of a write. After a restart, each confirmed change is present and no partial change is visible.
- **Performance:** 50 clients read published items at the same time on the minimum hardware. 95 percent of the responses arrive in less than 100 milliseconds.
- **Operability:** an operator installs a new version. The upgrade needs no manual step and keeps all data.
- **Security:** a client with read permission sends a request that changes data. The project rejects the request on each entry point.

If the sources rank no attributes, ask the user to rank the three most important. If the user is not available, write the attributes that the sources emphasize, mark the rank as `[assumption]`, and continue.
