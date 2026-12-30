import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity } from './communities.ts';
import { incorporateEvent, scheduleEvent } from './events.ts';
import type { EventProvenance } from './events.ts';
import { createSocialSpace as create } from './social-spaces.ts';
import type { SocialSpaceSnapshot } from './social-spaces.ts';

// @relation(RF-012, scope=range_start)
// @relation(RN-004, scope=range_start)
// @relation(RN-005, scope=range_start)
// @relation(RN-007, scope=range_start)
// @relation(DD-002, scope=range_start)
// Manually derived from social-spaces.feature and social-spaces.yaml; valid calls only.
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

// @relation(DD-002, scope=range_end)
// @relation(RN-007, scope=range_end)
// @relation(RN-005, scope=range_end)
// @relation(RN-004, scope=range_end)
// @relation(RF-012, scope=range_end)
