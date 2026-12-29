# Changelog

All notable changes to Keystone are documented in this file.

## 0.3.0 (draft, unreleased)

### Changed

- An active specification defines what the project requires now, even
  before implementation. A `TODO.` document describes a proposal. The
  project decides when a proposal takes effect.
- Each document needs one nonempty `## Requirements` section. Group its
  top-level dash bullets under optional `###` headings. Each bullet needs
  an uppercase requirement keyword in the visible text.
- Related entries accept a local Markdown link or a document name in
  backticks. Either form can include an explanation.
- Each named exception must provide its own `Source:`, `Exception:` and
  `Rationale:` fields. The source must be an applicable ancestor.
- The validator and explainer share one reader. Both report misplaced
  requirements and malformed sections and skip fenced examples.
  See [Upgrading from 0.2.0](README.md#upgrading-from-020).

### Added

- Expand the fictional Leash collection to demonstrate product-wide
  inheritance, deeper namespaces, related specifications, a narrow exception,
  and distinct active and TODO feature areas.
- Add a runnable engineering demo and a feature explainer that reports the
  applicable document chain and requirements without making semantic
  conformance claims.

## [0.2.0] - 2026-07-24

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

## [0.1.0] - 2026-07-20

### Added

- Publish the initial draft contract, validator, agent setup prompt, examples,
  and documentation site.

[0.2.0]: https://github.com/MichaelWDanko/keystone-feature-spec/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/MichaelWDanko/keystone-feature-spec/releases/tag/v0.1.0
