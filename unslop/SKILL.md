---
name: unslop
description: Review or edit human-facing prose when the writer asks to remove filler, formulaic language, or an artificial tone. Use for requests such as “unslop this release note” or “make this announcement sound more natural.”
---

# Unslop

## Editing workflow

1. Identify the reader, tone, and task. A newcomer following instructions may need context an expert checking a fact can skip.
2. Compare the revision with the source using the requirements below.
3. For a review, quote the passage, explain the difficulty, and suggest an edit. For a rewrite, return the revised prose. Keep effective wording. Identify what the reader could miss, misunderstand, or struggle to connect to the preceding point. Avoid guessing who wrote the passage.

## Requirements

- **Preserve claims.** Keep facts, conditions, negation, and commitments. “May reduce retries” must retain that uncertainty. Only add an actor, cause, date, or number the source establishes. For attributed claims, name the source if the draft identifies it. Flag unclear attributions for the author.
- **Preserve verbatim material.** Keep quotations, commands, identifiers, product labels, and link destinations intact unless the user asks to edit them.
- **Apply house punctuation.** Berlin Bytes excludes em dashes (U+2014) from editable house copy. Preserve them in verbatim material. An explicit user request or audience style guide takes precedence.

## Editorial judgment

- **Make the action easy to find.** Bring actor and action together. Keep conditions visible and headings informative.
- **Say what happens.** Replace “SQL close at hand” with “`.toSQL()` returns the query string” if the documentation supports it. Use familiar words. Keep the same term when a synonym could suggest a different thing. Explain necessary terms such as “vector index” on first use when readers need it.
- **Cut filler and keep the writer's voice.** Reread without the opening, closing, or trailing phrase. What fact, instruction, or tone would the reader lose? Keep a sincere thank-you or a connection a newcomer would otherwise miss.
- **Use formatting where it helps.** House style favors sentence case, straight quotation marks, and restrained emphasis. Keep a useful label or meaningful emoji.

## Optional checker

From the skill folder, run `python3 -I scripts/check-unslop.py draft.md`. To compare a rewrite, run `python3 -I scripts/check-unslop.py --original draft.md revision.md`. Use `-` for standard input. Without Python, review manually.

| Finding                   | Meaning                                                                                                                    |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Error · `em-dash`         | U+2014 in editable prose.                                                                                                  |
| Error · `verbatim`        | With an original, a recognized quotation, code span, fenced block, block quote, or link destination is missing or changed. |
| Review · `repeated-word`  | Adjacent identical words. “Had had” can be correct.                                                                        |
| Review · `repeated-label` | A leading bold label repeats the opening words of the prose.                                                               |

The checker skips frontmatter and recognized literals during prose checks. Compare facts, unmarked names, and intent manually. Exit 0 permits review notes, 1 indicates mechanical errors, and 2 indicates a usage or input error.

## Evaluating the skill

Berlin Bytes reader outcomes remain untested. Ask a colleague to paraphrase the message and say what they would do next.

To measure the skill's contribution, randomly assign readers the original, an ordinary edit, or an Unslop edit of each passage. Use the same model and brief for both edits and hide the method. Score task completion or comprehension against the author's answer key. Check meaning against the source and record tone preferences separately.

## Sources

- Free summary of the four reader goals in ISO 24495-1:2023. Readers get relevant information they can find, understand, and use. [International Plain Language Federation, Part 1 overview](https://www.iplfederation.org/advancing-standards)
- Guidance on adapting technical detail to the reader’s task and experience. [Software Engineering at Google, “Documentation”](https://abseil.io/resources/swe-book/html/ch10.html)
- Guidance on qualifying claims and communicating uncertainty. [UK Government Analysis Function](https://analysisfunction.civilservice.gov.uk/policy-store/communicating-quality-uncertainty-and-change/)
- A usability study in which technical readers completed tasks faster after changes to both wording and organization. [Nielsen Norman Group, Sun Microsystems study](https://www.nngroup.com/articles/applying-writing-guidelines-web-pages/)
- Guidance on using familiar language and explaining necessary specialist terms. [GOV.UK, “Use clear language”](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-language/)
- Editorial guidance on consistent terminology and concise, friendly wording. [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/word-choice/use-simple-words-concise-sentences)
- Passage-level research linking subjective judgments of “slop” to coherence and relevance. [Shaib et al., “Measuring AI Slop in Text”](https://arxiv.org/abs/2509.19163)
- Evidence of vocabulary shifts across biomedical abstracts. Its findings apply at the corpus level. [Kobak et al., LLM-assisted writing study](https://arxiv.org/html/2406.07016v3)
- A method for testing comprehension by asking readers to explain a message and their next action. [Digital.gov, paraphrase testing](https://digital.gov/guides/plain-language/test/paraphrase-testing)
