# Keystone

**Keystone 1.0.0**

Keep product requirements in Markdown beside the code. Start with a decision
someone might otherwise have to make twice. In Leash, a fictional dog-walking
app, a walker marks Friday unavailable. What happens to the walk someone
already booked for noon?

[Review the Friday change](examples/DEMO.md) or read the
[specification](SPEC.md). Keystone's own [product requirements](feature-spec/)
use the same format.

## Try one feature

[Download Keystone 1.0.0](https://github.com/MichaelWDanko/keystone-feature-spec/archive/refs/tags/v1.0.0.zip)
and open a terminal in the extracted folder. The tools use Python 3.9 or
later and its standard library. You can also read and write the files
without installing anything.

### Write it yourself

In a new project, create `feature-spec/Leash.Walkers.TimeOff.md` with these
contents. The [one-file example](examples/quickstart/feature-spec/Leash.Walkers.TimeOff.md)
is ready to run.

```markdown
# Leash.Walkers.TimeOff

## Requirements

- Marking a date unavailable MUST prevent new requests for that date.
- Marking a date unavailable MUST NOT cancel or alter a confirmed walk.
```

One file is enough. You can add parents, project guidance and proposals
as you need them.

### Set it up with an agent

Give your coding agent the [standalone setup prompt](agent-prompt.md).
For the same example, ask it to record both decisions above in
`feature-spec/Leash.Walkers.TimeOff.md` as current requirements. Review
the proposed files, wording and any guidance edits before you confirm.
The prompt asks the agent to preserve existing decisions and clarify
uncertainty. It includes the whole standard and works offline.

### Check the result

From the extracted Keystone folder, run these commands. Replace
`examples/quickstart/feature-spec` with your collection's path to check
your own files.

```sh
python3 scripts/validate_feature_spec.py examples/quickstart/feature-spec
python3 scripts/explain_feature_spec.py examples/quickstart/feature-spec Leash.Walkers.TimeOff
```

Expect one active file, two requirements and no proposals, exceptions or
related entries. The explanation shows each rule once, on lines 5 and 6.

To try a failure, change the first `MUST` to `must` in a practice copy.
Run validation on that folder. The error on line 5 asks for an uppercase
keyword. Restore `MUST` and check again. For broken links, misplaced rules
and invalid exceptions, try the [deliberate errors](examples/invalid/README.md).

## Review a change

- **Find the owner.** A single day off belongs to `Leash.Walkers.TimeOff`.
  Put rules shared by every walker feature in `Leash.Walkers`. Put rules
  shared by the entire app in `Leash`. An active child inherits each existing
  active parent, from broadest to most specific.
- **Check what applies.** An unprefixed file is active. As soon as the
  project adopts a rule, a mismatch is a defect, even before the first
  implementation. A `TODO.` file describes a proposal. You can also keep
  proposals in your issue tracker.
- **Look for exceptions and links.** Availability can qualify the general
  walker rule with a daily capacity limit. Time off links to Walks because
  a reviewer may need to check bookings. That link adds no inherited rules.

The [full Leash example](examples/DEMO.md#run-the-example-locally) shows
how to explain a proposal and find the files affected by a shared rule.

```sh
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.Scheduling --todo
python3 scripts/impact_feature_spec.py examples/feature-spec Leash.Walkers
```

Both commands take a collection directory and a feature name. Add
`--todo` to select a proposal. All three commands check the collection
without changing it. Exit status `0` means success, `1` means a structural
error and `2` means an invalid command, unavailable input or missing target.
Reviewers decide whether rules agree and tests show what the product does.

## Upgrade from 0.2.0 or 0.3.0

Run the read-only check against your existing files before editing them.

```sh
python3 scripts/validate_feature_spec.py path/to/feature-spec --migration
```

1. Review the accepted files and the corrections together. Keep the flat
   layout and existing feature names where valid. Resolve duplicate names,
   nested files and heading mismatches.
2. If you used 0.2.0, check whether any proposals now apply. A project can
   adopt a rule before implementing it. Merge only the adopted rules into
   the active file. Keep outstanding proposals separate. The 0.3.0 draft
   already uses this distinction.
3. Check for rules that older readers could miss. Use one nonempty
   `## Requirements` section with top-level dash bullets. Use `###` for
   groups. Put an uppercase keyword in the visible wording of each rule.
4. Keep valid descriptive Markdown links. Correct missing targets and remove
   any closing hashes on section headings. Give each exception its own
   heading, ancestor source, qualification and rationale.
5. Rerun the check. Compare the file, rule, exception and link counts with
   your originals. Explain the affected features before accepting the change.

See the [changelog](CHANGELOG.md), [compatibility policy](VERSIONING.md)
and [contributor checks](CONTRIBUTING.md#check-a-change).

## License

[MIT License](LICENSE) · [More from Michael W. Danko](https://michaelwdanko.com/)
