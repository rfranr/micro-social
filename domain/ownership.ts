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
 * @see ../docs/domain/policies.md#bounded-ownership-contract
 * Otherwise valid hierarchy, nonempty owner sets and readonly use are unverified
 * caller obligations. Missing targets throw plain Error, preserving all inputs.
 */
export declare function inspectOwnership(
  snapshot: OwnershipSnapshot, node: NodeId,
): OwnershipComposition;

/** Read-only composite identity membership; missing target throws plain Error. */
export declare function hasLocalConfigurationAuthority(
  snapshot: OwnershipSnapshot, node: NodeId, actor: Owner,
): boolean;

/**
 * Equal local authority for direct/inherited owners; preserves unrelated fields.
 * Rejects non-owner/missing target with plain Error and entire input preservation.
 * Otherwise-valid state and existing capability-edit admissibility remain caller
 * obligations. No full validation, owner management or application authorization.
 */
export declare function changeOwnedLocalCapabilitySelection<T extends OwnershipSnapshot>(
  before: T, node: NodeId, actor: Owner, selection: CapabilitySet,
): T;

// @relation(DD-004, scope=range_end)
// @relation(RN-024, scope=range_end)
// @relation(RN-015, scope=range_end)
// @relation(RN-014, scope=range_end)
// @relation(RN-013, scope=range_end)
// @relation(RF-015, scope=range_end)
