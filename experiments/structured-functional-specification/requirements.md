# Selected accepted baseline

Verbatim excerpts from `requirements/functional.md`, `requirements/business-rules.md` and the Decision section of `decisions/003-capability-composition.md` at `94e0f99`. Experiment only; originals remain authoritative.

## Hierarchical composition

**UID**: RF-014

Compose and suspend capabilities hierarchically.

## Ancestor bound

**UID**: RN-009

Effective capabilities cannot exceed effective capabilities of the immediate parent or any ancestor.

## Suspend, not erase

**UID**: RN-012

Ancestor restrictions suspend effective capabilities without erasing descendant configuration.

## Accepted decision

**UID**: DD-003

Capabilities are selected hierarchically. A descendant cannot enable a capability that is ineffective at any ancestor. A change to an ancestor suspends affected descendant capabilities while preserving local configuration.
