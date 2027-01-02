import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity } from './communities.ts';
import { scheduleEvent, incorporateEvent as incorporate } from './events.ts';
import type { EventProvenance, EventSnapshot } from './events.ts';

// @relation(RF-004, scope=range_start)
// Manually derived from events.feature and events.yaml, including actual rejections.
function empty(): EventSnapshot {
  const indie = createCommunity(new Map(), 'indie', 'music');
  return { communities: createCommunity(indie, 'cinema', 'music'), events: new Map() };
}

function checkActor(kind: EventProvenance['kind'], actorId: string): void {
  const before = empty();
  const original = structuredClone(before);
  const provenance = { actorId, kind };
  const after = incorporate(before, 'concert', 'indie', 'opaque text', { ...provenance });
  assert.deepEqual(after.events.get('concert'), {
    communityId: 'indie', description: 'opaque text', provenance,
  });
  assert.equal(after.events.size, 1);
  assert.deepEqual(before, original);
  assert.deepEqual(after.communities, original.communities);
  // Projection only: not application-level enforcement of space/access policies.
  assert.deepEqual(Object.keys(after).sort(), ['communities', 'events']);
  assert.deepEqual(Object.keys(after.events.get('concert')!).sort(),
    ['communityId', 'description', 'provenance']);
  assert.deepEqual(Object.keys(after.events.get('concert')!.provenance).sort(), ['actorId', 'kind']);
}

test('A user incorporates an event without a social space', () => {
  checkActor('user', 'alice');
});

test('An automated agent incorporates an event using the same transformation', () => {
  checkActor('automated-agent', 'collector');
});

test('Incorporating another event preserves all existing event data', () => {
  const first = incorporate(empty(), 'concert', 'indie', 'music', { actorId: 'alice', kind: 'user' });
  const original = structuredClone(first);
  const after = incorporate(first, 'screening', 'cinema', 'film', { actorId: 'collector', kind: 'automated-agent' });
  assert.equal(after.events.size, 2);
  assert.deepEqual(after.events.get('concert'), original.events.get('concert'));
  assert.deepEqual(after.events.get('screening'), {
    communityId: 'cinema', description: 'film', provenance: { actorId: 'collector', kind: 'automated-agent' },
  });
  assert.deepEqual(after.communities, original.communities);
  assert.deepEqual(first, original);
});

test('exact addition and frames across 120 admissible incorporation cases', () => {
  const kinds = ['user', 'automated-agent'] as const;
  let cases = 0;
  for (let size = 0; size <= 4; size++) for (const communityId of ['indie', 'cinema'])
    for (const kind of kinds) for (const description of ['', 'existing', 'concert'])
      for (const actorId of ['actor', 'a:b']) {
        const before: EventSnapshot = {
          ...empty(),
          events: new Map(Array.from({ length: size }, (_, i) => [`existing-${i}`, {
            communityId: i % 2 ? 'cinema' : 'indie', description: 'existing',
            provenance: { actorId: `actor-${i}`, kind: kinds[i % 2] },
          }])),
        };
        const original = structuredClone(before);
        const provenance = { actorId, kind };
        const after = incorporate(before, 'fresh', communityId, description, { ...provenance });
        assert.equal(after.events.size, original.events.size + 1);
        assert.deepEqual(after.events.get('fresh'), { communityId, description, provenance });
        for (const [id, event] of original.events) assert.deepEqual(after.events.get(id), event);
        assert.deepEqual(after.communities, original.communities);
        assert.deepEqual(before, original);
        cases++;
      }
  assert.equal(cases, 120);
});

test('opaque event and actor identities remain distinct without occurrence deduplication', () => {
  const first = incorporate(empty(), 'a:b', 'indie', 'same', { actorId: 'same', kind: 'user' });
  const after = incorporate(first, 'a', 'indie', 'same', { actorId: 'same', kind: 'automated-agent' });
  assert.equal(after.events.size, 2);
  assert.equal(after.events.get('a:b')!.provenance.kind, 'user');
  assert.equal(after.events.get('a')!.provenance.kind, 'automated-agent');
  assert.equal(first.events.size, 1);
});

test('Reject duplicate events and nonexistent communities', () => {
  for (const kind of ['user', 'automated-agent'] as const) {
    const communities = createCommunity(createCommunity(new Map(), '', ''), 'other', 'retained');
    const provenance = { actorId: '', kind };
    const first = incorporate({ communities, events: new Map() }, '', '', '', provenance);
    const populated = scheduleEvent(first, '', { start: 1, end: 2 }, 0);
    for (const before of [{ communities: new Map(), events: new Map() },
      { communities, events: new Map() }, first, populated]) {
      for (const [id, communityId] of [['fresh', 'missing'], ['', 'missing'], ['', '']]) {
        if (id === '' && communityId === '' && !before.events.has('') && before.communities.has('')) continue;
        const prior = structuredClone(before);
        const requested = structuredClone(provenance);
        assert.throws(() => incorporate(before, id, communityId, 'replacement', provenance),
          { name: 'Error' });
        assert.deepEqual(before, prior);
        assert.deepEqual(provenance, requested);
      }
    }
  }
});
// @relation(RF-004, scope=range_end)
