# Experimental capability-composition slice

Non-normative experiment fixture, not a replacement for the approved baseline.
Source: requirements/functional.md, requirements/business-rules.md,
domain/policies.md and decisions/003-capability-composition.md at
94e0f998ca3de3f300a056b5636c6b7f05609b5f. RF/RN identifiers are unchanged;
OFT type and revision are experimental metadata, not approved baseline revisions.
DD-003 is provenance, not a duplicated requirement. No open question is resolved.

## RF-014
`req~RF-014~1`

Compose and suspend capabilities hierarchically.

Needs: rule

## RN-009
`rule~RN-009~1`

Effective capabilities cannot exceed effective capabilities of the immediate parent or any ancestor.

Covers:
- req~RF-014~1

Needs: scn, mdl

## RN-010
`rule~RN-010~1`

Nodes may compose a local selection of available capabilities.

Covers:
- req~RF-014~1

Needs: scn, mdl

## RN-012
`rule~RN-012~1`

Ancestor restrictions suspend effective capabilities without erasing descendant configuration.

Covers:
- req~RF-014~1

Needs: scn, mdl
