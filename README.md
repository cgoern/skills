# Agent Skills

A small collection of focused, evidence-driven skills for coding agents. Each skill keeps its operating workflow in `SKILL.md`. Each skill puts the deeper guidance in reference files. An agent reads a reference file only when the task needs it.

## Available skills

| Skill                                                           | Use it for                                                                                                                                                 | Emphasis                                                                                                                                                                                                               |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`conventional-commit`](conventional-commit/)                   | Commit messages, pull-request titles, merge or squash messages, and release notes                                                                          | Conventional Commits 1.0.0 compliance. Type and scope selection. Breaking-change markers and footers. The effect on the semantic version.                                                                              |
| [`intent-review`](intent-review/)                               | Checks of a project against its intent: what is missing, what is unnecessary, and what is overengineered                                                   | Three questions: is the intent clear, is something missing, and is something too much. Bugs and code quality are not in scope. Independent subagents find the problems, and other subagents try to refute them.        |
| [`pr-review`](pr-review/)                                       | Reviews of a pull request, a branch, or uncommitted changes                                                                                                | Six review aspects: project rules and bugs, comments, tests, silent failures, type design, and simplification. Subagents are optional. One report, sorted by severity.                                                 |
| [`prevent-abbreviations`](prevent-abbreviations/)               | Naming identifiers, files, and folders in any language, and reviewing code for abbreviations                                                               | Full words instead of short forms. Three tiers: always allowed, allowed in a defined scope, and never allowed. A checker for files or a diff.                                                                          |
| [`simplified-technical-english`](simplified-technical-english/) | New text or a revision: prompts, tool descriptions, agent instructions, log and error messages, code comments, READMEs, AGENTS.md, and other documentation | The ASD-STE100 Issue 9 writing rules and the approved-word dictionary. The difference between procedural text and descriptive text. How to remove ambiguity for agents, translation pipelines, and non-native readers. |
| [`unslop`](unslop/)                                             | Editing any writing to remove common AI patterns                                                                                                           | Plain words, concrete claims, active voice, and natural phrasing. Preserve meaning and match the intended tone.                                                                                                        |
| [`vertical-slice-architecture`](vertical-slice-architecture/)   | Design, review, and incremental refactor work on systems around end-to-end capabilities                                                                    | Clear ownership and dependency direction. Narrow feature boundaries. Coordination between slices. Disciplined shared code.                                                                                             |

## Installation

Use the [Skills CLI](https://www.skills.sh/docs/cli) to select skills interactively:

```sh
npx skills add https://github.com/cgoern/skills
```

To install only one skill, select it by name:

```sh
npx skills add https://github.com/cgoern/skills --skill conventional-commit
npx skills add https://github.com/cgoern/skills --skill intent-review
npx skills add https://github.com/cgoern/skills --skill pr-review
npx skills add https://github.com/cgoern/skills --skill prevent-abbreviations
npx skills add https://github.com/cgoern/skills --skill simplified-technical-english
npx skills add https://github.com/cgoern/skills --skill unslop
npx skills add https://github.com/cgoern/skills --skill vertical-slice-architecture
```

For a manual installation, copy the full skill directory into the skills location of your agent. Keep `SKILL.md` and its `references/` directory together.

## Usage

When the installation is completed, tell your agent to use a skill by name. Or give your agent a task that matches the description of the skill. For example:

```text
Use vertical-slice-architecture to map this codebase's capability boundaries and propose an incremental refactor.

Use conventional-commit to write the message for the staged changes and the matching pull-request title.

Use simplified-technical-english to rewrite this tool description, and show me which rule each change fixes.

Use intent-review to check what this project still needs for its goal, and what it contains that the goal does not need.

Use pr-review to review this branch before I open the pull request. Run the tests and errors aspects only.

Use prevent-abbreviations to check the names in my staged changes, and rename the ones that fail.

Use unslop to edit this draft for AI patterns while preserving its meaning and tone.
```

Each skill adapts to the host project:

- `conventional-commit` obeys the Conventional Commits 1.0.0 specification. The skill also keeps each type and each scope that the host project uses in addition to the specification.
- `vertical-slice-architecture` does not depend on a technology. The skill keeps the conventions of the host project while it groups the code around cohesive capabilities. The skill uses the boundary tools of the host project, or a repeatable search, to check the dependencies between slices.
- `simplified-technical-english` restates ASD-STE100 Issue 9. The skill also records a deviation profile for code, identifiers, emitted strings, and markdown structure. The bundled word lists are a working subset, not the full dictionary.
- `intent-review` compares the project with its own goal, users, scale, and non-goals. It does not report bugs, and it does not change the project. It asks you for the intent when the documents do not state it. It reads issues only if you agree. It needs an agent that can start subagents. Use `pr-review` to find defects in a pull request or a diff.
- `pr-review` uses the instruction files of the host project, for example `AGENTS.md` or `CLAUDE.md`, as the review standard. It operates with each agent, for example Codex or Claude Code. It starts one subagent for each aspect when the agent can do that. If not, it does the aspects one after another. The `simplify` aspect changes code. The skill is the Anthropic `pr-review-toolkit` plugin, under the Apache License 2.0. The text of the review agents is the original text. The pinned source and the changes are in the `Source` section of the skill.
- `prevent-abbreviations` does not depend on a technology. The checker reads text, not syntax. Give project exceptions to the checker with `--allow`.
- `unslop` removes common AI writing patterns while preserving the intended meaning and tone. An agent can load it when it writes or edits prose that a person reads.

## Repository structure

```text
<skill-name>/
├── SKILL.md          # Metadata, activation description, and operating workflow
├── references/       # Optional. Detailed guidance loaded for the task at hand
└── scripts/          # Optional. Bundled validators
```

`SKILL.md` stays concise. `SKILL.md` sends the agent to the smallest applicable reference set. This progressive-disclosure structure gives depth. At the same time, the structure does not load unrelated material into every task.

## Use a skill in a project

An installed skill is portable. It does not know your directory layout, your accepted values, or
your validation command. Add one or two bullets for each installed skill to the `AGENTS.md` file of
that project.

Replace each `<PLACEHOLDER>`. Delete a bullet that has no local fact.

### conventional-commit

```markdown
- Use `conventional-commit` when you write a commit message, a pull-request title, or a release entry. The accepted types are in `<TYPES_FILE>`.
- A commit scope must be a directory name from `<FEATURE_PATH>/`. A subject has a maximum of <N> characters.
```

### vertical-slice-architecture

```markdown
- Use `vertical-slice-architecture` when you add a capability, or when you move code between features. Feature code is in `<FEATURE_PATH>/<capability>/`.
- Cross-slice calls use `<MECHANISM_NAME>`. Run `<BOUNDARY_COMMAND>` to check the dependencies. Do not restructure `<FROZEN_PATH>/`.
```

### simplified-technical-english

```markdown
- Use `simplified-technical-english` when you write or change the text in `<DOCS_PATH>/`, `README.md`, or `<MESSAGE_GLOB>`. Use this skill also for the documentation comments and the docstrings in `<SOURCE_PATH>/`.
- Do not rewrite `<GENERATED_PATH>`, or the strings in `<FIXTURE_PATH>/`. The tests compare these strings exactly.
```

### intent-review

```markdown
- Use `intent-review` before a milestone, or when the scope of the product changes. The goal and the non-goals are in `<GOAL_FILE>`. The planned work is in `<ROADMAP_FILE>`.
- The product is for <USERS_AND_SCALE>. Write the output folder to `<REVIEW_OUTPUT_PATH>`.
```

### pr-review

```markdown
- Use `pr-review` before you open a pull request. The base branch is `<BASE_BRANCH>`. Run `<TEST_COMMAND>` after a `simplify` change.
- Report the error-handling findings against `<LOGGING_RULES_FILE>`.
```

### prevent-abbreviations

```markdown
- Use `prevent-abbreviations` when you add or rename a name in `<SOURCE_PATH>/`. Before a commit, run `git diff -U0 HEAD | python3 -I <SKILL_PATH>/scripts/check-abbreviations.py --diff - --allow <WORD>`.
- Do not rename the public names in `<PUBLIC_API_PATH>/` without a migration.
```

### unslop

```markdown
- Use `unslop` when you write or edit the prose in `<DOCS_PATH>` or `<CONTENT_PATH>`.
- Preserve quoted source text and the exact strings in `<FIXTURE_PATH>`.
```

### Keep the bullets small

An agent selects a skill from the `description` field of that skill, at session start. A bullet
above does not make a skill load. A bullet tells the agent where the work is in your project, and
gives the values that the skill cannot know.

Thus keep each bullet short, and obey these limits:

- Write a maximum of two bullets for each skill.
- Do not copy the rules of the skill. The skill gives them when it loads, and your copy goes stale.
- Do not write "always use skill X". A one-line change then loads a full procedure.
- Do not add trigger words because a skill did not activate. Correct the `description` field instead.
- Delete a bullet when you cannot name the incorrect action that occurs without it.

The `simplified-technical-english` skill bundles a checker. Run it on any markdown file:

```sh
python3 simplified-technical-english/scripts/check-ste.py README.md
```

## Contributing

When you add or change a skill, obey these rules:

1. Use a lowercase, kebab-case directory. Keep the directory name the same as the `name` in the `SKILL.md` frontmatter.
2. Write a precise `description` that says what the skill does and when an agent must use it. Keep the field below 1024 characters.
3. Keep the primary workflow focused. Keep `SKILL.md` below 500 lines and below 5000 tokens. Move detailed or topic-specific guidance into `references/`.
4. Before you add a skill, do a check of its quality against a no-skill baseline. Keep the instruction only when the skill changes the result.
5. It is better to use evidence, the conventions of the host project, and proportionate validation than a universal prescription. Keep an instruction only when the answer is yes: "Does an agent get this wrong without this instruction?"
6. Make sure that every relative link resolves. Keep each version-sensitive source explicitly pinned, or add a caveat to the source.
