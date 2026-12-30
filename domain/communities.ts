// @relation(RF-001, scope=range_start)
// @relation(RF-003, scope=range_start)
// @relation(DD-001, scope=range_start)

export type CommunityId = string;

/** Thematic information is opaque here; no naming/validation policy is defined. */
export interface Community {
  readonly theme: string;
}

/** Community lifetime does not depend on an event collection or event count. */
export type CommunitySnapshot = ReadonlyMap<CommunityId, Community>;

/**
 * @see ../docs/domain/policies.md#persistent-community-contracts
 * Requires a fresh caller-supplied identity and an otherwise admissible creation.
 * Adds only that community; preserves the input and all existing communities.
 * Authorization, ownership initialization, validation and invalid-input outcomes
 * are external to this partial domain contract, as are event and storage lifecycles.
 */
export declare function createCommunity(
  before: CommunitySnapshot,
  id: CommunityId,
  theme: string,
): CommunitySnapshot;

/**
 * @see ../docs/domain/policies.md#persistent-community-contracts
 * Requires an existing identity. Observes its theme without changing the snapshot,
 * including when no events exist. No event context or runtime durability is implied.
 */
export declare function inspectCommunity(
  snapshot: CommunitySnapshot,
  id: CommunityId,
): Community;

// @relation(DD-001, scope=range_end)
// @relation(RF-003, scope=range_end)
// @relation(RF-001, scope=range_end)
