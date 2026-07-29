# Leash

Defines product-wide trust and reliability requirements for the fictional
Leash dog-walking app.

## Requirements

- Leash MUST distinguish owner and walker access and MUST show each participant
  only the private information needed for their role.
- A request or change that affects a walk MUST communicate whether it was
  accepted, rejected, or could not be completed.
- A failed change MUST leave the last confirmed product state unchanged.
- Safety instructions for a confirmed walk MUST remain available to its owner
  and assigned walker while that walk is active.
