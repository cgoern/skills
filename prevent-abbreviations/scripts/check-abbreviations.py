#!/usr/bin/env python3
"""Find abbreviated names in source files, folders, or the added lines of a diff.

The word lists come from references/abbreviations.md. The checker reads text,
not syntax, so it works for any language or format: it removes common comment
forms and prose strings, splits each identifier into words, and compares each
word with the tiers. Findings are candidates. Read each one in context.
Exit 0 when there are no errors, 1 for errors, and 2 for usage or input errors.
"""

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

TIERS_FILE = Path(__file__).resolve().parent.parent / "references" / "abbreviations.md"

# Keywords and built-ins of widely used languages and formats that have the
# spelling of a Tier 3 entry (Python def/len/str, JavaScript var, Go func,
# Rust impl/mod/ptr, Kotlin val, SQL DESC, CSS calc()/attr(), HTML rel).
# As a bare token, the word belongs to the language, so it is checked only
# inside a compound identifier such as `nameStr` or `max_len`.
RESERVED = frozenset(
    "attr calc def desc doc func impl len mod ptr rel ret str val var vars".split()
)

# Not walked in a directory scan: prose, data dumps, lock files, and media.
SKIP_SUFFIXES = frozenset(
    ".md .markdown .mdx .rst .txt .adoc .asciidoc .org .tex .log .csv .tsv .lock"
    " .sum .map .svg .png .jpg .jpeg .gif .ico .webp .pdf .zip .gz .woff .woff2"
    " .ttf .eot .mp3 .mp4 .wasm .bin .exe .dll .so .dylib .class .jar .pyc".split()
)
SKIP_NAMES = frozenset(
    "package-lock.json pnpm-lock.yaml yarn.lock go.sum Cargo.lock poetry.lock"
    " composer.lock Gemfile.lock LICENSE NOTICE".split()
)
SKIP_DIRS = frozenset(
    ".git .hg .svn node_modules vendor third_party dist build target out"
    " .venv venv __pycache__ .tox .next .nuxt coverage .gradle .idea".split()
)
MAX_BYTES = 1_000_000

# Removed before identifiers are read. The leftmost match wins, so a `//` or
# `#` inside a string stays in the string. Comments become blank space.
# A string keeps its content only when it is one identifier, such as a
# dictionary key or a CSS class; a string with spaces is prose.
REGIONS = re.compile(
    r"(?P<comment>/\*.*?(?:\*/|\Z)|<!--.*?(?:-->|\Z)"
    r"|(?:(?<=\s)|^)(?://|--(?=\s|$)|#(?=[\s#!]|$))[^\n]*"
    r"|^[ \t]*;[^\n]*)"
    r'|"""(?P<triple_double>.*?)(?:"""|\Z)'
    r"|'''(?P<triple_single>.*?)(?:'''|\Z)"
    r'|"(?P<double>(?:\\.|[^"\\\n])*)"'
    r"|'(?P<single>(?:\\.|[^'\\\n])*)'"
    r"|`(?P<backtick>(?:\\.|[^`\\\n])*)`",
    re.MULTILINE | re.DOTALL,
)
IDENTIFIER = re.compile(r"(?<![\w$])[A-Za-z_$][\w$]*(?:-[A-Za-z][\w$]*)*")
WHOLE_IDENTIFIER = re.compile(r"[A-Za-z_$][\w$]*(?:-[A-Za-z][\w$]*)*")
WORD = re.compile(
    r"[A-Z]+[0-9]*(?=[A-Z][a-z])|[A-Z]?[a-z]+[0-9]*[a-z]*|[A-Z]+[0-9]*|[0-9]+"
)
HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass(frozen=True)
class Finding:
    level: str
    rule: str
    path: str
    line: int  # 0 for a file or folder name
    name: str
    word: str
    advice: str

    def __str__(self):
        location = f"{self.path}:{self.line}" if self.line else self.path
        return (
            f"{location}  {self.level} [{self.rule}] {self.name!r}: "
            f"{self.word!r} -> {self.advice}"
        )


def words_of(text):
    return [
        word.lower()
        for part in re.split(r"[^A-Za-z0-9]+", text)
        for word in WORD.findall(part)
    ]


class Rules:
    """The tiers from the reference file, plus the words given with --allow."""

    def __init__(self):
        self.allowed = set()  # Tier 1 and --allow words
        self.scoped = {}  # Tier 2: word -> scope
        self.denied = {}  # Tier 3: word -> advice
        self.phrases = []  # (word tuple, tier, advice), longest first

    def add(self, tier, short_form, advice):
        words = tuple(words_of(short_form))
        if len(words) > 1:
            self.phrases.append((words, tier, advice))
        elif tier == "allow":
            self.allowed.add(words[0])
        elif tier == "scope":
            self.scoped[words[0]] = advice
        else:
            self.denied[words[0]] = advice

    def load_tiers(self, path):
        tier = None
        for line in path.read_text(encoding="utf-8").splitlines():
            heading = re.match(r"##\s+Tier\s+([123])\b", line)
            if heading:
                tier = {"1": "allow", "2": "scope", "3": "deny"}[heading.group(1)]
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if tier is None or not line.lstrip().startswith("|") or len(cells) < 2:
                continue
            short_forms = re.findall(r"`([^`]+)`", cells[0])
            advice = cells[-1].replace(
                "`", ""
            )  # the last column: "Write" or "Allowed where"
            for short_form in short_forms:
                self.add(tier, short_form, advice)
        if not (self.allowed and self.scoped and self.denied):
            raise ValueError(f"{path}: no tier tables found")

    def allow(self, word):
        """Add a word to Tier 1, in place of any tier it had."""
        words = tuple(words_of(word))
        if not words:
            raise ValueError(f"--allow {word!r}: no word to allow")
        if len(words) > 1:
            self.phrases = [phrase for phrase in self.phrases if phrase[0] != words]
            self.phrases.append((words, "allow", ""))
        else:
            self.allowed.add(words[0])
            self.scoped.pop(words[0], None)
            self.denied.pop(words[0], None)

    def finish(self):
        self.phrases.sort(key=lambda phrase: -len(phrase[0]))


class Checker:
    def __init__(self, rules, strict):
        self.rules = rules
        self.strict = strict
        self.findings = []
        self.seen = set()

    def check_name(self, path, line, name, bare_reserved_ok=True):
        words = words_of(name)
        done = [False] * len(words)
        hits = []
        for phrase, tier, advice in self.rules.phrases:
            size = len(phrase)
            for start in range(len(words) - size + 1):
                if tuple(words[start : start + size]) == phrase and not any(
                    done[start : start + size]
                ):
                    done[start : start + size] = [True] * size
                    if tier != "allow":
                        hits.append((tier, "".join(phrase), advice))
        for index, word in enumerate(words):
            if done[index]:
                continue
            for key in dict.fromkeys((word, word.rstrip("0123456789"))):
                if key in self.rules.allowed:
                    break
                if key in self.rules.denied:
                    if not (bare_reserved_ok and len(words) == 1 and key in RESERVED):
                        hits.append(("deny", key, self.rules.denied[key]))
                    break
                if key in self.rules.scoped:
                    hits.append(("scope", key, self.rules.scoped[key]))
                    break
        for tier, word, advice in hits:
            if tier == "scope" and not self.strict:
                continue
            key = (path, line, name, word)
            if key in self.seen:
                continue
            self.seen.add(key)
            level, rule = (
                ("error", "spell-out") if tier == "deny" else ("review", "scoped")
            )
            if tier == "scope":
                advice = f"allowed only here: {advice}"
            self.findings.append(Finding(level, rule, path, line, name, word, advice))

    def check_text(self, path, text, line_numbers=None):
        """Check identifiers in text. line_numbers maps text line index to file line."""
        code = REGIONS.sub(blank_region, text)
        for index, line in enumerate(code.split("\n")):
            number = line_numbers[index] if line_numbers else index + 1
            for match in IDENTIFIER.finditer(line):
                self.check_name(path, number, match.group())

    def check_path(self, relative, prefix=""):
        parts = Path(relative).parts
        for depth, part in enumerate(parts):
            stem = part if depth < len(parts) - 1 else part.split(".")[0] or part
            name = os.path.normpath(os.path.join(prefix, *parts[: depth + 1]))
            # A file or folder name is the project's choice, never a keyword.
            self.check_name(name, 0, stem.lstrip("."), bare_reserved_ok=False)


def blank_region(match):
    kind = match.lastgroup
    value = match.group()
    blank = re.sub(r"[^\n]", " ", value)
    if kind in {"double", "single", "backtick"}:
        content = match.group(kind)
        if len(content) > 1 and WHOLE_IDENTIFIER.fullmatch(content):
            return " " + content + " " * (len(value) - len(content) - 1)
    return blank


def skipped(relative):
    path = Path(relative)
    return (
        any(part in SKIP_DIRS for part in path.parts[:-1])
        or path.name in SKIP_NAMES
        or path.suffix.lower() in SKIP_SUFFIXES
        or path.name.endswith((".min.js", ".min.css"))
    )


def read_code(path):
    """Return the text of a file, or None when it is binary, too large, or not UTF-8."""
    try:
        if path.stat().st_size > MAX_BYTES:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def list_files(root):
    try:
        output = subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "ls-files",
                "-z",
                "--cached",
                "--others",
                "--exclude-standard",
            ],
            capture_output=True,
            check=True,
        ).stdout
        names = [name for name in output.decode("utf-8", "replace").split("\0") if name]
    except (OSError, subprocess.CalledProcessError):
        names = []
        for directory, folders, files in os.walk(root):
            folders[:] = [folder for folder in folders if folder not in SKIP_DIRS]
            for file in files:
                names.append(os.path.relpath(os.path.join(directory, file), root))
    return sorted(name for name in names if not skipped(name))


def check_paths(checker, targets, check_names):
    for target in targets:
        root = Path(target)
        if root.is_dir():
            for relative in list_files(root):
                text = read_code(root / relative)
                if text is None:
                    continue
                display = os.path.normpath(os.path.join(target, relative))
                checker.check_text(display, text)
                if check_names:
                    checker.check_path(relative, target)
        else:
            text = sys.stdin.read() if target == "-" else read_code(root)
            if text is None:
                raise OSError(f"{target}: not a readable UTF-8 text file")
            checker.check_text(target, text)
            if check_names and target != "-":
                checker.check_path(root.name)


def parse_diff(text):
    """Yield (path, is_new_file, [(line_number, text), ...]) for each file in a unified diff."""
    path, new_file, added = None, False, []
    old_left = new_left = 0
    line_number = 0
    for raw in text.split("\n"):
        if old_left > 0 or new_left > 0:
            if raw.startswith("+"):
                if path:
                    added.append((line_number, raw[1:]))
                line_number += 1
                new_left -= 1
            elif raw.startswith("-"):
                old_left -= 1
            elif raw.startswith("\\"):
                pass
            else:
                line_number += 1
                old_left -= 1
                new_left -= 1
            continue
        if raw.startswith("--- "):
            if path is not None:
                yield path, new_file, added
            path, added = None, []
            new_file = raw[4:].split("\t")[0] == "/dev/null"
        elif raw.startswith("+++ "):
            name = raw[4:].split("\t")[0]
            path = None if name == "/dev/null" else re.sub(r"^[a-z]/", "", name)
        elif hunk := HUNK.match(raw):
            old_left = 1 if hunk.group(1) is None else int(hunk.group(1))
            new_left = 1 if hunk.group(3) is None else int(hunk.group(3))
            line_number = int(hunk.group(2))
    if path is not None:
        yield path, new_file, added


def check_diff(checker, source, check_names):
    text = (
        sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    )
    for path, new_file, added in parse_diff(text):
        if skipped(path):
            continue
        if added:
            numbers = [number for number, _ in added]
            checker.check_text(path, "\n".join(line for _, line in added), numbers)
        if new_file and check_names:
            checker.check_path(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "paths", nargs="*", help="files or folders to scan, or - for stdin"
    )
    parser.add_argument(
        "--diff",
        metavar="FILE",
        help="check only the added lines of a unified diff (- for stdin)",
    )
    parser.add_argument(
        "--strict", action="store_true", help="also report Tier 2 words as review notes"
    )
    parser.add_argument(
        "--no-names", action="store_true", help="do not check file and folder names"
    )
    parser.add_argument(
        "--allow",
        metavar="WORD",
        action="append",
        default=[],
        help="treat WORD as Tier 1, for a name that another system owns (repeatable)",
    )
    args = parser.parse_args()
    if bool(args.diff) == bool(args.paths):
        parser.error("give either --diff FILE or one or more paths")
    if args.diff == "-" and "-" in args.paths:
        parser.error("only one input can use stdin")

    rules = Rules()
    try:
        rules.load_tiers(TIERS_FILE)
        for word in args.allow:
            rules.allow(word)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    rules.finish()

    checker = Checker(rules, args.strict)
    try:
        if args.diff:
            check_diff(checker, args.diff, not args.no_names)
        else:
            check_paths(checker, args.paths, not args.no_names)
    except (OSError, UnicodeError) as error:
        parser.exit(2, f"{error}\n")

    for finding in checker.findings:
        print(finding)
    errors = sum(finding.level == "error" for finding in checker.findings)
    print(f"{errors} error(s), {len(checker.findings) - errors} review note(s)")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
