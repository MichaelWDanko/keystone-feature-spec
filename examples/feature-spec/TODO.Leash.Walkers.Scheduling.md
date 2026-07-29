# Leash.Walkers.Scheduling

Defines intended recurring scheduling behavior that has not yet been
implemented.

## Requirements

- A walker MUST be able to define recurring available hours.
- An owner MUST NOT be offered a walk outside a walker's available hours.
- Changing future availability MUST NOT alter a confirmed walk.
- A recurring schedule change MUST identify the first date it affects before
  the walker saves it.

## Related specifications

- `Leash.Walkers.Availability`
- `Leash.Walkers.TimeOff`
- `Leash.Walks`
