import assert from 'node:assert/strict';
import { test } from 'node:test';
import { conformance, constraintsFromYaml, observe } from './cel.ts';

test('CEL input types preserve existing integer contracts and native non-finite doubles', () => {
  const check = conformance({ types: `
    type(state.integer) == int && state.integer == 9007199254740991 &&
    type(state.unsafe) == int && state.unsafe > 9007199254740991 &&
    type(state.fraction) == double && type(state.nan) == double &&
    type(state.infinity) == double && state.infinity > 9007199254740991 &&
    state.list == [{'id': 'opaque', 'nested': {'enabled': true}}] &&
    state.empty == {} && !('missing' in state.empty) && state.nil == null
  ` });
  check('types', { integer: Number.MAX_SAFE_INTEGER, unsafe: Number.MAX_SAFE_INTEGER + 1,
    fraction: 19.5, nan: NaN, infinity: Infinity,
    list: [{ id: 'opaque', nested: { enabled: true } }], empty: {}, nil: null });
});

test('Conformance fails closed on false, CEL errors, malformed expressions and unknown selectors', () => {
  assert.throws(() => conformance({ bad: '(' }));
  const check = conformance({ false: 'false', error: 'state.missing == 1', nonBoolean: '1' });
  for (const selector of ['false', 'error', 'nonBoolean', 'absent']) assert.throws(() => check(selector, {}));
  assert.throws(() => check('false', { unsupported: new Date() }), /Unsupported CEL input/);
});

test('Constraint loader accepts the existing folded YAML subset and rejects unsupported or empty input', () => {
  assert.deepEqual(constraintsFromYaml('# comment\nconstraints:\n  valid: >-\n    true &&\n      true\n'), { valid: 'true && true ' });
  for (const source of ['', 'constraints:\n  empty: >-', 'constraints:\n  x: true',
    'constraints:\n  x: >-\n    true\n  x: >-\n    false', 'other:\n  x: >-\n    true']) {
    assert.throws(() => constraintsFromYaml(source));
  }
});

test('Observation captures input independently, actual return and the original exception', () => {
  const input = { entries: new Map([['id', { value: 1 }]]) };
  const returned = observe(input, () => { input.entries.get('id').value = 2; return input; });
  assert.equal(returned.inputBefore.entries.get('id').value, 1);
  assert.equal(returned.inputAfter.entries.get('id').value, 2);
  assert.equal(returned.returned, input);
  const error = new Error('actual exception');
  const rejected = observe(input, () => { throw error; });
  assert.equal(rejected.exception, error);
  assert.equal(rejected.returned, null);
  assert.deepEqual(rejected.inputBefore, rejected.inputAfter);
});
