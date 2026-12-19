#!/usr/bin/env python3
"""Validate, merge, verify, and render the findings of an intent review.

The formats are in references/findings.md. The script uses the standard
library only.

Exit 0 means no errors. Exit 1 means validation errors. Exit 2 means a usage
or input error.
"""

import argparse
import json
import re
import sys
from pathlib import Path

LEVELS = ["goal", "specification", "structure", "code"]
SEVERITIES = ["critical", "high", "medium", "low"]
CONFIDENCES = ["high", "medium", "low"]
FIX_LOCATIONS = ["goal", "specification", "structure", "code", "owner-decision"]
VERDICTS = ["confirmed", "refuted", "uncertain"]
KINDS = [
    "goal-contradiction",
    "goal-gap",
    "missing-decision",
    "weak-decision",
    "specification-conflict",
    "ambiguity",
    "untestable-requirement",
    "scope-creep",
    "nonconformance",
    "undocumented-behavior",
    "unforeseen-case",
    "unverified-requirement",
    "quality-attribute-risk",
    "boundary-violation",
    "misplaced-responsibility",
    "unnecessary-complexity",
    "change-amplification",
]
ROLES = [
    "goal-coverage",
    "decision-soundness",
    "specification-consistency",
    "quality-attributes",
    "structure",
    "conformance",
    "unforeseen-behavior",
    "verification-coverage",
]

FINDING_FIELDS = {
    "title",
    "level",
    "kind",
    "severity",
    "confidence",
    "claim",
    "goal_effect",
    "evidence",
    "specification_items",
    "recommendation",
}
MERGED_FIELDS = FINDING_FIELDS | {"id", "found_by", "combined_from", "verifications"}
VERIFICATION_FIELDS = {
    "finding_id",
    "verdict",
    "level",
    "severity",
    "fix_at",
    "reason",
    "evidence",
    "question_for_owner",
}
TITLE_MAXIMUM = 100
LINE_TOLERANCE = 5


class InputError(Exception):
    """A file that the script cannot read or parse."""


def load_json(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except OSError as error:
        raise InputError(f"{path}: cannot read: {error.strerror}") from error
    except json.JSONDecodeError as error:
        raise InputError(f"{path}: not valid JSON: {error}") from error


def write_json(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def is_text(value):
    return isinstance(value, str) and value.strip() != ""


def check_text(errors, where, document, key):
    if not is_text(document.get(key)):
        errors.append(f"{where}: '{key}' must be a text that is not empty")


def check_choice(errors, where, document, key, choices):
    value = document.get(key)
    if value not in choices:
        errors.append(
            f"{where}: '{key}' is {value!r}, permitted values are {', '.join(choices)}"
        )


def check_evidence(errors, where, evidence, may_be_empty):
    if not isinstance(evidence, list):
        errors.append(f"{where}: 'evidence' must be a list")
        return
    if not evidence and not may_be_empty:
        errors.append(f"{where}: 'evidence' needs at least one item")
    for index, item in enumerate(evidence):
        item_where = f"{where}: evidence {index + 1}"
        if not isinstance(item, dict):
            errors.append(f"{item_where}: must be an object")
            continue
        check_text(errors, item_where, item, "location")
        check_text(errors, item_where, item, "observation")
        unknown = set(item) - {"location", "observation"}
        if unknown:
            errors.append(f"{item_where}: unknown fields {', '.join(sorted(unknown))}")


def check_finding(errors, where, finding, merged=False):
    if not isinstance(finding, dict):
        errors.append(f"{where}: must be an object")
        return
    unknown = set(finding) - (MERGED_FIELDS if merged else FINDING_FIELDS)
    if unknown:
        errors.append(f"{where}: unknown fields {', '.join(sorted(unknown))}")
    check_text(errors, where, finding, "title")
    if is_text(finding.get("title")) and len(finding["title"]) > TITLE_MAXIMUM:
        errors.append(f"{where}: 'title' has more than {TITLE_MAXIMUM} characters")
    check_choice(errors, where, finding, "level", LEVELS)
    check_choice(errors, where, finding, "kind", KINDS)
    check_choice(errors, where, finding, "severity", SEVERITIES)
    check_choice(errors, where, finding, "confidence", CONFIDENCES)
    check_text(errors, where, finding, "claim")
    check_text(errors, where, finding, "goal_effect")
    check_evidence(errors, where, finding.get("evidence"), may_be_empty=False)
    items = finding.get("specification_items", [])
    if not isinstance(items, list) or not all(is_text(item) for item in items):
        errors.append(f"{where}: 'specification_items' must be a list of texts")
    recommendation = finding.get("recommendation")
    if not isinstance(recommendation, dict):
        errors.append(
            f"{where}: 'recommendation' must be an object with 'fix_at' and 'action'"
        )
    else:
        check_choice(
            errors, f"{where}: recommendation", recommendation, "fix_at", FIX_LOCATIONS
        )
        check_text(errors, f"{where}: recommendation", recommendation, "action")


def check_coverage(errors, where, coverage):
    if not isinstance(coverage, dict):
        errors.append(f"{where}: 'coverage' must be an object")
        return
    examined = coverage.get("examined")
    if not isinstance(examined, list) or not all(is_text(item) for item in examined):
        errors.append(f"{where}: 'coverage.examined' must be a list of texts")
    not_examined = coverage.get("not_examined", [])
    if not isinstance(not_examined, list):
        errors.append(f"{where}: 'coverage.not_examined' must be a list")
    else:
        for index, item in enumerate(not_examined):
            item_where = f"{where}: coverage.not_examined {index + 1}"
            if not isinstance(item, dict):
                errors.append(
                    f"{item_where}: must be an object with 'item' and 'reason'"
                )
                continue
            check_text(errors, item_where, item, "item")
            check_text(errors, item_where, item, "reason")
    notes = coverage.get("notes", [])
    if not isinstance(notes, list) or not all(is_text(note) for note in notes):
        errors.append(f"{where}: 'coverage.notes' must be a list of texts")
    unknown = set(coverage) - {"examined", "not_examined", "notes"}
    if unknown:
        errors.append(f"{where}: unknown coverage fields {', '.join(sorted(unknown))}")


def check_review(path, document):
    errors = []
    where = str(path)
    if not isinstance(document, dict):
        return [f"{where}: the review file must be an object"]
    check_choice(errors, where, document, "role", ROLES)
    check_text(errors, where, document, "part")
    check_coverage(errors, where, document.get("coverage"))
    findings = document.get("findings")
    if not isinstance(findings, list):
        errors.append(f"{where}: 'findings' must be a list")
    else:
        for index, finding in enumerate(findings):
            check_finding(errors, f"{where}: finding {index + 1}", finding)
    unknown = set(document) - {"role", "part", "coverage", "findings"}
    if unknown:
        errors.append(f"{where}: unknown fields {', '.join(sorted(unknown))}")
    return errors


def check_verification(where, entry):
    errors = []
    if not isinstance(entry, dict):
        return [f"{where}: must be an object"]
    unknown = set(entry) - VERIFICATION_FIELDS
    if unknown:
        errors.append(f"{where}: unknown fields {', '.join(sorted(unknown))}")
    check_text(errors, where, entry, "finding_id")
    check_choice(errors, where, entry, "verdict", VERDICTS)
    check_choice(errors, where, entry, "level", LEVELS)
    check_choice(errors, where, entry, "severity", SEVERITIES)
    check_choice(errors, where, entry, "fix_at", FIX_LOCATIONS)
    check_text(errors, where, entry, "reason")
    check_evidence(
        errors,
        where,
        entry.get("evidence"),
        may_be_empty=entry.get("verdict") == "uncertain",
    )
    if entry.get("verdict") == "uncertain" and not is_text(
        entry.get("question_for_owner")
    ):
        errors.append(f"{where}: the verdict 'uncertain' needs a 'question_for_owner'")
    return errors


def check_verification_file(path, document):
    if not isinstance(document, dict) or not isinstance(
        document.get("verifications"), list
    ):
        return [
            f"{path}: the verification file must be an object with a list 'verifications'"
        ]
    errors = []
    for index, entry in enumerate(document["verifications"]):
        errors.extend(check_verification(f"{path}: verification {index + 1}", entry))
    return errors


def check_findings_file(path, document):
    if not isinstance(document, dict) or not isinstance(document.get("findings"), list):
        return [f"{path}: the findings file must be an object with a list 'findings'"]
    errors = []
    for index, finding in enumerate(document["findings"]):
        check_finding(errors, f"{path}: finding {index + 1}", finding, merged=True)
    return errors


def check_any(path, document):
    if isinstance(document, dict) and "verifications" in document:
        return check_verification_file(path, document)
    if isinstance(document, dict) and "reviews" in document:
        return check_findings_file(path, document)
    return check_review(path, document)


def json_files(folder):
    folder = Path(folder)
    if not folder.is_dir():
        raise InputError(f"{folder}: not a folder")
    return sorted(folder.glob("*.json"))


def sort_key(finding):
    result = effective(finding)
    return (
        LEVELS.index(result["level"]),
        SEVERITIES.index(result["severity"]),
        finding["title"],
    )


def parse_location(location):
    """Divide a location into its path, its line range, and its section."""
    match = re.fullmatch(r"(.+?)(?::(\d+)(?:-(\d+))?)?(?:#(.+))?", location.strip())
    if not match or location.startswith("command:"):
        return None
    path, first, last, section = match.groups()
    first = int(first) if first else None
    last = int(last) if last else first
    return path, first, last, section


def locations_overlap(first, second):
    if first is None or second is None or first[0] != second[0]:
        return False
    if first[3] or second[3]:
        return first[3] == second[3]
    if first[1] is None or second[1] is None:
        return first[1] is None and second[1] is None
    return (
        first[1] - LINE_TOLERANCE <= second[2]
        and second[1] - LINE_TOLERANCE <= first[2]
    )


def duplicate_groups(findings):
    """Group the findings that share an evidence location."""
    parents = list(range(len(findings)))

    def root(index):
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    parsed = [
        [parse_location(item["location"]) for item in finding["evidence"]]
        for finding in findings
    ]
    for first in range(len(findings)):
        for second in range(first + 1, len(findings)):
            if any(
                locations_overlap(first_location, second_location)
                for first_location in parsed[first]
                for second_location in parsed[second]
            ):
                parents[root(second)] = root(first)
    groups = {}
    for index in range(len(findings)):
        groups.setdefault(root(index), []).append(findings[index]["id"])
    return [group for group in groups.values() if len(group) > 1]


def effective(finding):
    """Return the verdict, level, severity, and fix location that the report uses."""
    verifications = finding.get("verifications") or []
    result = {
        "verdict": "not verified",
        "level": finding["level"],
        "severity": finding["severity"],
        "fix_at": finding["recommendation"]["fix_at"],
        "disagreement": False,
    }
    if not verifications:
        return result
    verdicts = {entry["verdict"] for entry in verifications}
    if len(verdicts) > 1:
        result["verdict"] = "uncertain"
        result["disagreement"] = True
        return result
    first = verifications[0]
    result["verdict"] = first["verdict"]
    result["level"] = first["level"]
    result["fix_at"] = first["fix_at"]
    result["severity"] = min(
        (entry["severity"] for entry in verifications), key=SEVERITIES.index
    )
    return result


def find_finding(document, identifier):
    for finding in document["findings"]:
        if finding["id"] == identifier:
            return finding
    raise InputError(f"no finding with the identifier {identifier}")


def command_validate(arguments):
    errors = []
    for path in arguments.files:
        errors.extend(check_any(path, load_json(path)))
    for error in errors:
        print(error)
    if not errors:
        print(f"{len(arguments.files)} files, no errors")
    return 1 if errors else 0


def command_merge(arguments):
    reviews = []
    errors = []
    files = json_files(arguments.folder)
    if not files:
        raise InputError(f"{arguments.folder}: contains no JSON files")
    for path in files:
        document = load_json(path)
        errors.extend(check_review(path, document))
        reviews.append((path, document))
    if errors:
        for error in errors:
            print(error)
        print("Did not write the findings file. Correct the errors first.")
        return 1
    findings = []
    for path, document in reviews:
        for finding in document["findings"]:
            merged = dict(finding)
            merged.setdefault("specification_items", [])
            merged["found_by"] = [
                {"role": document["role"], "part": document["part"], "file": path.name}
            ]
            merged["combined_from"] = []
            merged["verifications"] = []
            findings.append(merged)
    findings.sort(key=sort_key)
    for number, finding in enumerate(findings, start=1):
        finding["id"] = f"F-{number:03d}"
    result = {
        "reviews": [
            {
                "role": document["role"],
                "part": document["part"],
                "file": path.name,
                "coverage": document["coverage"],
            }
            for path, document in reviews
        ],
        "findings": [{"id": finding.pop("id"), **finding} for finding in findings],
    }
    write_json(arguments.output, result)
    print(
        f"Wrote {len(findings)} findings from {len(reviews)} review files to {arguments.output}"
    )
    groups = duplicate_groups(result["findings"])
    if groups:
        print(
            "Groups that share an evidence location. Read each group, and combine the findings with the same root cause:"
        )
        titles = {finding["id"]: finding["title"] for finding in result["findings"]}
        for group in groups:
            print(
                "  "
                + " | ".join(
                    f"{identifier} {titles[identifier]}" for identifier in group
                )
            )
    return 0


def command_combine(arguments):
    document = load_json(arguments.file)
    keep = find_finding(document, arguments.keep)
    others = [find_finding(document, identifier) for identifier in arguments.others]
    if arguments.keep in arguments.others:
        raise InputError("a finding cannot be combined with itself")
    for finding in [keep, *others]:
        if finding.get("verifications"):
            raise InputError(
                f"{finding['id']} has a verification. Combine findings before the verification."
            )
    for other in others:
        for item in other["evidence"]:
            if item not in keep["evidence"]:
                keep["evidence"].append(item)
        for item in other.get("specification_items", []):
            if item not in keep["specification_items"]:
                keep["specification_items"].append(item)
        for source in other["found_by"]:
            if source not in keep["found_by"]:
                keep["found_by"].append(source)
        keep["combined_from"].append(
            {
                "id": other["id"],
                "title": other["title"],
                "level": other["level"],
                "severity": other["severity"],
                "claim": other["claim"],
            }
        )
        keep["combined_from"].extend(other["combined_from"])
    removed = set(arguments.others)
    document["findings"] = [
        finding for finding in document["findings"] if finding["id"] not in removed
    ]
    write_json(arguments.file, document)
    print(f"Combined {', '.join(arguments.others)} into {arguments.keep}")
    return 0


def command_verifier_input(arguments):
    document = load_json(arguments.file)
    shown = [
        "id",
        "title",
        "level",
        "kind",
        "claim",
        "goal_effect",
        "evidence",
        "specification_items",
        "recommendation",
    ]
    entries = []
    for identifier in arguments.identifiers:
        finding = find_finding(document, identifier)
        entries.append({key: finding[key] for key in shown if key in finding})
    print(json.dumps({"findings_to_verify": entries}, indent=2, ensure_ascii=False))
    return 0


def command_attach(arguments):
    document = load_json(arguments.file)
    files = json_files(arguments.folder)
    errors = []
    loaded = []
    for path in files:
        verification_document = load_json(path)
        errors.extend(check_verification_file(path, verification_document))
        loaded.append((path, verification_document))
    identifiers = {finding["id"] for finding in document["findings"]}
    for path, verification_document in loaded:
        for entry in verification_document.get("verifications", []):
            if isinstance(entry, dict) and entry.get("finding_id") not in identifiers:
                errors.append(
                    f"{path}: no finding with the identifier {entry.get('finding_id')}"
                )
    if errors:
        for error in errors:
            print(error)
        print("Did not change the findings file. Correct the errors first.")
        return 1
    for finding in document["findings"]:
        finding["verifications"] = []
    for path, verification_document in loaded:
        for entry in verification_document["verifications"]:
            finding = find_finding(document, entry["finding_id"])
            finding["verifications"].append({**entry, "file": path.name})
    document["findings"].sort(key=sort_key)
    write_json(arguments.file, document)
    missing = [
        finding["id"]
        for finding in document["findings"]
        if not finding["verifications"]
    ]
    disagreements = [
        finding["id"]
        for finding in document["findings"]
        if effective(finding)["disagreement"]
    ]
    print(f"Attached the verifications of {len(files)} files to {arguments.file}")
    if missing:
        print(f"No verification: {', '.join(missing)}")
    if disagreements:
        print(
            f"Verifiers do not agree, the verdict is uncertain: {', '.join(disagreements)}"
        )
    return 0


def markdown_text(text):
    return " ".join(str(text).split())


def render_evidence(lines, evidence):
    for item in evidence:
        lines.append(f"- `{item['location']}`: {markdown_text(item['observation'])}")


def render_finding(lines, finding):
    result = effective(finding)
    lines.append(
        f"#### {finding['id']} · {result['severity']} · {markdown_text(finding['title'])}"
    )
    lines.append("")
    sources = ", ".join(
        f"{source['role']} ({source['part']})" for source in finding["found_by"]
    )
    lines.append(
        f"- Kind: {finding['kind']} · Confidence: {finding['confidence']} · Found by: {sources}"
    )
    verification = f"- Verification: {result['verdict']}"
    changes = []
    if result["verdict"] != "not verified" and not result["disagreement"]:
        if result["severity"] != finding["severity"]:
            changes.append(
                f"severity changed from {finding['severity']} to {result['severity']}"
            )
        if result["level"] != finding["level"]:
            changes.append(
                f"level changed from {finding['level']} to {result['level']}"
            )
        if result["fix_at"] != finding["recommendation"]["fix_at"]:
            changes.append(
                f"fix location changed from {finding['recommendation']['fix_at']} to {result['fix_at']}"
            )
    if changes:
        verification += " (" + "; ".join(changes) + ")"
    lines.append(verification)
    if finding["combined_from"]:
        lines.append(
            "- Combined with: "
            + ", ".join(entry["id"] for entry in finding["combined_from"])
        )
    lines.append("")
    lines.append(f"**Claim.** {markdown_text(finding['claim'])}")
    lines.append("")
    lines.append(f"**Effect on the goal.** {markdown_text(finding['goal_effect'])}")
    lines.append("")
    lines.append("**Evidence.**")
    lines.append("")
    render_evidence(lines, finding["evidence"])
    lines.append("")
    lines.append(
        f"**Fix at {result['fix_at']}.** {markdown_text(finding['recommendation']['action'])}"
    )
    lines.append("")
    for entry in finding.get("verifications", []):
        lines.append(
            f"**Verifier ({entry['verdict']}).** {markdown_text(entry['reason'])}"
        )
        lines.append("")
        if entry["evidence"]:
            render_evidence(lines, entry["evidence"])
            lines.append("")


def render(document):
    findings = sorted(document["findings"], key=sort_key)
    states = {finding["id"]: effective(finding) for finding in findings}
    lines = ["## Findings", ""]
    columns = ["confirmed", "not verified", "uncertain", "refuted"]
    lines.append(
        "| Level | " + " | ".join(column.capitalize() for column in columns) + " |"
    )
    lines.append("| --- | " + " | ".join("---" for _ in columns) + " |")
    for level in LEVELS:
        counts = []
        for column in columns:
            selected = [
                finding
                for finding in findings
                if states[finding["id"]]["level"] == level
                and states[finding["id"]]["verdict"] == column
            ]
            by_severity = [
                f"{sum(1 for finding in selected if states[finding['id']]['severity'] == severity)} {severity}"
                for severity in SEVERITIES
                if any(
                    states[finding["id"]]["severity"] == severity
                    for finding in selected
                )
            ]
            counts.append(
                f"{len(selected)}"
                + (f" ({', '.join(by_severity)})" if by_severity else "")
            )
        lines.append(f"| {level.capitalize()} | " + " | ".join(counts) + " |")
    lines.append("")
    for level in LEVELS:
        selected = [
            finding
            for finding in findings
            if states[finding["id"]]["level"] == level
            and states[finding["id"]]["verdict"] in ("confirmed", "not verified")
        ]
        if not selected:
            continue
        lines.append(f"### {level.capitalize()}")
        lines.append("")
        for finding in selected:
            render_finding(lines, finding)
    owner = [
        finding
        for finding in findings
        if states[finding["id"]]["verdict"] == "uncertain"
    ]
    decisions = [
        finding
        for finding in findings
        if states[finding["id"]]["verdict"] == "confirmed"
        and states[finding["id"]]["fix_at"] == "owner-decision"
    ]
    if owner or decisions:
        lines.append("## Questions for the owner")
        lines.append("")
        for finding in decisions:
            lines.append(
                f"- **{finding['id']}** {markdown_text(finding['title'])}: "
                f"{markdown_text(finding['recommendation']['action'])}"
            )
        for finding in owner:
            questions = [
                entry.get("question_for_owner", "")
                for entry in finding["verifications"]
            ]
            question = " ".join(
                markdown_text(text) for text in questions if is_text(text)
            )
            if states[finding["id"]]["disagreement"]:
                question = ("The verifiers do not agree. " + question).strip()
            lines.append(
                f"- **{finding['id']}** {markdown_text(finding['title'])}: {question}"
            )
        lines.append("")
        for finding in owner:
            render_finding(lines, finding)
    refuted = [
        finding
        for finding in findings
        if states[finding["id"]]["verdict"] == "refuted"
    ]
    if refuted:
        lines.append("## Refuted findings")
        lines.append("")
        lines.append("| Finding | Title | Reason |")
        lines.append("| --- | --- | --- |")
        for finding in refuted:
            reason = " ".join(
                markdown_text(entry["reason"]) for entry in finding["verifications"]
            )
            title = markdown_text(finding["title"])
            lines.append(
                f"| {finding['id']} | {title.replace('|', '/')} | {reason.replace('|', '/')} |"
            )
        lines.append("")
    lines.append("## Coverage")
    lines.append("")
    for review in document.get("reviews", []):
        coverage = review["coverage"]
        lines.append(f"### {review['role']}: {markdown_text(review['part'])}")
        lines.append("")
        lines.append(
            "Examined: "
            + (
                "; ".join(markdown_text(item) for item in coverage["examined"])
                or "nothing"
            )
        )
        lines.append("")
        if coverage.get("not_examined"):
            lines.append("Not examined:")
            lines.append("")
            for item in coverage["not_examined"]:
                lines.append(
                    f"- {markdown_text(item['item'])}: {markdown_text(item['reason'])}"
                )
            lines.append("")
        if coverage.get("notes"):
            lines.append("Notes:")
            lines.append("")
            for note in coverage["notes"]:
                lines.append(f"- {markdown_text(note)}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def command_render(arguments):
    document = load_json(arguments.file)
    errors = check_findings_file(arguments.file, document)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    sys.stdout.write(render(document))
    return 0


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser(
        "validate", help="check review files, verification files, or a findings file"
    )
    validate.add_argument("files", nargs="+")
    validate.set_defaults(function=command_validate)

    merge = commands.add_parser(
        "merge", help="merge the review files of a folder into one findings file"
    )
    merge.add_argument("folder")
    merge.add_argument("--output", required=True)
    merge.set_defaults(function=command_merge)

    combine = commands.add_parser(
        "combine", help="combine findings with the same root cause into one finding"
    )
    combine.add_argument("file")
    combine.add_argument("keep")
    combine.add_argument("others", nargs="+")
    combine.set_defaults(function=command_combine)

    verifier_input = commands.add_parser(
        "verifier-input",
        help="print the findings for a verifier, without severity, confidence, and reviewers",
    )
    verifier_input.add_argument("file")
    verifier_input.add_argument("identifiers", nargs="+")
    verifier_input.set_defaults(function=command_verifier_input)

    attach = commands.add_parser(
        "attach", help="add the verification files of a folder to the findings file"
    )
    attach.add_argument("file")
    attach.add_argument("folder")
    attach.set_defaults(function=command_attach)

    render_command = commands.add_parser(
        "render", help="write the Markdown body of the report to standard output"
    )
    render_command.add_argument("file")
    render_command.set_defaults(function=command_render)

    arguments = parser.parse_args()
    try:
        return arguments.function(arguments)
    except InputError as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
