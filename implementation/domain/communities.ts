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
 * @see ../../model/domain/policies.md#persistent-community-contracts
 * Requires otherwise valid state and externally eligible creation.
 * Rejects duplicate identity with a plain Error, preserving the entire input.
 * Adds only that community; preserves the input and all existing communities.
 * Authorization, ownership initialization, other validation/invalid-input outcomes
 * remain outside this partial contract, as do event and storage lifecycles.
 */
export function createCommunity(
  before: CommunitySnapshot,
  id: CommunityId,
  theme: string,
): CommunitySnapshot {
  if (before.has(id)) throw new Error('Community already exists');
  const after = new Map(before);
  after.set(id, { theme });
  return after;
}

/**
 * @see ../../model/domain/policies.md#persistent-community-contracts
 * Rejects a nonexistent identity with a plain Error without changing input.
 * Otherwise observes its theme without changing the snapshot,
 * including when no events exist. No event context or runtime durability is implied.
 */
export function inspectCommunity(
  snapshot: CommunitySnapshot,
  id: CommunityId,
): Community {
  if (!snapshot.has(id)) throw new Error('Community does not exist');
  return snapshot.get(id)!;
}

// @relation(DD-001, scope=range_end)
// @relation(RF-003, scope=range_end)
// @relation(RF-001, scope=range_end)
