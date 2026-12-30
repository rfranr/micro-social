import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity } from './communities.ts';
import { incorporateEvent, scheduleEvent } from './events.ts';
import type { EventProvenance, EventSnapshot } from './events.ts';

// @relation(RF-010, scope=range_start)
// Manually derived from scheduling.feature/yaml, including actual rejection calls.
const kinds = ['user', 'automated-agent'] as const;
function initial(kind: EventProvenance['kind'] = 'user'): EventSnapshot {
  const communities = createCommunity(createCommunity(new Map(), 'indie', 'music'), 'cinema', 'film');
  const first = incorporateEvent({ communities, events: new Map() }, 'target', 'indie', 'opaque',
    { actorId: 'original', kind });
  return incorporateEvent(first, 'other', 'cinema', 'film', { actorId: 'collector', kind: 'automated-agent' });
}

function check(before: EventSnapshot, id: string, start: number, end: number, reference: number): EventSnapshot {
  const prior = structuredClone(before);
  const request = { start, end };
  const after = scheduleEvent(before, id, request, reference);
  const expected = new Map(prior.events);
  expected.set(id, { ...expected.get(id)!, schedule: { start, end } });
  assert.deepEqual(after, { communities: prior.communities, events: expected });
  assert.deepEqual(before, prior);
  // The result captures the caller's interval rather than aliasing a mutable request.
  request.start = 42;
  request.end = 43;
  assert.deepEqual(after.events.get(id)!.schedule, { start, end });
  return after;
}

test('Schedule an incorporated event while retaining its provenance', () => {
  for (const kind of kinds) check(initial(kind), 'target', 1001, 1002, 1000);
});

test('An existing schedule remains valid as reference time advances', () => {
  const first = check(initial(), 'target', 1001, 1002, 1000);
  const after = check(first, 'other', 2001, 2002, 2000);
  assert.deepEqual(after.events.get('target'), first.events.get('target'));
  assert.equal(after.events.size, 2);
});

test('Incorporating another event preserves existing schedules', () => {
  for (const kind of kinds) {
    const before = check(initial(kind), 'target', 1001, 1002, 1000);
    const prior = structuredClone(before);
    const provenance = { actorId: 'new-actor', kind };
    const after = incorporateEvent(before, 'fresh', 'indie', 'new', provenance);
    assert.deepEqual(after.events.get('fresh'), { communityId: 'indie', description: 'new', provenance });
    for (const [id, event] of prior.events) assert.deepEqual(after.events.get(id), event);
    assert.equal(after.events.size, prior.events.size + 1);
    assert.deepEqual(after.communities, prior.communities);
    assert.deepEqual(before, prior);
  }
});

test('Safe integer boundaries and exact frames across 40 deterministic scheduling calls', () => {
  const references = [Number.MIN_SAFE_INTEGER, -2, 0, 1000, Number.MAX_SAFE_INTEGER - 2];
  let cases = 0;
  for (const kind of kinds) for (const reference of references) for (const id of ['target', 'other']) {
    const first = check(initial(kind), id, reference + 1, reference + 2, reference);
    // Existing schedules need not be future relative to a later call's reference.
    const other = id === 'target' ? 'other' : 'target';
    check(first, other, Number.MAX_SAFE_INTEGER - 1, Number.MAX_SAFE_INTEGER,
      Number.MAX_SAFE_INTEGER - 2);
    cases += 2;
  }
  assert.equal(cases, 40);
});
test('Reject invalid scheduling without changing any input state', () => {
  for (const kind of kinds) {
    const before = check(initial(kind), 'other', 1001, 1002, 1000);
    const cases: [string, number, number, number][] = [
      ['missing', 1001, 1002, 1000],
      ['other', 1001, 1002, 1000],
      ['target', 1000, 1002, 1000],
      ['target', 999, 1002, 1000],
      ['target', 1001, 1001, 1000],
      ['target', 1002, 1001, 1000],
    ];
    // Each temporal argument independently: fractional, nonfinite and just outside
    // both inclusive safe-integer limits. No coercion or clock is involved.
    for (const invalid of [0.5, NaN, Infinity, -Infinity,
      Number.MIN_SAFE_INTEGER - 1, Number.MAX_SAFE_INTEGER + 1]) {
      cases.push(['target', 1001, 1002, invalid],
        ['target', invalid, 1002, 1000], ['target', 1001, invalid, 1000]);
    }
    for (const [id, start, end, reference] of cases) {
      const prior = structuredClone(before);
      const request = { start, end };
      const requested = structuredClone(request);
      assert.throws(() => scheduleEvent(before, id, request, reference),
        { name: 'Error', message: 'Invalid scheduling request' });
      assert.deepEqual(before, prior); // Includes every event, schedule and community.
      assert.deepEqual(request, requested);
    }
  }
});
// @relation(RF-010, scope=range_end)
