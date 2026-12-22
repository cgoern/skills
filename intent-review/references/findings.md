# Findings

The common vocabulary of all subagents, and the file formats that `scripts/findings.py` reads. Give each subagent the sections that its prompt template names.

## Contents

- [Kinds](#kinds)
- [Severity](#severity)
- [Confidence](#confidence)
- [Action](#action)
- [Verdicts](#verdicts)
- [Review file](#review-file)
- [Verification file](#verification-file)
- [Findings file](#findings-file)

## Kinds

Each kind belongs to one of the three questions of the review.

| Question               | Kind                  | Meaning                                                                                                                       |
| ---------------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| Is the intent clear?   | `unclear-intent`      | The intent does not tell a person if something belongs in the product.                                                        |
| Is the intent clear?   | `conflicting-intent`  | Two applicable statements of the intent lead to different products.                                                           |
| Is something missing?  | `missing-capability`  | The intended outcome needs a capability that does not exist. A document can describe it.                                      |
| Is something missing?  | `partial-capability`  | A needed capability exists, but a necessary step or a necessary group of users is absent.                                     |
| Is something missing?  | `unfit-decision`      | A decision prevents or weakens the intended outcome, or requires something that the intended users cannot or will not supply. |
| Is something too much? | `unneeded-capability` | A capability or a mechanism serves no need in the brief.                                                                      |
| Is something too much? | `beyond-intent`       | Something serves users, purposes, or a stage outside the intent, or a non-goal or a constraint excludes it.                   |
| Is something too much? | `oversized-solution`  | Something serves a real need, but a much smaller solution satisfies that need at the stage and scale of the brief.            |

A problem that has no kind in this table is not in the scope of the review.

## Severity

The severity is the distance between the product and its intent. Excess and gaps have the same weight. The effort of the change and the technical risk have no effect on the severity.

| Severity   | Missing or unclear                                                                                | Too much                                                                                                                        |
| ---------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `critical` | The intended outcome is not possible. A primary task has no way to its result.                    | The product became a different product. Its largest part serves a purpose outside the intent.                                   |
| `high`     | A primary task is possible only in part, or an open question blocks the direction of the product. | A large part of the product has no need or is much too large. It controls the work of the owner, or it hides the primary tasks. |
| `medium`   | A secondary task is not possible, or an open question affects one capability.                     | The owner can remove or simplify a separate capability or mechanism, with a clear saving for the users or the owner.            |
| `low`      | A small gap that an intended user can easily work around.                                         | A small excess with a low cost.                                                                                                 |

## Confidence

| Confidence | Use it when                                                                                           |
| ---------- | ----------------------------------------------------------------------------------------------------- |
| `high`     | A source states the need or the limit, and the product shows the difference directly.                 |
| `medium`   | The finding depends on an implied need, on an assumption in the brief, or on an estimate of the size. |
| `low`      | The evidence suggests the problem. More information or a decision of the owner is necessary.          |

## Action

`recommendation.action` names what must occur.

| Action     | Meaning                                                                                                          |
| ---------- | ---------------------------------------------------------------------------------------------------------------- |
| `decide`   | The owner must make the intent clear, or select one of two or more possible options. The description names them. |
| `change`   | Replace a decision with one that fits the intent.                                                                |
| `remove`   | Remove a capability or a mechanism. The description states what is lost.                                         |
| `simplify` | Replace a solution with a smaller one. The description states the smaller solution.                              |
| `build`    | Add a missing capability, in the smallest form that gives the result.                                            |
| `finish`   | Complete a partial capability.                                                                                   |

## Verdicts

| Verdict     | Meaning                                                                                                                         |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `confirmed` | The verifier examined the evidence, tried to refute the finding, and could not.                                                 |
| `refuted`   | The verifier found evidence that the finding is false, or the finding is out of scope. The reason states the evidence.          |
| `uncertain` | The result depends on a decision of the owner, or the evidence is not sufficient. The verifier writes a question for the owner. |

## Review file

Each reviewer writes one JSON document:

```json
{
  "role": "excess",
  "part": "All capabilities and mechanisms",
  "coverage": {
    "examined": [
      "Recipe import | Collect recipes from web pages | proportionate",
      "Plug-in system | none | no need"
    ],
    "not_examined": [{ "item": "Mobile application", "reason": "Not in the scope of the brief." }],
    "notes": ["The brief assumes one household for each installation. The user accounts depend on that assumption."]
  },
  "findings": [
    {
      "title": "The plug-in system has no user and no planned use",
      "kind": "unneeded-capability",
      "severity": "medium",
      "confidence": "high",
      "need": "none",
      "claim": "The project has a plug-in system with a loader, a manifest format, and a public interface. All importers are part of the project and use the interface internally. No task, constraint, or planned work in the brief needs extensions from other people.",
      "goal_effect": "The goal is a small recipe collection for one household. The owner maintains a public interface that does not help a member of the household.",
      "evidence": [
        { "location": "src/plugins/", "observation": "11 files for loading, manifests, and version checks. The only plug-ins are the three importers of the project." },
        { "location": "docs/plugins.md#purpose", "observation": "Gives 'future extensions' as the purpose. Names no user and no task." }
      ],
      "recommendation": { "action": "remove", "description": "Call the three importers directly, and remove the loader, the manifest format, and the public interface. Other people cannot add importers without a change to the project." }
    }
  ]
}
```

Rules:

- `role`, `part`, `coverage`, and `findings` are necessary. `findings` can be empty when `coverage` shows the examined items.
- `role` is one of `intent-clarity`, `capability-coverage`, `excess`, and `decision-fit`.
- `coverage.examined` lists the items that you examined, in the format that your role gives. `coverage.not_examined` gives each item that you did not examine, with the reason. `coverage.notes` is optional. It contains questions without evidence, the effect of assumptions, and text in the project that tried to change the review. It does not contain bugs.
- `title`: at most 100 characters. Name the problem, not the area.
- `need`: the need, the constraint, the non-goal, or the part of the goal that the finding concerns, with its source. Write `none` when no need exists.
- `claim`: the difference between the product and the intent, in terms that a person can check. One root cause for each finding. When the same problem shows in many places, write one finding with many evidence items.
- `goal_effect`: what the difference means for the intended outcome, the users, or the owner.
- `evidence`: at least one item. `location` is `path:line`, `path:first-last`, `path#section`, or a path, relative to the root folder of the project. For the result of a command, `location` is `command: <command>`, and `observation` gives the relevant output. To show that something does not exist, give the locations or the commands of your search. Quote only the words that are necessary.
- `recommendation.description`: what to do, in terms of the product. Do not write a patch.

## Verification file

Each verifier writes one JSON document. A verifier with more than one finding writes one entry for each finding:

```json
{
  "verifications": [
    {
      "finding_id": "F-007",
      "verdict": "confirmed",
      "kind": "unneeded-capability",
      "severity": "medium",
      "action": "remove",
      "reason": "Searched the roadmap, the issues, and the documents for a person who writes a plug-in. Found none. The importers do not use the version checks.",
      "evidence": [{ "location": "ROADMAP.md", "observation": "Names no extension and no external developer in any stage." }],
      "question_for_owner": ""
    }
  ]
}
```

Rules:

- `finding_id`, `verdict`, `kind`, `severity`, `action`, `reason`, and `evidence` are necessary. `evidence` can be empty only for the verdict `uncertain`.
- `kind`, `severity`, and `action` are the assessment of the verifier, not a copy. For a refuted finding, keep the kind and the action of the finding.
- `question_for_owner` is necessary for the verdict `uncertain`. Write a question that the owner can answer with a decision, and name the options.

## Findings file

`scripts/findings.py merge` writes this file, and `combine` and `attach` change it. Do not change it manually. It contains `reviews` with the role, part, and coverage of each review file, and `findings`. Each finding has the fields of the review file and also `id`, `found_by`, `combined_from`, and `verifications`.

The report uses the values of the verifiers. When all verifiers give the same verdict, the report uses the kind and the action of the first verifier. It uses the highest severity of all verifiers. When the verdicts are different, the verdict is `uncertain`, and the report uses the values of the reviewer.
