# Versioning Keystone

The current contract is **1.0.0**.

Keystone uses [Semantic Versioning](https://semver.org/). Version 1.0.0
establishes the first stable contract. Earlier 0.x documents are historical
drafts. See the [upgrade guide](README.md#upgrade-from-020-or-030).

## What stays compatible

Within a major version, a conforming collection keeps its interpretation.
This includes document identity, active and proposed states, inheritance,
exceptions, related entries and the meaning of requirement keywords. A
reader can still run the documented commands and distinguish their exit
statuses. Human-readable wording and layout can improve between releases.

- A **patch** corrects an implementation or documentation error while
  preserving the published contract. Fixing a validator that missed a rule
  already prohibited by the standard qualifies.
- A **minor** release adds compatible capabilities, such as an optional
  report, without changing what an existing document means.
- A **major** release is required to reject previously conforming documents,
  reinterpret them or break a documented command or exit status.

## Reproduce a review

Record the version alongside your project guidance. Download the
[1.0.0 source archive](https://github.com/MichaelWDanko/keystone-feature-spec/archive/refs/tags/v1.0.0.zip)
for the corresponding specification, prompt, examples, tools and tests.
From its extracted root, check the collection with the commands in the
[guide](README.md#try-one-feature). Use the same tag in automation. A branch
can change between runs.

## Publish a release

1. Set [VERSION](VERSION), update the current version declarations and
   pinned links, and describe changes and migration steps in the
   [changelog](CHANGELOG.md). Use the top entry for release notes. Update
   the prompt's embedded contract and regenerate the page from [SPEC.md](SPEC.md).
2. Run the [contributor checks](CONTRIBUTING.md#check-a-change). Review the
   same checks on the pull request. A successful push to `main` publishes
   the site, so prepare versioned downloads before updating the live links.
3. After release approval, tag the reviewed commit with `v` followed by the
   exact version in `VERSION`. Keep published tags immutable. Check that
   the archive opens, run the checks from the extracted directory and
   verify that the setup link serves the tagged prompt.
4. Publish a stable GitHub release for that tag with its release notes.
   The release check compares the tag with the version in that commit.
5. Push the reviewed changes to `main`. The Pages workflow validates and
   deploys from that branch. To retry a deployment, run the workflow
   manually on `main`. Keep the published tag unchanged.
6. Verify the live home page and specification against the tagged files.
   Open the download, setup and example links. Confirm the copied prompt
   URL returns the same prompt. Record release and deployment separately.
