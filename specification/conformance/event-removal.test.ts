import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { conformance, constraintsFromYaml } from './cel.ts';
import { eventRemovalObservations } from './event-removal.conformance.ts';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)
test('RF-007 mandatory executable CEL conformance: all 10 actual cases', () => {
  const constraints = constraintsFromYaml(readFileSync(new URL('../event-removal.yaml', import.meta.url), 'utf8'));
  assert.deepEqual(Object.keys(constraints).sort(), ['reject', 'remove']);
  const check = conformance(constraints);
  const observations = eventRemovalObservations();
  assert.equal(observations.length, 10);
  for (const record of observations) {
    assert.doesNotThrow(() => check(record.expected, record.state), record.name);
    assert.deepEqual(record.actual.inputAfter, record.actual.inputBefore, record.name);
    if (record.expected === 'remove') {
      assert.notEqual(record.actual.returned, null, record.name);
      assert.equal(record.actual.exception, null, record.name);
    } else {
      assert.equal(record.actual.returned, null, record.name);
      assert.equal(record.actual.exception?.constructor, Error, record.name);
    }
  }
});
// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
