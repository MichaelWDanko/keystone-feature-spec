# Keystone

**Define your product beside the code.**

**Current version: 0.2.0 (draft).** Keystone is usable now, but the framework
contract can still change before `1.0.0`. See
[Versioning Keystone](VERSIONING.md) and the [changelog](CHANGELOG.md).

Keystone puts product intent in structured Markdown that people and coding
agents can follow. Define the whole product or only the features that need a
durable contract. Anything else stays outside Keystone by design.

Keystone keeps two kinds of documents together:

- active specifications define implemented, supported behavior; and
- `TODO.*.md` documents define intended behavior that is not implemented.

For example, a dog walker takes Friday off. New requests should stop, but
what happens to a walk already booked for noon? [Review the change with
Keystone](examples/DEMO.md) to see how the requirements guide the decision
and which cases to test.

## Getting started

Give [`agent-prompt.md`](agent-prompt.md) to a coding agent. It drafts the
product context, adds `KEYSTONE.md`, updates existing agent guidance, asks
before creating `AGENTS.md`, and proposes a focused set of active and TODO
documents for approval.

The setup adds:

```text
your-project/
├── KEYSTONE.md
├── AGENTS.md  (existing or approved)
└── feature-spec/
    ├── Leash.md
    ├── Leash.Settings.md
    ├── Leash.Owners.md
    ├── Leash.Walkers.md
    ├── Leash.Walkers.Availability.md
    ├── Leash.Walkers.TimeOff.md
    ├── Leash.Walks.md
    └── TODO.Leash.Walkers.Scheduling.md
```

## Define as much of the product as needed

`KEYSTONE.md` explains the product, identifies relevant surfaces, and maps them
to feature namespaces. Normative product behavior belongs in `feature-spec/`.

A namespace root can define broad guarantees. Its descendants inherit them. For
example, `Leash.md` defines product-wide behavior inherited by
`Leash.Owners.md` and `Leash.Walkers.md`. A monorepo can instead use separate
roots such as `Desktop`, `Server`, and `Shared`.

Keystone does not require complete coverage. A project can define one important
feature, every product surface, or anything in between.

## Distinguish current behavior from intended behavior

An unprefixed file is an active Keystone specification:

```text
feature-spec/Leash.Walkers.md
```

Its requirements describe implemented, supported behavior. Applicable
implementation and tests must conform to it.

A file prefixed with `TODO.` defines behavior that has not been implemented:

```text
feature-spec/TODO.Leash.Walkers.Scheduling.md
```

The prefix is not part of the target feature name, so its first heading remains:

```markdown
# Leash.Walkers.Scheduling
```

TODO documents are product definitions, not backlog items. They do not assign,
prioritize, schedule, or authorize work. When someone chooses to implement one,
its requirements define what the completed feature must do. After the behavior
is implemented and verified, reconcile it with any matching active
specification and remove the `TODO.` prefix.

An active specification and TODO document may target the same feature:

```text
feature-spec/Leash.Walkers.md
feature-spec/TODO.Leash.Walkers.md
```

The active file governs the current product. The TODO file defines its intended
replacement or expansion. They must be reconciled when the TODO behavior ships.

## Write product requirements, not implementation instructions

Describe what a feature must do, not how its code is built:

```markdown
# Leash.Walkers

## Requirements

- Every walker profile MUST identify the walker and their service area.
- An unavailable walker MUST NOT be assigned a new walk.
- Updating one walker profile MUST NOT change another walker profile.
```

Need something more specific? Add another dot-separated segment.
`Leash.Walkers.Availability.md` inherits active requirements from
`Leash.Walkers.md`.

Read the [full specification](SPEC.md), inspect the
[complete Leash collection](examples/feature-spec), or
[run the walkthrough locally](examples/DEMO.md#run-the-example-locally).

## Repository map

- Root Markdown files define Keystone and explain how to adopt it.
- [`examples/`](examples/) contains a realistic fictional collection and a
  guided engineering demo.
- [`scripts/`](scripts/) contains the validator, feature explainer, and website
  renderer.
- [`tests/`](tests/) contains validator and version tests.
- [`site/`](site/) contains the static website and generated specification page.

## Validate the examples

```sh
python3 scripts/validate_feature_spec.py examples/feature-spec
python3 -m unittest discover -s tests
```

Explain the active contract for one feature:

```sh
python3 scripts/explain_feature_spec.py \
  examples/feature-spec \
  Leash.Walkers.Availability
```

Explain how intended recurring scheduling relates to current behavior:

```sh
python3 scripts/explain_feature_spec.py \
  examples/feature-spec \
  Leash.Walkers.Scheduling \
  --todo
```

The tooling uses only the Python standard library. The explainer resolves the
document structure and groups requirements by source. It does not decide
whether natural-language requirements conflict or whether code conforms.

## Current status

Keystone `0.2.0` is an early framework release. Its active specifications,
TODO documents, filename, inheritance, exception, and reference rules are
usable now, but the contract is not final.

## License

MIT License. See [LICENSE](LICENSE).

[More from Michael W. Danko](https://michaelwdanko.com/)
