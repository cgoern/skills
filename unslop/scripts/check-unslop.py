#!/usr/bin/env python3
"""Check house punctuation, protected source material, and two structural editing cues."""

import argparse
import re
import sys
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

# Consume these before looking for editorial patterns. Capture literal content
# separately from its Markdown delimiters so changing a fence length is harmless.
DESTINATION = r"(?:\\.|[^()\s\\]|\([^()\s]*\))+"
REGIONS = re.compile(
    r"(?P<meta>\A---[ \t]*\n.*?^(?:---|\.\.\.)[ \t]*$)"
    r"|^[ ]{0,3}(?P<fence>`{3,}|~{3,})[^\n]*\n(?P<block_code>.*?)"
    r"(?:^[ ]{0,3}(?P=fence)(?:(?<=`)`*|(?<=~)~*)[ \t]*$|\Z)"
    r"|(?P<blockquote>^(?:[ ]{0,3}>[^\n]*(?:\n|\Z))+)"
    r"|(?<!`)(?P<ticks>`+)(?!`)(?P<inline_code>.*?)(?<!`)(?P=ticks)(?!`)"
    r'|"(?P<straight>[^"]*?)"|“(?P<curly>[^”]*?)”'
    r"|(?<!\w)'(?P<single>[^'\n]*(?:'(?=\w)[^'\n]*)*)'(?!\w)"
    r"|‘(?P<curly_single>[^’\n]*(?:’(?=\w)[^’\n]*)*)’"
    r"|^[ ]{0,3}\[[^\]\n]+\]:[ \t]*(?:<(?P<ref_angle>[^>\n]+)>|(?P<ref_dest>"
    + DESTINATION
    + r"))"
    r"|\]\(\s*(?:<(?P<angle_dest>[^>\n]*)>|(?P<destination>" + DESTINATION + r"))"
    r"(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'))?\s*\)"
    r"|(?P<url>https?://[^\s<>]+)",
    re.MULTILINE | re.DOTALL,
)
WORD = r"[^\W\d_]+(?:['’][^\W\d_]+)*"
REPEAT = re.compile(
    rf"(?<!\w)(?P<word>{WORD})(?:[ \t]+|[ \t]*\n[ \t]*)(?P=word)(?!\w)", re.I
)
LABEL = re.compile(
    r"^[ \t]*(?:[-*+]\s+|\d+[.)]\s+)?\*\*(?P<label>[\w-]+(?:[ \t]+[\w-]+)*)"
    r"[:.]?\*\*[:.]?[ \t]+(?P=label)(?![\w-])",
    re.I | re.M,
)


@dataclass(frozen=True)
class Finding:
    level: str
    rule: str
    file: str
    line: int
    message: str


def read_source(path):
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


class Document:
    def __init__(self, path):
        self.path = path
        text = read_source(path)
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]
        self.literals = []
        self.prose = REGIONS.sub(self.protect, text)

    def line(self, offset):
        return bisect_right(self.starts, offset)

    def protect(self, match):
        value = match.group()
        kind = match.lastgroup
        if kind != "meta":
            literal = match.group(kind)
            if kind in {"straight", "curly", "single", "curly_single"}:
                kind = "quotation"
            elif kind in {"angle_dest", "destination", "ref_dest", "ref_angle", "url"}:
                if kind == "url":
                    # Sentence punctuation is outside a bare URL.
                    literal = literal.rstrip(".,;:!?")
                kind = "destination"
            elif kind == "blockquote":
                literal = re.sub(r"^[ ]{0,3}> ?", "", literal, flags=re.M).rstrip("\n")
            self.literals.append((kind, literal, self.line(match.start())))
        # Keep newlines and offsets, and prevent matches across protected text.
        return re.sub(r"[^\n]", "\0", value)


def inspect(document, original=None):
    findings = []
    for match in re.finditer("—", document.prose):
        findings.append(
            Finding(
                "error",
                "em-dash",
                document.path,
                document.line(match.start()),
                "Em dash in house copy. Recast the sentence or change the punctuation.",
            )
        )
    for pattern, rule, advice in (
        (REPEAT, "repeated-word", "Read the repetition in context."),
        (LABEL, "repeated-label", "Does the label help the reader scan?"),
    ):
        for match in pattern.finditer(document.prose):
            excerpt = " ".join(match.group().split())
            findings.append(
                Finding(
                    "review",
                    rule,
                    document.path,
                    document.line(match.start()),
                    f"{excerpt!r}. {advice}",
                )
            )
    findings.sort(key=lambda finding: finding.line)
    if original:
        remaining = Counter((kind, text) for kind, text, _ in document.literals)
        for kind, text, line in original.literals:
            key = (kind, text)
            if remaining[key]:
                remaining[key] -= 1
            else:
                findings.append(
                    Finding(
                        "error",
                        "verbatim",
                        original.path,
                        line,
                        f"Original {kind} missing from revision: {text[:64]!r}",
                    )
                )
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--original", metavar="FILE", help="compare protected material with this source"
    )
    parser.add_argument("file", help="UTF-8 Markdown or plain text, or - for stdin")
    args = parser.parse_args()
    if args.original == args.file == "-":
        parser.error("only one input can use stdin")
    try:
        document = Document(args.file)
        original = Document(args.original) if args.original else None
    except (OSError, UnicodeError) as error:
        parser.exit(2, f"{error}\n")
    findings = inspect(document, original)
    for item in findings:
        print(f"{item.file}:{item.line}  {item.level} [{item.rule}] {item.message}")
    errors = sum(item.level == "error" for item in findings)
    print(f"{errors} error(s), {len(findings) - errors} review note(s)")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
