# Leash.Walkers.TimeOff

Defines the implemented controls for dates when a walker cannot accept new
walks.

## Requirements

- A walker MUST be able to mark an individual future date as unavailable.
- Marking a date unavailable MUST prevent new requests for that date.
- Marking a date unavailable MUST NOT cancel or alter a confirmed walk.
- A failed time-off change MUST leave the previous availability in effect.

## Related specifications

- `Leash.Walkers.Availability`
- `Leash.Walks`
