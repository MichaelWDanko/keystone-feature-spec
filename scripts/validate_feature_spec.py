#!/usr/bin/env python3
"""Validate a Keystone collection or check it for migration without changing files."""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator


TODO_PREFIX = "TODO."
NAME_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9-]*(?:\.[A-Za-z][A-Za-z0-9-]*)*")
RESERVED = ("Requirements", "Related specifications", "Exceptions")
HEADING = re.compile(r"^(#{1,6})(?:[ \t]+(.*))?$")
LIST_ITEM = re.compile(r"^\s*(?:[-+*]|\d+[.)])(?:[ \t]|$)")
FENCE = re.compile(r"^ *(`{3,}|~{3,})(.*)$")
KEYWORD = re.compile(r"\b_*(?:MUST|SHOULD|MAY|REQUIRED)_*\b")
# Mask non-prose spans only for keyword detection. Reports keep the original text.
NON_PROSE = re.compile(
    r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)"
    r"|<(?:https?://|mailto:)[^>]*>"
    r"|<!--.*?-->|<code\b[^>]*>.*?</code>"
    r"""|</?[a-z](?:[^<>"']|"[^"]*"|'[^']*')*>""",
    re.IGNORECASE,
)
REFERENCE = re.compile(
    r"^(?:`(?P<name>[^`]+)`|\[(?P<label>[^\[\]]+)\]\((?:\./)?(?P<file>[^/#?\s()]+)\.md(?:#[^\s()]+)?\))"
    r"(?P<note>(?:[ \t.,:;!?()–—-].*)?)$"
)
FIELD = re.compile(r"^(Source|Exception|Rationale):\s*(.*)$")


@dataclass(frozen=True)
class Diagnostic:
    path: Path
    line: int
    message: str

    def __str__(self) -> str:
        location = f"{self.path}:{self.line}" if self.line else str(self.path)
        return f"{location}: {self.message}"


@dataclass
class Requirement:
    line: int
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

    @property
    def source(self) -> str:
        return self.fields["Source"][1].strip("`")


@dataclass
class Document:
    name: str
    path: Path
    is_todo: bool
    heading_line: int = 1
    requirements: list[Requirement] = field(default_factory=list)
    related: list[Reference] = field(default_factory=list)
    exceptions: list[ExceptionEntry] = field(default_factory=list)
    errors: list[Diagnostic] = field(default_factory=list)

    @property
    def key(self) -> str:
        return self.path.stem

    @property
    def state(self) -> str:
        return "TODO" if self.is_todo else "active"

    def location(self, line: int) -> str:
        return f"{self.path.name}:{line}"

    def error(self, line: int, message: str) -> None:
        self.errors.append(Diagnostic(self.path, line, message))


def valid_feature_name(name: str) -> bool:
    return not name.startswith(TODO_PREFIX) and NAME_PATTERN.fullmatch(name) is not None


def ancestors(name: str) -> list[str]:
    segments = name.split(".")
    return [".".join(segments[:index]) for index in range(1, len(segments))]


def has_keyword(text: str) -> bool:
    """Only count visible words. Inline destinations may have nested parentheses."""
    text = NON_PROSE.sub(" ", text)
    start = 0
    while True:
        opening = text.find("](", start)
        if opening == -1:
            return KEYWORD.search(text, start) is not None
        if KEYWORD.search(text, start, opening):
            return True
        depth = 1
        start = opening + 2
        while depth and start < len(text):
            char = text[start]
            if char == "\\":
                start += 1
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            start += 1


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
    section_line = 0
    first = True
    ended_by = ""
    for number, line in blocks(doc, lines):
        if re.match(r"^\s*##(?:Requirements|Related specifications|Exceptions)\b", line, re.I):
            doc.error(number, "put a space between the heading marker and its title")
        heading = HEADING.match(line.lstrip())
        if heading:
            level = len(heading[1])
            title = (heading[2] or "").strip()
            plain = re.sub(r"\s+#+$", "", title).strip()
            if line.startswith((" ", "\t")) or line[level:level + 1] == "\t" or plain != title:
                doc.error(number, f"use a left-aligned heading without closing marks: {'#' * level} {plain}")
                title = plain
            if first:
                first = False
                doc.heading_line = number
                if level != 1 or title != doc.name:
                    doc.error(number, f"first heading must be '# {doc.name}'")
            elif level == 1:
                doc.error(number, "use a single feature heading")
            if level == 2:
                if section == "Requirements":
                    ended_by = f"## {title} (line {number})"
                section_line = number
                normalized = " ".join(title.strip("*_`~").split()).casefold()
                for canonical in RESERVED:
                    if title != canonical and normalized == canonical.casefold():
                        doc.error(number, f"use the exact heading ## {canonical}")
                        title = canonical
                section = title
                if title in {"Status", "Verification"}:
                    doc.error(number, f"{title!r} is not a Feature Spec section. Track it separately")
                if title in RESERVED:
                    if title in headings:
                        doc.error(
                            number, f"duplicate ## {title}, first declared on line {headings[title]}. "
                            "Merge these sections",
                        )
                    else:
                        headings[title] = number
                        sections[title] = []
                continue

        if section != "Requirements" and LIST_ITEM.match(line) and has_keyword(line):
            origin = f"## {section} (line {section_line})" if section_line else "the introduction"
            if ended_by and origin != ended_by:
                origin += f". {ended_by} ended ## Requirements"
            doc.error(
                number,
                f"misplaced requirement under {origin}. "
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
            fix = "Add a requirement" if title == "Requirements" else "Add an entry or remove the heading"
            doc.error(headings[title], f"empty ## {title} section. {fix}")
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
            doc.requirements.append(Requirement(number, group, line[2:]))
    if items and not doc.requirements:
        doc.error(items[0][0], "## Requirements needs at least one requirement")


def read_references(doc: Document, items: list[tuple[int, str]]) -> None:
    for number, line in items:
        match = REFERENCE.fullmatch(line[2:]) if line.startswith("- ") else None
        if not match or (match["label"] and not match["label"].strip()):
            doc.error(
                number,
                "use one related specification per bullet, "
                "such as '- `Feature`' or '- [Label](Feature.md)'",
            )
            continue
        target = match["name"] or match["file"]
        note = match["note"]
        if not valid_feature_name(target.removeprefix(TODO_PREFIX)) or re.search(r"\[[^]]*\]\(|`", note):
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
                doc.error(
                    number, f"{entry.heading}: duplicate {current}, first declared on line {original}. "
                    "Keep one value",
                )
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


def collection_files(root: Path, errors: list[Diagnostic]) -> Iterator[Path]:
    """Inspect subdirectories for misplaced files. Never follow a symbolic link."""
    pending = [root]
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                path = Path(entry.path)
                if entry.is_symlink():
                    errors.append(Diagnostic(path, 0, "remove the symbolic link or use a local file"))
                elif entry.is_dir(follow_symlinks=False):
                    pending.append(path)
                elif entry.name.lower().endswith(".md"):
                    if directory != root:
                        errors.append(Diagnostic(path, 0, "nested specification. Move it to the collection root"))
                    elif not entry.is_file(follow_symlinks=False):
                        errors.append(Diagnostic(path, 0, "use a regular Markdown file"))
                    elif not entry.name.endswith(".md"):
                        errors.append(Diagnostic(path, 0, "use the lowercase .md extension"))
                    else:
                        yield path


def validate_collection(root: Path) -> tuple[dict[str, Document], list[Diagnostic]]:
    documents: dict[str, Document] = {}
    errors: list[Diagnostic] = []
    for path in sorted(collection_files(root, errors), key=lambda path: path.name):
        identifier = path.stem
        name = identifier.removeprefix(TODO_PREFIX)
        if not valid_feature_name(name):
            errors.append(Diagnostic(
                path, 0, f"invalid feature name {name!r}. Use one optional TODO. prefix "
                "and dot-separated segments starting with an ASCII letter, then letters, digits or hyphens",
            ))
            continue
        doc = Document(name, path, identifier.startswith(TODO_PREFIX))
        documents[identifier] = doc
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError as error:
            number = error.object[:error.start].count(b"\n") + 1
            doc.error(number, "save the document as UTF-8")
            continue
        sections = read_sections(doc, lines)
        read_requirements(doc, sections.get("Requirements", []))
        read_references(doc, sections.get("Related specifications", []))
        read_exceptions(doc, sections.get("Exceptions", []))

    if not documents and not errors:
        errors.append(Diagnostic(root, 0, "no specification Markdown files found. Add a feature file"))
    for doc in documents.values():
        for ref in doc.related:
            target = documents.get(ref.target)
            if target is None:
                doc.error(
                    ref.line, f"unknown related specification {ref.target!r}. "
                    "Check the filename, case and state",
                )
            elif not doc.is_todo and target.is_todo:
                doc.error(
                    ref.line, f"active specifications must not depend on TODO document {ref.target!r}. "
                    "Remove the link or use an active target",
                )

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
    errors.sort(key=lambda e: (e.path.as_posix(), e.line))
    return documents, errors


def counts(documents: list[Document]) -> str:
    totals = (
        (sum(len(doc.requirements) for doc in documents), "requirement", "requirements"),
        (sum(len(doc.exceptions) for doc in documents), "exception", "exceptions"),
        (sum(len(doc.related) for doc in documents), "related entry", "related entries"),
    )
    return ", ".join(f"{n} {one if n == 1 else many}" for n, one, many in totals)


def print_migration(root: Path, documents: dict[str, Document], errors: list[Diagnostic]) -> None:
    problems = {error.path for error in errors}
    files = {doc.path: doc for doc in documents.values()}
    for path in sorted(problems | files.keys(), key=lambda p: p.as_posix()):
        if path in problems:
            print(f"Needs correction: {path.relative_to(root)}")
        else:
            print(f"Accepted: {path.name} ({counts([files[path]])})")
    if errors:
        print("Resolve the diagnostics and check the collection again. No files were changed.")
    else:
        print("No structural changes needed. Confirm which rules apply now with the project owner.")


def load_for_command(root: Path, *, migration: bool = False) -> tuple[dict[str, Document], int]:
    """All reports require a complete, valid collection before resolving a target."""
    try:
        if root.is_symlink() or not root.is_dir():
            print(
                f"error: {root} is not a directory or is a symbolic link. Use the collection directory",
                file=sys.stderr,
            )
            return {}, 2
        documents, errors = validate_collection(root)
    except OSError as error:
        print(f"error: cannot read {error.filename or root}: {error.strerror or error}. "
              "Check the path and read permissions", file=sys.stderr)
        return {}, 2
    if migration:
        print_migration(root, documents, errors)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return {}, 1
    return documents, 0


def load_target(
    root: Path, feature: str, *, todo: bool
) -> tuple[dict[str, Document], Document | None, int]:
    """Look up exactly the requested state, even if the opposite state exists."""
    if not valid_feature_name(feature):
        print(f"error: invalid feature name {feature!r}. Omit the TODO. prefix and .md extension", file=sys.stderr)
        return {}, None, 2
    documents, status = load_for_command(root)
    if status:
        return {}, None, status
    target = documents.get(TODO_PREFIX + feature if todo else feature)
    if target is None:
        label = "TODO document" if todo else "active specification"
        print(f"error: no {label} found for {feature!r}", file=sys.stderr)
        parents = [name for name in ancestors(feature) if name in documents]
        if parents:
            print("Existing active parents:", file=sys.stderr)
            for name in parents:
                print(f"- {name}", file=sys.stderr)
        return {}, None, 2
    return documents, target, 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Path to a feature-spec directory")
    parser.add_argument(
        "--migration", action="store_true",
        help="list accepted files and corrections needed for the current format",
    )
    args = parser.parse_args()
    documents, status = load_for_command(args.root, migration=args.migration)
    if status:
        return status

    active_count = sum(not doc.is_todo for doc in documents.values())
    todo_count = len(documents) - active_count
    active_label = "active specification" if active_count == 1 else "active specifications"
    todo_label = "TODO document" if todo_count == 1 else "TODO documents"
    print(
        f"Validated {active_count} {active_label} and {todo_count} {todo_label} in {args.root} "
        f"({counts(list(documents.values()))})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
