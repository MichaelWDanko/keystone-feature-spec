# Review a change with Keystone

Sam walks dogs through Leash, a fictional dog-walking app. A neighbor has
already booked a walk for noon on Friday. On Tuesday, Sam marks Friday
unavailable.

The change request sounds simple.

> Stop taking bookings for Sam on Friday.

One way to do that would be to remove Sam from Friday’s schedule. That
would also remove the walk the neighbor already booked. Before changing
the code, we need to know which part of the schedule can change.

## Start with the feature

Open [Time off](feature-spec/Leash.Walkers.TimeOff.md). Two requirements
answer the question together.

> - Marking a date unavailable MUST prevent new requests for that date.
> - Marking a date unavailable MUST NOT cancel or alter a confirmed walk.

The neighbor keeps the noon booking. Someone looking for a walker on
Friday afternoon can no longer request Sam. Those are two separate cases
to test, even though the change request only mentioned new bookings.

There’s a third case. If saving the day off fails, the previous availability
stays in effect. Leash also has to tell Sam the change failed. That last
requirement comes from a different file.

## Find the shared rules

The dots in `Leash.Walkers.TimeOff` tell you which files to read. Each
level adds rules that apply to this change.

| File | What it contributes |
| --- | --- |
| [Leash.md](feature-spec/Leash.md) | Tell people whether a change went through and preserve the last confirmed state if it failed. |
| [Leash.Walkers.md](feature-spec/Leash.Walkers.md) | Keep unavailable walkers out of new walk offers. |
| [Leash.Walkers.TimeOff.md](feature-spec/Leash.Walkers.TimeOff.md) | Apply the change to the selected date and leave confirmed walks alone. |

Time off **inherits** the rules in the first two files. The author can
write a shared requirement once and leave it out of the more specific files.

Time off also links to [Availability](feature-spec/Leash.Walkers.Availability.md)
and [Walks](feature-spec/Leash.Walks.md). These are related features. For
example, if someone suggests moving the noon walk to another walker, Walks
explains who needs to be told. A related link adds context without making
one feature inherit the other’s rules. The time-off rule still protects
the noon booking.

## When an exception applies

Suppose Sam works Thursday and has already booked the maximum number of
walks for the day. Sam is still available in the neighborhood, so the
general walker rule would make Sam eligible for new requests.

[Availability](feature-spec/Leash.Walkers.Availability.md#exceptions)
names that rule’s source and explains a narrow exception. Leash can stop
offering Sam for new requests once the daily limit is reached. The exception
prevents overbooking while keeping Sam on the walks already confirmed.

## What if Sam wants every Friday off?

Leash currently supports individual dates. [Recurring scheduling](feature-spec/TODO.Leash.Walkers.Scheduling.md)
describes a future feature that would let Sam set weekly hours. It also
requires Leash to show the first date a schedule change would affect
before Sam saves it.

The `TODO.` prefix keeps those requirements out of today’s time-off feature.
A reviewer can use them to plan recurring hours without treating the
missing weekly control as a bug. If Leash adopts the rules before the
first implementation, the team can review that work against an active
specification from the start.

## Run the example locally

You can follow the links above without installing anything. To see what
the tools report, download or clone the [Keystone repository](https://github.com/MichaelWDanko/keystone-feature-spec)
and run these commands from its root with Python 3.9 or later. The tools
use the Python standard library.

Check the example files first.

```sh
python3 scripts/validate_feature_spec.py examples/feature-spec
```

Expect seven active specifications and one TODO document. Now look up
Sam’s day off.

```sh
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.TimeOff
```

The report lists the three files in the table above in order, groups
requirements by source and lists the two related features separately.
Next, look up Availability and find the daily limit under **Declared exceptions**.

```sh
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.Availability
```

Under Availability, compare the **New requests** and **Confirmed walks**
groups. The link to Walks appears separately with a note explaining when
to consult it. Finally, include `--todo` to review the proposed weekly schedule.

```sh
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.Scheduling --todo
```

The current walker rules appear under **Effective active requirements**.
The weekly scheduling rules appear under **Intended TODO requirements**.
The tools show you where the requirements came from. A reviewer still
has to decide whether the change fits, and tests have to show what the
app actually does.

## Try the same review with a coding agent

Give an agent access to this repository and ask it to review a suggestion
without editing anything.

> A walker marks Friday unavailable. We plan to cancel their confirmed
> walks for Friday and notify each owner. Review this against the active
> Leash specifications in `examples/feature-spec/`. Which rule decides
> whether we can do that? Cite the file and suggest what to test.

A useful review should catch that notifying the owner still leaves a
confirmed walk canceled. To honor the existing time-off rule, keep the
noon walk and block new requests for that date.
