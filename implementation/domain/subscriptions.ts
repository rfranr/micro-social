import type { CommunityId, CommunitySnapshot } from './communities';

// @relation(RF-002, scope=range_start)
// @relation(RN-003, scope=range_start)
// @relation(RN-016, scope=range_start)
// @relation(RN-022, scope=range_start)
// @relation(DD-006, scope=range_start)

/** Opaque caller-supplied identity, not a user account or registration model. */
export type UserId = string;

export interface Subscription {
  readonly userId: UserId;
  readonly communityId: CommunityId;
}

/** Valid snapshots contain unique pairs referring to existing communities. */
export interface SubscriptionSnapshot {
  readonly communities: CommunitySnapshot;
  readonly subscriptions: readonly Subscription[];
}

/**
 * @see ../../model/domain/policies.md#community-subscription-contracts
 * Requires otherwise valid state and externally eligible request.
 * Rejects a nonexistent community with plain Error, preserving the entire input.
 * Adds only the requested pair, or succeeds unchanged if it already exists.
 * Preserves all communities, other pairs and the input snapshot.
 */
export function subscribeToCommunity(
  before: SubscriptionSnapshot,
  userId: UserId,
  communityId: CommunityId,
): SubscriptionSnapshot {
  if (inspectSubscription(before, userId, communityId)) return before;
  return {
    communities: before.communities,
    subscriptions: [...before.subscriptions, { userId, communityId }],
  };
}

/** Read-only observation; missing community throws Error without changing input. */
export function inspectSubscription(
  snapshot: SubscriptionSnapshot,
  userId: UserId,
  communityId: CommunityId,
): boolean {
  if (!snapshot.communities.has(communityId)) throw new Error('Community does not exist');
  return snapshot.subscriptions.some(pair =>
    pair.userId === userId && pair.communityId === communityId);
}

// @relation(DD-006, scope=range_end)
// @relation(RN-022, scope=range_end)
// @relation(RN-016, scope=range_end)
// @relation(RN-003, scope=range_end)
// @relation(RF-002, scope=range_end)
