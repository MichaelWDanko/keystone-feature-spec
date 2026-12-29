# Keystone.Tools.Explanation

A reviewer starts with a feature name and needs to see what applies, where
each rule came from and what else to read.

## Requirements

### Reading either report

- Each contributing requirement MUST appear once per declaration, first
  ordered by document read order, then by starting line within that file.
  Each MUST retain its wording, group when present, source file and
  one-based starting line. Wrapping MAY change without changing the text.
- The report MUST show each declared exception along the chain with its
  declaring location, cited ancestor, qualification and rationale. The
  original inherited rule MUST remain visible for comparison.
- Direct related entries from each document in the read order MUST appear
  separately, preserving the referring location, resolved target, state and
  any explanation. The report MUST NOT follow further related links or import
  rules through them.
- A missing target MUST be identified as undocumented in the requested state.
  Existing active parents MUST remain visible as context. Neither a parent
  nor a same-name document in the other state can stand in for the target.

### Choosing current or proposed behavior

- Given a feature name, the default report MUST show its existing active
  parents in order, followed by the active target. It MUST exclude proposals,
  including any proposal with that same name.
- A proposal report MUST show the active parents, matching active document
  when present, TODO parents from broadest to most specific and target TODO,
  in that order.
- The report MUST separate current obligations from proposed ones, including
  the state of each exception. It MUST preserve both sides of an intended
  replacement for a reviewer to reconcile.
- A proposal MUST NOT be presented as shipped, as an active defect or as
  permission to implement it.

## Related specifications

- `Keystone.State`
- `Keystone.Format`
- `Keystone.Tools.Validation`
