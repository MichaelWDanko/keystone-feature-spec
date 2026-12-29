# Keystone.Publication

An adopter needs to know which rules a team used and be able to reproduce a
review after the default branch changes.

## Requirements

- Starting with 1.0.0, a release that rejects a previously conforming
  collection or changes the meaning of its requirements MUST use a new
  major version. A compatible addition MAY use a minor version. A patch
  MUST preserve the published contract.
- Each published version MUST have a matching version tag and release from
  which an adopter can retrieve that version’s contract, reference tools,
  setup prompt and examples together.
- Version-specific setup and download links MUST continue to resolve to the
  selected version when a later version becomes available.
- The public specification MUST define the portable format and how to
  interpret it. Project-specific approval procedures and instructions for
  individual agents MUST remain distinguishable from conformance rules.
- The rendered specification, setup prompt, release notes, repository guide
  and website MUST agree on the version, draft status and meaning of the
  published rules. The standalone prompt MUST preserve those rules without
  requiring a live lookup.
- A release that changes interpretation or accepted syntax MUST identify the
  affected documents, explain what changes and provide a read-only way to
  assess an existing collection before upgrading.
- An adopter MUST be able to run the documented checks locally and in
  continuous integration using the same release. The release MUST include
  fictional valid and invalid examples with expected results that expose
  omissions, invalid references and incorrect inheritance.
- A contributor MUST be able to see failures in the published examples,
  version agreement, generated specification and documentation links during
  pull request review, before publication.

## Related specifications

- `Keystone.Adoption`
- `Keystone.Tools.Validation`
