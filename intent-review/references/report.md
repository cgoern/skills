# Report

`scripts/findings.py render` writes the findings, the questions for the owner, the refuted findings, and the coverage. You write the parts above them. Write for the owner of the product. The owner must decide what to build, what to remove, and what to keep.

## Structure

```markdown
# Intent review: <project>

<If one agent did all steps: "Not independent: one agent did all steps.">

## Verdict

<Three to six sentences. Start with the answer: is this the product that the brief describes? Then the most important thing that is missing, the most important thing that is too much, and the decision that the owner must make first. Say also what fits the intent well.>

## Capabilities

| Capability or need | Needed by       | Status                                           | Finding |
| ------------------ | --------------- | ------------------------------------------------ | ------- |
| <name>             | <user and task> | <present, partial, missing, planned, or no need> | <F-001> |

## Recommended order

<A numbered list of the confirmed findings. Give the action of each one: decide, change, remove, simplify, build, or finish. Show the dependencies: "Decide F-001 before F-004, because a product for one person does not need F-004.">

## Assumptions

<Each statement of the brief that is marked [assumption] or [unresolved], and the findings that depend on it.>

## Scope

- Revision: <commit, changes that are not committed: yes or no>
- Date: <date>
- Questions and areas: <from the brief>
- Issues: <used, or not used>
- Not in scope: bugs, tests, security, and code quality. <Other exclusions.>
- Subagents: <number of reviewers by role and part, number of verifiers, inventory yes or no>
- Mechanical checks: <scripts/findings.py ran, or did not run and the reason>

<the output of scripts/findings.py render>
```

## Rules

- **Capability table.** Take the needs and their status from the coverage of the capability coverage reviewer. Add a row with the status `no need` for each confirmed `unneeded-capability` and `beyond-intent`. When a verifier refuted a gap, correct the status of its row. Mark an oversized solution with its finding in the last column.
- **Order.** Put the actions in this sequence: `decide`, `change`, `remove`, `simplify`, `build`, `finish`. An intent that is clear can make other findings obsolete. A smaller product makes the remaining work smaller. In each group, start with the most severe finding. Move an item forward when a different item depends on it.
- In the verdict, state only what the confirmed findings and the coverage show. Do not add new problems, and do not mention bugs.
- A product that fits its intent is a correct result. Say so clearly, and do not make small findings look important.
- Do not change the claims, the evidence, or the verdicts in the rendered part. If you disagree with a verdict, write a note below the finding. Mark it as a note of the orchestrator.
- Use the kind, the severity, and the action of the verifier. The rendered part shows the two values when they are different.
- Keep the refuted findings in the report. They show what the review examined, and they prevent the same question in the next review.
