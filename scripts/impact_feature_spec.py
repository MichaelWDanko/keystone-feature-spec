#!/usr/bin/env python3
"""Inspect structural dependents of one Keystone document."""

from __future__ import annotations

import argparse
from pathlib import Path

from validate_feature_spec import Document, TODO_PREFIX, load_target


def print_documents(title: str, documents: list[Document]) -> None:
    if documents:
        print(f"\n{title}")
        for doc in documents:
            print(f"- {doc.key} ({doc.state}) [{doc.location(doc.heading_line)}]")


def impact(root: Path, feature: str, *, todo: bool = False) -> int:
    documents, target, status = load_target(root, feature, todo=todo)
    if target is None:
        return status

    # Sort by identity, not filename. Lists in a document retain source order.
    ordered = [documents[key] for key in sorted(documents)]
    children = [doc for doc in ordered if doc.name.startswith(feature + ".")]
    active = [doc for doc in children if not doc.is_todo and not todo]
    proposed = [doc for doc in children if doc.is_todo]
    other = documents.get(feature if todo else TODO_PREFIX + feature)
    exceptions = [
        (doc, entry) for doc in ordered for entry in doc.exceptions
        if entry.source == target.key
    ]
    related = [
        (doc, ref) for doc in ordered for ref in doc.related
        if ref.target == target.key
    ]

    print(f"Feature: {feature}")
    print(f"Target: {target.key} ({target.state})")
    print_documents("Active descendants", active)
    if other:
        print_documents("Matching active definition" if todo else "Future TODO context", [other])
    print_documents("TODO descendants", proposed)

    if exceptions:
        print("\nDeclared exceptions citing target")
        for doc, entry in exceptions:
            print(f"- {doc.key}: {entry.heading} ({doc.state}) [{doc.location(entry.line)}]")
            for label in ("Source", "Exception", "Rationale"):
                line, value = entry.fields[label]
                print(f"  {label}: {value} [{doc.location(line)}]")

    if related:
        print("\nDirect related references")
        for doc, ref in related:
            print(f"- {doc.key} ({doc.state}) -> {target.key} [{doc.location(ref.line)}]{ref.note}")

    # A proposal's active counterpart provides context but does not depend on it.
    if not (active or proposed or exceptions or related or (other and not todo)):
        print("\nNo structural dependents found.")
    print(
        "\nBoundary\nThis report describes structural relationships only. "
        "It does not infer which code will break or which product decisions require revision."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Path to a feature-spec directory")
    parser.add_argument("feature", help="Feature name without TODO. or .md")
    parser.add_argument("--todo", action="store_true", help="inspect a TODO document")
    arguments = parser.parse_args()
    return impact(arguments.root, arguments.feature, todo=arguments.todo)


if __name__ == "__main__":
    raise SystemExit(main())
