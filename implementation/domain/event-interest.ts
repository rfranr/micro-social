import type { EventId, EventSnapshot } from './events';
import type { UserId } from './subscriptions';

// @relation(RF-005, scope=range_start)
// @relation(RF-017, scope=range_start)
// @relation(RN-020, scope=range_start)
// @relation(RN-021, scope=range_start)
// @relation(RN-022, scope=range_start)
// @relation(DD-006, scope=range_start)

/** Expressing interest and following are the same relation. */
export interface EventInterest {
  readonly userId: UserId;
  readonly eventId: EventId;
}

/** Caller guarantees otherwise valid state: unique pairs and existing references. */
export interface EventInterestSnapshot extends EventSnapshot {
  readonly interests: readonly EventInterest[];
}

/**
 * @see ../../model/domain/policies.md#event-interest-contract
 * Adds only the requested pair; repeated interest succeeds unchanged.
 * No subscription, participation, schedule or space is required.
 * Missing event throws plain Error without changing input. Otherwise valid
 * snapshots, readonly use and external eligibility are unverified caller duties.
 * Spread preserves unrelated snapshot fields, including independently supplied
 * subscriptions/spaces; no participation or lifecycle operation is introduced.
 */
export function expressEventInterest<T extends EventInterestSnapshot>(
  before: T, userId: UserId, eventId: EventId,
): T {
  if (inspectEventInterest(before, userId, eventId)) return before;
  return { ...before, interests: [...before.interests, { userId, eventId }] };
}

/** Read-only pair observation; missing event throws plain Error unchanged. */
export function inspectEventInterest(
  snapshot: EventInterestSnapshot, userId: UserId, eventId: EventId,
): boolean {
  if (!snapshot.events.has(eventId)) throw new Error('Event does not exist');
  return snapshot.interests.some(pair => pair.userId === userId && pair.eventId === eventId);
}

// @relation(DD-006, scope=range_end)
// @relation(RN-022, scope=range_end)
// @relation(RN-021, scope=range_end)
// @relation(RN-020, scope=range_end)
// @relation(RF-017, scope=range_end)
// @relation(RF-005, scope=range_end)
