# Selected accepted baseline

Reused from experiment `fde5240`, based on `94e0f99`. Verbatim excerpts from the original requirements below; originals remain authoritative. `validate.py` detects excerpt drift. StrictDoc connects each UID below bidirectionally to the Gherkin and YAML source ranges.

| UID | Original source | Structured specifications |
|---|---|---|
| RF-014 | [Functional requirements](../requirements/functional.md) | [Gherkin](capabilities.feature), [YAML + CEL](capabilities.yaml) |
| RN-009 | [Business rules](../requirements/business-rules.md) | [Gherkin](capabilities.feature), [YAML + CEL](capabilities.yaml) |
| RN-012 | [Business rules](../requirements/business-rules.md) | [Gherkin](capabilities.feature), [YAML + CEL](capabilities.yaml) |
| DD-003 | [Accepted decision](../decisions/003-capability-composition.md) | [Gherkin](capabilities.feature), [YAML + CEL](capabilities.yaml) |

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
