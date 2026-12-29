# Keystone agent guidance

This repository uses Keystone for its own [product requirements](feature-spec/).
Start with [Keystone](feature-spec/Keystone.md) and follow the relevant topic.

- [Document states](feature-spec/Keystone.State.md) and [format](feature-spec/Keystone.Format.md)
  define how a project records a decision and when it takes effect.
- [Local tools](feature-spec/Keystone.Tools.md) share requirements across
  [validation and migration](feature-spec/Keystone.Tools.Validation.md),
  [explanation](feature-spec/Keystone.Tools.Explanation.md) and
  [change impact](feature-spec/Keystone.Tools.Impact.md).
- [Adoption](feature-spec/Keystone.Adoption.md) covers manual and agent setup.
  [Publication](feature-spec/Keystone.Publication.md) covers version compatibility,
  distribution and reproducible checks.

The 0.3.0 proposal files under `docs/proposals/` record the earlier review.
Use the root collection for all work on 1.0.

Unprefixed files are active Keystone specifications. They describe behavior the
project requires now. Implementation and tests MUST follow their applicable
requirements. A mismatch is a defect to resolve explicitly.

Files prefixed with `TODO.` define intended behavior that does not yet bind the
current product. They are not active specifications. When the project chooses
to implement a TODO document, its requirements define the intended behavior.

## Feature context

Keystone is a Markdown-native framework for defining the intended shape of a
whole product or selected features. This repository contains the framework
contract, reusable agent guidance, local tools for validation, explanation
and impact review, examples and the documentation site.

[SPEC.md](SPEC.md) defines the portable contract for adopters.
Keep the standalone [setup prompt](agent-prompt.md), tools, examples and
generated site consistent with that contract. The [Leash collection](examples/feature-spec/)
is a fictional example and has its own independent requirements.

## Before changing an active feature

Agents MUST follow these steps for a documented feature.

1. List the filenames in the relevant collection.
2. Ignore unrelated `TODO.*.md` files.
3. Identify the most specific active specification affected by the work.
4. Read its active parents from least specific to most specific.
5. Read the target and inspect the direct links from each file in the chain.
6. Identify inherited requirements and declared exceptions.
7. Make implementation and tests conform to the effective active requirements.
8. Report conflicts instead of silently weakening or removing a requirement.

## When working on a proposal

Look for matching `TODO.*.md` files. Before implementing a proposal, read
the following documents in order.

1. The applicable active parent chain.
2. An active specification with the same feature name, when present.
3. Applicable TODO parents from least specific to most specific.
4. The target TODO document.
5. The direct related documents from each file in the chain.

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

List the filenames first.

```sh
find feature-spec -maxdepth 1 -type f -name '*.md' -print | sort
```

Use `examples/feature-spec/` instead when reviewing the Leash examples.

The `TODO.` prefix records proposal state. Remove it before deriving the
target feature name and parent chain. Use targeted searches to find relevant
requirements across features. Open only the files needed for the task.
