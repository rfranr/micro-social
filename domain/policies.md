# Hierarchical policies

## Capability composition — accepted (DD-003)

Let C(n) denote configured capabilities and E(n) effective capabilities. At the root, E(root) is the configured root catalog. For a non-root node:

```text
E(n) = C(n) ∩ E(parent(n))
```

Thus effective capabilities always form subsets of their ancestors' effective capabilities. A descendant cannot override an ancestor's restriction.

The Suspend strategy is accepted: local selections survive an ancestor disabling a capability, but it becomes ineffective until ancestor availability returns. The details of configuring an unavailable capability for the first time, in-flight operations, and capability dependencies remain open.

## Ownership — accepted (DD-004)

Let O(n) be direct owners and A(n) effective authority.

```text
A(root) = O(root)
A(n) = O(n) ∪ A(parent(n))
```

Effective owners have equivalent authority over local configuration. Authority follows descendants, not ancestors or sibling nodes. A superior owner can impose a restriction on a superior node rather than relying on local precedence. Creation, ownership and reputation are separate.

Exact privileges, transfers, delegation and dispute resolution remain open.

## Visibility and access — accepted feature direction (DD-007)

Visibility and access are independent, optional policy dimensions.

Candidate visibility: Public / Restricted.
Candidate access: Open / Approval / Invitation.
Candidate default: open/public.

Candidate composition: effective visibility is the intersection of ancestor and local visibility grants; effective access is the conjunction of applicable conditions. Descendants must not bypass ancestor restrictions. This precise composition, defaults, subject sets and owner bypass behavior require confirmation; the user approved optional restricted spaces and invitation/approval support, not all these details.

No authorization implementation or policy language has been chosen.
