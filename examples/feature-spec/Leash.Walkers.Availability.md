# Leash.Walkers.Availability

Defines how current walker availability affects the walks an owner can request.

## Requirements

- Availability MUST be evaluated for the requested time and service area.
- A walker who becomes unavailable MUST NOT disappear from walks that are
  already confirmed.
- An availability change MUST be visible to the walker before it affects new
  requests.

## Exceptions

### Daily capacity can pause new requests

Source: `Leash.Walkers`

Exception: Leash MAY stop offering an otherwise available walker after that
walker reaches their configured daily walk capacity.

Rationale: The capacity limit prevents overbooking without changing the
walker's recurring availability.

## Related specifications

- `Leash.Walks`
