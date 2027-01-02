import { inspectCapabilityComposition, type CapabilityId } from './capabilities.ts';
import type { AccessSnapshot } from './restricted-access.ts';
import { inspectAccessEligibility } from './restricted-access.ts';
import type { SocialSpaceId } from './social-spaces.ts';
import type { UserId } from './subscriptions.ts';

// @relation(RF-006, scope=range_start)
// @relation(RN-016, scope=range_start)
// @relation(RN-017, scope=range_start)
// @relation(RN-018, scope=range_start)
// @relation(RN-022, scope=range_start)
// @relation(DD-002, scope=range_start)
// @relation(DD-003, scope=range_start)
// @relation(DD-006, scope=range_start)
// @relation(DD-007, scope=range_start)

/** Each nested set represents unique user participation in one space. */
export interface ParticipationSnapshot extends AccessSnapshot {
  readonly participation: ReadonlyMap<SocialSpaceId, ReadonlySet<UserId>>;
}

/** Explicit join requires an existing opened space and current local access. */
export function joinSocialSpace<T extends ParticipationSnapshot>(
  before: T, space: SocialSpaceId, user: UserId,
): T {
  const target = before.spaces.get(space);
  if (!target || target.openedAt === undefined || !inspectAccessEligibility(before, space, user)) {
    throw new Error('User is not eligible to join this Social Space');
  }
  const current = before.participation.get(space) ?? new Set<UserId>();
  if (current.has(user)) return before;
  const participants = new Map(before.participation);
  participants.set(space, new Set([...current, user]));
  return { ...before, participation: participants };
}

/** Leave requires an existing space; an absent pair is an idempotent no-op. */
export function leaveSocialSpace<T extends ParticipationSnapshot>(
  before: T, space: SocialSpaceId, user: UserId,
): T {
  if (!before.spaces.has(space)) throw new Error('Social Space does not exist');
  const current = before.participation.get(space);
  if (!current?.has(user)) return before;
  const participants = new Map(before.participation);
  const next = new Set(current);
  next.delete(user);
  if (next.size === 0) participants.delete(space);
  else participants.set(space, next);
  return { ...before, participation: participants };
}

/**
 * Guard for a contextual capability invocation; concrete capability behavior is
 * outside this model. Every check uses current access and derived effective state.
 * Owner identity has no bypass. Rejection is a plain Error without state changes.
 */
export function assertContextualCapabilityUse(
  snapshot: ParticipationSnapshot,
  space: SocialSpaceId,
  user: UserId,
  capability: CapabilityId,
): void {
  if (!snapshot.spaces.has(space) ||
      !snapshot.participation.get(space)?.has(user) ||
      !inspectAccessEligibility(snapshot, space, user) ||
      !inspectCapabilityComposition(snapshot.hierarchy, space).effective.has(capability)) {
    throw new Error('User is not eligible to use this contextual capability');
  }
}

// @relation(DD-007, scope=range_end)
// @relation(DD-006, scope=range_end)
// @relation(DD-003, scope=range_end)
// @relation(DD-002, scope=range_end)
// @relation(RN-022, scope=range_end)
// @relation(RN-018, scope=range_end)
// @relation(RN-017, scope=range_end)
// @relation(RN-016, scope=range_end)
// @relation(RF-006, scope=range_end)
