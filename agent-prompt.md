# Provision Keystone in this project

Set up this project with Keystone 1.0.0. The full contract is included below.
Use local project evidence. No external lookup or software installation is
required.

## Provisioning steps

1. Read existing project guidance, including `README.md`, `AGENTS.md`,
   `CLAUDE.md`, `KEYSTONE.md`, relevant specifications and product decisions.
   Use the source tree to clarify boundaries. Code tells you what exists.
   Ask the owner about any conflicting evidence or uncertainty over what
   the product must do.
2. Start with the requested behavior. Identify the feature that owns it,
   the narrowest parent for any shared rule and related features a reviewer
   should consult. Do not invent a root feature or require a full inventory.
3. Propose active files for commitments that apply now, even before
   implementation. Keep proposals in the project's chosen tracker. Propose
   `TODO.` files only when the project keeps proposals in Keystone. An
   experiment, roadmap item or issue alone establishes no commitment.
4. Present the proposed project context, filenames, states, requirements,
   inherited rules, related links and guidance edits. Explain ambiguities.
   **Stop before writing anything and wait for explicit confirmation.**
   When nothing needs changing, report that and leave all files untouched.
5. After confirmation, write only the agreed changes. For a new `KEYSTONE.md`,
   use the template below with the confirmed context. For an existing
   guide or feature, merge only missing decisions and preserve handwritten
   text, exceptions, references and unrelated instructions. Never overwrite
   an active file with a proposal.
6. Include this reminder once in an existing `AGENTS.md` if equivalent
   guidance is absent. Ask before creating a missing `AGENTS.md`.

   ```text
   This project uses Keystone. Before changing a Keystone feature, read and follow `KEYSTONE.md`.
   ```

7. Leave an absent `CLAUDE.md` absent. Leave an import of `@AGENTS.md`
   intact without duplicating the reminder. If the file provides independent
   guidance, propose the same reminder there only when needed and approved.
8. Check the resulting files against the embedded contract. Explain how to
   find the owning feature again. Repeat setup with the same decisions
   without changing any bytes. Leave product code and external trackers
   untouched.

## `KEYSTONE.md` content

Replace `{{FEATURE_CONTEXT}}` in the template with the agreed project context.

````markdown
# Keystone agent guidance

This project uses Keystone 1.0.0 to define product behavior beside the code.
The Markdown files in `feature-spec/` are the durable source of truth for the
parts of the product the project chooses to define.

Unprefixed files are active Keystone specifications. They describe behavior the
project requires now. Implementation and tests MUST follow their applicable
requirements. A mismatch is a defect to resolve explicitly.

Files prefixed with `TODO.` define intended behavior that does not yet bind the
current product. They are not active specifications. When the project chooses
to implement a TODO document, its requirements define the intended behavior.

## Feature context

{{FEATURE_CONTEXT}}

Product context in this file is descriptive. Normative product behavior belongs
in active or TODO documents under `feature-spec/`.

## Before changing an active feature

Agents MUST follow these steps for a documented feature.

1. List the filenames in `feature-spec/`.
2. Ignore unrelated `TODO.*.md` files.
3. Identify the most specific active specification affected by the work.
4. Read its active parents from least specific to most specific.
5. Read the target and inspect the direct links from each file in the chain.
6. Identify inherited requirements and declared exceptions.
7. Make implementation and tests conform to the effective active requirements.
8. Report conflicts instead of silently weakening or removing a requirement.

## When working on a proposal

Look for matching `TODO.*.md` files. Before implementing a proposal, read
the following documents in order.

1. The applicable active parent chain.
2. An active specification with the same feature name, when present.
3. Applicable TODO parents from least specific to most specific.
4. The target TODO document.
5. The direct related documents from each file in the chain.

When the project adopts all or part of a proposal, reconcile conflicts and
merge the adopted rules into the active document. Preserve existing
commitments, exceptions and references. Keep only outstanding proposals in
the TODO file. The project may adopt a rule before implementing it.

Keystone does not decide what an agent may implement. Follow the user's request
and repository instructions. Do not implement a TODO document merely because it
exists. Implement it only when the task or local guidance calls for that work.

When work defines new product behavior, ask whether it belongs in Keystone. If
it belongs to the current product, propose the smallest suitable active
specification. For proposals, follow the project's choice of TODO files or
an external tracker. Get confirmation before writing specifications.

## Navigate `feature-spec/` efficiently

List the filenames first.

```sh
find feature-spec -maxdepth 1 -type f -name '*.md' -print | sort
```

Remove the `TODO.` prefix when deriving the feature name and parent chain.
Open the applicable active chain, matching TODO chain when relevant, and
related documents. Use targeted searches to find other applicable rules.
````

## Embedded authoring contract

Apply this self-contained specification when proposing or writing feature files.

````markdown
# Keystone Feature Specification

Version 1.0.0

A Keystone collection records the rules a product must follow. A reader
can start with a feature name, find the requirements it inherits and see
where the project made each decision.

`MUST` and `REQUIRED` state an obligation. `MUST NOT` prohibits a behavior.
`SHOULD` and `SHOULD NOT` express recommendations. `MAY` permits a choice.
These words have that force in uppercase. Each rule keeps its original
strength when inherited.

Sections 2 through 9 define the document format. Section 12 distinguishes
collection conformance from tool behavior. Sections 1, 10 and 11 give
guidance for adoption. Projects decide which tools, approval processes
and testing practices to use.

Keystone defines a product in plain Markdown. A project can define the whole
product or only the features that need a durable contract. Anything not
documented stays outside Keystone by design.

A document’s state tells a reader whether its requirements apply now.

- An unprefixed file defines active requirements. A project MAY adopt them
  before implementation or wait until it has verified the behavior.
- A `TODO.*.md` file describes a proposal. Projects MAY omit TODO files.

Neither state establishes what has been implemented, tested or shipped.
Keystone does not assign, prioritize, or authorize work. A user or repository
decides what an agent may implement.

## 1. Feature context

A project can use root `KEYSTONE.md` to give a person or agent enough context
to choose a feature namespace. Include the details relevant to that choice.

- the project's purpose and intended users, when relevant
- distinct surfaces, executables, services, or runtimes
- behavior shared across those surfaces
- the namespace boundaries implied by those distinctions.

`KEYSTONE.md` MAY be self-contained when a project is starting fresh. When
`README.md` or `AGENTS.md` already exists, give each file a distinct role.

- `README.md` is the human-facing overview, setup, and usage guide
- `AGENTS.md` contains repository-wide working instructions
- `KEYSTONE.md` contains durable product context plus instructions for finding
  and applying feature documents.

Keep shared facts consistent. An agent SHOULD be able to choose a namespace
from `KEYSTONE.md` without reading the source code. The guide MAY link to
more detail about architecture or operations.

Project-specific context in `KEYSTONE.md` is descriptive. Record each
product rule in an applicable active or TODO document under `feature-spec/`.
That keeps it discoverable even when a reader starts with a filename.

For example, a fictional dog-walking app called Leash could describe three
namespace boundaries before defining individual features.

```text
Leash.Settings.*  shared app settings and safety controls
Leash.Owners.*    behavior specific to dog owners
Leash.Walkers.*   behavior specific to dog walkers
```

## 2. Repository layout

A collection MUST contain at least one UTF-8 Markdown file directly inside
a flat `feature-spec/` directory. One document is enough, even when its name
has several parts. A root feature, project guide, agent, test annotations and
proposal files are all optional.

For example, a project can start with these files.

```text
feature-spec/
  Leash.Settings.md
  Leash.Owners.md
  Leash.Walkers.md
  TODO.Leash.Walkers.Scheduling.md
```

Every unprefixed Markdown file directly inside the directory defines one active
specification. Every Markdown file beginning with `TODO.` defines one proposed
feature document. Each document MUST use the exact `.md` suffix.
Readers MUST report nested Markdown files and extensions such as `.MD`.
Use regular files in a real directory. Readers MUST report symbolic links
inside the collection without following them. Other file types contribute
no requirements.

## 3. Feature names

Remove the `.md` extension to get an active specification's feature name.

```text
Leash.Walkers.md -> Leash.Walkers
```

For a proposal, remove both the `TODO.` prefix and `.md`.

```text
TODO.Leash.Walkers.Scheduling.md -> Leash.Walkers.Scheduling
```

`TODO.` is file-level proposal state and is not part of the target feature
namespace. Each feature-name segment MUST contain only ASCII letters, digits,
or hyphens and MUST begin with an ASCII letter. Names are case-sensitive.
The leading `TODO.` is reserved. A second leading `TODO.` is ambiguous and
MUST be rejected. One feature can have at most one document per state.

The first heading outside a fenced code block MUST be an H1 whose text exactly
matches the feature name. For example, the scheduling proposal begins with
this heading.

```markdown
# Leash.Walkers.Scheduling
```

An active specification and a TODO document MAY have the same feature name.
The active file defines current requirements. The TODO file defines an intended
replacement or expansion that does not bind the current product. Approval for
future work or experimental code alone MUST NOT make it active.

Requirements, tests, change descriptions, and related specifications SHOULD
reference feature names. References to TODO documents MUST include `TODO.` when
the distinction matters.

## 4. Active parent inheritance

An active specification inherits every normative requirement from each active
parent prefix, ordered from least specific to most specific.

Read the active files for `Leash.Walkers.Availability` in this order.

1. `Leash.md`, when present
2. `Leash.Walkers.md`, when present
3. `Leash.Walkers.Availability.md`.

TODO documents never add requirements to an active specification. Intermediate
active parents MAY be absent. Every existing active parent still applies.
Only complete segments count. `Leash.Walk` is not a parent of `Leash.Walkers`.

An active child MAY add requirements and make an inherited requirement
stricter. It MUST NOT silently weaken or contradict an inherited rule.
It MUST declare a justified exception if it cannot satisfy that rule.

Updating an active parent immediately updates the effective requirements of
every active descendant.

### Top-level namespace specifications

A top-level active specification has a feature name with one segment, such as
`Leash`. Its normative requirements apply to every active descendant in that
namespace. It SHOULD contain only behavior shared across the whole namespace.

A project is not required to have one project-wide root. A monorepo or system
with independent boundaries MAY use several top-level namespaces, such as
`Desktop`, `Server`, and `Shared`.

## 5. TODO documents

A TODO document defines intended behavior that does not bind the current
product. Its requirements do not apply to active descendants and do not make
missing behavior a defect.

TODO documents are not backlog items. They MUST NOT require priority, schedule,
assignment, estimates, or an implementation plan. They define intended behavior
clearly enough to guide implementation when that work is chosen.

Keystone does not decide when or whether a TODO document is implemented. A user,
agent prompt, or repository policy controls that work.

To review a proposal, a person or agent SHOULD read the files in this order.

1. the applicable active parent chain
2. an active specification with the same feature name, when present
3. applicable TODO parents from least specific to most specific
4. the target TODO document
5. the direct related documents from each of those files.

When a proposal takes effect, the author MUST reconcile conflicts and merge
the adopted requirements into the active definition. A rename MUST NOT
overwrite an existing file. Preserve unaffected requirements, references
and exceptions.

- If only part takes effect, the TODO file MUST retain only the remaining
  proposal.
- If all of it takes effect, only the active definition MUST remain.
- Withdrawing a proposal MUST leave existing commitments in force without
  creating a new active definition.

After any of these changes, affected references and exception sources MUST
still resolve.

Active specifications MUST NOT depend on TODO documents through related
references or exception sources. TODO documents MAY reference active or TODO
documents.

## 6. Document structure

Each document MUST contain exactly one nonempty `## Requirements` section.
Use `## Exceptions` and `## Related specifications` only when needed.
These three reserved sections MUST NOT repeat. A new `##` heading ends
the preceding section. Other sections, such as a child index, can provide
context outside the contract. Omit empty optional sections. `## Status` and
`## Verification` are unsupported. Track delivery and test results separately.

Use a single `#` title, `##` sections and `###` groups or exception names.
Start headings and contract bullets at the left margin. Put a space after
each marker. Use the exact reserved names and capitalization shown here,
without decoration or closing hash marks. For example, write
`## Related specifications` even if the Markdown renderer also accepts
`## Related specifications ##`. Text can precede the first heading.
Keystone recognizes hash headings only. A line of dashes beneath text
does not create a section.

The following example groups requirements by the walks they affect.
The exception qualifies a parent rule that makes available walkers
eligible for new requests.

```markdown
# Leash.Walkers.Availability

Defines how current walker availability affects the walks an owner can request.

## Requirements

### New requests

- Availability MUST be evaluated for the requested time and service area.
- An availability change MUST be visible to the walker before it affects new
  requests.

### Confirmed walks

- A walker who becomes unavailable MUST NOT disappear from walks that are
  already confirmed.

## Exceptions

### Daily capacity can pause new requests

Source: `Leash.Walkers`

Exception: Leash MAY stop offering an otherwise available walker after that
walker reaches their configured daily walk capacity.

Rationale: The capacity limit prevents overbooking without changing the
walker's recurring availability.

## Related specifications

- [Walks](Leash.Walks.md). Check the rules for confirming a walk.
```

Tools MUST ignore headings, bullets, exceptions and references inside fenced
examples. Open with three or more backticks or tildes. Close with the same
character repeated at least as many times, with no trailing content. A
reader MUST report an unclosed fence. Purpose text, examples and rationale
stay local. Outside fenced examples, tools MUST report unsupported content
in a reserved section and any list item containing a requirement keyword
outside the requirements section.

## 7. Requirements

Each requirement MUST be a top-level dash bullet. It MUST include at
least one uppercase requirement keyword as a whole word in visible prose.
Punctuation next to a keyword is fine. Code, link destinations and HTML
tags MUST NOT supply the keyword. In an inline link, the label is visible.
The destination begins after `](` and ends at the matching closing
parenthesis. Balance nested parentheses and skip backslash-escaped
characters. A keyword in a destination such as
`[policy](https://example.test/p(a(b/MUST)))` does not count.

A continuation MUST follow the preceding line immediately and start with at
least two spaces. Join wrapped lines with one space after trimming indentation.
A blank line, heading, list item or fence ends a bullet. A nested list is
unsupported in a reserved section. Use another top-level bullet for an
independent requirement.

Authors MAY group requirements under `###` headings. Groups and line
breaks do not affect inheritance, scope or strength. A requirement
SHOULD describe observable behavior or a durable constraint.

In an active specification, every requirement defines behavior the project
requires now. A mismatch between an active specification and the implementation
is a defect to reconcile explicitly. Missing implementation or tests do not
authorize weakening an active specification.

In a TODO document, requirements define intended behavior that does not bind
the current product. They remain normative for an implementation if the
project chooses to build the proposal.

Use one requirement per list item when practical. Requirements SHOULD be
specific, observable, and testable where practical. A document MUST NOT repeat
a requirement as a separate verification instruction.

## 8. Exceptions

An exception qualifies a specific inherited rule for a narrower set of
circumstances. Each exception MUST have its own nonempty `###` heading
and exactly one of each of the following fields.

- `Source:` names one applicable ancestor in backticks.
- `Exception:` identifies the guarantee and the circumstances of the departure.
- `Rationale:` explains why the departure is necessary.

Each field MUST begin on its own line and have a value. Exception and
rationale text can wrap until the next field, heading or section.
Fields MUST NOT carry over to the next exception. Descendants retain the
exception for review alongside the original rule. Reviewers decide when
it applies. It changes neither the parent nor its other branches.

An active exception MUST cite an active ancestor. A TODO exception MAY cite an
active ancestor or a TODO ancestor. An exception MUST NOT cite a sibling,
descendant, or unrelated document.

## 9. Related specifications

Each dash bullet MUST identify one existing document to consult. Write
either its name in backticks or a Markdown link to its file. Both forms
allow a short plain-text explanation after whitespace or punctuation.
Wrap notes like requirement bullets. Keep each entry to one target, with no
second link or backtick span in the note. Use a nonempty label without
brackets for a Markdown link. These examples refer to the same document.

```markdown
- `Leash.Walks`
- [Walks](./Leash.Walks.md#requirements). Check how a walk is confirmed.
```

The link destination determines identity. It MUST use the exact filename
including case, the `TODO.` prefix when applicable and the `.md` extension.
A leading `./` is optional. A nonempty fragment without whitespace or
parentheses is for navigation only. Do not add a query or a link title.
Tools resolve the file and MUST NOT imply that they checked the fragment.
External URLs, parent directories and subdirectories MUST be rejected
as related targets. Ordinary prose links may point elsewhere.

An active specification MUST NOT reference a TODO document. A TODO document MAY
reference either state. Related references do not create inheritance.
Two features MAY link to one another. Reading one direct link never requires
following a second link or importing requirements from its target.

## 10. Tests and implementation

Tests SHOULD reference the most specific applicable active feature name.
These examples use a comment in Swift and Python.

```swift
// Feature-Spec: Leash.Walkers.Availability
```

```python
# Feature-Spec: Leash.Walkers.Availability
```

Repositories MAY require every active specification to have referenced test
coverage. TODO documents do not imply that implementation or tests exist.

Source paths and test filenames SHOULD NOT be maintained in a specification as
the primary mapping because they change more often than product intent.

## 11. Agent resolution

For work on current behavior, an agent SHOULD ignore unrelated TODO documents
and resolve the applicable active specification chain.

For work that implements or plans future behavior, an agent SHOULD inspect
matching TODO documents and their active and TODO context as described in
section 5.

Keystone defines product intent and proposal state. It does not grant or
withhold permission to implement work. Agents follow the user's request and the
repository's operating instructions.

When work adds behavior that is not documented, an agent SHOULD ask whether the
behavior belongs in Keystone. With confirmation, it SHOULD create the smallest
suitable active specification when the behavior belongs to the current product,
or propose a TODO document if the project keeps proposals in Keystone.

## 12. Conformance

### Collections and projects

A conforming collection MUST follow sections 2 through 9. A project MAY
adopt stricter conventions without changing the meaning of the base format.
Human review determines whether a requirement is useful, an exception is
narrow enough or a product meets its commitments. A successful structural
check does not establish any of these conclusions.

### Tool behavior

A tool need only implement the operations it offers. For each operation
it supports, it MUST use the same feature names, states, source documents
and parent relationships. Reading a collection MUST leave it unchanged.
An invalid collection MUST NOT yield a successful feature or impact report.

Validation MUST check the entire collection, including proposals, and report
independent problems together in a consistent order. Each diagnostic MUST
identify the path, source line when available, problem and correction. For
a misplaced rule, identify the section that ended the requirements and the
affected bullet. A successful check MUST count active documents, proposals,
requirements, exceptions and related entries once at their source. A migration
check MUST distinguish accepted content from corrections still needed.

### Explaining a feature

An explanation MUST read the active parent chain followed by the active
target. For a proposal, use the order in section 5. Keep active requirements
and proposed changes separate. Show each requirement once in document and
line order, with its wording, group, source file and starting line. Retain
the inherited rules alongside the exceptions that qualify them. Give each
exception’s location, state, source, qualification and rationale. List direct
links from every contributing file separately with the referring location,
target, state and note. If the requested state is missing, report that fact
and show available active parents only as context.

### Assessing a change

An impact report MUST distinguish active descendants, direct references
and exceptions citing the requested document. Only whole name segments
count, even when an intermediate parent is missing. Follow direct links only.
Preserve all reasons for review, including locations and explanations.
For an active document, show a matching proposal and descendant proposals
separately. For a proposal, show its matching active file as context and
identify proposal descendants.
Within each group, sort by case-sensitive document name including any
`TODO.` prefix, then by source line.
Distinguish an existing document with no dependents from an unknown one.
Do not infer effects on code from document relationships.

### Reference commands

The reference commands use exit code `0` for success, `1` for structural
errors and `2` for invalid usage, unavailable input or an unknown target.
Other implementations may choose their own interface.

### Compatibility

Starting with 1.0.0, rejecting a previously conforming collection or
changing its meaning requires a new major version. A minor version can add
compatible capabilities. A patch preserves the published contract. Record
the version used for a review so another person can repeat it.
````
