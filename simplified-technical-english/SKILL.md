---
name: simplified-technical-english
description: Review or rewrite technical text using ASD-STE100 Simplified Technical English (STE) when the user requests controlled English or the project requires it. Applies to instructions, procedures, descriptions, and software documentation.
---

# Simplified Technical English

Use Issue 9 to write instructions and descriptions.

## Review or rewrite

1. Identify what the reader must do or know. Preserve facts, conditions, uncertainty, permissions, recommendations, and requirements. Keep identifiers, commands, labels, and quoted output exact. Use the source text or schema for values, units, defaults, and limits.
2. In a procedure, use commands. Write one action per sentence unless actions occur together. Put a prerequisite before its action. Use at most 20 words per sentence. In a safety instruction, give the command or condition and then the risk.
3. In a description, use at most 25 words per sentence and six sentences per paragraph. Keep one topic per paragraph. Use active voice when the actor is known. Classify each passage by its purpose, including prose inside lists and tables.
4. Choose dictionary words with the correct meaning and part of speech. Use the same term for the same item. Use an applicable technical noun or verb when needed. For a new term, consult the project's glossary if available. Return proposed terms to the writer unless asked to update that glossary.
5. Check the result against the original. For conditional “should,” “if” can preserve the condition. For advice, retain the recommendation. Use “must” only for an actual requirement. If a replacement changes the meaning, recast the sentence.

For a **review**, return findings and suggested corrections. Leave the original intact. For a **rewrite**, give the revised text first. Identify deliberate deviations when applicable. When asked for a comparison, give the rule, original, revision, and reason.

## Check the result

With Python 3 available, run `python3 -I scripts/check-ste.py --procedural FILE` from this skill folder for instructions. Use `--descriptive` for descriptions. Both options accept `-` for standard input. For mixed text, check each passage in its mode when the distinction affects the result. The default estimates the mode from Markdown list structure. Use `--term "Berlin Bytes"` to count a known proper name as one word.

Check meaning, dictionary usage, proper names, and technical terms by reading the text. In a host without Python, perform the review manually. State whether you ran the mechanical check. Full conformance requires review against the standard.

## When to open a reference

Use the workflow above for routine edits. Open the relevant section when a decision needs more detail.

- **Rule or exception.** Open [writing rules](references/writing-rules.md) when you need to explain an edit by rule number, choose the form of a safety instruction, or resolve a word-count exception.
- **Meaning or terminology.** Look up the source word in [word choice](references/word-choice.md) when it has several senses, a checker suggestion might change the meaning, or you need to decide whether to keep a technical term.
- **Software-specific decision.** Open [software adaptation](references/software-adaptation.md) when the artifact affects the edit. For example, an error message gives information and its remedy gives instructions. Look up the artifact type for examples of what to rewrite and what to preserve.

## Source

The primary reference is [ASD-STE100, Issue 9, 15 January 2025](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf). Cite Part 1 by rule or general recommendation number and Part 2 by headword and part of speech. Identify project-specific guidance as a local adaptation.
