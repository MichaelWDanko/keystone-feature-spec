# Find a broken contract

These fictional files deliberately fail. From the distribution root run

```sh
python3 scripts/validate_feature_spec.py examples/invalid/feature-spec --migration
```

Expect exit status `1`. All three files need correction. The command lists
the problems together and leaves the files alone.

| File | Line | What to fix |
| --- | --- | --- |
| Leash.md | 7, 9 | Remove the closing hashes from the heading. Point the link to an existing file such as `Leash.Walks.md`. |
| Leash.Walkers.md | 5 | Write a rule such as “A walker MUST have a service area.” The word inside the URL cannot supply the keyword. |
| Leash.Walkers.md | 7, 9 | Change the group to `### Time off` so the rule stays inside Requirements. |
| Leash.Walks.md | 9, 11 | The exception lacks a rationale and cites a sibling. Remove it or describe a real departure from an ancestor and explain why. |
| Leash.Walks.md | 17 | Replace the missing target with an existing document such as `Leash.Walkers`. |

For a working exception, see [the capacity limit](../feature-spec/Leash.Walkers.Availability.md#exceptions).
For the smallest valid collection, use [the one-file example](../quickstart/feature-spec/Leash.Walkers.TimeOff.md).
