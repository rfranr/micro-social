// @relation(RF-014, scope=range_start)
// @relation(RN-009, scope=range_start)
// @relation(RN-010, scope=range_start)
// @relation(RN-011, scope=range_start)
// @relation(RN-012, scope=range_start)
// @relation(DD-003, scope=range_start)

/** @see ../../model/domain/policies.md#minimal-domain-state */
export type NodeId = string;
export type CapabilityId = string;
export type CapabilitySet = ReadonlySet<CapabilityId>;

export interface CapabilityNode {
  /** null identifies the Platform root. */
  readonly parent: NodeId | null;
  /** C(n); retained even when ancestor restrictions suspend availability. */
  readonly configured: CapabilitySet;
}

/**
 * Existing finite single-parent hierarchy, keyed by node identity.
 * One root, existing parents and acyclicity are preconditions, not type guarantees.
 * OQ-002: multi-parent/nested Events remain outside this slice.
 */
export type CapabilitySnapshot = ReadonlyMap<NodeId, CapabilityNode>;

/** Derived observation, not additional independently configured state. */
export interface CapabilityComposition {
  readonly configured: CapabilitySet;
  /** E(root) = C(root); otherwise E(n) = C(n) intersect E(parent(n)). */
  readonly effective: CapabilitySet;
}

/**
 * @see ../../model/domain/policies.md#inspect-capability-composition
 * @relation(RF-014)
 * @relation(RN-009)
 * @relation(DD-003)
 * Requires otherwise valid hierarchy; changes no state.
 * Nonexistent target throws plain Error, preserving the entire input.
 */
export function inspectCapabilityComposition(
  snapshot: CapabilitySnapshot,
  node: NodeId,
): CapabilityComposition {
  if (!snapshot.has(node)) throw new Error('Capability target does not exist');
  const local = snapshot.get(node)!;
  let effective = new Set(local.configured);
  let parent = local.parent;
  while (parent !== null) {
    const ancestor = snapshot.get(parent)!;
    effective = new Set([...effective].filter(capability => ancestor.configured.has(capability)));
    parent = ancestor.parent;
  }
  return { configured: local.configured, effective };
}

/**
 * @see ../../model/domain/policies.md#change-a-local-capability-selection
 * @relation(RF-014)
 * @relation(RN-009)
 * @relation(RN-010)
 * @relation(RN-011)
 * @relation(RN-012)
 * @relation(DD-003)
 * Requires otherwise valid hierarchy and an externally admissible/eligible edit.
 * Nonexistent target throws plain Error, preserving the entire input.
 * Only the target's configured set changes; the hierarchy stays fixed.
 * Effective sets are derived by inspection, not stored in the returned snapshot.
 *
 * OQ-005: newly selecting capabilities ineffective at the parent, root catalog
 * edits, defaults, dependencies and runtime suspension effects remain unspecified.
 * Retaining a suspended selection is not a new selection. Authority, other invalid-input
 * outcomes and concurrent edits are not defined by this contract.
 */
export function changeLocalCapabilitySelection(
  before: CapabilitySnapshot,
  target: NodeId,
  selection: CapabilitySet,
): CapabilitySnapshot {
  if (!before.has(target)) throw new Error('Capability target does not exist');
  const after = new Map(before);
  after.set(target, { ...before.get(target)!, configured: new Set(selection) });
  return after;
}

// @relation(DD-003, scope=range_end)
// @relation(RN-012, scope=range_end)
// @relation(RN-011, scope=range_end)
// @relation(RN-010, scope=range_end)
// @relation(RN-009, scope=range_end)
// @relation(RF-014, scope=range_end)
