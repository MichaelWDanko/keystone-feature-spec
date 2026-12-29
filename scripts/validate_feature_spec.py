#!/usr/bin/env python3
"""Read and validate the Markdown shared by both Keystone commands."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator


TODO_PREFIX = "TODO."
NAME_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9-]*(?:\.[A-Za-z][A-Za-z0-9-]*)*")
RESERVED = {"Requirements", "Related specifications", "Exceptions"}
HEADING = re.compile(r"^(#{1,6})(?:[ \t]+(.*))?$")
LIST_ITEM = re.compile(r"^\s*(?:[-+*]|\d+[.)])(?:[ \t]|$)")
FENCE = re.compile(r"^ *(`{3,}|~{3,})(.*)$")
KEYWORD = re.compile(r"\b(?:MUST|SHOULD|MAY|REQUIRED)\b")
# Mask non-prose spans only for keyword detection. Reports keep the original text.
NON_PROSE = re.compile(
    r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)"
    r"|\]\((?:[^()]|\([^()]*\))*\)"
    r"|<!--.*?-->|<code\b[^>]*>.*?</code>"
    r"""|</?[a-z](?:[^<>"']|"[^"]*"|'[^']*')*>""",
    re.IGNORECASE,
)
REFERENCE = re.compile(
    r"^(?:`(?P<name>[^`]+)`|\[[^\]]+\]\((?:\./)?(?P<file>[^/#?\s()]+)\.md(?:#[^\s()]+)?\))"
    r"(?P<note>(?:[ .,:;!?()-].*)?)$"
)
FIELD = re.compile(r"^(Source|Exception|Rationale):\s*(.*)$")


@dataclass
class Requirement:
    group: str
    text: str


@dataclass
class Reference:
    line: int
    target: str
    note: str


@dataclass
class ExceptionEntry:
    line: int
    heading: str
    fields: dict[str, tuple[int, str]] = field(default_factory=dict)


@dataclass
class Document:
    name: str
    path: Path
    is_todo: bool
    requirements: list[Requirement] = field(default_factory=list)
    related: list[Reference] = field(default_factory=list)
    exceptions: list[ExceptionEntry] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def error(self, line: int, message: str) -> None:
        self.errors.append(f"{self.path}:{line}: {message}")


def ancestors(name: str) -> list[str]:
    segments = name.split(".")
    return [".".join(segments[:index]) for index in range(1, len(segments))]


def has_keyword(text: str) -> bool:
    return KEYWORD.search(NON_PROSE.sub(" ", text)) is not None


def blocks(doc: Document, lines: list[str]) -> Iterator[tuple[int, str]]:
    """Skip fenced examples and join indented list continuations at their source."""
    fence = ""
    i = 0
    while i < len(lines):
        number, line = i + 1, lines[i].rstrip()
        i += 1
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if marker:
            fence, opening = marker[1], number
            continue
        if not line:
            continue

        if LIST_ITEM.match(line):
            parts = [line]
            while i < len(lines) and lines[i].startswith("  "):
                extra = lines[i].strip()
                if not extra or any(p.match(extra) for p in (LIST_ITEM, HEADING, FENCE)):
                    break
                parts.append(extra)
                i += 1
            line = " ".join(parts)
        yield number, line

    if fence:
        doc.error(opening, f"close the {fence} example fence")


def read_sections(doc: Document, lines: list[str]) -> dict[str, list[tuple[int, str]]]:
    sections: dict[str, list[tuple[int, str]]] = {}
    headings: dict[str, int] = {}
    section = ""
    first = True
    for number, line in blocks(doc, lines):
        heading = HEADING.match(line)
        if heading:
            level = len(heading[1])
            title = (heading[2] or "").strip()
            if first:
                first = False
                if level != 1 or title != doc.name:
                    doc.error(number, f"first heading must be '# {doc.name}'")
            elif level == 1:
                doc.error(number, "use a single feature heading")
            if level == 2:
                section = title
                if title in {"Status", "Verification"}:
                    doc.error(number, f"{title!r} is not a Feature Spec section")
                if title in RESERVED:
                    if title in headings:
                        doc.error(number, f"duplicate ## {title}, first declared on line {headings[title]}")
                    else:
                        headings[title] = number
                        sections[title] = []
                continue

        if section != "Requirements" and LIST_ITEM.match(line) and has_keyword(line):
            doc.error(
                number,
                f"misplaced requirement under {section or 'the introduction'!r}. "
                "Move it inside ## Requirements and use ### for groups",
            )
        if section in RESERVED:
            sections[section].append((number, line))

    if first:
        doc.error(1, f"first heading must be '# {doc.name}'")
    if "Requirements" not in sections:
        doc.error(1, "add one ## Requirements section with at least one requirement")
    for title, items in sections.items():
        if not items:
            doc.error(headings[title], f"empty ## {title} section")
    return sections


def read_requirements(doc: Document, items: list[tuple[int, str]]) -> None:
    group = ""
    for number, line in items:
        if line.startswith("### ") and line[4:].strip():
            group = line[4:].strip()
        elif not line.startswith("- "):
            doc.error(
                number,
                "use a top-level '- ' requirement, a ### group, "
                "or indent a continuation by at least two spaces",
            )
        elif not has_keyword(line):
            doc.error(
                number,
                "include an uppercase requirement keyword in visible prose "
                "(MUST, SHOULD, MAY or REQUIRED)",
            )
        else:
            doc.requirements.append(Requirement(group, line[2:]))
    if items and not doc.requirements:
        doc.error(items[0][0], "## Requirements needs at least one requirement")


def read_references(doc: Document, items: list[tuple[int, str]]) -> None:
    for number, line in items:
        match = REFERENCE.fullmatch(line[2:]) if line.startswith("- ") else None
        if not match:
            doc.error(
                number,
                "use one related specification per bullet, "
                "such as '- `Feature`' or '- [Label](Feature.md)'",
            )
            continue
        target = match["name"] or match["file"]
        note = match["note"]
        if not NAME_PATTERN.fullmatch(target) or re.search(r"\[[^]]+\]\(|`[^`]+`", note):
            doc.error(number, "name exactly one local related specification per bullet")
            continue
        doc.related.append(Reference(number, target, note))


def read_exceptions(doc: Document, items: list[tuple[int, str]]) -> None:
    entry = None
    current = ""
    for number, line in items:
        if HEADING.match(line):
            entry = None
            current = ""
            if not line.startswith("### ") or not line[4:].strip():
                doc.error(number, "give each exception a nonempty ### heading")
            else:
                entry = ExceptionEntry(number, line[4:].strip())
                doc.exceptions.append(entry)
            continue
        if entry is None:
            doc.error(number, "start each exception with its own ### heading")
            continue

        match = FIELD.fullmatch(line.strip())
        if match:
            current, value = match.groups()
            if current in entry.fields:
                original = entry.fields[current][0]
                doc.error(number, f"{entry.heading}: duplicate {current}, first declared on line {original}")
                current = ""
            else:
                entry.fields[current] = (number, value)
        elif current in {"Exception", "Rationale"} and not LIST_ITEM.match(line):
            start, text = entry.fields[current]
            entry.fields[current] = (start, f"{text} {line.strip()}".strip())
        else:
            doc.error(number, f"{entry.heading}: expected Source:, Exception: or Rationale:")

    for entry in doc.exceptions:
        for name in ("Source", "Exception", "Rationale"):
            number, text = entry.fields.get(name, (entry.line, ""))
            if not text:
                doc.error(number, f"{entry.heading}: provide a nonempty {name}: field")


def validate_collection(root: Path) -> tuple[dict[str, Document], list[str]]:
    documents: dict[str, Document] = {}
    errors: list[str] = []
    for path in sorted(root.glob("*.md")):
        identifier = path.stem
        name = identifier.removeprefix(TODO_PREFIX)
        if not NAME_PATTERN.fullmatch(name):
            errors.append(f"{path}: invalid feature name {name!r}")
            continue
        doc = Document(name, path, identifier.startswith(TODO_PREFIX))
        documents[identifier] = doc
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as error:
            doc.error(1, f"cannot read Markdown as UTF-8: {error}")
            continue
        sections = read_sections(doc, lines)
        read_requirements(doc, sections.get("Requirements", []))
        read_references(doc, sections.get("Related specifications", []))
        read_exceptions(doc, sections.get("Exceptions", []))

    if not documents:
        errors.append(f"{root}: no specification Markdown files found")
    for doc in documents.values():
        for ref in doc.related:
            target = documents.get(ref.target)
            if target is None:
                doc.error(ref.line, f"unknown related specification {ref.target!r}")
            elif not doc.is_todo and target.is_todo:
                doc.error(ref.line, f"active specifications must not depend on TODO document {ref.target!r}")

        parents = ancestors(doc.name)
        eligible = {key for key in parents if key in documents and not documents[key].is_todo}
        if doc.is_todo:
            eligible.update(TODO_PREFIX + key for key in parents if TODO_PREFIX + key in documents)
        sources = {f"`{key}`" for key in eligible}
        for entry in doc.exceptions:
            number, source = entry.fields.get("Source", (entry.line, ""))
            if source and source not in sources:
                doc.error(
                    number,
                    f"{entry.heading}: exception source {source!r} must be an "
                    "applicable existing namespace parent in backticks",
                )
        errors.extend(doc.errors)
    return documents, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Path to a feature-spec directory")
    root = parser.parse_args().root
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2

    documents, errors = validate_collection(root)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    active_count = sum(not document.is_todo for document in documents.values())
    todo_count = len(documents) - active_count
    todo_label = "TODO document" if todo_count == 1 else "TODO documents"
    print(
        f"Validated {active_count} active specifications and "
        f"{todo_count} {todo_label} in {root}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
