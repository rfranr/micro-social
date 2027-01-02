import type { SocialSpaceId, SocialSpaceSnapshot } from './social-spaces.ts';
import type { UserId } from './subscriptions.ts';
import { hasLocalConfigurationAuthority } from './ownership.ts';
import type { Owner, OwnershipSnapshot } from './ownership.ts';

// @relation(RF-018, scope=range_start)
// @relation(RN-026, scope=range_start)
// @relation(DD-007, scope=range_start)

export type AccessPolicy = 'open' | 'invitation-only';
export type InvitationStatus = 'pending' | 'accepted';

/** Explicit local policies; the ownership hierarchy is not a policy hierarchy. */
export interface AccessSnapshot extends OwnershipSnapshot, Pick<SocialSpaceSnapshot, 'spaces'> {
  readonly accessPolicies: ReadonlyMap<SocialSpaceId, AccessPolicy>;
  readonly invitations: ReadonlyMap<SocialSpaceId, ReadonlyMap<UserId, InvitationStatus>>;
}

function requireSpace(snapshot: AccessSnapshot, space: SocialSpaceId): void {
  if (!snapshot.spaces.has(space)) throw new Error('Social Space does not exist');
}

function requireManager(snapshot: AccessSnapshot, space: SocialSpaceId, actor: Owner): void {
  requireSpace(snapshot, space);
  if (!hasLocalConfigurationAuthority(snapshot, space, actor)) {
    throw new Error('Actor has no invitation management authority');
  }
}

/** Read-only eligibility, not participation; no owner bypass or ancestor policies. */
export function inspectAccessEligibility(
  snapshot: AccessSnapshot, space: SocialSpaceId, user: UserId,
): boolean {
  requireSpace(snapshot, space);
  return snapshot.accessPolicies.get(space) !== 'invitation-only' ||
    snapshot.invitations.get(space)?.get(user) === 'accepted';
}

function setInvitation<T extends AccessSnapshot>(
  before: T, space: SocialSpaceId, user: UserId, status: InvitationStatus | undefined,
): T {
  if (before.invitations.get(space)?.get(user) === status) return before;
  const local = new Map(before.invitations.get(space));
  if (status === undefined) local.delete(user);
  else local.set(user, status);
  const invitations = new Map(before.invitations);
  if (local.size === 0) invitations.delete(space);
  else invitations.set(space, local);
  return { ...before, invitations };
}

/** Effective owners may issue user invitations; repeats never downgrade accepted access. */
export function issueInvitation<T extends AccessSnapshot>(
  before: T, space: SocialSpaceId, actor: Owner, user: UserId,
): T {
  requireManager(before, space, actor);
  return setInvitation(before, space, user, before.invitations.get(space)?.get(user) ?? 'pending');
}

/** No target-user parameter: the authenticated identity is an external responsibility. */
export function acceptInvitation<T extends AccessSnapshot>(
  before: T, space: SocialSpaceId, actor: Owner,
): T {
  requireSpace(before, space);
  if (actor.kind !== 'user' || !before.invitations.get(space)?.has(actor.actorId)) {
    throw new Error('User has no invitation to accept');
  }
  return setInvitation(before, space, actor.actorId, 'accepted');
}

/** Removes pending invitations or accepted access; absent invitation is a successful no-op. */
export function revokeInvitation<T extends AccessSnapshot>(
  before: T, space: SocialSpaceId, actor: Owner, user: UserId,
): T {
  requireManager(before, space, actor);
  return setInvitation(before, space, user, undefined);
}

// @relation(DD-007, scope=range_end)
// @relation(RN-026, scope=range_end)
// @relation(RF-018, scope=range_end)
