import test from 'node:test';
import assert from 'node:assert/strict';
import { joinSocialSpace, leaveSocialSpace, assertContextualCapabilityUse } from './social-space-participation.ts';
import type { ParticipationSnapshot } from './social-space-participation.ts';
import { createCommunity } from './communities.ts';
import { incorporateEvent, scheduleEvent } from './events.ts';
import { createSocialSpace, openSocialSpace } from './social-spaces.ts';
import type { Owner } from './ownership.ts';
import type { InvitationStatus, AccessPolicy } from './restricted-access.ts';

// @relation(RF-006, scope=range_start)
// @relation(RN-016, scope=range_start)
// @relation(RN-017, scope=range_start)
// @relation(RN-018, scope=range_start)
// @relation(RN-022, scope=range_start)
// @relation(DD-002, scope=range_start)
// @relation(DD-003, scope=range_start)
// @relation(DD-006, scope=range_start)
// @relation(DD-007, scope=range_start)

const user = (actorId: string): Owner => ({ kind: 'user', actorId });
function fixture(opened = true, eligible = true, participant = false): ParticipationSnapshot {
  const communities = createCommunity(new Map(), 'c', 'music');
  const incorporated = incorporateEvent({communities, events: new Map()}, 'e', 'c', 'concert', user('event-creator'));
  const events = opened ? scheduleEvent(incorporated, 'e', {start: 20, end: 30}, 0) : incorporated;
  const initial = createSocialSpace({...events, spaces: new Map()}, 's', 'e', user('space-creator'));
  const openedSnapshot = opened
    ? openSocialSpace({...initial, hierarchy: new Map()}, 's', 10)
    : initial;
  return {
    ...openedSnapshot,
    hierarchy: new Map([
      ['root', {parent: null, configured: new Set(['chat', 'map'])}],
      ['s', {parent: 'root', configured: new Set(['chat'])}],
      ['other', {parent: 'root', configured: new Set(['chat'])}],
    ]),
    directOwners: new Map([['root', [user('owner')]], ['s', [user('local')]], ['other', [user('sibling')]]]),
    accessPolicies: new Map<string, AccessPolicy>(eligible ? [] : [['s', 'invitation-only']]),
    invitations: new Map<string, ReadonlyMap<string, InvitationStatus>>([
      ['s', new Map<string, InvitationStatus>(eligible ? [] : [['guest', 'pending']])],
    ]),
    participation: new Map([['s', new Set(participant ? ['guest'] : [])], ['other', new Set(['untouched'])]]),
    subscriptions: [{userId: 'guest', communityId: 'c'}],
    interests: [{userId: 'guest', eventId: 'e'}],
  } as ParticipationSnapshot;
}
function rejection(before: ParticipationSnapshot, call: () => unknown) {
  const original = structuredClone(before);
  assert.throws(call, {constructor: Error});
  assert.deepEqual(before, original);
}

test('Join an opened accessible space and repeat without change', () => {
  const before = fixture();
  const original = structuredClone(before);
  const joined = joinSocialSpace(before, 's', 'guest');
  assert.deepEqual([...joined.participation.get('s')!], ['guest']);
  assert.deepEqual(joined.participation.get('other'), new Set(['untouched']));
  assert.deepEqual(before, original);
  assert.equal(joinSocialSpace(joined, 's', 'guest'), joined);
  assert.deepEqual(joined, {...joined});
});

test('Reject joining a missing closed or inaccessible space', () => {
  for (const [state, space, id] of [[fixture(), 'missing', 'guest'], [fixture(false), 's', 'guest'], [fixture(true, false), 's', 'guest']] as const) {
    rejection(state, () => joinSocialSpace(state, space, id));
  }
});

test('Leave an existing space and repeat without change', () => {
  const before = fixture(true, true, true);
  const left = leaveSocialSpace(before, 's', 'guest');
  assert.equal(left.participation.get('s'), undefined);
  assert.equal(left.participation.get('other')!.has('untouched'), true);
  assert.deepEqual(before.participation.get('s'), new Set(['guest']));
  assert.equal(leaveSocialSpace(left, 's', 'guest'), left);
  rejection(before, () => leaveSocialSpace(before, 'missing', 'guest'));
});

test('Capability use requires participation access and effective capability', () => {
  const base = fixture(true, true, true);
  assert.equal(assertContextualCapabilityUse(base, 's', 'guest', 'chat'), undefined);
  const absent = fixture(true, true, false);
  rejection(absent, () => assertContextualCapabilityUse(absent, 's', 'guest', 'chat'));
  const denied = fixture(true, false, true);
  rejection(denied, () => assertContextualCapabilityUse(denied, 's', 'guest', 'chat'));
  const ownerNoAccess: ParticipationSnapshot = {...fixture(true, false, true),
    participation: new Map([['s', new Set(['owner'])]]),
  };
  rejection(ownerNoAccess, () => assertContextualCapabilityUse(ownerNoAccess, 's', 'owner', 'chat'));
  const ineffective: ParticipationSnapshot = {...base,
    hierarchy: new Map([['root', {parent: null, configured: new Set(['map'])}],
      ['s', {parent: 'root', configured: new Set(['chat'])}]]),
  };
  rejection(ineffective, () => assertContextualCapabilityUse(ineffective, 's', 'guest', 'chat'));
});

test('Access revocation blocks capability use without removing participation', () => {
  const before = fixture(true, true, true);
  const after: ParticipationSnapshot = {...before,
    accessPolicies: new Map([['s', 'invitation-only']]), invitations: new Map(),
  };
  assert.equal(after.participation.get('s')!.has('guest'), true);
  rejection(after, () => assertContextualCapabilityUse(after, 's', 'guest', 'chat'));
});

test('Participation is independent of subscriptions and event interest', () => {
  const before = fixture();
  const joined = joinSocialSpace(before, 's', 'guest');
  assert.deepEqual(joined.subscriptions, before.subscriptions);
  assert.deepEqual(joined.interests, before.interests);
  const left = leaveSocialSpace(joined, 's', 'guest');
  assert.deepEqual(left.subscriptions, before.subscriptions);
  assert.deepEqual(left.interests, before.interests);
  const inaccessible = fixture(true, false);
  rejection(inaccessible, () => joinSocialSpace(inaccessible, 's', 'guest'));
});

// @relation(DD-007, scope=range_end)
// @relation(DD-006, scope=range_end)
// @relation(DD-003, scope=range_end)
// @relation(DD-002, scope=range_end)
// @relation(RN-022, scope=range_end)
// @relation(RN-018, scope=range_end)
// @relation(RN-017, scope=range_end)
// @relation(RN-016, scope=range_end)
// @relation(RF-006, scope=range_end)
