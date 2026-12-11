#!/usr/bin/env python3
"""Check selected ASD-STE100 Issue 9 patterns in Markdown or plain text.

Findings are candidates for review. The vocabulary list and unit recognition
are partial. Use the dictionary and human judgment to verify meaning and terms.
Exit 0 for no findings, 1 for findings, and 2 for input or usage errors.
"""

import argparse
import pathlib
import re
import sys
from collections import Counter

PROCEDURAL_LIMIT = 20
DESCRIPTIVE_LIMIT = 25
PARAGRAPH_LIMIT = 6

CODE = "QQCODEQQ"  # stands for one inline-code span or one URL
EXEMPTED = "QQEXQQ"  # stands for an exempt technical noun

# Rule 1.1 frequent errors and software replacements, from references/word-choice.md.
NOT_APPROVED = {
    "ability": "CAN (v)",
    "able": "CAN (v)",
    "achieve": "GET",
    "additional": "MORE",
    "allow": "LET",
    "allows": "LETS",
    "appropriate": "APPLICABLE",
    "ascertain": "MAKE SURE",
    "assist": "HELP",
    "avoid": "PREVENT",
    "cease": "STOP",
    "commence": "START",
    "conduct": "DO",
    "desired": "NECESSARY",
    "employ": "USE",
    "ensure": "MAKE SURE THAT",
    "execute": "DO",
    "executes": "DOES",
    "facilitate": "HELP",
    "generally": "USUALLY",
    "generate": "GIVE",
    "generates": "GIVES",
    "however": "BUT",
    "implement": "DO",
    "indicate": "SHOW",
    "indicates": "SHOWS",
    "insert": "PUT",
    "limitation": "LIMIT",
    "maintain": "KEEP",
    "modify": "CHANGE",
    "obtain": "GET",
    "perform": "DO",
    "performs": "DOES",
    "permit": "LET",
    "portion": "PART",
    "proper": "CORRECT",
    "properly": "CORRECTLY",
    "provide": "GIVE",
    "provides": "GIVES",
    "render": "MAKE",
    "retrieve": "GET",
    "several": "SOME",
    "shall": "MUST",
    "since": "BECAUSE",
    "terminate": "STOP",
    "therefore": "THUS",
    "throughout": "DURING",
    "toward": "TO",
    "utilize": "USE",
    "various": "DIFFERENT",
    "verify": "MAKE SURE THAT",
    "via": "THROUGH",
    "within": "IN",
    "leverage": "USE",
    "robust": "(recast)",
    "powerful": "(recast)",
    "seamless": "(recast)",
    "simply": "(recast)",
}
PHRASAL = {
    "carry out": "do",
    "turn on": "start",
    "turn off": "stop",
    "set up": "prepare",
    "shut down": "stop",
    "bring up": "show",
    "fill out": "complete",
    "put off": "delay",
    "back up": "make a backup",
}
LATIN = {
    "e.g.": "for example",
    "i.e.": "that is",
    "etc.": "and so on",
    "cf.": "refer to",
    "et al.": "and others",
}
BRITISH = {
    "initialise": "initialize",
    "colour": "color",
    "behaviour": "behavior",
    "cancelled": "canceled",
    "organise": "organize",
    "analyse": "analyze",
    "centre": "center",
    "licence": "license",
    "catalogue": "catalog",
    "façade": "facade",
    "acknowledgements": "acknowledgments",
}
# Grammar and domain technical nouns, exempt from the word-choice test (rule 1.5, category 19).
EXEMPT = [
    "simple present tense",
    "simple past tense",
    "simple future tense",
    "past participle",
    "infinitive form",
    "imperative form",
    "technical noun",
    "technical verb",
    "multi-word noun",
    "active voice",
    "passive voice",
    "auxiliary verb",
    "part of speech",
    "proper noun",
    "operating system",
    "machine learning",
    "large language model",
    "prompt engineering",
]

# These modals have multiple senses. The alternatives depend on the author's intent.
MODALS = {
    "should": "conditional: IF; requirement: MUST; advice: preserve the recommendation",
    "may": "distinguish permission from possibility",
    "might": "preserve uncertainty",
    "would": "preserve the condition or intended degree of certainty",
}

LIST_MARKER = re.compile(r"^(?:\d+[.)]|[-+*])\s+")
PROTECTED = re.compile(
    r"(?P<ticks>`+).*?(?P=ticks)"
    r'|"[^"]*"|“[^”]*”|(?<!\w)\x27[^\x27]+\x27(?!\w)|‘[^’]*’'
    r"|<https?://[^>]+>|https?://[^\s)]+",
    re.DOTALL,
)
# Common measurement symbols and names. A project can supply additional units.
UNITS = (
    "mm",
    "cm",
    "km",
    "m",
    "in",
    "ft",
    "µm",
    "μm",
    "nm",
    "g",
    "kg",
    "mg",
    "lb",
    "oz",
    "L",
    "mL",
    "V",
    "mV",
    "A",
    "mA",
    "W",
    "kW",
    "Hz",
    "kHz",
    "MHz",
    "GHz",
    "Pa",
    "kPa",
    "MPa",
    "bar",
    "psi",
    "°C",
    "°F",
    "K",
    "%",
    "ms",
    "s",
    "min",
    "h",
    "seconds",
    "minutes",
    "hours",
    "bytes",
    "MB",
    "GB",
    "inches",
    "feet",
    "meters",
    "millimeters",
    "degrees",
)


def blocks(text):
    """Join soft wraps. Each list item, paragraph, or table cell has its own budget."""
    pending = []
    start = 1
    kind = "descriptive"
    fence = None
    lines = text.splitlines()
    first = 0
    if lines and lines[0].strip() == "---":
        for end in range(1, len(lines)):
            if lines[end].strip() in {"---", "..."}:
                first = end + 1
                break
    for i, raw in enumerate(lines[first:], first + 1):
        line = raw.strip()
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{" + str(len(fence)) + ",}", line):
                fence = None
            continue
        opening = re.match(r"^(`{3,}|~{3,})", line)
        item = LIST_MARKER.match(line)
        table = line.startswith("|")
        skip = not line or line.startswith(("#", ">")) or bool(opening)
        if skip or item or table:
            if pending:
                yield start, " ".join(pending), kind
                pending = []
            kind = "descriptive"
        if opening:
            fence = opening.group()
        if skip:
            continue
        if table:
            # Protect code and quoted labels that contain the table delimiter.
            cells = re.split(r"(?<!\\)\|", PROTECTED.sub(CODE, line.strip("|")))
            for cell in cells:
                if cell.strip() and not re.fullmatch(r"[\s:-]+", cell):
                    yield i, cell.strip(), "descriptive"
            continue
        if item:
            kind = "procedural"
            line = line[item.end() :]
        if not pending:
            start = i
        pending.append(line)
    if pending:
        yield start, " ".join(pending), kind


def mask_protected(text, terms):
    text = PROTECTED.sub(" " + CODE + " ", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    for term in sorted(terms, key=len, reverse=True):
        text = re.sub(r"(?<!\w)" + re.escape(term) + r"(?!\w)", CODE, text)
    return text


def sentence_groups(text):
    """Check balanced parentheses separately, including nested groups (rule 8.5)."""
    groups = []
    while True:
        inner = re.search(r"\(([^()]*)\)", text)
        if not inner:
            break
        groups.append(inner.group(1))
        text = text[: inner.start()] + " " + CODE + " " + text[inner.end() :]
    return [text, *groups]


def word_count(text, units):
    text = units.sub(CODE, text)
    return len(re.findall(r"\w+(?:[-./@]\w+)*", text))


def unit_pattern(extra_units):
    alternatives = "|".join(
        re.escape(u) for u in sorted((*UNITS, *extra_units), key=len, reverse=True)
    )
    return re.compile(r"(?<!\w)[+-]?\d+(?:[.,]\d+)*\s*(?:" + alternatives + r")(?!\w)")


def check(text, mode, terms, units):
    for line, block, kind in blocks(text):
        prose = mask_protected(block, terms)
        low = prose.lower()
        masked = low
        for phrase in EXEMPT:
            masked = masked.replace(phrase, EXEMPTED)
        if ";" in prose:
            yield line, "8.1", "semicolon"
        # GR-8 permits possessives. Only flag unambiguous contractions here.
        for match in re.finditer(
            r"\b(?:\w+['’](?:t|re|ve|ll|d|m)|(?:it|that|there|he|she|what|who)['’]s)\b",
            low,
        ):
            yield line, "4.2", f"contraction {match.group()!r}"
        for phrase, alternative in LATIN.items():
            if phrase in low:
                yield line, "GR-6", f"{phrase!r}: consider {alternative!r}"
        for phrase, alternative in PHRASAL.items():
            if re.search(r"\b" + phrase + r"\b", masked):
                yield (
                    line,
                    "9.3",
                    f"{phrase!r}: consider {alternative!r} if the meaning matches",
                )
        # Literal movement through an object is valid (Part 1, rule 9.3).
        if re.search(
            r"\bgo through (?:the |these |your )?(?:documents?|manuals?|notes|reports?)\b",
            masked,
        ):
            yield (
                line,
                "9.3",
                "If 'go through' means to read or examine the text, use that verb.",
            )
        for spelling, alternative in BRITISH.items():
            if re.search(r"\b" + spelling + r"\b", low):
                yield line, "1.14", f"{spelling!r}: {alternative!r}"
        for word in sorted(set(re.findall(r"[a-z]+", masked))):
            if word in MODALS:
                yield line, "1.1", f"Review {word!r} in context ({MODALS[word]})"
            elif word in NOT_APPROVED:
                yield (
                    line,
                    "1.1",
                    f"{word!r}: consider {NOT_APPROVED[word]} if the meaning matches",
                )
        for match in re.finditer(
            r"\b(?:is|are|was|were|be|been)\s+([a-z]+ing)\b", masked
        ):
            yield line, "3.5", f"review verb form {match.group(1)!r}"

        procedural = (kind if mode == "auto" else mode) == "procedural"
        limit = PROCEDURAL_LIMIT if procedural else DESCRIPTIVE_LIMIT
        for index, group in enumerate(sentence_groups(prose)):
            for abbreviation in LATIN:
                group = re.sub(
                    re.escape(abbreviation), CODE, group, flags=re.IGNORECASE
                )
            sentences = [s for s in re.split(r"(?<=[.!?])\s+", group.strip()) if s]
            if (
                index == 0
                and kind == "descriptive"
                and len(sentences) > PARAGRAPH_LIMIT
            ):
                yield (
                    line,
                    "6.6",
                    f"{len(sentences)} sentences in paragraph (limit {PARAGRAPH_LIMIT})",
                )
            for sentence in sentences:
                count = word_count(sentence, units)
                if count > limit:
                    yield (
                        line,
                        "5.1" if procedural else "6.3",
                        f"{count} words (limit {limit}): {sentence[:88]}",
                    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for name in ("procedural", "descriptive"):
        modes.add_argument("--" + name, action="store_const", const=name, dest="mode")
    parser.set_defaults(mode="auto")
    parser.add_argument(
        "--term",
        action="append",
        default=[],
        help="proper name or exact label counted as one word (repeatable)",
    )
    parser.add_argument(
        "--unit",
        action="append",
        default=[],
        help="additional unit of measurement (repeatable)",
    )
    parser.add_argument("--quiet", action="store_true", help="print counts only")
    parser.add_argument("files", nargs="+", help="UTF-8 paths, or - for stdin")
    args = parser.parse_args()
    units = unit_pattern(args.unit)
    total = 0
    for path in args.files:
        try:
            text = (
                sys.stdin.read()
                if path == "-"
                else pathlib.Path(path).read_text(encoding="utf-8")
            )
        except (OSError, UnicodeError) as error:
            parser.exit(2, f"{error}\n")
        findings = list(check(text, args.mode, args.term, units))
        print(f"{path}: {len(findings)} finding(s)")
        if findings:
            print(
                "  by rule:",
                dict(Counter(rule for _, rule, _ in findings).most_common()),
            )
        if not args.quiet:
            for line, rule, message in findings:
                print(f"{path}:{line}  [{rule}] {message}")
        total += len(findings)
    print(f"TOTAL: {total}")
    return int(bool(total))


if __name__ == "__main__":
    sys.exit(main())
