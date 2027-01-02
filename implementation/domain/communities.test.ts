import test from 'node:test';
import assert from 'node:assert/strict';
import { createCommunity as create, inspectCommunity as inspect } from './communities.ts';
import type { CommunitySnapshot } from './communities.ts';

// @relation(RF-001, scope=range_start)
// @relation(RF-003, scope=range_start)
// @relation(DD-001, scope=range_start)

// Manually derived from model/specification/communities.feature and communities.yaml.
test('A thematic community can be created without events', () => {
  const before: CommunitySnapshot = new Map();
  const after = create(before, 'indie', 'indie music');
  assert.deepEqual(inspect(after, 'indie'), { theme: 'indie music' });
  assert.deepEqual([...after.keys()], ['indie']);
  assert.deepEqual(before, new Map());
});

test('Adding another community preserves an eventless community', () => {
  const before = create(new Map(), 'indie', 'indie music');
  const original = structuredClone(before);
  const after = create(before, 'cinema', 'film discussion');
  assert.deepEqual(inspect(after, 'indie'), { theme: 'indie music' });
  assert.deepEqual(inspect(after, 'cinema'), { theme: 'film discussion' });
  assert.deepEqual(new Set(after.keys()), new Set(['indie', 'cinema']));
  assert.deepEqual(before, original);
});

test('Observing a community does not depend on event context', () => {
  const snapshot = create(new Map(), 'indie', 'indie music');
  const original = structuredClone(snapshot);
  // Illustrative external context, not a production event model/removal operation.
  const context = new Set(['concert-a', 'concert-b']);
  assert.deepEqual(inspect(snapshot, 'indie'), { theme: 'indie music' });
  context.clear();
  assert.equal(context.size, 0);
  for (let repeat = 0; repeat < 3; repeat++) {
    assert.deepEqual(inspect(snapshot, 'indie'), { theme: 'indie music' });
    assert.deepEqual(snapshot, original);
  }
});

test('community identities remain distinct even when thematic information matches', () => {
  const first = create(new Map(), 'indie', 'indie music');
  const second = create(first, 'another-indie', 'indie music');
  assert.deepEqual(new Set(second.keys()), new Set(['indie', 'another-indie']));
  assert.deepEqual(inspect(second, 'indie'), inspect(second, 'another-indie'));
  assert.deepEqual([...first.keys()], ['indie']);
});

test('creation preserves all earlier snapshots and inspection is read-only', () => {
  const snapshots: CommunitySnapshot[] = [new Map()];
  const themes = ['indie music', 'film discussion', 'jazz'];
  for (let index = 0; index < 12; index++) {
    const before = snapshots.at(-1)!;
    const original = structuredClone(before);
    const after = create(before, `community-${index}`, themes[index % themes.length]);
    assert.notEqual(after, before);
    assert.equal(after.size, before.size + 1);
    assert.deepEqual(before, original);
    for (const [id, community] of before) {
      assert.deepEqual(inspect(after, id), community);
    }
    snapshots.push(after);
  }
  for (const [size, snapshot] of snapshots.entries()) {
    assert.equal(snapshot.size, size);
    const original = structuredClone(snapshot);
    for (let index = 0; index < size; index++) {
      assert.deepEqual(inspect(snapshot, `community-${index}`), {
        theme: themes[index % themes.length],
      });
    }
    assert.deepEqual(snapshot, original);
  }
});

test('Reject duplicate creation and missing community inspection', () => {
  for (const id of ['', '__proto__', 'a:b']) {
    const before = create(create(new Map(), id, ''), 'other', 'retained');
    const prior = structuredClone(before);
    for (const theme of ['', 'replacement']) {
      assert.throws(() => create(before, id, theme), { name: 'Error' });
      assert.deepEqual(before, prior);
    }
    for (const snapshot of [new Map(), before]) {
      const saved = structuredClone(snapshot);
      assert.throws(() => inspect(snapshot, 'missing'), { name: 'Error' });
      assert.deepEqual(snapshot, saved);
    }
    assert.deepEqual(inspect(before, id), { theme: '' });
  }
});
// @relation(DD-001, scope=range_end)
// @relation(RF-003, scope=range_end)
// @relation(RF-001, scope=range_end)
