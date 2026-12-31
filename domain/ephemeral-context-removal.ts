import type { EventInterestSnapshot } from './event-interest.ts';
import type { ParticipationSnapshot } from './social-space-participation.ts';
import type { AccessSnapshot } from './restricted-access.ts';
import type { SocialSpaceId } from './social-spaces.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)

export type EphemeralContextSnapshot = EventInterestSnapshot & ParticipationSnapshot & AccessSnapshot & {
  readonly subscriptions: readonly unknown[];
  readonly history: readonly unknown[];
};

/**
 * Explicit context removal. Caller readiness and authorization are unverified.
 * Requires the target space and its associated event, and rejects if a hierarchy
 * node has the target as parent. Removes only target-owned relations and node;
 * does not cascade. All rejections are plain Error and leave input unchanged.
 */
export function removeSocialSpace<T extends EphemeralContextSnapshot>(before: T, id: SocialSpaceId): T {
  const space = before.spaces.get(id);
  if (!space || !before.events.has(space.eventId) ||
      [...before.hierarchy.values()].some(node => node.parent === id)) {
    throw new Error('Invalid social-space removal request');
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
  return { ...before, spaces, participation, invitations, accessPolicies, directOwners, hierarchy };
}

// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
