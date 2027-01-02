import test from 'node:test';
import assert from 'node:assert/strict';
import { inspectOwnership as inspect, hasLocalConfigurationAuthority as has,
  changeOwnedLocalCapabilitySelection as edit } from './ownership.ts';
import type { Owner, OwnershipSnapshot } from './ownership.ts';
import { inspectCapabilityComposition, changeLocalCapabilitySelection } from './capabilities.ts';
import { createCommunity } from './communities.ts';
import { incorporateEvent } from './events.ts';
import { createSocialSpace } from './social-spaces.ts';

// @relation(RF-015, scope=range_start)
// @relation(RN-013, scope=range_start)
// @relation(RN-014, scope=range_start)
// @relation(RN-015, scope=range_start)
// @relation(RN-024, scope=range_start)
// @relation(DD-004, scope=range_start)

const human = (actorId: string): Owner => ({ kind: 'user', actorId });
const bot = (actorId: string): Owner => ({ kind: 'automated-agent', actorId });
const paths = [ ['p'], ['p', 'c'], ['p', 'c', 'e'], ['p', 'c', 'e', 's'],
  ['p', 'c', 'e', 'sibling'], ['p', 'other'] ];
function fixture() {
  const communities = createCommunity(new Map(), 'c', 'music');
  const events = incorporateEvent({communities, events: new Map()}, 'e', 'c', 'concert', human('creator'));
  const spaces = createSocialSpace({...events, spaces: new Map()}, 's', 'e', bot('creator'));
  return {
    ...spaces,
    subscriptions: [{userId: 'fan', communityId: 'c'}],
    hierarchy: new Map(paths.map(path => [path.at(-1)!, {
      parent: path.at(-2) ?? null, configured: new Set(['chat', 'map']),
    }])),
    directOwners: new Map<string, readonly Owner[]>([
      ['p', [human('root'), bot('root-bot')]],
      ['c', [human('community')]], ['e', [bot('event')]],
      ['s', [human('local'), bot('local-bot')]],
      ['sibling', [human('sibling')]], ['other', [bot('other')]],
    ]),
  } satisfies OwnershipSnapshot;
}
function pairKeys(owners: readonly Owner[]) {
  return owners.map(o => JSON.stringify([o.kind, o.actorId])).sort();
}
function assertOwners(actual: readonly Owner[], expected: readonly Owner[]) {
  assert.deepEqual(pairKeys(actual), [...new Set(pairKeys(expected))].sort());
}
function rejected(before: OwnershipSnapshot, target: string, actor: Owner) {
  const original = structuredClone(before);
  const selection = new Set(['chat']);
  const request = structuredClone({actor, selection});
  assert.throws(() => edit(before, target, actor, selection), {constructor: Error});
  assert.deepEqual(before, original);
  assert.deepEqual({actor, selection}, request);
}
function successful<T extends OwnershipSnapshot>(before: T, target: string, actor: Owner) {
  const original = structuredClone(before);
  const selection = new Set(['chat']);
  const request = structuredClone({actor, selection});
  const after = edit(before, target, actor, selection);
  assert.deepEqual(before, original);
  assert.deepEqual({actor, selection}, request);
  assert.deepEqual(after, {...before,
    hierarchy: changeLocalCapabilitySelection(before.hierarchy, target, selection)});
  selection.add('later-request-mutation');
  assert.deepEqual(after.hierarchy.get(target)!.configured, new Set(['chat']));
  return after;
}

test('Multiple direct and ancestral owners have equal local authority', () => {
  const before = fixture();
  const expected = [human('root'), bot('root-bot'), human('community'), bot('event'),
    human('local'), bot('local-bot')];
  assertOwners(inspect(before, 's').direct, [human('local'), bot('local-bot')]);
  assertOwners(inspect(before, 's').effective, expected);
  const outputs = expected.map(actor => {
    assert.equal(has(before, 's', {...actor}), true);
    return successful(before, 's', {...actor});
  });
  outputs.forEach(after => assert.deepEqual(after, outputs[0]));
  // Inherited owners have no precedence: local owner can make a later admissible edit.
  const localAfter = edit(outputs[0], 's', human('local'), new Set());
  assert.deepEqual(localAfter.hierarchy.get('s')!.configured, new Set());
});

test('Reject upward sibling and unrelated configuration attempts', () => {
  const before = fixture();
  for (const [target, actor] of [
    ['p', human('local')], ['c', bot('event')], ['e', human('local')],
    ['sibling', human('local')], ['s', human('sibling')],
    ['other', human('community')], ['s', bot('other')], ['s', human('stranger')],
  ] as const) {
    assert.equal(has(before, target, actor), false);
    rejected(before, target, actor);
  }
});

test('Actor kind collisions never grant authority', () => {
  const before = fixture();
  for (const [owner, imposter] of [[human('local'), bot('local')],
    [bot('local-bot'), human('local-bot')], [human('root'), bot('root')],
    [bot('root-bot'), human('root-bot')]]) {
    assert.equal(has(before, 's', owner!), true);
    assert.equal(has(before, 's', imposter!), false);
    rejected(before, 's', imposter!);
  }
});

test('Creator provenance does not assign ownership', () => {
  for (const actor of [human('creator'), bot('creator')]) {
    let before = fixture();
    const events = incorporateEvent(before, 'created-event', 'c', '', actor);
    const created = createSocialSpace({...events, spaces: before.spaces}, 'created-space', 'created-event', actor);
    before = {...before, ...created};
    assert.equal('directOwners' in events, false);
    assert.equal('directOwners' in created, false);
    assert.equal(has(before, 's', actor), false);
    rejected(before, 's', actor);
    // Same provenance with explicit ownership grants authority, not a provenance ban.
    before.directOwners.set('s', [actor]);
    assert.equal(has(before, 's', actor), true);
    successful(before, 's', actor);
  }
});

test('Inherited ownership never overrides capability restrictions', () => {
  const before = fixture();
  before.hierarchy.set('c', {parent: 'p', configured: new Set(['chat'])});
  // Retaining map is admissible: it was already selected before suspension.
  for (const actor of [human('root'), human('local')]) {
    const after = edit(before, 's', actor, new Set(['map']));
    assert.deepEqual(inspectCapabilityComposition(after.hierarchy, 's').effective, new Set());
    assert.deepEqual(after.hierarchy.get('s')!.configured, new Set(['map']));
    assert.deepEqual(after.hierarchy.get('sibling'), before.hierarchy.get('sibling'));
    assert.deepEqual(after.directOwners, before.directOwners);
  }
  // Superior owner may restrict the superior node; all descendant selections survive.
  const after = successful(before, 'e', human('root'));
  for (const id of ['s', 'sibling']) {
    assert.deepEqual(after.hierarchy.get(id), before.hierarchy.get(id));
    assert.deepEqual(inspectCapabilityComposition(after.hierarchy, id).effective, new Set(['chat']));
  }
});

test('Missing targets reject ownership operations without mutation', () => {
  const populated = fixture();
  const empty = {...populated, hierarchy: new Map(), directOwners: new Map()};
  for (const before of [populated, empty]) {
    const original = structuredClone(before);
    for (const target of ['missing', '']) {
      assert.throws(() => inspect(before, target), {constructor: Error});
      assert.throws(() => has(before, target, human('root')), {constructor: Error});
      rejected(before, target, human('root'));
    }
    assert.deepEqual(before, original);
  }
});

test('Ownership boundaries use composite set semantics', () => {
  const before = fixture();
  const root = [human(''), bot(''), human('a:b'), human('a'), human('__proto__')];
  before.directOwners.set('p', [...root, {...root[0]!}]);
  before.directOwners.set('s', [human(''), bot(''), human('a:b'), human('a:b')]);
  before.hierarchy.set('', {parent: 's', configured: new Set()});
  before.directOwners.set('', [bot('leaf')]);
  const original = structuredClone(before);
  assertOwners(inspect(before, 'p').direct, root);
  assertOwners(inspect(before, 'p').effective, root);
  const leafExpected = [...root, human('community'), bot('event'), bot('leaf')];
  for (let i = 0; i < 2; i++) {
    assertOwners(inspect(before, '').effective, leafExpected);
    assert.equal(has(before, '', human('absent')), false);
    assert.equal(has(before, 'p', bot('leaf')), false);
    assert.equal(has(before, '', {...human('')}), true);
  }
  successful(before, '', bot('leaf'));
  // The target may be the root for an unchanged selection (no catalog edit policy).
  assert.deepEqual(edit(before, 'p', human(''), before.hierarchy.get('p')!.configured), before);
  assert.deepEqual(before, original);
});

test('Every bounded owner path agrees with independent membership and edit oracle', () => {
  const actors = [human('x'), bot('x'), human('y'), bot('y')];
  // Every nonempty subset of actors at each of three nodes: 15^3 snapshots.
  const subsets = Array.from({length: 15}, (_, i) => actors.filter((_, bit) => (i + 1) & (1 << bit)));
  for (const root of subsets) for (const mid of subsets) for (const leaf of subsets) {
    const before: OwnershipSnapshot = {
      hierarchy: new Map([
        ['p', {parent: null, configured: new Set(['chat'])}],
        ['c', {parent: 'p', configured: new Set(['chat'])}],
        ['s', {parent: 'c', configured: new Set(['chat'])}],
      ]), directOwners: new Map([['p', root], ['c', mid], ['s', leaf]]),
    };
    const original = structuredClone(before);
    for (const [target, expected] of [['p', root], ['c', [...root, ...mid]],
      ['s', [...root, ...mid, ...leaf]]] as const) {
      assertOwners(inspect(before, target).effective, expected);
      for (const actor of [...actors, human('absent')]) {
        const allowed = expected.some(o => o.kind === actor.kind && o.actorId === actor.actorId);
        assert.equal(has(before, target, actor), allowed);
        if (allowed) {
          const after = edit(before, target, actor, new Set());
          assert.deepEqual(after.hierarchy, changeLocalCapabilitySelection(before.hierarchy, target, new Set()));
          assert.deepEqual(after.directOwners, before.directOwners);
        } else rejected(before, target, actor);
      }
    }
    assert.deepEqual(before, original);
  }
});

// @relation(DD-004, scope=range_end)
// @relation(RN-024, scope=range_end)
// @relation(RN-015, scope=range_end)
// @relation(RN-014, scope=range_end)
// @relation(RN-013, scope=range_end)
// @relation(RF-015, scope=range_end)
