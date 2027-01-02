import test from 'node:test';
import assert from 'node:assert/strict';
import { leaveSocialSpace } from './social-space-participation.ts';
import { removeSocialSpace } from './ephemeral-context-removal.ts';
import { EPHEMERAL_REMOVAL_CASES } from '../../verification/conformance/ephemeral-context-removal.cases.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)
// @relation(DD-005, scope=range_start)

test('RF-008 removes only target social-space context or rejects atomically', () => {
  for (const { name, expected, before, id, expectedHistory } of EPHEMERAL_REMOVAL_CASES) {
    const original = structuredClone(before);
    if (expected === 'reject') {
      assert.throws(() => removeSocialSpace(before, id), { constructor: Error }, name);
      assert.deepEqual(before, original, name);
      continue;
    }
    const after = removeSocialSpace(before, id);
    assert.deepEqual(before, original, name);
    assert.equal(after.spaces.has(id), false, name);
    assert.equal(after.hierarchy.has(id), false, name);
    assert.equal(after.directOwners.has(id), false, name);
    assert.equal(after.accessPolicies.has(id), false, name);
    assert.equal(after.invitations.has(id), false, name);
    assert.equal(after.participation.has(id), false, name);
    assert.deepEqual(after.events, before.events, name);
    assert.deepEqual(after.interests, before.interests, name);
    assert.deepEqual(after.communities, before.communities, name);
    assert.deepEqual(after.subscriptions, before.subscriptions, name);
    assert.deepEqual(after.history, expectedHistory, name);
    for (const summary of after.history) {
      assert.deepEqual(Object.keys(summary).sort(), ['removedSocialSpaceCount', 'userId']);
    }
    const removed = structuredClone(after);
    assert.throws(() => removeSocialSpace(after, id), { constructor: Error }, name);
    assert.deepEqual(after, removed, name);
    assert.equal(after.spaces.has('other'), true, name);
    assert.equal(after.hierarchy.has('other'), true, name);
    for (const key of ['spaces', 'hierarchy', 'directOwners', 'accessPolicies', 'invitations', 'participation'] as const) {
      assert.deepEqual([...after[key]], [...before[key]].filter(([target]) => target !== id), name);
    }
  }
});

test('RF-016 counts only current participants across sequential removals', () => {
  const base = EPHEMERAL_REMOVAL_CASES[0].before;
  const before = { ...base, participation: new Map([
    ['s', new Set(['guest'])], ['other', new Set(['guest', 'peer'])],
  ]) };
  const first = removeSocialSpace(before, 's');
  const second = removeSocialSpace(first, 'other');
  assert.deepEqual(second.history, [
    { userId: 'guest', removedSocialSpaceCount: 4 },
    { userId: 'unrelated', removedSocialSpaceCount: 9 },
    { userId: 'peer', removedSocialSpaceCount: 1 },
  ]);
  const left = leaveSocialSpace(before, 's', 'guest');
  assert.deepEqual(removeSocialSpace(left, 's').history, before.history);
  assert.deepEqual(before.history, base.history);
  assert.equal(first.history[0].removedSocialSpaceCount, 3);
});

test('RF-016 rejects a NaN affected counter without mutation', () => {
  const before = { ...EPHEMERAL_REMOVAL_CASES[0].before,
    history: [{ userId: 'guest', removedSocialSpaceCount: NaN }] };
  const original = structuredClone(before);
  assert.throws(() => removeSocialSpace(before, 's'), { constructor: Error });
  assert.deepEqual(before, original);
});

// @relation(DD-005, scope=range_end)
// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
