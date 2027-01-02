import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity } from './communities.ts';
import { incorporateEvent, scheduleEvent } from './events.ts';
import { expressEventInterest as add, inspectEventInterest as inspect } from './event-interest.ts';
import type { EventInterestSnapshot } from './event-interest.ts';
import type { SubscriptionSnapshot } from './subscriptions.ts';
import type { SocialSpaceSnapshot } from './social-spaces.ts';

// @relation(RF-005, scope=range_start)
// @relation(RF-017, scope=range_start)
// @relation(RN-020, scope=range_start)
// @relation(RN-021, scope=range_start)
// @relation(RN-022, scope=range_start)
// @relation(DD-006, scope=range_start)
// Manually derived from event-interest.feature and event-interest.yaml.
function empty(): EventInterestSnapshot & Pick<SubscriptionSnapshot, 'subscriptions'> & Pick<SocialSpaceSnapshot, 'spaces'> {
  const communities = createCommunity(new Map(), 'community', 'music');
  const first = incorporateEvent({ communities, events: new Map() }, 'indie', 'community', 'concert', {actorId: 'bot', kind: 'automated-agent'});
  const events = incorporateEvent(first, 'cinema', 'community', 'film', {actorId: 'human', kind: 'user'});
  return { ...scheduleEvent(events, 'cinema', {start: 1, end: 2}, 0), interests: [],
    subscriptions: [{userId: 'other', communityId: 'community'}],
    spaces: new Map([['space', {eventId: 'cinema', provenance: {actorId: 'creator', kind: 'user'}}]]) };
}

const pairs = [
  { userId: 'alice', eventId: 'indie' },
  { userId: 'alice', eventId: 'cinema' },
  { userId: 'bob', eventId: 'indie' },
  { userId: 'bob', eventId: 'cinema' },
];

test('Follow an unscheduled event without other relations', () => {
  const { subscriptions, spaces, ...before } = empty();
  const original = structuredClone(before);
  const after = add(before, 'alice', 'indie');
  assert.equal(inspect(after, 'alice', 'indie'), true);
  assert.deepEqual(after.interests, [pairs[0]]);
  assert.deepEqual({...after, interests: []}, {...original, interests: []});
  assert.deepEqual(before, original);
  // Only the relation is modeled: no production participation/access enforcement.
  assert.deepEqual(Object.keys(after).sort(), ['communities', 'events', 'interests']);
});

test('Repeated event interest succeeds unchanged', () => {
  const before = add(add(empty(), 'bob', 'cinema'), 'alice', 'indie');
  const original = structuredClone(before);
  let after = before;
  for (let repeat = 0; repeat < 5; repeat++) {
    after = add(after, 'alice', 'indie');
    assert.deepEqual(after, original);
    assert.equal(after.interests.filter(p => p.userId === 'alice' && p.eventId === 'indie').length, 1);
    assert.equal(inspect(after, 'alice', 'indie'), true);
    assert.equal(inspect(after, 'bob', 'cinema'), true);
    assert.deepEqual(before, original);
  }
});

test('Users and events have independent interests', () => {
  const first = add(empty(), 'alice', 'indie');
  const original = structuredClone(first);
  const after = add(add(first, 'alice', 'cinema'), 'bob', 'indie');
  const saved = structuredClone(after);
  for (let repeat = 0; repeat < 3; repeat++) {
    for (const [index, pair] of pairs.entries()) {
      assert.equal(inspect(after, pair.userId, pair.eventId), index < 3);
    }
    assert.deepEqual(after, saved);
  }
  assert.deepEqual(first, original);
  assert.deepEqual(after.communities, first.communities);
});

test('set union, uniqueness, frames and idempotence across every two-by-two snapshot', () => {
  for (let mask = 0; mask < 16; mask++) for (const requested of pairs) {
    const before: EventInterestSnapshot = {
      ...empty(), interests: pairs.filter((_, bit) => mask & (1 << bit)),
    };
    const original = structuredClone(before);
    const alreadyPresent = original.interests.some(p =>
      p.userId === requested.userId && p.eventId === requested.eventId);
    const after = add(before, requested.userId, requested.eventId);
    assert.equal(after.interests.length, before.interests.length + (alreadyPresent ? 0 : 1));
    for (const pair of pairs) {
      const wasPresent = original.interests.some(p => p.userId === pair.userId && p.eventId === pair.eventId);
      assert.equal(inspect(after, pair.userId, pair.eventId), pair === requested || wasPresent);
      assert.ok(after.interests.filter(p => p.userId === pair.userId && p.eventId === pair.eventId).length <= 1);
    }
    assert.deepEqual({...after, interests: []}, {...original, interests: []});
    assert.deepEqual(before, original);
    const saved = structuredClone(after);
    assert.deepEqual(add(after, requested.userId, requested.eventId), saved);
    assert.deepEqual(after, saved);
  }
});

test('Opaque and empty identities remain distinct', () => {
  let snapshot: EventInterestSnapshot = {communities: createCommunity(new Map(), '', ''), events: new Map(), interests: []};
  for (const id of ['', 'b:c', 'c', '__proto__']) snapshot = {...incorporateEvent(snapshot, id, '', '', {actorId: '', kind: 'user'}), interests: snapshot.interests};
  const before = structuredClone(snapshot);
  for (const [user, event] of [['', ''], ['a', 'b:c'], ['a:b', 'c'], ['', '__proto__']]) snapshot = add(snapshot, user, event);
  assert.equal(snapshot.interests.length, 4);
  assert.equal(inspect(snapshot, '', ''), true);
  assert.equal(inspect(snapshot, 'a', 'c'), false);
  assert.equal(inspect(snapshot, 'a:b', 'b:c'), false);
  const saved = structuredClone(snapshot);
  assert.deepEqual(add(snapshot, '', ''), saved);
  assert.deepEqual(snapshot, saved);
  assert.equal(before.interests.length, 0);
});

test('Reject interest operations for nonexistent events', () => {
  for (const before of [{communities: new Map(), events: new Map(), interests: []}, empty(), add(empty(), 'alice', 'indie')]) {
    for (const operation of [add, inspect]) for (const id of ['', 'missing', '__proto__']) {
      const prior = structuredClone(before);
      assert.throws(() => operation(before, '', id), error => error instanceof Error && error.constructor === Error);
      assert.deepEqual(before, prior);
    }
  }
});
// @relation(DD-006, scope=range_end)
// @relation(RN-022, scope=range_end)
// @relation(RN-021, scope=range_end)
// @relation(RN-020, scope=range_end)
// @relation(RF-017, scope=range_end)
// @relation(RF-005, scope=range_end)
