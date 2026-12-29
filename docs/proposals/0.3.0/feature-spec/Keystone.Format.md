# Keystone.Format

People and tools need to find the same requirements, related documents
and exceptions in a Markdown file.

## Requirements

### Identifying a feature

- A feature MUST have a case-sensitive, dot-separated name derived from its
  filename in the flat `feature-spec/` directory. The optional leading
  `TODO.` marker and the final `.md` extension are outside the feature name.
- The first heading MUST be an H1 matching the feature name in either state.
- Every existing active parent formed by removing whole trailing name segments
  MUST contribute its requirements, from broadest to most specific. Missing
  intermediate parents MUST NOT interrupt inheritance.

### Writing a requirement

- Authors SHOULD describe observable behavior and durable constraints,
  with one requirement per list item where practical. Purpose, examples
  and rationale MUST remain distinct from requirements.
- Each feature document MUST contain exactly one `## Requirements` section
  with at least one requirement. A project MAY omit a parent file that would
  otherwise serve only as an index.
- Each requirement MUST start with a top-level dash bullet and contain at
  least one uppercase requirement keyword from the public specification as
  a whole word in the visible prose. Adjacent punctuation is allowed. Text
  inside code, link destinations and HTML tags MUST NOT supply a keyword.
- Authors MAY group requirements under `###` headings and wrap a bullet onto
  continuation lines indented by at least two spaces. Group names and line
  wrapping MUST NOT change the strength or scope of a requirement.
- A second-level heading MUST end the preceding section. Outside fenced
  examples, a list item containing a requirement keyword outside
  `## Requirements` MUST be reported as misplaced.
- A fenced example MUST NOT contribute headings, requirements, references
  or exceptions. Descriptive sections such as child indexes MAY coexist
  with the contract.
- The three reserved sections, `Requirements`, `Exceptions` and
  `Related specifications`, MUST NOT repeat. Unsupported content inside
  them, including nested requirements, MUST be reported.

### Linking to another feature

- A related reference MUST resolve to an existing document. References
  MUST NOT create inheritance. Active documents MUST NOT depend on TODO
  documents. TODO documents MAY refer to either state.
- Each entry under `## Related specifications` MUST be a dash bullet naming
  one target as a backtick-delimited document name or a Markdown link to
  its file. Authors MAY add a short explanation after either form.
- A Markdown target MUST name a file in this collection, with its exact
  case, state prefix when applicable and `.md` extension. A leading `./`
  MAY be used. The destination determines identity regardless of link text.
- A heading fragment MAY be retained for navigation. Only the file target
  participates in contract resolution. A result MUST NOT imply that the
  fragment was checked.
- The same existence and state restrictions MUST apply to both forms.
  External URLs, parent-directory paths and links into subdirectories MUST
  be rejected as related specifications. Ordinary prose links remain free
  to point elsewhere.

### Qualifying a shared rule

- A child MAY strengthen a parent rule. A departure MUST declare a narrower
  exception. An active exception MUST cite an active ancestor. A TODO
  exception MAY cite an active or TODO ancestor. A sibling MUST NOT qualify
  as an ancestor.
- Each exception under `## Exceptions` MUST have its own nonempty `###`
  heading. It MUST contain exactly one of each field, `Source:`,
  `Exception:` and `Rationale:`. Each field MUST have a value.
- A field MUST begin on its own line. Wrapped exception and rationale text
  MUST stay with its field until the next field, exception or section.
  Fields MUST NOT carry over to another exception.
- The source MUST name one applicable ancestor in backticks. The exception
  MUST identify the guarantee it qualifies and the circumstances in which
  the departure applies, without requiring a separate rule identifier.
- Descendants MUST retain the declared qualification for review. Reviewers
  decide whether the stated circumstances apply. An exception MUST NOT
  change the parent or a sibling.

## Related specifications

- [Document states](Keystone.State.md). Check when a requirement takes effect.
