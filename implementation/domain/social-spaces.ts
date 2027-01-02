import type { EventId, EventProvenance, EventSnapshot } from './events';

// @relation(RF-013, scope=range_start)
// @relation(RF-011, scope=range_start)
// @relation(RN-006, scope=range_start)
// @relation(RF-012, scope=range_start)
// @relation(RN-004, scope=range_start)
// @relation(RN-005, scope=range_start)
// @relation(RN-007, scope=range_start)
// @relation(DD-002, scope=range_start)

export type SocialSpaceId = string;

/** Creator provenance is independent of event provenance, ownership and authority. */
export interface SocialSpace {
  readonly eventId: EventId;
  readonly provenance: EventProvenance;
  readonly openedAt?: number;
}

/** Distinct space IDs remain distinct even with the same event and creator. */
export interface SocialSpaceSnapshot extends EventSnapshot {
  readonly spaces: ReadonlyMap<SocialSpaceId, SocialSpace>;
}

/**
 * @see ../../model/domain/policies.md#social-space-creation-contract
 * Requires otherwise valid state, actor kind and external eligibility.
 * Duplicate space ID or nonexistent event throws plain Error without input changes.
 * Adds only the requested space; preserves all prior data and input snapshots.
 * Both actor kinds use this operation; organizers are users, not a new actor kind.
 * Creation does not open a space. Opening is a separate explicit operation.
 * Other invalid inputs remain outside this partial contract.
 */
export function createSocialSpace(
  before: SocialSpaceSnapshot,
  id: SocialSpaceId,
  eventId: EventId,
  provenance: EventProvenance,
): SocialSpaceSnapshot {
  if (before.spaces.has(id) || !before.events.has(eventId)) {
    throw new Error('Invalid social-space creation request');
  }
  const spaces = new Map(before.spaces);
  spaces.set(id, { eventId, provenance: { ...provenance } });
  return { communities: before.communities, events: before.events, spaces };
}

/**
 * @see ../../model/domain/policies.md#social-space-opening-contract
 * Requires an existing closed space, an associated scheduled event, and a
 * safe-integer instant strictly before occurrence start. Rejects each failed
 * condition with plain Error before changing state. No system clock is read.
 * Returns a snapshot changing only the target's openedAt; preserves all input,
 * event, community, other-space and creator-provenance data.
 */
export function openSocialSpace(
  before: SocialSpaceSnapshot,
  id: SocialSpaceId,
  openedAt: number,
): SocialSpaceSnapshot {
  const space = before.spaces.get(id);
  const event = space && before.events.get(space.eventId);
  if (!space || !event?.schedule || space.openedAt !== undefined ||
      !Number.isSafeInteger(openedAt) || openedAt >= event.schedule.start) {
    throw new Error('Invalid social-space opening request');
  }
  const spaces = new Map(before.spaces);
  spaces.set(id, { ...space, openedAt });
  return { communities: before.communities, events: before.events, spaces };
}

// @relation(DD-002, scope=range_end)
// @relation(RN-007, scope=range_end)
// @relation(RN-005, scope=range_end)
// @relation(RN-004, scope=range_end)
// @relation(RF-012, scope=range_end)
// @relation(RN-006, scope=range_end)
// @relation(RF-011, scope=range_end)
// @relation(RF-013, scope=range_end)
