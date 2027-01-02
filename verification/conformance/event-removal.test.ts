import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { removeCompletedEvent } from '../../implementation/domain/event-removal.ts';
import { conformance, constraintsFromYaml } from './cel.ts';
import { EVENT_REMOVAL_CASES } from './event-removal.cases.ts';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)
test('RF-007 mandatory executable CEL conformance: all 10 actual cases', () => {
  const constraints = constraintsFromYaml(readFileSync(new URL('../../model/specification/event-removal.yaml', import.meta.url), 'utf8'));
  assert.deepEqual(Object.keys(constraints).sort(), ['reject', 'remove']);
  const verify = conformance(constraints);
  assert.equal(EVENT_REMOVAL_CASES.length, 10);
  for (const { name, expected, before, ...request } of EVENT_REMOVAL_CASES) {
    assert.doesNotThrow(() => verify(expected, request, before,
      (input, request) => removeCompletedEvent(input, request.id, request.referenceTime)), name);
  }
});
// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
