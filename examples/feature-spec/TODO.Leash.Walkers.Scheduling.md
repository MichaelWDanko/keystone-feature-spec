# Leash.Walkers.Scheduling

Proposes recurring hours for walkers. The project has not adopted these
rules for the current product.

## Requirements

- A walker MUST be able to define recurring available hours.
- An owner MUST NOT be offered a walk outside a walker's available hours.
- Changing future availability MUST NOT alter a confirmed walk.
- A recurring schedule change MUST identify the first date it affects before
  the walker saves it.

## Related specifications

- `Leash.Walkers.Availability`
- `Leash.Walkers.TimeOff`
- [Walks](Leash.Walks.md). Check bookings.
