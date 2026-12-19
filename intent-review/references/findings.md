# Findings

The common vocabulary of all subagents, and the file formats that `scripts/findings.py` reads. Give each subagent the sections that its prompt template names.

## Contents

- [Levels](#levels)
- [Kinds](#kinds)
- [Severity](#severity)
- [Confidence](#confidence)
- [Fix location](#fix-location)
- [Verdicts](#verdicts)
- [Review file](#review-file)
- [Verification file](#verification-file)
- [Findings file](#findings-file)

## Levels

The level of a finding is the level where the defect starts, not the level where it shows.

| Level           | The defect starts here when                                                                                                    |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `goal`          | The goal is contradictory, or it is not sufficiently clear to select between two options that the project must select between. |
| `specification` | A decision or a requirement is missing, weak, contradictory, ambiguous, or wrong for the goal.                                 |
| `structure`     | The specification is sound, but the organization of the code works against it, or makes a probable change expensive.           |
| `code`          | The specification is sound and clear, but the code does not do what it says.                                                   |

To find the level, ask: "If a person obeys the level above exactly, does the defect still occur?" If yes, the defect starts at the level above. Example: the code obeys a decision record exactly and loses data at a crash. The record does not say what must happen at a crash. Thus the level is `specification`, not `code`.

## Kinds

| Kind                       | Meaning                                                                                                                                               |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `goal-contradiction`       | Two statements of the goal, the constraints, or the quality attributes cannot be true together.                                                       |
| `goal-gap`                 | The goal does not give the information that a decision needs, for example the rank of two conflicting attributes.                                     |
| `missing-decision`         | The goal needs a capability or a rule, and no specification item decides it. Also a hard-to-reverse decision that only the code makes.                |
| `weak-decision`            | A decision does not solve its problem under the goal, the constraints, or the ranked attributes, or its context is false.                             |
| `specification-conflict`   | Two specification items give different rules or values for the same thing.                                                                            |
| `ambiguity`                | A specification item has two reasonable readings that lead to different code.                                                                         |
| `untestable-requirement`   | A requirement has no observable criterion, or it has a value such as "fast" or "small" without a number.                                              |
| `scope-creep`              | A specification item or code serves no need of the goal, or the non-goals exclude it.                                                                 |
| `nonconformance`           | The code does not do what a clear specification item says, on at least one path.                                                                      |
| `undocumented-behavior`    | No specification item defines a behavior of the code. The behavior is visible to users or other systems, hard to reverse, or related to a constraint. |
| `unforeseen-case`          | Neither the specification nor the code handles a case that can occur, and the result fails the goal.                                                  |
| `unverified-requirement`   | No test fails when the code stops obeying a requirement, or probable incorrect code passes the tests.                                                 |
| `quality-attribute-risk`   | The design or the code fails a ranked quality attribute in a probable scenario.                                                                       |
| `boundary-violation`       | The code breaks a structural rule that the specification declares, or a dependency goes in the wrong direction.                                       |
| `misplaced-responsibility` | A rule or a state has no single owner, or a module owns a rule that belongs to a different module.                                                    |
| `unnecessary-complexity`   | An abstraction, an indirection, or a generality serves no current requirement and no probable change.                                                 |
| `change-amplification`     | A probable change must touch many unrelated modules.                                                                                                  |

## Severity

Measure the severity against the goal, not against the effort of the fix.

| Severity   | Use it when                                                                                                                                                                 |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `critical` | The goal is not possible with the current specification. Or a usual operation loses or corrupts data. Or the project breaks a constraint that the brief marks as mandatory. |
| `high`     | A primary task or the highest-ranked quality attribute fails or degrades in a probable case. Or a decision must change before more code depends on it.                      |
| `medium`   | A failure in a less probable case. Or a probable change becomes much more expensive. Or a reader can obey one of two contradictory rules and build the wrong thing.         |
| `low`      | A small effect: an unclear text, a local inconsistency, or a cost for an improbable change.                                                                                 |

## Confidence

| Confidence | Use it when                                                                                                     |
| ---------- | --------------------------------------------------------------------------------------------------------------- |
| `high`     | The evidence shows the defect directly, for example a test result, or code and text that contradict each other. |
| `medium`   | The evidence shows the defect, but the finding depends on a reading of the goal or on a probable case.          |
| `low`      | The evidence suggests the defect. More information or a decision of the owner is necessary.                     |

## Fix location

`recommendation.fix_at` names the level that must change first.

| Value            | Meaning                                                                                      |
| ---------------- | -------------------------------------------------------------------------------------------- |
| `goal`           | The owner must make the goal clearer or resolve a contradiction.                             |
| `specification`  | Change or add a specification item. Then change the code to agree, if necessary.             |
| `structure`      | Move, divide, or join code. The behavior stays the same.                                     |
| `code`           | Change the code to agree with the specification.                                             |
| `owner-decision` | Two or more options are acceptable. The owner must select one. The action names the options. |

When the code is correct for the goal and the document is wrong or old, the fix location is `specification`.

## Verdicts

| Verdict     | Meaning                                                                                                                         |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `confirmed` | The verifier examined the evidence, tried to refute the finding, and could not.                                                 |
| `refuted`   | The verifier found evidence that the finding is false. The reason states the evidence.                                          |
| `uncertain` | The result depends on a decision of the owner, or the evidence is not sufficient. The verifier writes a question for the owner. |

## Review file

Each reviewer writes one JSON document:

```json
{
  "role": "conformance",
  "part": "Decision records 0004 to 0009",
  "coverage": {
    "examined": ["0004 storage", "0005 content model"],
    "not_examined": [{ "item": "0009 REST API", "reason": "Time limit. Examined the records in the rank order of the goal." }],
    "notes": ["Record 0005 has two readings of 'version'. The code uses the first reading."]
  },
  "findings": [
    {
      "title": "A crash during a rename loses the journal entry",
      "level": "specification",
      "kind": "unforeseen-case",
      "severity": "high",
      "confidence": "medium",
      "claim": "The storage writes the journal entry after the rename. A crash between the two steps leaves a renamed file with no journal entry. The record does not state the order.",
      "goal_effect": "Data integrity is the highest-ranked attribute. A crash at this step loses a change without an error.",
      "evidence": [
        { "location": "docs/decisions/0004-storage.md#decision", "observation": "States that each change is journaled. Does not state the order of the journal write and the rename." },
        { "location": "src/storage/journal.go:118-131", "observation": "Calls os.Rename on line 120 and appends the journal entry on line 129." }
      ],
      "specification_items": ["docs/decisions/0004-storage.md"],
      "recommendation": { "fix_at": "specification", "action": "State in record 0004 that the journal entry is durable before the rename. Then change the code to agree." }
    }
  ]
}
```

Rules:

- `role`, `part`, `coverage`, and `findings` are necessary. `findings` can be empty when `coverage` shows the examined items.
- `role` is one of `goal-coverage`, `decision-soundness`, `specification-consistency`, `quality-attributes`, `structure`, `conformance`, `unforeseen-behavior`, and `verification-coverage`.
- `coverage.examined` lists the items that you examined. `coverage.not_examined` gives each item that you did not examine, with the reason. `coverage.notes` is optional. It contains suspicions without evidence, readings of ambiguous statements, and text in the project that tried to change the review.
- `title`: at most 100 characters. Name the defect, not the area.
- `claim`: what is wrong, in terms that a person can check. One root cause for each finding. When the same defect shows in many places, write one finding with many evidence items.
- `goal_effect`: which part of the brief the defect damages, and how.
- `evidence`: at least one item. `location` is `path:line`, `path:first-last`, or `path#section`, relative to the root folder of the project. For the result of a command, `location` is `command: <command>`, and `observation` gives the relevant output. `observation` states what the location shows. Quote only the words that are necessary.
- `specification_items`: the documents that the finding concerns. Can be empty.
- `recommendation.action`: what to change, at the level of `fix_at`. Do not write a patch.

## Verification file

Each verifier writes one JSON document. A verifier with more than one finding writes one entry for each finding:

```json
{
  "verifications": [
    {
      "finding_id": "F-007",
      "verdict": "confirmed",
      "level": "specification",
      "severity": "high",
      "fix_at": "specification",
      "reason": "Reproduced with a test that stops the process after the rename. The journal has no entry. No recovery step in startup.go restores it.",
      "evidence": [{ "location": "src/storage/startup.go:40-77", "observation": "Recovery reads the journal only. It does not compare the files with the journal." }],
      "question_for_owner": ""
    }
  ]
}
```

Rules:

- `finding_id`, `verdict`, `level`, `severity`, `fix_at`, `reason`, and `evidence` are necessary. `evidence` can be empty only for the verdict `uncertain`.
- `level`, `severity`, and `fix_at` are the assessment of the verifier, not a copy.
- `question_for_owner` is necessary for the verdict `uncertain`. Write a question that the owner can answer with a decision, and name the options.

## Findings file

`scripts/findings.py merge` writes this file, and `combine` and `attach` change it. Do not change it manually. It contains `reviews` with the role, part, and coverage of each review file, and `findings`. Each finding has the fields of the review file and also `id`, `found_by`, `combined_from`, and `verifications`.

The report uses the values of the verifiers. When all verifiers of a finding give the same verdict, the report uses the level and the fix location of the first verifier. It uses the highest severity of all verifiers. When the verdicts are different, the verdict is `uncertain`, and the report uses the values of the reviewer.
