# Keystone Feature Specification

Version 0.3.0 (draft)

This document defines the Keystone format. The key words `MUST`,
`MUST NOT`, `REQUIRED`, `SHOULD`, `SHOULD NOT`, and `MAY` are normative.

Keystone defines a product in plain Markdown. A project can define the whole
product or only the features that need a durable contract. Anything not
documented stays outside Keystone by design.

Document state answers one question. Does the requirement apply now?

- An unprefixed file defines active requirements. A project MAY adopt them
  before implementation or wait until it has verified the behavior.
- A `TODO.*.md` file describes a proposal. Projects MAY omit TODO files.

Neither state establishes what has been implemented, tested or shipped.
Keystone does not assign, prioritize, or authorize work. A user or repository
decides what an agent may implement.

## 1. Feature context

A project SHOULD use root `KEYSTONE.md` to give a person or agent enough context
to understand the product before choosing a feature namespace. The context
SHOULD identify:

- the project's purpose and intended users, when relevant;
- distinct surfaces, executables, services, or runtimes;
- behavior shared across those surfaces; and
- the namespace boundaries implied by those distinctions.

`KEYSTONE.md` MAY be self-contained when a project is starting fresh. When
`README.md` or `AGENTS.md` already exists, the files have compatible roles:

- `README.md` is the human-facing overview, setup, and usage guide;
- `AGENTS.md` contains repository-wide working instructions; and
- `KEYSTONE.md` contains durable product context plus instructions for finding
  and applying feature documents.

The files MAY summarize the same facts, but they MUST NOT contradict one
another. `KEYSTONE.md` SHOULD let an agent choose a namespace without
reverse-engineering system boundaries from source files. It MAY link to deeper
operational or architectural detail.

Project-specific context in `KEYSTONE.md` is descriptive. Defined product
behavior MUST appear as normative requirements in an applicable active or TODO
document under `feature-spec/`, not only in `KEYSTONE.md` prose.

For example, a fictional dog-walking app called Leash could describe three
namespace boundaries before defining individual features:

```text
Leash.Settings.*  shared app settings and safety controls
Leash.Owners.*    behavior specific to dog owners
Leash.Walkers.*   behavior specific to dog walkers
```

## 2. Repository layout

A project adopts Keystone by creating a flat `feature-spec/` directory:

```text
feature-spec/
  Leash.Settings.md
  Leash.Owners.md
  Leash.Walkers.md
  TODO.Leash.Walkers.Scheduling.md
```

Every unprefixed Markdown file directly inside the directory defines one active
specification. Every Markdown file beginning with `TODO.` defines one proposed
feature document. Directories MUST NOT encode specification inheritance or
proposal state.

## 3. Feature names

An active specification's feature name is its filename without `.md`:

```text
Leash.Walkers.md -> Leash.Walkers
```

A TODO document's feature name removes both the `TODO.` prefix and `.md`:

```text
TODO.Leash.Walkers.Scheduling.md -> Leash.Walkers.Scheduling
```

`TODO.` is file-level proposal state and is not part of the target feature
namespace. Each feature-name segment MUST contain only ASCII letters, digits,
or hyphens and MUST begin with an ASCII letter. Names are case-sensitive.

The first heading outside a fenced code block MUST be an H1 whose text exactly
matches the feature name:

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

The effective active specification for `Leash.Walkers.Availability` is:

1. `Leash.md`, when present;
2. `Leash.Walkers.md`, when present; and
3. `Leash.Walkers.Availability.md`.

TODO documents never add requirements to an active specification. Intermediate
active parents MAY be absent. Every existing active parent still applies.

An active child:

- MAY add requirements;
- MAY make an inherited requirement stricter;
- MUST NOT silently weaken or contradict an inherited requirement; and
- MUST declare a justified exception when its behavior cannot satisfy an
  inherited requirement.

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

Before implementing a TODO document, a person or agent SHOULD read:

1. the applicable active parent chain;
2. an active specification with the same feature name, when present;
3. applicable TODO parents from least specific to most specific;
4. the target TODO document; and
5. its related documents.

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
context outside the contract.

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
examples. Use matching backtick or tilde fences. Purpose text, examples
and rationale stay local. Tools MUST report unsupported content in a
reserved section and any list item containing a requirement keyword
outside the requirements section, except inside a fenced example.

## 7. Requirements

Each requirement MUST be a top-level dash bullet. It MUST include at
least one uppercase requirement keyword as a whole word in visible prose.
Punctuation next to a keyword is fine. Code, link destinations and HTML
tags MUST NOT supply the keyword. Use at least two spaces to indent
continuation lines. Nested requirements MUST be reported.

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
allow a short explanation. These examples refer to the same document.

```markdown
- `Leash.Walks`
- [Walks](./Leash.Walks.md#requirements). Check how a walk is confirmed.
```

The link destination determines identity. It MUST use the exact filename
including case, the `TODO.` prefix when applicable and the `.md` extension.
A leading `./` is optional. A heading fragment is for navigation only.
Tools resolve the file and MUST NOT imply that they checked the fragment.
External URLs, parent directories and subdirectories MUST be rejected
as related targets. Ordinary prose links may point elsewhere.

An active specification MUST NOT reference a TODO document. A TODO document MAY
reference either state. Related references do not create inheritance.

## 10. Tests and implementation

Tests SHOULD reference the most specific applicable active feature name using a
language-appropriate comment or annotation:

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

A conforming collection MUST satisfy this specification’s filename, heading,
namespace, section, requirement, reference and exception rules. A conforming
setup MUST provide enough context to distinguish its top-level namespaces.

A project MAY adopt stricter conventions without changing the meaning of the
base format.
