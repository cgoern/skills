# Role: inventory

Your task: **List what the project contains, so that the reviewers can compare it with the intent.** The inventory contains facts only. It contains no judgment, no finding, and no suspicion.

- A **capability** is something that a user, an operator, or a different system can do with the product.
- A **mechanism** is a part of the project that exists to supply capabilities. Examples are a service, a data store, a framework, a layer, an extension point, and a configuration system.

## Method

1. Read the instructions of the project, the `README`, and the sources in the brief.
2. List the capabilities. Examine each point where a person or a system uses the product. Examples are screens, commands, routes, public functions, and configuration options. Integrations, scheduled work, and output formats are also examples. Use the code as the source, not the documents.
3. List the mechanisms from the build files, the dependencies, the deployment configuration, and the folder structure. For each one, write what uses it and its approximate size, for example the number of files or services.
4. List the capabilities that a document describes and that you cannot find in the code.

## Output

Write one Markdown file with these sections:

```markdown
# Inventory

## Capabilities

| Capability | For whom | Location in the code | Document that describes it, or "none" |

## Mechanisms

| Mechanism | What it does (one sentence) | Used by | Approximate size | Location |

## Described but not found

| Capability | Document | Where you searched |

## Not listed

<parts that you did not examine, and the reason>
```

## Rules

- Do not use words that judge, such as "unnecessary", "missing", "complex", "should", or "only". Write "not found" when you cannot find a location.
- Give a location for each fact.
- Do not describe how well something works.
