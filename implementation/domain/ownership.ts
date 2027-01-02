import { changeLocalCapabilitySelection } from './capabilities.ts';
import type { CapabilitySet, CapabilitySnapshot, NodeId } from './capabilities.ts';
import type { EventProvenance } from './events.ts';

// @relation(RF-015, scope=range_start)
// @relation(RN-013, scope=range_start)
// @relation(RN-014, scope=range_start)
// @relation(RN-015, scope=range_start)
// @relation(RN-024, scope=range_start)
// @relation(DD-004, scope=range_start)

/** Identity is (kind, actorId), reused independently of creator provenance. */
export type Owner = EventProvenance;

/** No duplicate hierarchy: capability parent links are the only parent source. */
export interface OwnershipSnapshot {
  readonly hierarchy: CapabilitySnapshot;
  /** Explicit nonempty collections per node; composite pair set semantics. */
  readonly directOwners: ReadonlyMap<NodeId, readonly Owner[]>;
}

export interface OwnershipComposition {
  readonly direct: readonly Owner[];
  readonly effective: readonly Owner[];
}

/**
 * @see ../../model/domain/policies.md#bounded-ownership-contract
 * Otherwise valid hierarchy, nonempty owner sets and readonly use are unverified
 * caller obligations. Missing targets throw plain Error, preserving all inputs.
 */
export function inspectOwnership(
  snapshot: OwnershipSnapshot, node: NodeId,
): OwnershipComposition {
  if (!snapshot.hierarchy.has(node)) throw new Error('Ownership target does not exist');
  const direct: Owner[] = [];
  appendOwners(direct, snapshot.directOwners.get(node)!);
  const effective: Owner[] = [];
  let current: NodeId | null = node;
  while (current !== null) {
    appendOwners(effective, snapshot.directOwners.get(current)!);
    current = snapshot.hierarchy.get(current)!.parent;
  }
  return { direct, effective };
}

function sameOwner(left: Owner, right: Owner): boolean {
  return left.kind === right.kind && left.actorId === right.actorId;
}

/** Composite set union, independent of object identity and delimiter encoding. */
function appendOwners(into: Owner[], owners: readonly Owner[]): void {
  for (const owner of owners) {
    if (!into.some(existing => sameOwner(existing, owner))) {
      into.push({ kind: owner.kind, actorId: owner.actorId });
    }
  }
}

/** Read-only composite identity membership; missing target throws plain Error. */
export function hasLocalConfigurationAuthority(
  snapshot: OwnershipSnapshot, node: NodeId, actor: Owner,
): boolean {
  return inspectOwnership(snapshot, node).effective.some(owner => sameOwner(owner, actor));
}

/**
 * Equal local authority for direct/inherited owners; preserves unrelated fields.
 * Rejects non-owner/missing target with plain Error and entire input preservation.
 * Otherwise-valid state and existing capability-edit admissibility remain caller
 * obligations. No full validation, owner management or application authorization.
 */
export function changeOwnedLocalCapabilitySelection<T extends OwnershipSnapshot>(
  before: T, node: NodeId, actor: Owner, selection: CapabilitySet,
): T {
  if (!hasLocalConfigurationAuthority(before, node, actor)) {
    throw new Error('Actor has no local configuration authority');
  }
  return { ...before, hierarchy: changeLocalCapabilitySelection(before.hierarchy, node, selection) };
}

// @relation(DD-004, scope=range_end)
// @relation(RN-024, scope=range_end)
// @relation(RN-015, scope=range_end)
// @relation(RN-014, scope=range_end)
// @relation(RN-013, scope=range_end)
// @relation(RF-015, scope=range_end)
