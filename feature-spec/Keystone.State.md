# Keystone.State

Document state tells a reviewer whether a requirement applies now. The
project decides when it takes effect.

## Requirements

### When a requirement takes effect

- An unprefixed specification MUST define what the project requires now.
  A project MAY make a requirement active before implementation or wait
  until it has verified the behavior.
- A mismatch with an active requirement MUST be treated as a defect even
  if the behavior has never worked. Missing implementation or tests
  MUST NOT justify weakening the requirement.
- A `TODO.` document MUST define intended behavior that does not yet bind
  the product. Approval for future work or the presence of experimental
  code alone MUST NOT make it active.
- A project MAY omit TODO documents or keep one alongside an active
  specification for the same feature. Only the active requirements apply
  to the current product.
- Keystone MUST NOT infer implementation, test coverage or shipment from
  either state.

### Changing a commitment

- When a proposal takes effect, the author MUST reconcile the affected rules
  with the current contract, preserving unaffected requirements, exceptions
  and references. A same-name active file MUST NOT be overwritten by a rename.
- If only part takes effect, the active file MUST contain the binding part
  and the TODO file MUST retain only the remaining proposal.
- When the entire proposal takes effect, the collection MUST contain one
  active definition for that feature and no matching TODO document.
- Withdrawing a proposal MUST leave all existing commitments in force
  without creating a new active definition.
- References and exception sources affected by promotion or withdrawal
  MUST resolve in the resulting collection.
