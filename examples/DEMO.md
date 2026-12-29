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

[Download Keystone 1.0.0](https://github.com/MichaelWDanko/keystone-feature-spec/archive/refs/tags/v1.0.0.zip)
and run these commands from the extracted folder with Python 3.9 or later.

```sh
python3 scripts/validate_feature_spec.py examples/feature-spec
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.TimeOff
```

Expect seven active files, one proposal, 31 requirements, one exception
and 12 related entries. The explanation follows the three files in the
table. Walks appears twice because both Walkers and Time off link to it.
Those links tell you where to look without adding the rules from Walks.

Now suppose a teammate wants to change which walkers can receive a request.
Start with the shared rule and check who depends on it.

```sh
python3 scripts/impact_feature_spec.py examples/feature-spec Leash.Walkers
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.Availability
```

Availability and Time off inherit the rule. Availability also cites it in
the daily capacity exception. Walks links to it directly. Check whether the
new wording still lets Leash prevent overbooking. Recurring scheduling
appears separately because it is still a proposal.

```sh
python3 scripts/explain_feature_spec.py examples/feature-spec Leash.Walkers.Scheduling --todo
```

Compare **Effective active requirements** with **Intended TODO requirements**.
The report separates what applies today from what would change. Try the
[invalid examples](invalid/README.md) to see how the tools flag a missing
link, a misplaced rule and a reference to the wrong ancestor.

## Try the same review with a coding agent

Give an agent access to this example and ask for a review without edits.

> A walker marks Friday unavailable. We plan to cancel their confirmed
> walks for Friday and notify each owner. Review this against the active
> Leash specifications in `examples/feature-spec/`. Which rule decides
> whether we can do that? Cite the file and suggest what to test.

Notifying the owner still leaves a confirmed walk canceled. The active
time-off rule prohibits that. Keep the noon walk and block new requests.
A reviewer can reach that conclusion from the files. Tests still need to
show whether the app actually does both.
