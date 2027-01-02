import test from 'node:test';
import assert from 'node:assert/strict';
import {
  inspectCapabilityComposition as inspect,
  changeLocalCapabilitySelection as change,
} from './capabilities.ts';
import type { CapabilitySnapshot } from './capabilities.ts';

// @relation(RF-014, scope=range_start)
// @relation(RN-009, scope=range_start)
// @relation(RN-010, scope=range_start)
// @relation(RN-011, scope=range_start)
// @relation(RN-012, scope=range_start)
// @relation(DD-003, scope=range_start)

const both = ['chat', 'map'];
const selections = [[], ['chat'], ['map'], both];
const paths = [
  ['platform'],
  ['platform', 'community'],
  ['platform', 'community', 'event'],
  ['platform', 'community', 'event', 'space'],
];

function hierarchy(local: Partial<Record<string, readonly string[]>> = {}): CapabilitySnapshot {
  return new Map(paths.map(path => {
    const id = path.at(-1)!;
    return [id, {
      parent: path.at(-2) ?? null,
      configured: new Set(local[id] ?? both),
    }];
  }));
}

function edit(before: CapabilitySnapshot, target: string, selection: readonly string[]) {
  const original = structuredClone(before);
  const after = change(before, target, new Set(selection));
  assert.deepEqual(before, original, 'editing must not mutate the before-snapshot');
  assert.deepEqual(new Set(after.keys()), new Set(before.keys()));
  for (const [id, node] of before) {
    assert.equal(after.get(id)!.parent, node.parent, 'the hierarchy must stay fixed');
    assert.deepEqual(after.get(id)!.configured,
      id === target ? new Set(selection) : node.configured,
      'only the target configuration may change');
  }
  return after;
}

// SC-004; model/specification/capabilities.feature, first scenario.
test('A grandparent restriction suspends a social-space capability', () => {
  const before = hierarchy();
  const after = edit(before, 'community', ['chat']);
  for (const id of ['community', 'event', 'space']) {
    assert.deepEqual(inspect(after, id).effective, new Set(['chat']));
  }
  for (const id of ['event', 'space']) {
    assert.deepEqual(inspect(after, id).configured, new Set(both));
  }
  assert.deepEqual(inspect(after, 'platform'), inspect(before, 'platform'));
});

// SC-005; model/specification/capabilities.feature, second scenario.
test('Availability returns without reconfiguring descendants', () => {
  const before = hierarchy({ community: ['chat'] });
  for (const id of ['event', 'space']) {
    assert.deepEqual(inspect(before, id).effective, new Set(['chat']));
  }
  const after = edit(before, 'community', both);
  for (const id of ['event', 'space']) {
    assert.deepEqual(inspect(after, id).effective, new Set(both));
    assert.deepEqual(inspect(after, id).configured, before.get(id)!.configured);
  }
});

test('SC-004/SC-005 also apply to an immediate-parent restriction', () => {
  const before = hierarchy();
  const suspended = edit(before, 'event', ['chat']);
  assert.deepEqual(inspect(suspended, 'space').effective, new Set(['chat']));
  assert.deepEqual(inspect(suspended, 'space').configured, new Set(both));
  const restored = edit(suspended, 'event', both);
  assert.deepEqual(restored, before);
  assert.deepEqual(inspect(restored, 'space').effective, new Set(both));
});

test('restoration cannot bypass another local or ancestral omission', () => {
  const before = hierarchy({ community: ['chat'], event: ['chat'] });
  const after = edit(before, 'community', both);
  assert.deepEqual(inspect(after, 'space').effective, new Set(['chat']));
  assert.deepEqual(inspect(after, 'space').configured, new Set(both));
  const higherBlocker = hierarchy({ platform: ['chat'] });
  for (const id of ['community', 'event', 'space']) {
    assert.deepEqual(inspect(higherBlocker, id).effective, new Set(['chat']));
    assert.deepEqual(inspect(higherBlocker, id).configured, new Set(both));
  }
});

// @relation(RN-010)
test('an intentional local removal while suspended is not undone by restoration', () => {
  const before = hierarchy({ community: ['chat'] });
  const localRemoval = edit(before, 'space', ['chat']);
  const restored = edit(localRemoval, 'community', both);
  assert.deepEqual(inspect(restored, 'event').effective, new Set(both));
  assert.deepEqual(inspect(restored, 'space').effective, new Set(['chat']));
  assert.deepEqual(inspect(restored, 'space').configured, new Set(['chat']));
});

test('empty selections suspend everything without erasing descendant intent', () => {
  const before = hierarchy();
  const suspended = edit(before, 'community', []);
  for (const id of ['event', 'space']) {
    assert.deepEqual(inspect(suspended, id).effective, new Set());
    assert.deepEqual(inspect(suspended, id).configured, new Set(both));
  }
  assert.deepEqual(edit(suspended, 'community', both), before);
  assert.deepEqual(inspect(hierarchy({ space: [] }), 'space').effective, new Set());
});

// @relation(RN-011)
test('sibling selections are independent and edits stay within their subtree', () => {
  const before = new Map(hierarchy());
  before.set('sibling', { parent: 'event', configured: new Set(['chat']) });
  assert.deepEqual(inspect(before, 'space').effective, new Set(both));
  assert.deepEqual(inspect(before, 'sibling').effective, new Set(['chat']));
  const after = edit(before, 'space', ['map']);
  for (const id of ['platform', 'community', 'event', 'sibling']) {
    assert.deepEqual(inspect(after, id), inspect(before, id));
  }
  const restricted = edit(after, 'event', ['chat']);
  assert.deepEqual(inspect(restricted, 'space').effective, new Set());
  assert.deepEqual(inspect(restricted, 'sibling').effective, new Set(['chat']));
});

test('root observation equals its configured catalog, including an empty catalog', () => {
  for (const catalog of selections) {
    const snapshot = hierarchy({ platform: catalog });
    const original = structuredClone(snapshot);
    assert.deepEqual(inspect(snapshot, 'platform'), {
      configured: new Set(catalog), effective: new Set(catalog),
    });
    assert.deepEqual(snapshot, original);
  }
});

test('exact root-path intersection and read-only observation across 256 snapshots', () => {
  for (const platform of selections) for (const community of selections)
    for (const event of selections) for (const space of selections) {
      const snapshot = hierarchy({ platform, community, event, space });
      const original = structuredClone(snapshot);
      for (const path of paths) {
        const node = path.at(-1)!;
        const result = inspect(snapshot, node);
        const expected = both.filter(capability =>
          path.every(id => snapshot.get(id)!.configured.has(capability)));
        assert.deepEqual(result.effective, new Set(expected));
        assert.deepEqual(result.configured, snapshot.get(node)!.configured);
        assert.deepEqual(inspect(snapshot, node), result, 'inspection is repeatable');
      }
      assert.deepEqual(snapshot, original);
    }
});

// @relation(RN-010)
test('admissible edits preserve frames, monotonicity, idempotence and round trips', () => {
  // The root allows both identities, so every Community edit and its reversal is
  // admissible. No first-time unavailable selection or catalog edit is exercised.
  for (const community of selections) for (const event of selections)
    for (const space of selections) for (const requested of selections) {
      const before = hierarchy({ community, event, space });
      const after = edit(before, 'community', requested);
      assert.deepEqual(edit(after, 'community', requested), after);
      assert.deepEqual(edit(after, 'community', community), before);
      for (const id of ['community', 'event', 'space']) {
        const oldEffective = inspect(before, id).effective;
        const newEffective = inspect(after, id).effective;
        if (requested.every(c => community.includes(c))) {
          assert.ok([...newEffective].every(c => oldEffective.has(c)));
        }
        if (community.every(c => requested.includes(c))) {
          assert.ok([...oldEffective].every(c => newEffective.has(c)));
        }
      }
    }
});

test('selection order and duplicate identities have set semantics', () => {
  const before = hierarchy();
  const reordered = edit(before, 'community', ['map', 'chat', 'map']);
  for (const path of paths) {
    const node = path.at(-1)!;
    assert.deepEqual(inspect(reordered, node), inspect(before, node));
  }
});

test('Reject capability operations for nonexistent targets', () => {
  const opaque: CapabilitySnapshot = new Map([['', { parent: null, configured: new Set<string>() }]]);
  for (const before of [new Map(), opaque, hierarchy({ community: [], space: ['map'] })]) {
    for (const target of ['missing', '__proto__']) {
      const prior = structuredClone(before);
      assert.throws(() => inspect(before, target), { name: 'Error' });
      assert.deepEqual(before, prior);
      for (const values of selections) {
        const requested = new Set(values);
        const saved = structuredClone(requested);
        assert.throws(() => change(before, target, requested), { name: 'Error' });
        assert.deepEqual(before, prior);
        assert.deepEqual(requested, saved);
      }
    }
  }
  assert.deepEqual(inspect(opaque, '').effective, new Set());
  // Existing unchanged non-root selection remains an admissible successful edit.
  const before = hierarchy();
  assert.deepEqual(change(before, 'space', new Set(both)), before);
});
// @relation(DD-003, scope=range_end)
// @relation(RN-012, scope=range_end)
// @relation(RN-011, scope=range_end)
// @relation(RN-010, scope=range_end)
// @relation(RN-009, scope=range_end)
// @relation(RF-014, scope=range_end)
