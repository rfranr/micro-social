import type { CommunityId, CommunitySnapshot } from './communities';

// @relation(RF-010, scope=range_start)
// @relation(RF-004, scope=range_start)

/** UTC Unix epoch milliseconds; Number.isSafeInteger is an input precondition. */
export type EventInstant = number;

/** Required interval for this scheduling slice, not all future event types. */
export interface EventSchedule {
  readonly start: EventInstant;
  readonly end: EventInstant;
}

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
  readonly schedule?: EventSchedule;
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

/**
 * @see ../docs/domain/policies.md#event-scheduling-contract
 * Requires valid state, an existing unscheduled event and external eligibility.
 * All three instants are safe integers; start > reference and end > start.
 * Adds only the target schedule; preserves all other data and input snapshots.
 * Temporal inequalities apply at this call, not as time-dependent state invariants.
 * Invalid inputs, repeats, rescheduling and cancellation are outside the contract.
 */
export function scheduleEvent(
  before: EventSnapshot,
  id: EventId,
  schedule: EventSchedule,
  reference: EventInstant,
): EventSnapshot {
  // reference participates in the admissibility precondition, not stored state.
  // No clock read or validation/error policy is part of this partial contract.
  const events = new Map(before.events);
  events.set(id, {
    ...before.events.get(id)!,
    schedule: { start: schedule.start, end: schedule.end },
  });
  return { communities: before.communities, events };
}

// @relation(RF-010, scope=range_end)
