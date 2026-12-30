import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity } from './communities.ts';
import { incorporateEvent, scheduleEvent } from './events.ts';
import { removeCompletedEvent } from './event-removal.ts';
import { createSocialSpace } from './social-spaces.ts';
import type { EventRemovalSnapshot } from './event-removal.ts';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)
function setup(): EventRemovalSnapshot & { subscriptions: { readonly userId: string; readonly communityId: string }[] } {
  const communities = createCommunity(new Map(), 'community', 'theme');
  let events = incorporateEvent({ communities, events: new Map() }, 'done', 'community', 'completed', { actorId: 'host', kind: 'user' }).events;
  events = incorporateEvent({ communities, events }, 'later', 'community', 'unrelated', { actorId: 'bot', kind: 'automated-agent' }).events;
  events = scheduleEvent({ communities, events }, 'done', { start: 10, end: 20 }, 0).events;
  events = scheduleEvent({ communities, events }, 'later', { start: 30, end: 40 }, 0).events;
  const interests = [{ userId: 'alice', eventId: 'done' }, { userId: 'bob', eventId: 'later' }];
  const subscriptions = [{ userId: 'alice', communityId: 'community' }];
  return { communities, events, interests, spaces: new Map(), subscriptions };
}

test('Remove an ended scheduled event and its interests', () => {
  const before = setup();
  const history = { userId: 'alice', summary: 'retained' };
  const enriched = { ...before, history };
  const original = structuredClone(enriched);
  const after = removeCompletedEvent(enriched, 'done', 20);
  assert.equal(after.events.has('done'), false);
  assert.deepEqual(after.interests, [{ userId: 'bob', eventId: 'later' }]);
  assert.deepEqual(after.events.get('later'), original.events.get('later'));
  assert.deepEqual(after.communities, original.communities);
  assert.deepEqual(after.subscriptions, original.subscriptions);
  assert.deepEqual(after.spaces, original.spaces);
  assert.deepEqual(after.history, history);
  assert.deepEqual(enriched, original);
});

test('Reject an ineligible event removal', () => {
  const scheduled = setup();
  const unscheduled = { ...scheduled, events: new Map(scheduled.events) };
  unscheduled.events.set('open', { communityId: 'community', description: 'open', provenance: { actorId: 'host', kind: 'user' } });
  const withSpace = createSocialSpace(scheduled, 'space', 'done', { actorId: 'host', kind: 'user' });
  const cases: Array<[EventRemovalSnapshot, string, number]> = [
    [scheduled, 'missing', 20], [unscheduled, 'open', 20],
    [scheduled, 'done', 19], [scheduled, 'done', NaN], [scheduled, 'done', Infinity],
    [scheduled, 'done', 1.5], [withSpace, 'done', 20],
  ];
  for (const [before, id, reference] of cases) {
    const original = structuredClone(before);
    assert.throws(() => removeCompletedEvent(before, id, reference), { name: 'Error' });
    assert.deepEqual(before, original);
  }
});

// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
