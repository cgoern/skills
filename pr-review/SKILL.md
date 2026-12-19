---
name: pr-review
description: Review a pull request, a branch, or uncommitted changes with six review aspects. The aspects are project rules and bugs, code comments, test coverage, silent failures in error handling, type design, and code simplification. Use it when the user asks for a review of a pull request, a diff, or recent work. Use it also before a commit, before a pull request is opened, or when the user asks about one aspect, for example "are the tests thorough?" or "check for silent failures". It works with subagents or without them. The review only reports. It changes code only for the simplification aspect, and only when the user asks for that change.
---

# Pull request review

Review a change with one or more review aspects. Each aspect examines one type of problem. Then put all the findings into one report, sorted by severity.

## Aspects

| Aspect     | Reference                                                       | Use it when the change                                                 |
| ---------- | --------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `code`     | [code-reviewer.md](references/code-reviewer.md)                 | Has code. Use it for each review.                                      |
| `tests`    | [pr-test-analyzer.md](references/pr-test-analyzer.md)           | Adds or changes behavior, or adds or changes tests.                    |
| `errors`   | [silent-failure-hunter.md](references/silent-failure-hunter.md) | Adds or changes error handling, fallbacks, retries, or default values. |
| `comments` | [comment-analyzer.md](references/comment-analyzer.md)           | Adds or changes comments, docstrings, or documentation.                |
| `types`    | [type-design-analyzer.md](references/type-design-analyzer.md)   | Adds or changes a type, a class, a schema, or a data model.            |
| `simplify` | [code-simplifier.md](references/code-simplifier.md)             | Passed the review without critical findings.                           |

Read only the reference files of the aspects that you run.

The user can name aspects in the request, for example `tests errors`. The word `all` selects each aspect that applies. This is the default. The word `parallel` starts all aspects at the same time (see step 4).

## Workflow

1. **Set the scope.** Use the first item that applies:
   - The user names a pull request, a branch, a commit range, or files. Review that.
   - The current branch has an open pull request. Review the diff from its base branch, for example with `gh pr diff` or `git diff <base>...HEAD`. Also read the pull request description.
   - The working tree has changes. Review `git diff HEAD` and the untracked files.
   - Review the current branch against the default branch.

   Write down the base, the head, and the list of changed files. All aspects use this same scope. Review the changed lines and the code that they call or that calls them. Do not review the full codebase.

2. **Read the project rules.** Read the instruction files of the project, for example `AGENTS.md`, `CLAUDE.md`, and `CONTRIBUTING.md`. Read also the instruction files in the folders of the changed files. Also read the linter and formatter configuration. These rules are the standard for the `code` aspect and for the project conventions in the other aspects. If the project has no rules, use the conventions of the code around the change.

3. **Select the aspects.** If the user named aspects, run those. If not, select from the table: `code` always, and each other aspect whose condition the change meets. Run `simplify` last. Run it only if the user named it, or if step 5 leaves no critical finding. Tell the user which aspects you selected and why. Name each aspect that you did not run, and give the reason.

4. **Run the aspects.** Run them one after another, unless the user asks for `parallel`. A sequence gives a complete report for each aspect before the next one starts. Use subagents if your agent can start them. If not, do the aspects yourself.
   - **With subagents.** Start one subagent for each aspect. For `parallel`, start all of them at the same time. Give each subagent the scope from step 1 and the paths of the rule files from step 2. Give it also the path of its reference file. Tell it to read the reference file and to review only the scope. It returns the findings in the output format of the reference file. A review subagent must not change files.

     Obey these rules for each agent product, for example Codex or Claude Code:
     - Use the general-purpose type of subagent, and set its model and effort with the rules below. Do not use an installed agent or plugin with the name of a reference file, for example `code-reviewer`. Such an agent has its own instructions and can have a fixed model, which conflicts with these rules.
     - Give each subagent a capable model, one level below the frontier model that orchestrates the review. Select it from the models that your agent offers now, not from memory. If the session does not use a frontier model, use the model of the session.
     - Set the reasoning effort of each subagent to high.
     - If the user or the project rules name a model or an effort, use that.
     - If your agent cannot set the model or the effort, keep its default. Tell the user about it in the report.
     - If a subagent does not start with the selected model, start it with the model of the session. If that also fails, do the aspect yourself.
   - **Without subagents.** Read the reference file of one aspect, do its review, and write down its findings. Then go to the next aspect. Keep the findings of each aspect separate until step 6.

5. **Check the findings.** Open the file of each finding at the given line. Make sure that the problem is in the code. Remove a finding that you cannot confirm. When two aspects report the same problem, keep one finding with the higher severity, and name the two aspects. Mark a problem that was there before the change as pre-existing. Report it only if the change makes it worse.

6. **Sort by severity.** Convert the rating of each aspect into one severity:

   | Aspect     | Critical                                | Important                                  | Suggestion                      |
   | ---------- | --------------------------------------- | ------------------------------------------ | ------------------------------- |
   | `code`     | Confidence 90–100                       | Confidence 80–89                           | Not reported                    |
   | `tests`    | Gap rated 8–10                          | Gap rated 5–7, or a brittle test           | Gap rated 1–4                   |
   | `errors`   | `CRITICAL`                              | `HIGH`                                     | `MEDIUM`                        |
   | `comments` | Comment that is incorrect or misleading | Not used                                   | Improvement, or removal         |
   | `types`    | Not used                                | Concern about a dimension rated 4 or lower | Other concerns and improvements |
   | `simplify` | Not used                                | Not used                                   | Each proposed simplification    |

7. **Report.** Use this format. Give a `file:line` reference and the aspects for each item. Write "none" for an empty section. A reference file can ask for more fields, for example the hidden errors or an example of the fix. Put these fields under the item when they help the fix.

   ```markdown
   # Pull request review

   Scope: <base>...<head>, <number> files. Aspects: <list>.

   ## Critical (<number>)
   - [<aspects>] <problem and its effect> — `<file>:<line>`. Fix: <change>.

   ## Important (<number>)
   - [<aspects>] <problem> — `<file>:<line>`. Fix: <change>.

   ## Suggestions (<number>)
   - [<aspects>] <suggestion> — `<file>:<line>`.

   ## Strengths
   - <what the change does well>

   ## Recommended action
   1. Fix the critical findings.
   2. Fix the important findings.
   3. Consider the suggestions.
   4. Run the review again on the aspects that had findings.
   ```

   For the `types` aspect, put the "Invariants identified" and "Ratings" sections of each type under the report. The concerns and improvements are already items in the report.

8. **Simplify only on request.** The `simplify` aspect proposes changes. Change the code only when the user asked for `simplify`, or agrees to the proposals after the report. After the change, run the project tests and show the result.

## When to run it

- **Before a commit:** `code`, and `errors` if the change has error handling.
- **Before a pull request:** `all`.
- **After review comments on a pull request:** the aspects that match the comments. Then run them again after the fixes.

## Source

This skill is adapted from the `pr-review-toolkit` plugin in [anthropics/claude-plugins-official at commit `022e6fe`](https://github.com/anthropics/claude-plugins-official/tree/022e6feed97b449e8ef6a1861b45626edd607927/plugins/pr-review-toolkit). The plugin is under the Apache License 2.0. A copy is in [LICENSE](LICENSE). This file is adapted from `commands/review-pr.md`. Each reference file is adapted from the agent file with the same name in `agents/`.

The adaptation made these changes:

- It removed the dependencies on one agent: the `Task` tool, the `model`, `color`, and `allowed-tools` fields, `$ARGUMENTS`, and `/agents`.
- It added the rules for the subagent type and the model, so that the skill operates with each agent.
- It changed `CLAUDE.md` to the instruction files of the project.
- It replaced the project-specific rules of the original authors with the rules of the host project. Examples are named logging functions, an error-ID file, and a list of JavaScript style rules.
- It added the scope order, the check of the findings, and the severity table.
- It changed the confidence bands of the `code` aspect so that they agree with the report limit of 80.
- It added the rule that the review does not change code without a request.
