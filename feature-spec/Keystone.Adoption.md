# Keystone.Adoption

A maintainer should be able to try Keystone on one decision and hand the next
change to someone who was absent when that decision was made.

## Requirements

### Trying one feature

- The getting-started guide MUST provide a manual path and an optional agent
  path that yield the same effective contract for the same confirmed decision.
- A single valid feature file MUST be sufficient to validate and explain that
  feature. A root specification, `KEYSTONE.md`, test annotations and TODO
  documents MUST NOT be prerequisites for those operations.
- Setup guidance MUST show how to map a task to its owning feature, place a
  shared rule in the narrowest common parent and use a related reference
  when another feature needs review without inheritance.
- The agent setup path MUST distinguish existing code, current commitments
  and proposed behavior. The agent MUST ask about ambiguity before assigning
  a state and respect projects that keep proposals elsewhere.
- Repeating setup with unchanged choices MUST leave files unchanged. Extending
  a collection MUST preserve existing decisions, local instructions and
  hand-written context without duplicating guidance.

### Setting up with an agent

- A maintainer MUST be able to give an agent one self-contained setup prompt
  without requiring the agent to retrieve another contract.
- The prompt MUST direct the agent to inspect available project guidance,
  identify product boundaries and surface conflicting accounts of behavior.
- Before writing specifications or project context, the agent MUST present
  the proposed context, filenames, states and requirements and receive
  confirmation.
- The agent MUST preserve unrelated project instructions, ask before
  creating a missing `AGENTS.md` and leave an absent `CLAUDE.md` absent.
- Setup MUST NOT change product behavior or turn an unconfirmed idea into
  a product requirement.

### Reviewing a change

- A visitor MUST be able to review a realistic change before adopting Keystone
  or giving an agent access to a repository.
- The walkthrough MUST show a permitted change, a request that conflicts with
  an active rule and a future proposal. It MUST distinguish a reviewer’s
  conclusion from what the tools can establish.
- The quickstart MUST include a working one-file example, how to check and
  explain it, the expected results and a deliberate error the reader can
  diagnose and correct.
- The website and repository guide MUST lead to the same maintained examples,
  terminology and setup choices. Public examples MUST use fictional data.

## Related specifications

- `Keystone.State`
- `Keystone.Tools.Explanation`
- `Keystone.Publication`
