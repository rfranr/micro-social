import test from 'node:test';
import assert from 'node:assert/strict';
import { removeCompletedEvent } from './event-removal.ts';
import { EVENT_REMOVAL_CASES } from '../../verification/conformance/event-removal.cases.ts';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)
test('Remove an ended scheduled event and its interests', () => {
  const cases = EVENT_REMOVAL_CASES.filter(item => item.expected === 'remove');
  assert.equal(cases.length, 2);
  for (const item of cases) {
    const original = structuredClone(item.before);
    const after = removeCompletedEvent(item.before, item.id, item.referenceTime);
    assert.equal(after.events.has(item.id), false);
    assert.deepEqual(after.interests, [{ userId: 'bob', eventId: 'other' }]);
    assert.deepEqual(after.events.get('other'), original.events.get('other'));
    assert.deepEqual(after.communities, original.communities);
    assert.deepEqual(after.subscriptions, original.subscriptions);
    assert.deepEqual(after.spaces, original.spaces);
    assert.deepEqual(after.history, original.history);
    assert.deepEqual(item.before, original);
  }
});

test('Reject an ineligible event removal', () => {
  const cases = EVENT_REMOVAL_CASES.filter(item => item.expected === 'reject');
  assert.equal(cases.length, 8);
  for (const item of cases) {
    const original = structuredClone(item.before);
    assert.throws(() => removeCompletedEvent(item.before, item.id, item.referenceTime), { name: 'Error' }, item.name);
    assert.deepEqual(item.before, original, item.name);
  }
});

// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
