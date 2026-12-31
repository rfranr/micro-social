import test from 'node:test';
import assert from 'node:assert/strict';
import { removeSocialSpace } from './ephemeral-context-removal.ts';
import { EPHEMERAL_REMOVAL_CASES } from '../specification/conformance/ephemeral-context-removal.cases.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)

test('RF-008 removes only target social-space context or rejects atomically', () => {
  for (const { name, expected, before, id } of EPHEMERAL_REMOVAL_CASES) {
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
    assert.deepEqual(after.history, before.history, name);
    assert.equal(after.spaces.has('other'), true, name);
    assert.equal(after.hierarchy.has('other'), true, name);
  }
});

// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
