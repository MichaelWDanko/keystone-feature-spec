# Keystone.Tools.Impact

Before revising a shared rule, a maintainer needs to find the other documents
that depend on it and understand why each one matters.

## Requirements

- A maintainer MUST be able to inspect one existing document by feature name
  and state offline, without preparing a diff or supplying source code.
  The default target MUST be the active document. The lookup MUST leave
  the collection unchanged.
- For an active target, the result MUST name every active descendant, even
  across missing intermediate parents. A name sharing only a partial segment
  MUST NOT count as a descendant.
- The result MUST separately identify exceptions citing the target and
  documents directly referring to it. Each citation or reference MUST include
  its source location and reason when supplied.
- A document matching several relationships MUST retain each reason for
  review. Related links MUST NOT cause transitive expansion.
- Within each relationship group, results MUST follow case-sensitive
  document name order, then source line order for multiple citations.
- A same-name proposal and descendant proposals MUST be shown separately as
  future context for an active target. A proposal target MUST show its
  matching active definition as context when present, its descendant
  proposals and direct citations, without implying changes to active rules.
- A known document with no dependents MUST return an explicit empty result.
  An unknown target MUST be reported as missing.
- The report MUST describe structural relationships only. It MUST NOT infer
  which code will break or which product decisions require revision.

## Related specifications

- `Keystone.Tools.Explanation`
- `Keystone.Tools.Validation`
