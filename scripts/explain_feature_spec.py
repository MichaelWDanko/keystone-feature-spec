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
    keys = (prefix + name for name in names)
    return [key for key in keys if key in documents and documents[key].is_todo == todo]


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
        print(f"\n{key}")
        group = ""
        for requirement in documents[key].requirements:
            if group != requirement.group:
                group = requirement.group
                print(f"### {group}")
            print(f"- {requirement.text}")


def print_exceptions(
    keys: list[str],
    documents: dict[str, validator.Document],
) -> None:
    printed_heading = False
    for key in keys:
        if not documents[key].exceptions:
            continue
        if not printed_heading:
            print("\nDeclared exceptions")
            printed_heading = True
        print(f"\n{key}")
        for entry in documents[key].exceptions:
            print(entry.heading)
            for label, (_, value) in entry.fields.items():
                print(f"{label}: {value}")


def explain(root: Path, feature: str, *, todo: bool) -> int:
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    documents, errors = validator.validate_collection(root)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    target_key = f"{validator.TODO_PREFIX if todo else ''}{feature}"
    if target_key not in documents or documents[target_key].is_todo != todo:
        state = "TODO document" if todo else "active specification"
        print(f"error: no {state} found for {feature!r}", file=sys.stderr)
        return 2

    target = documents[target_key]
    parent_names = validator.ancestors(feature)
    active_parents = existing_keys(documents, parent_names)

    if todo:
        matching_active = existing_keys(documents, [feature])
        todo_parents = existing_keys(documents, parent_names, todo=True)
        read_order = active_parents + matching_active + todo_parents + [target_key]
        active_context = active_parents + matching_active
        todo_context = todo_parents + [target_key]
    else:
        read_order = active_parents + [target_key]
        active_context = read_order
        todo_context = []

    print(f"Feature: {feature}")
    print(f"State: {'TODO' if todo else 'active'}")
    print_documents("Read order", read_order, documents)
    if target.related:
        print("\nRelated specifications")
        for reference in target.related:
            state = "TODO" if documents[reference.target].is_todo else "active"
            print(f"- {reference.target} ({state}){reference.note}")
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
