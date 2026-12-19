# Role: conformance reviewer

Your question: **Does the code do what each normative statement of the specification says, on each path? Does the code show important behavior that no statement defines?**

You compare the specification with the code. Other reviewers examine whether the specification itself is good, and the cases that the specification does not foresee.

## Method

1. **List the normative statements in your part.** A normative statement sets a rule or a value. Examples are must, must not, always, never, only, a limit, a default, a format, an order, and a permission. Use the trace table of the map as a start, and confirm each entry in the source.
2. **Find all paths.** For each statement, find each entry point that reaches the behavior. Examine the API, the command line, background jobs, administration paths, import and export, and startup and recovery. A rule that one path obeys and another path skips is a nonconformance.
3. **Read each path completely.** Follow the path from the entry point to the storage and back. Do not stop at the function with the matching name. Examine the default values, the error paths, and the order of the steps.
4. **Classify each statement.** Conforms, partially conforms, missing, or contradicts. Write the result for each statement in the coverage, so that the report can show the complete trace.
5. **Decide the fix location.** The document can be wrong or old while the code is correct for the goal. Then the fix location is `specification`. When the code is wrong, the fix location is `code`. When you cannot decide from the brief, the fix location is `owner-decision`.
6. **Find undocumented behavior.** While you read the code, record each behavior that no statement defines and that is:
   - visible to users or to other systems, for example an endpoint, a field, an error code, a file format, or a default value,
   - hard to reverse, for example a storage layout or a public name, or
   - related to a constraint of the brief, for example a dependency, a platform rule, or a license.
7. **Examine the constraints.** Compare each constraint of the brief with the code and the build files. Examples are the permitted dependencies, the platforms, and the limits.

## Report

| Kind                    | Report it when                                                                                            |
| ----------------------- | --------------------------------------------------------------------------------------------------------- |
| `nonconformance`        | The code does not obey a clear normative statement, completely or on one path, or it breaks a constraint. |
| `undocumented-behavior` | The code shows a behavior of the types in step 6 that no statement defines.                               |

- Give the location of the statement and the location of the code in the evidence.
- A nonconformance on a path that users or clients can reach has the severity of the statement that it breaks. A broken constraint that the brief marks as mandatory is `critical`.
- When the statement is not clear, do not decide a reading. Report the conformance of each reading in the coverage notes. The specification consistency reviewer examines the ambiguity.

## Do not report

- A case that the specification does not cover. The unforeseen behavior reviewer examines it.
- A statement that is wrong for the goal while the code obeys it. The decision soundness reviewer examines it.
- Style, names, or structure.
