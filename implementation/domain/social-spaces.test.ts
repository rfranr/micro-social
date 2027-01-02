import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity } from './communities.ts';
import { incorporateEvent, scheduleEvent } from './events.ts';
import type { EventProvenance } from './events.ts';
import { createSocialSpace as create, openSocialSpace as open } from './social-spaces.ts';
import type { SocialSpaceSnapshot } from './social-spaces.ts';

// @relation(RF-013, scope=range_start)
// @relation(RF-011, scope=range_start)
// @relation(RN-006, scope=range_start)
// @relation(RF-012, scope=range_start)
// @relation(RN-004, scope=range_start)
// @relation(RN-005, scope=range_start)
// @relation(RN-007, scope=range_start)
// @relation(DD-002, scope=range_start)
// Manually derived from social-spaces.feature and social-spaces.yaml, including rejections.
function snapshot(scheduled = false): SocialSpaceSnapshot {
  const communities = createCommunity(createCommunity(new Map(), 'indie', 'music'), 'cinema', 'film');
  let events = incorporateEvent({ communities, events: new Map() }, 'concert', 'indie', 'opaque',
    { actorId: 'event-agent', kind: 'automated-agent' });
  events = incorporateEvent(events, 'screening', 'cinema', 'opaque', { actorId: 'event-human', kind: 'user' });
  if (scheduled) events = scheduleEvent(events, 'concert', { start: 1, end: 2 }, 0);
  return { ...events, spaces: new Map() };
}

function check(before: SocialSpaceSnapshot, id: string, eventId: string, provenance: EventProvenance): SocialSpaceSnapshot {
  const original = structuredClone(before);
  const requested = { ...provenance };
  const argument = { ...provenance };
  const after = create(before, id, eventId, argument);
  assert.deepEqual(after.spaces.get(id), { eventId, provenance: requested });
  assert.equal(after.spaces.size, original.spaces.size + 1);
  for (const [key, value] of original.spaces) assert.deepEqual(after.spaces.get(key), value);
  assert.deepEqual(after.events, original.events);
  assert.deepEqual(after.communities, original.communities);
  assert.deepEqual(before, original);
  // Mutating request data must not rewrite provenance retained by the result.
  argument.actorId = 'changed';
  argument.kind = argument.kind === 'user' ? 'automated-agent' : 'user';
  assert.deepEqual(after.spaces.get(id), { eventId, provenance: requested });
  assert.deepEqual(Object.keys(after).sort(), ['communities', 'events', 'spaces']);
  assert.deepEqual(Object.keys(after.spaces.get(id)!).sort(), ['eventId', 'provenance']);
  assert.deepEqual(Object.keys(after.spaces.get(id)!.provenance).sort(), ['actorId', 'kind']);
  return after;
}

test('A human creates a space with independent creator provenance', () => {
  const after = check(snapshot(), 'discussion', 'concert', { actorId: 'alice', kind: 'user' });
  assert.notDeepEqual(after.spaces.get('discussion')!.provenance, after.events.get('concert')!.provenance);
});

test('An automatic actor creates a space using the same transformation', () => {
  check(snapshot(), 'discussion', 'screening', { actorId: 'platform-agent', kind: 'automated-agent' });
});

test('Creating a space preserves existing social spaces and event data', () => {
  const first = check(snapshot(true), 'existing', 'concert', { actorId: 'organizer', kind: 'user' });
  const original = structuredClone(first);
  const second = check(first, 'discussion', 'concert', { actorId: 'platform-agent', kind: 'automated-agent' });
  assert.equal(second.spaces.size, 2);
  assert.deepEqual(second.spaces.get('existing'), original.spaces.get('existing'));
  assert.deepEqual(first, original);
  assert.deepEqual(second.events.get('concert')!.schedule, { start: 1, end: 2 });
});

test('exact creation and frames across 160 admissible space requests', () => {
  let cases = 0;
  const kinds = ['user', 'automated-agent'] as const;
  for (let size = 0; size <= 4; size++) for (const scheduled of [false, true])
    for (const eventId of ['concert', 'screening']) for (const kind of kinds)
      for (const actorId of ['creator', 'a:b']) for (const id of ['fresh', 'a:b']) {
        const before: SocialSpaceSnapshot = {
          ...snapshot(scheduled),
          spaces: new Map(Array.from({ length: size }, (_, i) => [`existing-${i}`, {
            eventId: i % 2 ? 'screening' : 'concert',
            provenance: { actorId: `creator-${i}`, kind: kinds[i % 2] },
          }])),
        };
        check(before, id, eventId, { actorId, kind });
        cases++;
      }
  assert.equal(cases, 160);
});

test('opaque space identities and same actor identity with distinct kinds retain exact provenance', () => {
  const first = check(snapshot(), 'a:b', 'concert', { actorId: 'same', kind: 'user' });
  const second = check(first, 'a', 'concert', { actorId: 'same', kind: 'automated-agent' });
  assert.equal(second.spaces.get('a:b')!.provenance.kind, 'user');
  assert.equal(second.spaces.get('a')!.provenance.kind, 'automated-agent');
  assert.equal(first.spaces.size, 1);
});

test('Spaces sharing an event and creator retain distinct identities', () => {
  for (const kind of ['user', 'automated-agent'] as const) {
    const provenance = { actorId: 'same-creator', kind };
    let current = snapshot();
    const history = [{ state: current, captured: structuredClone(current) }];
    for (const id of ['first', 'second', 'third']) {
      current = check(current, id, 'concert', provenance);
      history.push({ state: current, captured: structuredClone(current) });
    }
    assert.deepEqual([...current.spaces.keys()].sort(), ['first', 'second', 'third']);
    for (const id of ['first', 'second', 'third'])
      assert.deepEqual(current.spaces.get(id), { eventId: 'concert', provenance });
    for (const prior of history) assert.deepEqual(prior.state, prior.captured);
  }
});

test('Creating spaces preserves associations and provenance across events', () => {
  let current = check(snapshot(true), 'first', 'concert', { actorId: 'alice', kind: 'user' });
  current = check(current, 'other-event', 'screening', { actorId: 'agent', kind: 'automated-agent' });
  const original = structuredClone(current);
  const after = check(current, 'fresh', 'concert', { actorId: 'bob', kind: 'user' });
  assert.deepEqual(after.spaces.get('first'), { eventId: 'concert', provenance: { actorId: 'alice', kind: 'user' } });
  assert.deepEqual(after.spaces.get('other-event'), { eventId: 'screening', provenance: { actorId: 'agent', kind: 'automated-agent' } });
  assert.deepEqual(after.spaces.get('fresh'), { eventId: 'concert', provenance: { actorId: 'bob', kind: 'user' } });
  assert.deepEqual(current, original);
});

test('independent records and preserved history across 128 sequential creations', () => {
  let calls = 0;
  for (const scheduled of [false, true]) for (const eventId of ['concert', 'screening'])
    for (const firstKind of ['user', 'automated-agent'] as const)
      for (const nextKind of ['user', 'automated-agent'] as const)
        for (const nextActor of ['same', 'different']) {
          let current = snapshot(scheduled);
          const history = [{ state: current, captured: structuredClone(current) }];
          const otherEvent = eventId === 'concert' ? 'screening' : 'concert';
          const requests = [
            { id: 'other', eventId: otherEvent, provenance: { actorId: 'seed', kind: nextKind } },
            { id: 'a:b', eventId, provenance: { actorId: 'same', kind: firstKind } },
            { id: 'a', eventId, provenance: { actorId: nextActor, kind: nextKind } },
            { id: 'third', eventId, provenance: { actorId: 'same', kind: firstKind } },
          ];
          for (const request of requests) {
            current = check(current, request.id, request.eventId, request.provenance);
            history.push({ state: current, captured: structuredClone(current) });
            for (const prior of history) assert.deepEqual(prior.state, prior.captured);
            calls++;
          }
          assert.equal(current.spaces.size, 4);
          for (const request of requests)
            assert.deepEqual(current.spaces.get(request.id), { eventId: request.eventId, provenance: request.provenance });
        }
  assert.equal(calls, 128);
});

test('Reject duplicate spaces and nonexistent events', () => {
  for (const kind of ['user', 'automated-agent'] as const) for (const scheduled of [false, true]) {
    const provenance = { actorId: '', kind };
    const first = create(snapshot(scheduled), '', 'concert', provenance);
    const populated = create(first, 'other', 'screening', provenance);
    for (const before of [{ communities: new Map(), events: new Map(), spaces: new Map() },
      snapshot(scheduled), first, populated]) {
      for (const [id, eventId] of [['fresh', 'missing'], ['', 'missing'], ['', 'concert']]) {
        if (id === '' && eventId === 'concert' && !before.spaces.has('') && before.events.has('concert')) continue;
        const prior = structuredClone(before);
        const requested = structuredClone(provenance);
        assert.throws(() => create(before, id, eventId, provenance), { name: 'Error' });
        assert.deepEqual(before, prior);
        assert.deepEqual(provenance, requested);
      }
    }
    // Equal creator/event data with a fresh identity is still an accepted creation.
    const after = create(populated, 'fresh', 'concert', provenance);
    assert.equal(after.spaces.size, 3);
    assert.deepEqual(after.spaces.get('fresh'), after.spaces.get(''));
  }
});

test('Explicitly open a scheduled space before its occurrence', () => {
  const created = create(snapshot(true), 'discussion', 'concert', { actorId: 'alice', kind: 'user' });
  const prior = structuredClone(created);
  const after = open(created, 'discussion', 0);
  assert.deepEqual(after.spaces.get('discussion'), {
    eventId: 'concert', provenance: { actorId: 'alice', kind: 'user' }, openedAt: 0,
  });
  assert.deepEqual(after.events, prior.events);
  assert.deepEqual(after.communities, prior.communities);
  assert.deepEqual(created, prior);
  assert.deepEqual(Object.keys(after.spaces.get('discussion')!).sort(), ['eventId', 'openedAt', 'provenance']);
});

test('Early opening accepts safe-integer temporal boundaries only before event start', () => {
  const before = snapshot(true);
  const atMinimum = create(before, 'minimum', 'concert', { actorId: '', kind: 'user' });
  assert.equal(open(atMinimum, 'minimum', Number.MIN_SAFE_INTEGER).spaces.get('minimum')!.openedAt,
    Number.MIN_SAFE_INTEGER);
  let events = incorporateEvent({ communities: before.communities, events: new Map() }, 'max', 'indie', '',
    { actorId: '', kind: 'user' });
  events = scheduleEvent(events, 'max', { start: Number.MAX_SAFE_INTEGER - 1, end: Number.MAX_SAFE_INTEGER },
    Number.MAX_SAFE_INTEGER - 2);
  const maxSnapshot = { ...events, spaces: new Map([["max-space", {
    eventId: 'max', provenance: { actorId: '', kind: 'user' },
  }]]) };
  assert.equal(open(maxSnapshot, 'max-space', Number.MAX_SAFE_INTEGER - 2).spaces.get('max-space')!.openedAt,
    Number.MAX_SAFE_INTEGER - 2);
});

test('Reject missing, unscheduled, already opened and temporally invalid openings unchanged', () => {
  const unscheduled = create(snapshot(), 'space', 'concert', { actorId: 'alice', kind: 'user' });
  const scheduled = create(snapshot(true), 'space', 'concert', { actorId: 'alice', kind: 'user' });
  const opened = open(scheduled, 'space', 0);
  const cases: Array<[SocialSpaceSnapshot, string, number]> = [
    [scheduled, 'missing', 0], [unscheduled, 'space', 0], [opened, 'space', 0],
    [scheduled, 'space', 1], [scheduled, 'space', 2],
    ...[1.5, NaN, Infinity, -Infinity, Number.MAX_SAFE_INTEGER + 1, Number.MIN_SAFE_INTEGER - 1]
      .map(time => [scheduled, 'space', time] as [SocialSpaceSnapshot, string, number]),
  ];
  for (const [before, id, instant] of cases) {
    const prior = structuredClone(before);
    assert.throws(() => open(before, id, instant), { name: 'Error' });
    assert.deepEqual(before, prior);
  }
});

// @relation(DD-002, scope=range_end)
// @relation(RN-007, scope=range_end)
// @relation(RN-005, scope=range_end)
// @relation(RN-004, scope=range_end)
// @relation(RF-012, scope=range_end)
// @relation(RN-006, scope=range_end)
// @relation(RF-011, scope=range_end)
// @relation(RF-013, scope=range_end)
