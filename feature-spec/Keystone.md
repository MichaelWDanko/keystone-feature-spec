# Keystone

Keystone helps maintainers and coding agents find the product decisions that
apply when they change a documented feature.

## Requirements

- A project MUST be able to define one feature, several independent parts of
  a product or the whole product.
- Keystone MUST leave undocumented behavior unspecified. Missing coverage
  MUST NOT imply permission to change behavior.
- A person MUST be able to read and maintain the authored requirements as
  plain Markdown alongside the code, without an agent, hosted service or
  generated index.
- A project MUST be able to state a shared rule once and apply it to more
  specific features without repeating the rule.
- Keystone MUST leave product approval, work authorization and backlog
  management with the adopting project.
- An adopting project MUST be free to use any programming language, test
  framework or issue tracker.
- Generated views MUST derive their product requirements from the authored
  documents and MUST NOT become an independent source of requirements.
