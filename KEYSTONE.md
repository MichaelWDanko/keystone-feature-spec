# Keystone agent guidance

This repository uses Keystone for its own [0.3.0 product requirements](docs/proposals/0.3.0/feature-spec/).
Start with [Keystone](docs/proposals/0.3.0/feature-spec/Keystone.md), then read
[document states](docs/proposals/0.3.0/feature-spec/Keystone.State.md) and
[document format](docs/proposals/0.3.0/feature-spec/Keystone.Format.md) as needed.

Unprefixed files are active Keystone specifications. They describe behavior the
project requires now. Implementation and tests MUST follow their applicable
requirements. A mismatch is a defect to resolve explicitly.

Files prefixed with `TODO.` define intended behavior that does not yet bind the
current product. They are not active specifications. When the project chooses
to implement a TODO document, its requirements define the intended behavior.

## Feature context

Keystone is a Markdown-native framework for defining the intended shape of a
whole product or selected features. This repository contains the framework
contract, reusable agent guidance, a validator, examples, and the static
documentation site.

[SPEC.md](SPEC.md) defines the portable contract for adopters.
Keep the standalone [setup prompt](agent-prompt.md), tools, examples and
generated site consistent with that contract. The [Leash collection](examples/feature-spec/)
is a fictional example and has its own independent requirements.

## Before changing an active feature

An agent MUST:

1. list the filenames in the relevant collection;
2. ignore unrelated `TODO.*.md` files;
3. identify the most specific active specification affected by the work;
4. read its active namespace parents from least specific to most specific;
5. read the target and its active related specifications;
6. identify inherited requirements and declared exceptions;
7. make implementation and tests conform to the effective active
   specification; and
8. report conflicts instead of silently weakening or removing a requirement.

## When working on a proposal

When a task concerns a proposal, look for matching `TODO.*.md` files.
Before implementing a TODO document, read:

1. its applicable active parent chain;
2. an active specification with the same feature name, when present;
3. applicable TODO parents from least specific to most specific;
4. the target TODO document; and
5. its related documents.

When the project adopts all or part of a proposal, reconcile conflicts and
merge the adopted rules into the active document. Preserve existing
commitments, exceptions and references. Keep only outstanding proposals in
the TODO file. The project may adopt a rule before implementing it.

Keystone does not decide what an agent may implement. Follow the user's request
and the repository's operating instructions. Do not implement a TODO document
merely because it exists unless the task or local guidance calls for that work.

When work defines new product behavior, ask whether it belongs in Keystone. If
it belongs to the current product, propose the smallest suitable active
specification. For proposals, follow the project's choice of TODO files or
an external tracker. Get confirmation before writing specifications.

## Navigate `feature-spec/` efficiently

Start with filenames instead of loading every document:

```sh
find docs/proposals/0.3.0/feature-spec -maxdepth 1 -type f -name '*.md' -print | sort
```

Use `examples/feature-spec/` instead when reviewing the Leash examples.

The `TODO.` prefix records proposal state. Remove it before deriving the
target feature name and parent chain. Use targeted searches to find relevant
cross-cutting requirements; do not concatenate the whole directory by default.
