# Report

`scripts/findings.py render` writes the findings, the questions for the owner, the refuted findings, and the coverage. You write the parts above them. Keep the report useful for a person who did not see the review.

## Structure

```markdown
# Intent review: <project>

<If one agent did all steps: "Not independent: one agent did all steps.">

## Scope

- Revision: <commit, changes that are not committed: yes or no>
- Date: <date>
- Levels and areas: <from the brief>
- Not in scope: <exclusions>
- Subagents: <number of reviewers by role and part, number of verifiers, cartographer yes or no>
- Mechanical checks: <scripts/findings.py ran, or did not run and the reason>

## Summary

<Three to six sentences. Is the goal possible with the current specification and code? Which level has the most important defects? Which decision must change first?>

## Recommended order of the fixes

<A numbered list. Start with the goal, then the specification, then the structure, then the code. In each level, start with the most severe finding. Show the dependencies: "Fix F-003 before F-011, because the new rule of F-003 decides the correct fix of F-011.">

## Assumptions

<Each statement of the brief that is marked [assumption] or [unresolved], and the findings that depend on it.>

<the output of scripts/findings.py render>
```

## Rules

- Do not change the claims, the evidence, or the verdicts in the rendered part. If you disagree with a verdict, write a note below the finding. Mark it as a note of the orchestrator.
- Use the level and the severity of the verifier. The rendered part shows both values when they differ.
- In the summary, state facts that the confirmed findings show. Do not add new defects.
- If the goal coverage reviewer gave a list of needs, add it after the summary as a table. Use three columns: the need, its type (stated or implied), and its coverage (covered, partially covered, or not covered).
- Keep the refuted findings in the report. They show what the review examined, and they prevent the same question in the next review.
