#!/usr/bin/env python3
"""Explain which Keystone documents apply to one active or TODO feature."""

from __future__ import annotations

import argparse
from pathlib import Path

from validate_feature_spec import Document, TODO_PREFIX, ancestors, load_target


def print_requirements(heading: str, chain: list[Document]) -> None:
    if not chain:
        return
    print(f"\n{heading}")
    for doc in chain:
        print(f"\n{doc.key}")
        group = ""
        for rule in doc.requirements:
            if group != rule.group:
                group = rule.group
                print(f"### {group}")
            print(f"- {rule.text} [{doc.location(rule.line)}]")


def print_exceptions(chain: list[Document], documents: dict[str, Document]) -> None:
    if not any(doc.exceptions for doc in chain):
        return
    print("\nDeclared exceptions")
    for doc in chain:
        for entry in doc.exceptions:
            print(f"\n{entry.heading} ({doc.state}) [{doc.location(entry.line)}]")
            source_line, source = entry.fields["Source"]
            state = documents[entry.source].state
            print(f"Source: {source} ({state}) [{doc.location(source_line)}]")
            for label in ("Exception", "Rationale"):
                line, value = entry.fields[label]
                print(f"{label}: {value} [{doc.location(line)}]")


def print_related(chain: list[Document], documents: dict[str, Document]) -> None:
    if not any(doc.related for doc in chain):
        return
    print("\nRelated specifications")
    for doc in chain:
        for ref in doc.related:
            target = documents[ref.target]
            print(f"- {target.key} ({target.state}){ref.note} [{doc.location(ref.line)}]")


def explain(root: Path, feature: str, *, todo: bool = False) -> int:
    documents, target, status = load_target(root, feature, todo=todo)
    if target is None:
        return status

    names = ancestors(feature) + [feature]
    active = [documents[name] for name in names if name in documents]
    proposed = []
    if todo:
        keys = (TODO_PREFIX + name for name in names)
        proposed = [documents[key] for key in keys if key in documents]
    chain = active + proposed

    print(f"Feature: {feature}")
    print(f"State: {target.state}")
    print("\nRead order")
    for doc in chain:
        print(f"- {doc.key} ({doc.state})")
    print_requirements("Effective active requirements", active)
    print_requirements("Intended TODO requirements", proposed)
    print_exceptions(chain, documents)
    print_related(chain, documents)
    print(
        "\nBoundary\nThis report resolves document structure. "
        "It does not decide whether requirements conflict, whether an exception is justified, "
        "or whether implementation and tests conform."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Path to a feature-spec directory")
    parser.add_argument("feature", help="Feature name without TODO. or .md")
    parser.add_argument("--todo", action="store_true", help="explain the TODO document and its context")
    arguments = parser.parse_args()
    return explain(arguments.root, arguments.feature, todo=arguments.todo)


if __name__ == "__main__":
    raise SystemExit(main())
