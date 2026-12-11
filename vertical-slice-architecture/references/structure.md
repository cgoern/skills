# Structure and Boundary Decisions

Details for the decisions that the workflow in [SKILL.md](../SKILL.md) raises. Each section stands alone.

## Contents

- [Map the roles to the host](#map-the-roles-to-the-host)
- [Enforce boundaries in the host](#enforce-boundaries-in-the-host)
- [Slice anatomy and facades](#slice-anatomy-and-facades)
- [Cross-slice coordination](#cross-slice-coordination)
- [State ownership](#state-ownership)
- [Shared-code decisions](#shared-code-decisions)
- [Naming](#naming)

## Map the roles to the host

The roles stay the same across system shapes. Their typical contents differ:

| System shape             | Entry point     | Application/composition               | Feature slice                                                | Infrastructure                                |
| ------------------------ | --------------- | ------------------------------------- | ------------------------------------------------------------ | --------------------------------------------- |
| HTTP API                 | Server startup  | Router, middleware, dependency wiring | One endpoint group: handlers, validation, use cases, queries | Database driver, HTTP clients, message broker |
| UI application           | Bootstrap       | Shell, navigation, global state       | One user flow: views, state, data loading                    | Storage, API client, platform services        |
| CLI                      | `main`          | Argument parsing and command dispatch | One command or command group                                 | Filesystem, network, configuration            |
| Worker or pipeline       | Process startup | Scheduler or job registry             | One job or stage family                                      | Broker, storage                               |
| Multi-package repository | App packages    | The package that wires the others     | One package per slice                                        | Adapter packages                              |

A framework can fix part of the layout, for example route directories in a web framework. Keep those files thin and let them delegate to slices.

## Enforce boundaries in the host

Prefer the mechanism of the host: it runs in every build, and it keeps working after the refactor. Tool names change, so confirm the current name and configuration in the host's documentation.

| Ecosystem              | Keep internals private                                     | Check dependencies                                                 |
| ---------------------- | ---------------------------------------------------------- | ------------------------------------------------------------------ |
| Rust                   | One crate per slice, `pub(crate)`, private modules         | The `[dependencies]` of each slice crate                           |
| Go                     | `internal/` directories                                    | `go list -f '{{.ImportPath}}: {{.Imports}}' ./...`                 |
| Java, Kotlin           | Java module `exports`, package-private, Kotlin `internal`  | Build module dependencies, ArchUnit                                |
| C#, .NET               | One project per slice, `internal`                          | `ProjectReference` entries, NetArchTest or ArchUnitNET             |
| TypeScript, JavaScript | An `index` facade, `exports` in `package.json`             | dependency-cruiser, eslint-plugin-boundaries, Nx module boundaries |
| Python                 | Leading underscore, `__all__` in the package `__init__.py` | import-linter `independence` and `forbidden` contracts             |
| Swift                  | One SwiftPM target per slice, default `internal` access    | Target dependencies in `Package.swift`                             |
| PHP, Ruby              | Namespaces or packs                                        | Deptrac, Packwerk                                                  |

In a multi-package layout, the manifests are the dependency graph between units: read them before the imports. Without a boundary tool, search the source directly, and report the command so that a reviewer can repeat it. Do not add a boundary tool without agreement. Propose it as a follow-up when the project wants lasting enforcement.

## Slice anatomy and facades

Include only the parts that the capability needs:

```text
features/
  capability-name/
    facade
    model
    use-cases-or-workflow
    presentation-or-delivery
    data-mapping
    persistence
    remote-integration
```

Do not create empty ceremonial layers, and do not make every slice look alike. Start with a small facade and a few cohesive modules. Split a module only when a responsibility becomes independently understandable.

Expose the capability, not its implementation. A facade normally reveals use-case entry points, intent and result types, and the presentation entry points that composition needs. Keep storage rows, response payloads, helper functions, and control state private unless another approved owner needs them.

## Cross-slice coordination

Express what happened or what is requested, without naming the implementation of another slice:

```text
Feature A -> OpenItem(item_id) intent -> application coordinator
application coordinator -> navigation, state, or use case -> Feature B facade
```

Use the natural mechanism of the host: events, messages, commands, callbacks, reducers, queues, or application services. The mechanism matters less than three constraints:

1. The emitting slice does not control the receiving slice.
2. The composition layer owns the multi-slice decision.
3. Payloads carry stable identifiers or contracts, not the private state of another slice.

## State ownership

For interactive or long-lived systems, use these default owners. They are examples, not mandatory roles.

| State                                                                                                | Owner                                                         |
| ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| Process lifecycle, current route, authenticated session, globally surfaced errors                    | Application state                                             |
| Initialized database handles, transport clients, credential configuration, clocks, platform gateways | Application services or a composition-owned runtime container |
| Capability workflow state and feature data                                                           | The feature slice, unless the state is truly global           |
| Focus, selection, expansion, draft input, scroll position                                            | The presentation component of that interaction                |
| Canonical identity or stable domain data with the same meaning for every consumer                    | A governed shared kernel                                      |

Separate mutable product state from initialized runtime capabilities when their ownership or lifecycle is otherwise not clear. In a small or short-lived system, keep them together when the split adds no clarity.

## Shared-code decisions

Apply the four tests in [SKILL.md](../SKILL.md#shared-code) first. Then choose the form:

| Form                | Use it when                                                              | Keep out of it                                                                                                      |
| ------------------- | ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| Duplication         | The meaning differs, even when the code looks alike                      | Not applicable                                                                                                      |
| Shared kernel       | Slices share vocabulary, contracts, or neutral primitives                | Infrastructure and feature policy                                                                                   |
| Shared capability   | Slices depend on the same cohesive subsystem, not only on the same words | Slice membership, permissions, navigation, user journeys, and coordination between slices                           |
| Shared presentation | A control accepts only values and callbacks or intents                   | Feature state, persistence, navigation, remote APIs, labels, permissions, loading rules, empty states, and commands |

A shared capability also needs all of these:

- One stable purpose and one owner.
- A narrow facade instead of public storage, transport, or workflow modules.
- Adapters for persistence, remote integration, or indexing only when they serve the shared purpose consistently.
- Evidence that the extraction removes competing sources of truth or duplicated invariants, not only files.

If a capability starts to coordinate slices, return that decision to composition. If a reusable control starts to read feature state or to dispatch feature operations, return that behavior to the owning slice.

**Shared entity, distinct workflows.** Two capabilities can use one canonical entity without becoming one slice. For example, `owned-items` and `saved-items` can both use an `item-catalog` capability. It owns canonical identity, metadata, persistence, remote synchronization, search projection, and ordering behind a narrow facade. Each slice keeps its membership rules, commands, empty states, errors, permissions, and user journeys.

A neutral list renderer is shared separately when its presentation semantics match. A separate `item-detail` slice serves both through an `OpenItem` intent. The result keeps one source of truth without coupling distinct reasons to change.

## Naming

- Name slices after user or business capabilities, preferably nouns or goal phrases.
- Name orchestration types after application roles such as root, shell, router, coordinator, state, or services.
- Name messages after intents or completed facts.
- Name use cases with verbs and outcomes.
- Name a shared kernel after the stable concept that it governs.
- Rename `controller`, `domain`, `screen`, `service`, and similar terms when they no longer describe the responsibility. Keep them when they stay accurate in the host ecosystem.
- Do not use `manager`, `helper`, `common`, or `utils` unless the name is a precise, established concept. Do not use names that only repeat a framework primitive or hide ownership.

During a migration, check the names of root and shell roles, features, use cases, views, handlers, endpoints, intents, and events. Names must separate application state from runtime services, shared concepts from feature models, and adapters from product services. Do not rename established framework terms or clear domain vocabulary only for uniformity.
