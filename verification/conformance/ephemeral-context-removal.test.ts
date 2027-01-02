import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { scheduleEvent } from '../../implementation/domain/events.ts';
import { removeCompletedEvent } from '../../implementation/domain/event-removal.ts';
import { leaveSocialSpace } from '../../implementation/domain/social-space-participation.ts';
import { removeSocialSpace } from '../../implementation/domain/ephemeral-context-removal.ts';
import { conformance, constraintsFromYaml } from './cel.ts';
import { EPHEMERAL_REMOVAL_CASES } from './ephemeral-context-removal.cases.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)
// @relation(DD-005, scope=range_start)
test('RF-008 mandatory executable CEL conformance: all actual cases', () => {
  const constraints = constraintsFromYaml(readFileSync(new URL('../../model/specification/ephemeral-context-removal.yaml', import.meta.url), 'utf8'));
  assert.deepEqual(Object.keys(constraints).sort(), ['reject', 'remove']);
  const verify = conformance(constraints);
  assert.equal(EPHEMERAL_REMOVAL_CASES.length, 15);
  for (const { name, expected, before, expectedHistory, ...request } of EPHEMERAL_REMOVAL_CASES) {
    const observation = verify(expected, request, before,
      (input, call) => removeSocialSpace(input, call.id));
    if (expected === 'remove') {
      assert.deepEqual(observation.result?.history, expectedHistory, name);
      verify('reject', request, observation.result!,
        (input, call) => removeSocialSpace(input, call.id));
    }
  }
});
test('RF-016 native CEL: summaries survive removal of all contexts and event', () => {
  const verify = conformance(constraintsFromYaml(readFileSync(new URL('../../model/specification/ephemeral-context-removal.yaml', import.meta.url), 'utf8')));
  const base = EPHEMERAL_REMOVAL_CASES[0].before;
  const scheduled = { ...base, ...scheduleEvent(base, 'e', { start: 10, end: 20 }, 0) };
  const left = leaveSocialSpace(scheduled, 's', 'guest');
  const first = verify('remove', { id: 's' }, left, (input, call) => removeSocialSpace(input, call.id)).result!;
  assert.deepEqual(first.history, base.history);
  const last = verify('remove', { id: 'other' }, first, (input, call) => removeSocialSpace(input, call.id)).result!;
  const removed = removeCompletedEvent(last, 'e', 20);
  assert.equal(removed.spaces.size, 0);
  assert.equal(removed.events.size, 0);
  assert.deepEqual(removed.history, [...base.history, { userId: 'peer', removedSocialSpaceCount: 1 }]);
});
// @relation(DD-005, scope=range_end)
// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
