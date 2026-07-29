# Keystone engineering demo

This walkthrough uses the fictional Leash product to show how Keystone behaves
in a realistic repository. It takes about ten minutes and requires only
Python 3.

## What the example demonstrates

- `Leash.md` defines product-wide requirements inherited by every active
  `Leash.*` specification.
- `Leash.Walkers.Availability.md` inherits through two namespace levels and
  declares a narrow exception to a parent requirement.
- Related specifications connect availability to the walk lifecycle without
  creating another inheritance path.
- `Leash.Walkers.TimeOff.md` describes the one-date-at-a-time controls
  implemented today.
- `TODO.Leash.Walkers.Scheduling.md` defines separate recurring scheduling
  behavior without changing the current contract.
- The validator checks deterministic format and reference rules. The explainer
  shows which documents and requirements a person or agent must review.

## 1. Validate the collection

From the repository root:

```sh
python3 scripts/validate_feature_spec.py examples/feature-spec
```

The result reports seven active specifications and one TODO document. This
checks filenames, headings, removed sections, related references, and exception
sources. It does not prove that the requirements are good or that code conforms
to them.

## 2. Resolve an active feature

```sh
python3 scripts/explain_feature_spec.py \
  examples/feature-spec \
  Leash.Walkers.Availability
```

The report reads `Leash`, `Leash.Walkers`, and
`Leash.Walkers.Availability` in order. It then lists `Leash.Walks` as related
context and groups the inherited and local requirements by source document.

Open
[`feature-spec/Leash.Walkers.Availability.md`](feature-spec/Leash.Walkers.Availability.md)
and point out the capacity exception. The validator can prove that
`Leash.Walkers` is an applicable ancestor. An engineer still decides whether
the exception is narrow, justified, and consistent with the product.

## 3. Inspect intended behavior without mixing it into the active contract

```sh
python3 scripts/explain_feature_spec.py \
  examples/feature-spec \
  Leash.Walkers.Scheduling \
  --todo
```

The report keeps the relevant product states separate:

- the active parent chain defines current product and walker behavior;
- related `Leash.Walkers.TimeOff` defines the existing one-date-at-a-time
  control;
- the TODO document defines recurring hours that have not been implemented.

The TODO does not make recurring scheduling part of the current product, does
not affect active descendants, and does not authorize an agent to build it.
When the feature is implemented, its requirements must be reconciled with
related active behavior and the `TODO.` prefix removed.

## 4. Use the contract during a change

Give an agent or engineer this change request:

> Stop offering a walker after they reach their daily capacity, but keep their
> confirmed walks unchanged.

The relevant target is `Leash.Walkers.Availability`. Its effective contract
requires the change to preserve the root reliability guarantees, the walker
rules, and the local availability rules. Its related reference also tells the
engineer to review the walk lifecycle without inheriting that separate
contract. The capacity exception makes the intended departure from the parent
eligibility rule explicit.

Then change the request:

> Let walkers define recurring weekly hours.

The matching TODO document now matters. It defines the intended result, but
Keystone still requires explicit authorization to implement it and explicit
reconciliation before it becomes active.

## What Keystone does not do

Keystone does not replace product judgment, tests, authorization, planning, or
code review. Its tooling does not infer the right feature namespace, decide
whether two natural-language requirements conflict, prove implementation
coverage, or rank TODO work. It makes the applicable product contract
discoverable and validates the structural rules that can be checked
deterministically.
