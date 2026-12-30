import type { CommunityId, CommunitySnapshot } from './communities';

// @relation(RF-004, scope=range_start)

export type EventId = string;

/** Opaque provenance only; implies neither ownership nor authorization. */
export interface EventProvenance {
  readonly actorId: string;
  readonly kind: 'user' | 'automated-agent';
}

/** Single-community projection for this iteration, not a global association rule. */
export interface IncorporatedEvent {
  readonly communityId: CommunityId;
  readonly description: string;
  readonly provenance: EventProvenance;
}

export interface EventSnapshot {
  readonly communities: CommunitySnapshot;
  readonly events: ReadonlyMap<EventId, IncorporatedEvent>;
}

/**
 * @see ../docs/domain/policies.md#event-incorporation-contracts
 * Requires valid state, a fresh identity, existing community and eligible request.
 * Adds only that event, retaining provenance; preserves input and communities.
 * No social space, ownership, authorization or schedule is established.
 */
export function incorporateEvent(
  before: EventSnapshot,
  id: EventId,
  communityId: CommunityId,
  description: string,
  provenance: EventProvenance,
): EventSnapshot {
  const events = new Map(before.events);
  events.set(id, { communityId, description, provenance: { ...provenance } });
  return { communities: before.communities, events };
}

// @relation(RF-004, scope=range_end)
