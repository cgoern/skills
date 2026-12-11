---
name: vertical-slice-architecture
description: Design, review, or refactor a codebase around end-to-end capabilities with technology-agnostic Vertical Slice Architecture. Use when the user wants to organize code by feature instead of technical layers, migrate a layered codebase, define slice and composition boundaries, decide what belongs in shared code, coordinate workflows across features, or audit a structure for coupling and scope drift. Do not use it to place one helper file or to rename folders without a boundary change.
---

# Vertical Slice Architecture

Organize code so that one product change stays inside one slice. Organize around why the system changes, not around the framework mechanism that implements it. Treat directories as evidence of ownership and dependency direction, not as the architecture itself.

## When to open the reference

This file carries the workflow and the rules for every task. Open a section of [structure.md](references/structure.md) only when its decision comes up:

- [Map the roles to the host](references/structure.md#map-the-roles-to-the-host): an API, a UI application, a CLI, a worker, or a monorepo.
- [Enforce boundaries in the host](references/structure.md#enforce-boundaries-in-the-host): dependency checks and private internals.
- [Slice anatomy and facades](references/structure.md#slice-anatomy-and-facades): the inside of a slice and what it exposes.
- [Cross-slice coordination](references/structure.md#cross-slice-coordination): a workflow that spans slices.
- [State ownership](references/structure.md#state-ownership): the owner of a state value or a runtime service.
- [Shared-code decisions](references/structure.md#shared-code-decisions): duplication, shared kernel, shared capability, or shared presentation.
- [Naming](references/structure.md#naming): names for slices, use cases, messages, and orchestration types.

## Workflow

1. **Set the contract.** Identify the task: analysis, design, implementation, review, or full refactor. Keep behavior unless the user asks for a change. Record scope exclusions such as tests, API changes, visual changes, persistence migrations, and deployment work. Preserve unrelated working-tree changes. Prefer moves, narrow facades, dependency changes, and accurate renames over speculative abstractions. Do not turn the request into an unrelated rewrite.
2. **Discover.** Read the project instructions and use its native build and validation commands. Get a passing baseline, or record the failures that already exist. Map entry points, capabilities, user-visible workflows, state owners, runtime services, persistence, external integrations, and shared concepts. Separate orchestration from feature behavior, and note folders named after technical layers. Build the map from imports, call sites, and package manifests, not from file names.
3. **Check the fit.** VSA is useful when two or more capabilities change independently. A small library, a single-purpose tool, or a pipeline whose stages are the product can already have the correct structure. Say so instead of forcing slices.
4. **Map the boundaries.** Before you move files, assign each in-scope runtime module one role from the table below. For each slice, write its capability in one sentence and define its facade. Name each cross-slice intent and its coordinator. Name the owner of each state value and runtime service, and the consumers of each shared item. Leave tests, generated code, migrations, vendored code, build tooling, and documentation in their native layout unless the task includes them.
5. **Change in increments.** Follow [Move existing code](#move-existing-code).
6. **Validate.** Follow [Validate](#validate).
7. **Report** the boundary map, important renames, and shared-code decisions with their consumers. Also report the coordination mechanism, the validation commands and results, deliberate exceptions, remaining risks, and excluded work.

## Roles

| Role                    | Owns                                                                                                                               | Must not become                                       |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- |
| Entry point             | Process startup and delegation to composition                                                                                      | A second composition root                             |
| Application/composition | Bootstrap, lifecycle, shell, routing, global coordination, and cross-slice intent handling                                         | A home for feature rules or data access details       |
| Feature slice           | One capability from input to outcome: its model, use cases, presentation or delivery, data mapping, and slice-specific persistence | A technical layer or a grab bag of screens            |
| Shared kernel           | Stable vocabulary, contracts, and neutral primitives with the same meaning for every consumer                                      | A dumping ground                                      |
| Shared capability       | One cohesive cross-slice subsystem with one owner and a narrow facade. It can own its adapters.                                    | A hidden composition layer or a speculative framework |
| Infrastructure          | Replaceable technical mechanisms: transport, persistence engines, telemetry, filesystem access, and platform integration           | The owner of product workflows                        |

Folder names can differ. Keep the roles and the directions when the host uses packages, modules, namespaces, crates, projects, or assemblies.

## Dependency direction

```text
entry             -> application
application       -> feature facades, shared kernel, shared capabilities, infrastructure
feature           -> its own slice, shared kernel, shared capabilities, infrastructure
shared capability -> shared kernel, infrastructure
shared kernel     -> shared kernel
infrastructure    -> shared kernel, external technology
```

- A feature never imports another feature. It sends an intent, a message, an event, or a command, and the application layer decides. Use the native mechanism of the host.
- A feature reaches the application layer only through a narrow, feature-neutral contract or host-native context access. For example, it can read an environment or context object. Access to a composition implementation is a reverse dependency: redesign it, or record it as an exception.
- Infrastructure can implement a port contract that an inner role owns. It holds no product policy.
- Shared code never imports a feature or the application layer. A shared kernel stays infrastructure-neutral: shared code that needs adapters is a shared capability.
- Add a port only when adapter replacement or testability justifies it.
- Accept an exception only with a record of its owner and its direction. Also record why it is cheaper and clearer than the preferred direction.

## Shared code

Move code into shared ownership only when all four tests pass:

1. Two or more current slices need it now.
2. It means the same thing to each consumer: the same semantics, invariants, and lifecycle, not only a similar shape.
3. It can change without learning feature-specific policy.
4. A fix or change to it must reach all its consumers together.

Share only canonical identity, stable domain vocabulary, query or ordering semantics, and stateless presentation. Share each only when it passes the tests. Keep distinct workflows in distinct slices, even when they show the same entity or list. Duplicate a little code when the meaning differs. Never use `shared` as a temporary home for code without a clear owner.

## Move existing code

1. Create the target top-level boundaries.
2. Migrate one representative pilot capability end to end: its model, workflow, presentation or delivery, and slice-specific data access.
3. Move only the infrastructure and shared concepts whose ownership the pilot proves. Add the pilot's facade, and replace its direct cross-feature calls with intents that composition handles.
4. Repeat for each capability. Grow shared and infrastructure ownership from demonstrated use.
5. Slim the entry point and the composition layer after feature ownership is settled.
6. Rename what still encodes the old layers.
7. Delete obsolete wrappers, re-exports, module declarations, and empty legacy directories. Keep the old and new structures in parallel only when a staged rollout requires it.

In a small, well-understood system, moving stable infrastructure or proven shared concepts first can reduce churn. Treat that as a deliberate choice, not a prerequisite. Keep the build passing between increments when practical. Prefer moves that version control recognizes, and focused edits over rewrites.

Unless the task requires it, do not upgrade dependencies or add frameworks, code generators, or architecture libraries. Do not extract an abstraction only to remove visual duplication, and do not move feature policy into global state for convenience.

## Validate

Check the dependencies with evidence. Use the boundary tool of the host when it has one. Otherwise, search the imports and manifest dependencies of each slice for the paths, namespaces, or package names of other units. Put the search command in the report. Look for:

- feature-to-feature imports, and features that reach composition internals or unrestricted global state
- shared code or infrastructure that imports feature or application policy
- imports that bypass a facade, and internals that the host could keep private
- shared items with fewer than two consumers, and competing sources of truth for one canonical identity
- old layer paths, compatibility re-exports, stale module declarations, and empty directories

Then judge what a search cannot show:

- Each slice's capability fits in one sentence, and a typical change to it stays in the slice.
- Entry points are thin. Composition coordinates and holds no feature policy.
- Each facade exposes only what composition and approved consumers use.
- Every mutable state value, runtime service, and workflow has one owner, and control state lives next to its interaction.

Run the native formatter, build or type check, linter, in-scope tests, and a whitespace check such as `git diff --check`. Do not write tests that the user excluded. Inspect the final diff for unintended changes to behavior, schema, public API, dependencies, lockfiles, generated files, or configuration. Compilation alone does not prove behavior: state what ran and what did not.

## Judgment

VSA does not require a universal folder tree, one file per use case, CQRS, domain-driven design, dependency injection, or microservices. Add one of these only when the system benefits from it independently. Prefer a modest shared kernel and slightly duplicated slice code over a premature abstraction that couples unrelated capabilities. Extract shared code after the evidence shows semantic identity.
