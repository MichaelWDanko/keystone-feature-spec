# Leash.Walks

Defines the shared walk-request lifecycle used by owners and walkers.

## Requirements

- A walk request MUST identify its dog, requested time, service area, and
  requested walker.
- A walk request MUST have one visible state: submitted, confirmed, or
  declined.
- Confirming a walk MUST preserve the assigned walker and the dog's care
  instructions for that walk.
- Declining one walk request MUST NOT change another request.
- A confirmed walk MUST NOT be reassigned without telling both its owner and
  its previously assigned walker.

## Related specifications

- `Leash.Owners`
- `Leash.Walkers`
