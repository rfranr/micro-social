import type { EventInterestSnapshot } from './event-interest.ts';
import type { ParticipationSnapshot } from './social-space-participation.ts';
import type { AccessSnapshot } from './restricted-access.ts';
import type { SocialSpaceId } from './social-spaces.ts';
import type { UserId } from './subscriptions.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)
// @relation(DD-005, scope=range_start)

/** Aggregate only: no retained context identities or relationships. */
export interface IndividualHistorySummary {
  readonly userId: UserId;
  readonly removedSocialSpaceCount: number;
}

export type EphemeralContextSnapshot = EventInterestSnapshot & ParticipationSnapshot & AccessSnapshot & {
  readonly subscriptions: readonly unknown[];
  readonly history: readonly IndividualHistorySummary[];
};

/**
 * Explicit context removal. Caller readiness and authorization are unverified.
 * Requires the target space and its associated event, and rejects if a hierarchy
 * node has the target as parent. Removes only target-owned relations and node;
 * does not cascade. Atomically increments aggregate history for current unique
 * participants; invalid affected counters and overflow reject. Otherwise valid
 * snapshots (including unique summary users) remain caller obligations.
 * All rejections are plain Error and leave input unchanged.
 */
export function removeSocialSpace<T extends EphemeralContextSnapshot>(before: T, id: SocialSpaceId): T {
  const space = before.spaces.get(id);
  if (!space || !before.events.has(space.eventId) ||
      [...before.hierarchy.values()].some(node => node.parent === id)) {
    throw new Error('Invalid social-space removal request');
  }
  const history = before.history.map(summary => ({ ...summary }));
  for (const userId of before.participation.get(id) ?? []) {
    const index = history.findIndex(summary => summary.userId === userId);
    const count = index < 0 ? 0 : history[index].removedSocialSpaceCount;
    if (!Number.isSafeInteger(count) || count < 0 || count === Number.MAX_SAFE_INTEGER) {
      throw new Error('Invalid or overflowing individual history count');
    }
    const summary = { userId, removedSocialSpaceCount: count + 1 };
    if (index < 0) history.push(summary);
    else history[index] = summary;
  }
  const spaces = new Map(before.spaces);
  spaces.delete(id);
  const participation = new Map(before.participation);
  participation.delete(id);
  const invitations = new Map(before.invitations);
  invitations.delete(id);
  const accessPolicies = new Map(before.accessPolicies);
  accessPolicies.delete(id);
  const directOwners = new Map(before.directOwners);
  directOwners.delete(id);
  const hierarchy = new Map(before.hierarchy);
  hierarchy.delete(id);
  return { ...before, spaces, participation, invitations, accessPolicies, directOwners, hierarchy, history };
}

// @relation(DD-005, scope=range_end)
// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
