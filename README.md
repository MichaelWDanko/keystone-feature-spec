# Keystone

**Define your product beside the code.**

**Keystone 0.3.0 (draft).** Keystone is usable now, but the framework
contract can still change before `1.0.0`. See
[Versioning Keystone](VERSIONING.md) and the [changelog](CHANGELOG.md).

Keystone puts product intent in structured Markdown that people and coding
agents can follow. Define the whole product or only the features that need a
durable contract. Anything else stays outside Keystone by design.

Keystone uses two kinds of documents.

- Active specifications define the requirements that apply now.
- Optional `TODO.*.md` documents describe proposals that do not yet apply.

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

## Decide when a requirement applies

An unprefixed file such as `Leash.Walkers.md` defines what the project
requires now. A team can adopt a requirement before writing code or wait
until it has verified the behavior. An active requirement stays in force
if the implementation falls short. Check tests and release notes to see
what works and what shipped.

A file such as `TODO.Leash.Walkers.Scheduling.md` describes a proposal.
Its first heading is `# Leash.Walkers.Scheduling`. A proposal does not
authorize work or change any active requirements.

An active file and a proposal may cover the same feature. When a proposal
takes effect, merge the adopted rules into the active file. Keep only
the remaining proposal in the TODO file. If you withdraw a proposal,
leave the existing commitments intact.

## Write a feature specification

Use a single `## Requirements` section. Give each requirement a dash bullet
and an uppercase keyword such as `MUST`, `SHOULD` or `MAY`. Optional `###`
headings group rules without ending the section.

```markdown
# Leash.Walkers.Availability

## Requirements

### New requests

- Availability MUST be evaluated for the requested time and service area.

### Confirmed walks

- A walker who becomes unavailable MUST NOT disappear from walks that are
  already confirmed.

## Related specifications

- [Walks](Leash.Walks.md). Check the rules for confirming a walk.
```

The [complete example](examples/feature-spec/Leash.Walkers.Availability.md)
includes an exception to the rule inherited from `Leash.Walkers.md`.
The link to Walks gives a reviewer another file to consult. It doesn't
make Availability inherit the rules in Walks.

## Upgrading from 0.2.0

Run the validator against your own directory before relying on a report.
It reads the files without changing them.

```sh
python3 scripts/validate_feature_spec.py path/to/feature-spec
```

- Move rules under one `## Requirements` heading. Change a group such as
  `## Confirmed walks` to `### Confirmed walks` inside that section.
  Keep descriptive sections and indexes separate.
- Use top-level dash bullets with a visible requirement keyword. Indent
  continuation lines by at least two spaces. Move nested rules to their
  own top-level bullets and put examples inside code fences.
- Check each related entry names one local document. Keep existing names
  in backticks or use a Markdown link with an optional explanation.
- Give each exception a `###` heading, an ancestor in backticks after
  `Source:`, and separate nonempty `Exception:` and `Rationale:` fields.
- Review when the rules take effect with the project owner. Existing
  filenames still work. Changing the format alone doesn't approve a proposal.

Read the [full specification](SPEC.md), inspect the
[complete Leash collection](examples/feature-spec), or
[run the walkthrough locally](examples/DEMO.md#run-the-example-locally).

## Repository map

- Root Markdown files define Keystone and explain how to adopt it.
- [Keystone’s own requirements](docs/proposals/0.3.0/feature-spec/) describe
  the approved 0.3.0 decisions in Keystone format.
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

The `0.3.0` draft includes the approved document states and format.
It is still under review and has no release tag yet.

## License

MIT License. See [LICENSE](LICENSE).

[More from Michael W. Danko](https://michaelwdanko.com/)
