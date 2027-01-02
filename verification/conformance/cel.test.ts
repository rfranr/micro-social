import assert from 'node:assert/strict';
import { test } from 'node:test';
import { celInput, conformance, constraintsFromYaml, observe } from './cel.ts';

const identity = input => input;

test('Common observation normalization preserves numeric types, nested state and ordered Map keys/values', () => {
  const verify = conformance({ types: `
    type(state.request.integer) == int && state.request.integer == 9007199254740991 &&
    type(state.request.unsafe) == int && state.request.unsafe > 9007199254740991 &&
    type(state.request.fraction) == double && type(state.request.nan) == double &&
    type(state.request.infinity) == double && state.request.infinity > 9007199254740991 &&
    state.inputBefore.entries == [{'key': 'opaque', 'value': {'key': 'not-the-id'}}, {'key': 'next', 'value': {}}] &&
    !('missing' in state.inputBefore.empty) && state.inputBefore.nil == null &&
    state.inputBefore == state.inputAfter && state.result == state.inputBefore && state.error == null
  ` });
  verify('types', { integer: Number.MAX_SAFE_INTEGER, unsafe: Number.MAX_SAFE_INTEGER + 1,
    fraction: 19.5, nan: NaN, infinity: Infinity }, {
    entries: new Map([['opaque', { key: 'not-the-id' }], ['next', {}]]), empty: {}, nil: null,
  }, identity);
  assert.notDeepEqual(celInput(new Map([['a', 1], ['b', 2]])), celInput(new Map([['b', 2], ['a', 1]])));
});

test('Common normalization handles sets as ordered CEL lists', () => {
  assert.deepEqual(celInput(new Set(['chat', 'map'])), ['chat', 'map']);
});

test('Conformance fails closed on false, CEL errors, malformed expressions and unknown selectors', () => {
  assert.throws(() => conformance({ bad: '(' }));
  const verify = conformance({ false: 'false', error: 'state.missing == 1', nonBoolean: '1' });
  for (const selector of ['false', 'error', 'nonBoolean']) assert.throws(() => verify(selector, {}, {}, identity));
  assert.throws(() => verify('absent', {}, {}, () => assert.fail('must not execute an unregistered selector')));
  assert.throws(() => verify('false', {}, { unsupported: new Date() }, identity), /Unsupported CEL input/);
});

test('YAML library accepts folded, literal, quoted and flow constraints and validates their shape', () => {
  assert.deepEqual(constraintsFromYaml('metadata: RF-007\nconstraints:\n  folded: >-\n    true &&\n    true\n  literal: |-\n    true\n  quoted: "true"\n'),
    { folded: 'true && true', literal: 'true', quoted: 'true' });
  assert.deepEqual(constraintsFromYaml('constraints: {inline: "true"}'), { inline: 'true' });
  for (const source of ['', 'constraints: {}', 'constraints: []', 'constraints: true',
    'constraints: {x: true}', 'constraints: {x: ""}', 'constraints: {x: " "}',
    'constraints: {x: "true", x: "false"}', 'other: {x: "true"}', 'constraints: [']) {
    assert.throws(() => constraintsFromYaml(source));
  }
});

test('Observation isolates fixtures and captures request, before/after, result and original error independently', () => {
  const input = { entries: new Map([['id', { value: 1 }]]) };
  const request = { id: 'id' };
  const observed = observe(request, input, (working, actualRequest) => {
    working.entries.get(actualRequest.id).value = 2;
    actualRequest.id = 'changed';
    return working;
  });
  assert.deepEqual(Object.keys(observed), ['request', 'inputBefore', 'inputAfter', 'result', 'error']);
  assert.deepEqual(observed.request, request);
  assert.equal(input.entries.get('id').value, 1);
  assert.equal(observed.inputBefore.entries.get('id').value, 1);
  assert.equal(observed.inputAfter.entries.get('id').value, 2);
  assert.deepEqual(observed.result, observed.inputAfter);
  observed.result.entries.get('id').value = 3;
  assert.equal(observed.inputAfter.entries.get('id').value, 2);
  const error = new Error('actual exception');
  const rejected = observe(request, input, () => { throw error; });
  assert.equal(rejected.error, error);
  assert.equal(rejected.result, null);
  assert.deepEqual(rejected.inputBefore, rejected.inputAfter);
});

test('Shared verification checks full raw input preservation independently of the CEL predicate', () => {
  const verify = conformance({ permissive: 'true' });
  const fixture = { unmodeled: { count: 1 } };
  assert.throws(() => verify('permissive', {}, fixture, input => { input.unmodeled.count++; return input; }));
  assert.equal(fixture.unmodeled.count, 1);
});

test('Common error normalization preserves plain Error rejection semantics and actual exception details', () => {
  const verify = conformance({ reject: `state.error != null && state.error.plain &&
    state.error.name == 'Error' && state.error.message == 'Error: actual' && state.result == null` });
  const error = new Error('actual');
  assert.equal(verify('reject', {}, {}, () => { throw error; }).error, error);
  for (const thrown of [new TypeError('actual'), { name: 'Error', plain: true }, 'Error', null, undefined]) {
    assert.throws(() => verify('reject', {}, {}, () => { throw thrown; }));
  }
});
