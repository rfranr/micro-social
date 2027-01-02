import type { EventId, EventSnapshot } from './events';
import type { EventInterestSnapshot } from './event-interest';
import type { SocialSpaceSnapshot } from './social-spaces';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)

export type EventRemovalSnapshot = EventInterestSnapshot & Pick<SocialSpaceSnapshot, 'spaces'>;

/**
 * @see ../../model/specification/events.md#completed-event-removal-contract
 * Explicit removal only: no clock or automatic lifecycle behavior. Requires an
 * existing scheduled event, a safe-integer reference at/after its end, and no
 * associated social spaces. Any rejection throws plain Error without mutation.
 * Success removes the event and its interest pairs; all other supplied state
 * and input snapshots are preserved.
 */
export function removeCompletedEvent<T extends EventRemovalSnapshot>(
  before: T, id: EventId, referenceTime: number,
): T {
  const event = before.events.get(id);
  if (!event?.schedule || !Number.isSafeInteger(referenceTime) ||
      referenceTime < event.schedule.end ||
      [...before.spaces.values()].some(space => space.eventId === id)) {
    throw new Error('Invalid completed-event removal request');
  }
  const events = new Map(before.events);
  events.delete(id);
  return {
    ...before,
    events,
    interests: before.interests.filter(interest => interest.eventId !== id),
  };
}

// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
