import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { removeSocialSpace } from '../../domain/ephemeral-context-removal.ts';
import { conformance, constraintsFromYaml } from './cel.ts';
import { EPHEMERAL_REMOVAL_CASES } from './ephemeral-context-removal.cases.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)
test('RF-008 mandatory executable CEL conformance: all actual cases', () => {
  const constraints = constraintsFromYaml(readFileSync(new URL('../ephemeral-context-removal.yaml', import.meta.url), 'utf8'));
  assert.deepEqual(Object.keys(constraints).sort(), ['reject', 'remove']);
  const verify = conformance(constraints);
  assert.equal(EPHEMERAL_REMOVAL_CASES.length, 4);
  for (const { name, expected, before, ...request } of EPHEMERAL_REMOVAL_CASES) {
    assert.doesNotThrow(() => verify(expected, request, before,
      (input, call) => removeSocialSpace(input, call.id)), name);
  }
});
// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
