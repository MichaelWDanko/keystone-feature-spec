# Keystone.Tools.Validation

An author needs to know when a document looks meaningful to a reader but
would lose information in a tool. A maintainer upgrading a collection needs
to find those cases before relying on a report.

## Requirements

### Trusting a result

- A successful check MUST account for every document, requirement, exception
  and related entry in the collection under the selected format rules.
  Unsupported contract content MUST cause a failed check.
- Validation MUST reject an empty collection, nested specification files,
  invalid names or headings, ambiguous document identities, malformed
  sections, unresolved references and ineligible exception sources.
- A missing intermediate parent, multiple independent roots, a same-name
  active and TODO pair, or a cycle of related links MUST NOT itself cause
  failure.
- Validation, explanation and impact review MUST agree on what each file
  contributes. An invalid collection MUST NOT yield a successful explanation
  or impact report.
- Successful collection validation MUST report active and TODO document counts,
  plus counts of authored requirements, declared exceptions and related
  entries. Each item counts once at its source, regardless of inheritance.
- A caller MUST receive exit status `0` for success, `1` for structural
  failure and `2` for an invalid invocation, unavailable input or missing
  requested target. A valid empty impact result MUST succeed.

### Correcting a collection

- A document diagnostic MUST name the affected path, give the one-based line
  when one exists, explain the problem and identify a corrective action.
  Missing content MUST be attributed to its containing document or section.
- An incomplete exception MUST identify its own heading. A repeated field
  MUST identify the duplicate line and the original field location.
- An author MUST be able to check an existing 0.2.0 or 0.3.0 collection against
  1.0.0 rules in one read-only pass. The report MUST distinguish accepted
  content from changes needed for migration and surface independent problems
  together.
- A misplaced group MUST identify the heading that ended the requirements
  and the affected items. An already valid descriptive Markdown reference
  MUST NOT require a duplicate backtick reference.
- The same input and format version MUST produce the same findings and
  ordering locally and in continuous integration. A check MUST NOT rewrite
  files or decide which product requirements to keep.

## Related specifications

- `Keystone.Format`
- `Keystone.State`
