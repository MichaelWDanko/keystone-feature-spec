# Contributing

Start with [Keystone's product requirements](KEYSTONE.md). The
[specification](SPEC.md) defines the format that people use in their own
projects. Keep every product decision in a single authored Markdown file.
Reports and generated pages should derive their content from those files.

## Check a change

Run the same suite as continuous integration from the repository root
using Python 3.9 or later. No external packages or network access are needed.

```sh
python3 -B -m unittest discover -s tests
```

The checks cover Keystone's own collection, the [one-file example](examples/quickstart/feature-spec/),
the [walkthrough](examples/DEMO.md), [invalid documents](examples/invalid/README.md),
the three commands, version agreement, links and the generated page.

To inspect individual results, run the following commands.

```sh
python3 scripts/validate_feature_spec.py feature-spec
python3 scripts/validate_feature_spec.py examples/feature-spec --migration
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.Availability
python3 scripts/impact_feature_spec.py examples/feature-spec Leash.Walkers
```

## Change the contract

Explain the decision with a before-and-after example. Identify which
collections would change meaning or need editing. Review inheritance,
state and [version compatibility](VERSIONING.md) before changing the rules.

1. Update the relevant product requirements and `SPEC.md`. Record upgrade
   steps in [CHANGELOG.md](CHANGELOG.md).
2. Update the examples and the shared document reader. Cover accepted
   and rejected input and all affected reports in tests.
3. Replace the contents of the final four-backtick Markdown block in
   [agent-prompt.md](agent-prompt.md) with the exact contents of `SPEC.md`.
   Preserve the setup instructions above it.
4. Update the [site](site/README.md) and run the commands below. Review
   the generated output alongside the source.

```sh
python3 scripts/render_specification.py
python3 -B -m unittest discover -s tests
```

Use fictional examples. Keep credentials, private URLs, customer data and
unpublished product requirements out of the repository.
