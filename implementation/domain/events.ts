import type { CommunityId, CommunitySnapshot } from './communities';

// @relation(RF-010, scope=range_start)
// @relation(RF-004, scope=range_start)

/** UTC Unix epoch milliseconds; scheduleEvent enforces Number.isSafeInteger. */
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
 * @see ../../model/domain/policies.md#event-incorporation-contracts
 * Requires otherwise valid state, actor kind and external eligibility.
 * Duplicate event ID or nonexistent community throws plain Error without input changes.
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
  if (before.events.has(id) || !before.communities.has(communityId)) {
    throw new Error('Invalid event incorporation request');
  }
  const events = new Map(before.events);
  events.set(id, { communityId, description, provenance: { ...provenance } });
  return { communities: before.communities, events };
}

// @relation(RF-004, scope=range_end)

/**
 * @see ../../model/domain/policies.md#event-scheduling-contract
 * Requires otherwise valid state and external eligibility.
 * Rejects missing/already scheduled targets and inadmissible temporal values
 * with Error, without changing any input state. All three instants must be safe
 * integers, with start > reference and end > start.
 * Adds only the target schedule; preserves all other data and input snapshots.
 * Temporal inequalities apply at this call, not as time-dependent state invariants.
 * Rescheduling is rejected; cancellation and other invalid-state policies remain outside scope.
 */
export function scheduleEvent(
  before: EventSnapshot,
  id: EventId,
  schedule: EventSchedule,
  reference: EventInstant,
): EventSnapshot {
  const target = before.events.get(id);
  if (!target || target.schedule !== undefined ||
      ![reference, schedule.start, schedule.end].every(Number.isSafeInteger) ||
      schedule.start <= reference || schedule.end <= schedule.start) {
    throw new Error('Invalid scheduling request');
  }
  const events = new Map(before.events);
  events.set(id, {
    ...before.events.get(id)!,
    schedule: { start: schedule.start, end: schedule.end },
  });
  return { communities: before.communities, events };
}

// @relation(RF-010, scope=range_end)
