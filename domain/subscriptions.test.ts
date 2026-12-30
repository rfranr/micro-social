import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity } from './communities.ts';
import { subscribeToCommunity as subscribe, inspectSubscription as inspect } from './subscriptions.ts';
import type { SubscriptionSnapshot } from './subscriptions.ts';

// @relation(RF-002, scope=range_start)
// @relation(RN-003, scope=range_start)
// @relation(RN-016, scope=range_start)
// @relation(RN-022, scope=range_start)
// @relation(DD-006, scope=range_start)

// Manually derived from subscriptions.feature and subscriptions.yaml.
function empty(): SubscriptionSnapshot {
  const indie = createCommunity(new Map(), 'indie', 'music');
  return { communities: createCommunity(indie, 'cinema', 'music'), subscriptions: [] };
}

const pairs = [
  { userId: 'alice', communityId: 'indie' },
  { userId: 'alice', communityId: 'cinema' },
  { userId: 'bob', communityId: 'indie' },
  { userId: 'bob', communityId: 'cinema' },
];

test('Subscribe to an eventless community without participation', () => {
  const before = empty();
  const original = structuredClone(before);
  const after = subscribe(before, 'alice', 'indie');
  assert.equal(inspect(after, 'alice', 'indie'), true);
  assert.deepEqual(after.subscriptions, [pairs[0]]);
  assert.deepEqual(after.communities, original.communities);
  assert.deepEqual(before, original);
  // Only the relation is modeled: no production participation/access enforcement.
  assert.deepEqual(Object.keys(after).sort(), ['communities', 'subscriptions']);
});

test('Repeated subscription succeeds without changing domain state', () => {
  const before = subscribe(subscribe(empty(), 'bob', 'cinema'), 'alice', 'indie');
  const original = structuredClone(before);
  let after = before;
  for (let repeat = 0; repeat < 5; repeat++) {
    after = subscribe(after, 'alice', 'indie');
    assert.deepEqual(after, original);
    assert.equal(after.subscriptions.filter(p => p.userId === 'alice' && p.communityId === 'indie').length, 1);
    assert.equal(inspect(after, 'alice', 'indie'), true);
    assert.equal(inspect(after, 'bob', 'cinema'), true);
    assert.deepEqual(before, original);
  }
});

test('Users and communities have independent subscriptions', () => {
  const first = subscribe(empty(), 'alice', 'indie');
  const original = structuredClone(first);
  const after = subscribe(subscribe(first, 'alice', 'cinema'), 'bob', 'indie');
  const saved = structuredClone(after);
  for (let repeat = 0; repeat < 3; repeat++) {
    for (const [index, pair] of pairs.entries()) {
      assert.equal(inspect(after, pair.userId, pair.communityId), index < 3);
    }
    assert.deepEqual(after, saved);
  }
  assert.deepEqual(first, original);
  assert.deepEqual(after.communities, first.communities);
});

test('set union, uniqueness, frames and idempotence across every two-by-two snapshot', () => {
  for (let mask = 0; mask < 16; mask++) for (const requested of pairs) {
    const before: SubscriptionSnapshot = {
      ...empty(), subscriptions: pairs.filter((_, bit) => mask & (1 << bit)),
    };
    const original = structuredClone(before);
    const alreadyPresent = original.subscriptions.some(p =>
      p.userId === requested.userId && p.communityId === requested.communityId);
    const after = subscribe(before, requested.userId, requested.communityId);
    assert.equal(after.subscriptions.length, before.subscriptions.length + (alreadyPresent ? 0 : 1));
    for (const pair of pairs) {
      const wasPresent = original.subscriptions.some(p => p.userId === pair.userId && p.communityId === pair.communityId);
      assert.equal(inspect(after, pair.userId, pair.communityId), pair === requested || wasPresent);
      assert.ok(after.subscriptions.filter(p => p.userId === pair.userId && p.communityId === pair.communityId).length <= 1);
    }
    assert.deepEqual(after.communities, original.communities);
    assert.deepEqual(before, original);
    const saved = structuredClone(after);
    assert.deepEqual(subscribe(after, requested.userId, requested.communityId), saved);
    assert.deepEqual(after, saved);
  }
});

test('opaque user and community identities cannot collide or merge equal themes', () => {
  const communities = createCommunity(createCommunity(new Map(), 'b:c', 'same'), 'c', 'same');
  const before: SubscriptionSnapshot = { communities, subscriptions: [] };
  const after = subscribe(subscribe(before, 'a', 'b:c'), 'a:b', 'c');
  assert.equal(after.subscriptions.length, 2);
  assert.equal(inspect(after, 'a', 'b:c'), true);
  assert.equal(inspect(after, 'a:b', 'c'), true);
  assert.equal(inspect(after, 'a', 'c'), false);
  assert.equal(inspect(after, 'a:b', 'b:c'), false);
  assert.deepEqual(before, { communities, subscriptions: [] });
});

test('Reject subscription operations for a nonexistent community', () => {
  const opaque: SubscriptionSnapshot = { communities: createCommunity(new Map(), '', ''), subscriptions: [] };
  for (const before of [{ communities: new Map(), subscriptions: [] }, empty(),
    subscribe(empty(), 'alice', 'indie'), opaque]) {
    for (const operation of [subscribe, inspect]) {
      for (const id of ['missing', '__proto__']) {
        const prior = structuredClone(before);
        assert.throws(() => operation(before, '', id), { name: 'Error' });
        assert.deepEqual(before, prior);
      }
    }
  }
  const prior = structuredClone(opaque);
  assert.equal(inspect(opaque, '', ''), false);
  assert.deepEqual(opaque, prior);
  const after = subscribe(opaque, '', '');
  assert.equal(inspect(after, '', ''), true);
  assert.deepEqual(subscribe(after, '', ''), after);
});
// @relation(DD-006, scope=range_end)
// @relation(RN-022, scope=range_end)
// @relation(RN-016, scope=range_end)
// @relation(RN-003, scope=range_end)
// @relation(RF-002, scope=range_end)
