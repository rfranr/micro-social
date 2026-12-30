import type { EventId, EventProvenance, EventSnapshot } from './events';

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
}

/** Distinct space IDs remain distinct even with the same event and creator. */
export interface SocialSpaceSnapshot extends EventSnapshot {
  readonly spaces: ReadonlyMap<SocialSpaceId, SocialSpace>;
}

/**
 * @see ../docs/domain/policies.md#social-space-creation-contract
 * Requires otherwise valid state, actor kind and external eligibility.
 * Duplicate space ID or nonexistent event throws plain Error without input changes.
 * Adds only the requested space; preserves all prior data and input snapshots.
 * Both actor kinds use this operation; organizers are users, not a new actor kind.
 * Creation is not opening. No schedule prerequisite or automatic trigger is implied.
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

// @relation(DD-002, scope=range_end)
// @relation(RN-007, scope=range_end)
// @relation(RN-005, scope=range_end)
// @relation(RN-004, scope=range_end)
// @relation(RF-012, scope=range_end)
// @relation(RN-006, scope=range_end)
// @relation(RF-011, scope=range_end)
