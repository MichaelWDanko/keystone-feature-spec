# Keystone.Tools

The local tools help a maintainer inspect a collection without changing the
documents or executing the adopting project.

## Requirements

- A maintainer MUST be able to validate a collection, explain a feature
  and inspect the impact of changing a document offline. These operations
  MUST leave the collection unchanged.
- All three operations MUST use the same feature identities, document
  states and parent relationships.
- A structural check MUST NOT claim that code conforms, tests exercise a
  requirement, two statements agree or an exception is justified.
- A caller MUST be able to distinguish success from failure by exit status
  without interpreting the wording of a report.

## Related specifications

- `Keystone.Format`
- `Keystone.State`
