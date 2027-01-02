import test from 'node:test';
import assert from 'node:assert/strict';
import { issueInvitation as issue, acceptInvitation as accept,
  revokeInvitation as revoke, inspectAccessEligibility as eligible } from './restricted-access.ts';
import type { AccessSnapshot, AccessPolicy, InvitationStatus } from './restricted-access.ts';
import type { Owner } from './ownership.ts';
import { createCommunity } from './communities.ts';
import { incorporateEvent } from './events.ts';
import { createSocialSpace } from './social-spaces.ts';

// @relation(RF-018, scope=range_start)
// @relation(RN-026, scope=range_start)
// @relation(DD-007, scope=range_start)

const human = (actorId: string): Owner => ({ kind: 'user', actorId });
const bot = (actorId: string): Owner => ({ kind: 'automated-agent', actorId });
const managers = [human('local'), bot('local-bot'), human('root'), bot('root-bot')];
function fixture(policy?: AccessPolicy, status?: InvitationStatus, user = 'guest') {
  const communities = createCommunity(new Map(), 'c', 'music');
  const events = incorporateEvent({communities, events: new Map()}, 'e', 'c', 'concert', human('creator'));
  const one = createSocialSpace({...events, spaces: new Map()}, 's', 'e', human('creator'));
  const spaces = createSocialSpace(one, 'other', 'e', bot('creator'));
  return {
    ...spaces,
    subscriptions: [{userId: 'fan', communityId: 'c'}],
    interests: [{userId: 'fan', eventId: 'e'}],
    participation: new Map([['other', ['participant']]]),
    hierarchy: new Map([
      ['p', {parent: null, configured: new Set(['chat'])}],
      ['s', {parent: 'p', configured: new Set(['chat'])}],
      ['other', {parent: 'p', configured: new Set(['chat'])}],
    ]),
    directOwners: new Map<string, readonly Owner[]>([
      ['p', [human('root'), bot('root-bot')]],
      ['s', [human('local'), bot('local-bot')]], ['other', [human('sibling')]],
    ]),
    accessPolicies: new Map<string, AccessPolicy>([
      ['p', 'invitation-only'], ['other', 'invitation-only'], ...(policy ? [['s', policy] as const] : []),
    ]),
    invitations: new Map<string, ReadonlyMap<string, InvitationStatus>>([
      ['s', new Map<string, InvitationStatus>([['untouched', 'accepted'], ...(status ? [[user, status] as const] : [])])],
      ['other', new Map([['guest', 'accepted']])],
    ]),
  } satisfies AccessSnapshot;
}

function unchanged<T extends AccessSnapshot>(before: T, operation: () => T): T {
  const original = structuredClone(before);
  const after = operation();
  assert.deepEqual(before, original);
  const {invitations: _old, ...oldFrame} = before;
  const {invitations: _new, ...newFrame} = after;
  assert.deepEqual(newFrame, oldFrame);
  assert.deepEqual(after.invitations.get('other'), before.invitations.get('other'));
  assert.equal(after.invitations.get('s')?.get('untouched'), 'accepted');
  return after;
}
function rejection(before: AccessSnapshot, operation: () => unknown) {
  const original = structuredClone(before);
  assert.throws(operation, {constructor: Error});
  assert.deepEqual(before, original);
}

test('Local policies distinguish eligibility from ownership and participation', () => {
  for (const policy of [undefined, 'open', 'invitation-only'] as const) {
    for (const status of [undefined, 'pending', 'accepted'] as const) {
      for (const user of ['guest', 'local', 'root', 'creator']) {
        const before = fixture(policy, status, user);
        const original = structuredClone(before);
        assert.equal(eligible(before, 's', user), policy !== 'invitation-only' || status === 'accepted');
        assert.deepEqual(before, original);
        assert.equal(before.participation.has('s'), false);
      }
    }
  }
});

test('Direct and inherited owners manage user invitation lifecycle equally', () => {
  for (const owner of managers) for (const revoker of managers) {
    const before = fixture('invitation-only');
    const actorCopy = structuredClone(owner);
    const pending = unchanged(before, () => issue(before, 's', owner, 'guest'));
    assert.equal(pending.invitations.get('s')?.get('guest'), 'pending');
    assert.equal(eligible(pending, 's', 'guest'), false);
    assert.strictEqual(issue(pending, 's', owner, 'guest'), pending);
    const accepted = unchanged(pending, () => accept(pending, 's', human('guest')));
    assert.equal(accepted.invitations.get('s')?.get('guest'), 'accepted');
    assert.equal(eligible(accepted, 's', 'guest'), true);
    assert.strictEqual(accept(accepted, 's', human('guest')), accepted);
    assert.strictEqual(issue(accepted, 's', owner, 'guest'), accepted);
    for (const source of [pending, accepted]) {
      const removed = unchanged(source, () => revoke(source, 's', revoker, 'guest'));
      assert.equal(removed.invitations.get('s')?.has('guest'), false);
      assert.equal(eligible(removed, 's', 'guest'), false);
      assert.strictEqual(revoke(removed, 's', revoker, 'guest'), removed);
      rejection(removed, () => accept(removed, 's', human('guest')));
      const reissued = issue(removed, 's', owner, 'guest');
      assert.equal(reissued.invitations.get('s')?.get('guest'), 'pending');
    }
    assert.deepEqual(owner, actorCopy);
  }
});

test('Reject unauthorized management missing spaces and invalid acceptance', () => {
  for (const status of [undefined, 'pending', 'accepted'] as const) {
    const before = fixture('invitation-only', status);
    for (const actor of [human('guest'), human('creator'), human('sibling'),
      bot('local'), human('local-bot'), bot('root'), human('root-bot')]) {
      const originalActor = structuredClone(actor);
      rejection(before, () => issue(before, 's', actor, 'guest'));
      rejection(before, () => revoke(before, 's', actor, 'guest'));
      assert.deepEqual(actor, originalActor);
    }
    for (const actor of [human('another-user'), bot('guest'), human('local'), human('root')]) {
      rejection(before, () => accept(before, 's', actor));
    }
    for (const actor of [...managers, human('guest')]) {
      rejection(before, () => issue(before, 'missing', actor, 'guest'));
      rejection(before, () => revoke(before, 'missing', actor, 'guest'));
      rejection(before, () => accept(before, 'missing', actor));
    }
    rejection(before, () => eligible(before, 'missing', 'guest'));
    if (!status) rejection(before, () => accept(before, 's', human('guest')));
  }
  // Ownership hierarchy membership alone must not establish space existence.
  const before = fixture();
  rejection(before, () => issue(before, 'p', human('root'), 'guest'));
  rejection(before, () => eligible(before, 'p', 'root'));
  // Owning one space grants no upward or sibling invitation management.
  rejection(before, () => issue(before, 'other', human('local'), 'guest'));
  rejection(before, () => revoke(before, 'other', human('local'), 'guest'));
});

test('Opaque user identities and local policy independence', () => {
  for (const policy of [undefined, 'open', 'invitation-only'] as const) {
    for (const user of ['', 'a:b', 'a', 'user\u0000id']) {
      const before = fixture(policy);
      const pending = unchanged(before, () => issue(before, 's', human('root'), user));
      assert.equal(eligible(pending, 's', user), policy !== 'invitation-only');
      const accepted = unchanged(pending, () => accept(pending, 's', human(user)));
      assert.equal(eligible(accepted, 's', user), true);
      const after = unchanged(accepted, () => revoke(accepted, 's', human('local'), user));
      assert.equal(eligible(after, 's', user), policy !== 'invitation-only');
    }
  }
  // Empty space/owner IDs work too; no nonempty-string policy is invented.
  const before = fixture('invitation-only');
  before.spaces.set('', before.spaces.get('s')!);
  before.hierarchy.set('', {parent: 'p', configured: new Set()});
  before.directOwners.set('', [human('')]);
  before.accessPolicies.set('', 'invitation-only');
  const pending = issue(before, '', human(''), '');
  assert.equal(eligible(pending, '', ''), false);
  const accepted = accept(pending, '', human(''));
  assert.equal(eligible(accepted, '', ''), true);
  const removed = revoke(accepted, '', human(''), '');
  assert.equal(removed.invitations.has(''), false);
  assert.strictEqual(revoke(removed, '', human(''), ''), removed);
});

// @relation(DD-007, scope=range_end)
// @relation(RN-026, scope=range_end)
// @relation(RF-018, scope=range_end)
