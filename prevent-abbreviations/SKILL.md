---
name: prevent-abbreviations
description: Names identifiers, files, and folders with full words instead of abbreviations, in any programming language or file format. Use it when you name or rename a variable, function, type, parameter, configuration key, CSS class, file, or folder. Use it also when you review names, or when a user asks to find or remove abbreviations. It gives the short forms that are always allowed, allowed only in a defined scope, or never allowed, and a checker for files or a diff.
---

# Prevent abbreviations

People read a name many more times than anyone writes it. Use the full word, unless readers know the short form as the usual term (`id`, `url`, `html`).

## When you choose a name

1. Write the full word. Use the tiers in [abbreviations.md](references/abbreviations.md):
   - **Tier 1** is always allowed.
   - **Tier 2** is allowed only in the scope that the table names. Examples are `i` as a loop counter, `req` and `res` as HTTP handler parameters, and `err` in a `catch` block. In a different scope, use the full word.
   - **Tier 3** is never allowed. When the table says "name the contents" or "the purpose", the full word is not sufficient. Write `pendingOrders`, not `array`, and `onUploadComplete`, not `callback`.
2. For a short form that is not in the tables, use the full word. You can keep an acronym that a newcomer to the field knows, or a term in the project glossary. This rule also applies to single letters other than `i`, `j`, `x`, `y`, and `z`.
3. Keep a name that another system owns. If the project wants its own name, map it at the boundary. Examples:
   - A language keyword or built-in.
   - A member of an external API, or a protocol field.
   - A column in a schema that you do not control.
   - An environment variable that another system defines.
4. Rename a private name in the code that you change. A rename of a public name is a breaking change. Public names include exported symbols, CLI flags, configuration keys, database columns, and routes. For a public name, report it and propose a migration.

## Check the result

Run the checker from the project root. To check only the lines that you changed:

```sh
git diff -U0 HEAD | python3 -I <skill-folder>/scripts/check-abbreviations.py --diff -
```

To check a branch, use `git diff -U0 main...HEAD`. To check files or folders, give the paths instead of `--diff`. A folder scan uses `git ls-files` when Git is available, and skips prose, lock, and binary files.

| Finding             | Meaning                                                                                           |
| ------------------- | ------------------------------------------------------------------------------------------------- |
| Error · `spell-out` | A Tier 3 word is in a name. The suggestion follows the arrow.                                     |
| Review · `scoped`   | With `--strict` only. A Tier 2 word is in a name. Make sure that the scope agrees with the table. |

Exit 0 means no errors. Exit 1 means one or more errors. Exit 2 means a usage or input error. `--no-names` stops the check of file and folder names. If Python is not available, compare the names with the tables manually.

The checker reads text, not syntax. Thus it works for each language. It has these limits:

- It removes comments that start with `//`, `#`, `--`, or `;`, and the comment blocks `/* */` and `<!-- -->`. It also removes strings that contain spaces, because these strings are prose.
- It checks a string that is one identifier, such as a dictionary key or a CSS class.
- It skips a bare keyword such as `def`, `var`, `len`, or `str`, because the language owns it. It flags the same word inside a compound name such as `nameStr`.
- It finds only the words in the tables, and it cannot see the scope of a Tier 2 word. Thus read the new names in the diff. Look for abbreviations that are not in the tables, and for Tier 2 words outside their scope.

## Exceptions

When a finding is a name that another system owns, keep the name and report it to the user with the reason. If the project accepts the word, give it to the checker with `--allow`. Give one `--allow` for each word:

```sh
git diff -U0 HEAD | python3 -I <skill-folder>/scripts/check-abbreviations.py --diff - --allow k8s --allow sep
```

`--allow` moves the word to Tier 1 for that run. The user can record the full command, with its exceptions, in the `AGENTS.md` file of the project. Use `--allow` only for a name that another system owns, or for a term in the project glossary.

## Sources

- The `prevent-abbreviations` rule and its replacement list in [eslint-plugin-unicorn](https://github.com/sindresorhus/eslint-plugin-unicorn/blob/main/docs/rules/prevent-abbreviations.md). The tiers use the list of v80.0.0. The link follows the main branch, thus later versions can be different.
- The tier of each entry is an editorial decision of this skill. Some entries in the tables are additions to the unicorn list.
