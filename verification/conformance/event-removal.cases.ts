import { createCommunity } from '../../implementation/domain/communities.ts';
import { incorporateEvent, scheduleEvent } from '../../implementation/domain/events.ts';
import { createSocialSpace } from '../../implementation/domain/social-spaces.ts';
import type { IndividualHistorySummary } from '../../implementation/domain/ephemeral-context-removal.ts';
import type { EventRemovalSnapshot } from '../../implementation/domain/event-removal.ts';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)

export type EventRemovalTestSnapshot = EventRemovalSnapshot & {
  readonly subscriptions: readonly { readonly userId: string; readonly communityId: string }[];
  readonly history: readonly IndividualHistorySummary[];
};

export interface EventRemovalCase {
  readonly name: string;
  readonly expected: 'remove' | 'reject';
  readonly before: EventRemovalTestSnapshot;
  readonly id: string;
  readonly referenceTime: number;
}

function base(): EventRemovalTestSnapshot {
  const communities = createCommunity(new Map(), 'community', 'theme');
  let events = incorporateEvent({ communities, events: new Map() }, 'done', 'community', 'completed', { actorId: 'host', kind: 'user' }).events;
  events = incorporateEvent({ communities, events }, 'other', 'community', 'retained', { actorId: 'agent', kind: 'automated-agent' }).events;
  events = scheduleEvent({ communities, events }, 'done', { start: 10, end: 20 }, 0).events;
  events = scheduleEvent({ communities, events }, 'other', { start: 30, end: 40 }, 0).events;
  return {
    communities, events,
    interests: [{ userId: 'alice', eventId: 'done' }, { userId: 'bob', eventId: 'other' }],
    spaces: new Map(),
    subscriptions: [{ userId: 'alice', communityId: 'community' }],
    history: [{ userId: 'alice', removedSocialSpaceCount: 2 }],
  };
}

const standard = base();
const unscheduled: EventRemovalTestSnapshot = {
  ...standard,
  events: new Map([...standard.events, ['open', {
    communityId: 'community', description: 'open', provenance: { actorId: 'host', kind: 'user' as const },
  }]]),
};
const withSpace: EventRemovalTestSnapshot = {
  ...createSocialSpace(standard, 'space', 'done', { actorId: 'host', kind: 'user' }),
  interests: standard.interests,
  subscriptions: standard.subscriptions,
  history: standard.history,
};

export const EVENT_REMOVAL_CASES: readonly EventRemovalCase[] = [
  { name: 'inclusive end boundary', expected: 'remove', before: standard, id: 'done', referenceTime: 20 },
  { name: 'later safe-integer reference boundary', expected: 'remove', before: standard, id: 'done', referenceTime: Number.MAX_SAFE_INTEGER },
  { name: 'missing event', expected: 'reject', before: standard, id: 'missing', referenceTime: 20 },
  { name: 'unscheduled event', expected: 'reject', before: unscheduled, id: 'open', referenceTime: 20 },
  { name: 'event not yet ended', expected: 'reject', before: standard, id: 'done', referenceTime: 19 },
  { name: 'fractional reference', expected: 'reject', before: standard, id: 'done', referenceTime: 19.5 },
  { name: 'unsafe reference', expected: 'reject', before: standard, id: 'done', referenceTime: Number.MAX_SAFE_INTEGER + 1 },
  { name: 'NaN reference', expected: 'reject', before: standard, id: 'done', referenceTime: Number.NaN },
  { name: 'infinite reference', expected: 'reject', before: standard, id: 'done', referenceTime: Number.POSITIVE_INFINITY },
  { name: 'associated social space', expected: 'reject', before: withSpace, id: 'done', referenceTime: 20 },
];

// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
