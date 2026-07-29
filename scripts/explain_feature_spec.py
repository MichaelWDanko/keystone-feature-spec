#!/usr/bin/env python3
"""Explain which Keystone documents apply to one active or TODO feature."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import validate_feature_spec as validator


def existing_keys(
    documents: dict[str, validator.Document], names: list[str], *, todo: bool = False
) -> list[str]:
    prefix = validator.TODO_PREFIX if todo else ""
    return [f"{prefix}{name}" for name in names if f"{prefix}{name}" in documents]


def section_items(document: validator.Document, title: str) -> list[str]:
    items: list[str] = []
    for _, line in validator.section_lines(document, title):
        if line.startswith("- "):
            items.append(line[2:])
        elif items and line.startswith("  "):
            items[-1] += " " + line.strip()
    return items


def related_keys(document: validator.Document) -> list[str]:
    keys: list[str] = []
    for _, line in validator.section_lines(document, "Related specifications"):
        match = validator.REFERENCE_PATTERN.fullmatch(line)
        if match:
            keys.append(match.group(1))
    return keys


def print_documents(
    heading: str,
    keys: list[str],
    documents: dict[str, validator.Document],
) -> None:
    if not keys:
        return
    print(f"\n{heading}")
    for key in keys:
        state = "TODO" if documents[key].is_todo else "active"
        print(f"- {key} ({state})")


def print_requirements(
    heading: str,
    keys: list[str],
    documents: dict[str, validator.Document],
) -> None:
    if not keys:
        return
    print(f"\n{heading}")
    for key in keys:
        requirements = section_items(documents[key], "Requirements")
        if not requirements:
            continue
        print(f"\n{key}")
        for requirement in requirements:
            print(f"- {requirement}")


def print_exceptions(
    keys: list[str],
    documents: dict[str, validator.Document],
) -> None:
    printed_heading = False
    for key in keys:
        lines = [
            line.strip()
            for _, line in validator.section_lines(documents[key], "Exceptions")
            if line.strip()
        ]
        if not lines:
            continue
        if not printed_heading:
            print("\nDeclared exceptions")
            printed_heading = True
        print(f"\n{key}")
        for line in lines:
            print(line.removeprefix("### "))


def explain(root: Path, feature: str, *, todo: bool) -> int:
    documents, errors = validator.load_documents(root)
    errors.extend(validator.validate_sections(documents))
    errors.extend(validator.validate_references(documents))
    errors.extend(validator.validate_exceptions(documents))
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    target_key = f"{validator.TODO_PREFIX if todo else ''}{feature}"
    if target_key not in documents:
        state = "TODO document" if todo else "active specification"
        print(f"error: no {state} found for {feature!r}", file=sys.stderr)
        return 2

    target = documents[target_key]
    parent_names = validator.ancestors(feature)
    active_parents = existing_keys(documents, parent_names)

    if todo:
        matching_active = [feature] if feature in documents else []
        todo_parents = existing_keys(documents, parent_names, todo=True)
        read_order = active_parents + matching_active + todo_parents + [target_key]
        active_context = active_parents + matching_active
        todo_context = todo_parents + [target_key]
    else:
        read_order = active_parents + [target_key]
        active_context = read_order
        todo_context = []

    related = related_keys(target)

    print(f"Feature: {feature}")
    print(f"State: {'TODO' if todo else 'active'}")
    print_documents("Read order", read_order, documents)
    print_documents("Related specifications", related, documents)
    print_requirements("Effective active requirements", active_context, documents)
    print_requirements("Intended TODO requirements", todo_context, documents)
    print_exceptions(read_order, documents)

    print(
        "\nBoundary\n"
        "This report resolves document structure. It does not decide whether "
        "requirements conflict, whether an exception is justified, or whether "
        "implementation and tests conform."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Path to a feature-spec directory")
    parser.add_argument("feature", help="Feature name without TODO. or .md")
    parser.add_argument(
        "--todo",
        action="store_true",
        help="explain the TODO document and its active and TODO context",
    )
    arguments = parser.parse_args()
    return explain(arguments.root, arguments.feature, todo=arguments.todo)


if __name__ == "__main__":
    raise SystemExit(main())
