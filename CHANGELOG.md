# Changelog

All notable changes to Keystone are documented in this file.

## 1.0.0

Keystone 1.0.0 establishes a stable Markdown format. It incorporates the
unreleased 0.3.0 work. A project can start with a single feature and
review a change without running its application.

### Upgrading from 0.2.0 or the 0.3.0 draft

- An active rule applies when the project adopts it, even before anyone
  implements it. A `TODO.` file records a proposal. Review the state of
  existing files with the project owner.
- Use a flat collection, one nonempty `## Requirements` section, optional
  `###` groups and top-level dash bullets with visible uppercase keywords.
  Put examples inside fences. Give each exception a named heading and
  separate source, exception and rationale fields. Related entries accept
  one local Markdown link or backtick name and an optional explanation.
- The reader now reports nested files, ambiguous names, unsupported headings
  and misplaced bullets. It ignores keywords in code and link destinations.
  Run `python3 scripts/validate_feature_spec.py path/to/feature-spec --migration`
  before editing. Follow the [upgrade guide](README.md#upgrade-from-020-or-030)
  and check the resulting counts.

### Reviewing a feature

- Explanations show active and proposed rules separately, including source
  locations, inherited exceptions and direct links from the entire chain.
- The new impact report identifies descendants, exceptions, direct references
  and related proposals that might need review when a shared rule changes.
- The release includes a one-file start, a standalone setup prompt, a
  [worked example](examples/DEMO.md) and [deliberate errors](examples/invalid/README.md).

## 0.2.0 - 2026-07-24

### Added

- Add `TODO.*.md` documents for defining product behavior that has not yet been
  implemented.
- Allow active and TODO documents to describe the same target namespace while
  keeping current and intended behavior distinct.
- Validate TODO filenames, target headings, related references, and exception
  sources.

### Changed

- Reframe Keystone as a way to define the intended shape of a whole product or
  selected features, with preservation as a benefit of active specifications.
- Clarify that Keystone defines product intent and implementation state without
  managing a backlog or deciding what an agent may implement.

## 0.1.0 - 2026-07-20

### Added

- Publish the initial draft contract, validator, agent setup prompt, examples,
  and documentation site.
