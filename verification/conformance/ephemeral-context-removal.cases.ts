import { createCommunity } from '../../implementation/domain/communities.ts';
import { incorporateEvent } from '../../implementation/domain/events.ts';
import { createSocialSpace } from '../../implementation/domain/social-spaces.ts';
import type { IndividualHistorySummary, EphemeralContextSnapshot } from '../../implementation/domain/ephemeral-context-removal.ts';
import type { InvitationStatus } from '../../implementation/domain/restricted-access.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)
// @relation(DD-005, scope=range_start)

export interface EphemeralRemovalCase {
  readonly name: string;
  readonly expected: 'remove' | 'reject';
  readonly before: EphemeralContextSnapshot;
  readonly id: string;
  readonly expectedHistory?: readonly IndividualHistorySummary[];
}

function base(): EphemeralContextSnapshot {
  const communities = createCommunity(new Map(), 'c', 'music');
  const incorporated = incorporateEvent({ communities, events: new Map() }, 'e', 'c', 'concert',
    { actorId: 'host', kind: 'user' });
  const one = createSocialSpace({ ...incorporated, spaces: new Map() }, 's', 'e',
    { actorId: 'creator', kind: 'user' });
  const two = createSocialSpace(one, 'other', 'e', { actorId: 'other', kind: 'automated-agent' });
  return {
    ...two,
    hierarchy: new Map([
      ['root', { parent: null, configured: new Set(['chat']) }],
      ['s', { parent: 'root', configured: new Set(['chat']) }],
      ['other', { parent: 'root', configured: new Set(['chat']) }],
    ]),
    directOwners: new Map([['s', [{ actorId: 'owner', kind: 'user' as const }]],
      ['other', [{ actorId: 'other-owner', kind: 'user' as const }]]]),
    accessPolicies: new Map([['s', 'invitation-only' as const], ['other', 'open' as const]]),
    invitations: new Map<string, ReadonlyMap<string, InvitationStatus>>([
      ['s', new Map([['guest', 'pending']])], ['other', new Map([['peer', 'accepted']])],
    ]),
    participation: new Map([['s', new Set(['guest'])], ['other', new Set(['peer'])]]),
    interests: [{ userId: 'guest', eventId: 'e' }],
    subscriptions: [{ userId: 'guest', communityId: 'c' }],
    history: [{ userId: 'guest', removedSocialSpaceCount: 2 },
      { userId: 'unrelated', removedSocialSpaceCount: 9 }],
  } as EphemeralContextSnapshot;
}

const standard = base();
const missingEvent: EphemeralContextSnapshot = { ...standard,
  events: new Map(),
};
const descendant: EphemeralContextSnapshot = { ...standard,
  hierarchy: new Map([...standard.hierarchy, ['child', { parent: 's', configured: new Set(['chat']) }]]),
};
export const EPHEMERAL_REMOVAL_CASES: readonly EphemeralRemovalCase[] = [
  { name: 'remove local context and increment existing summary', expected: 'remove', before: standard, id: 's',
    expectedHistory: [{ userId: 'guest', removedSocialSpaceCount: 3 }, { userId: 'unrelated', removedSocialSpaceCount: 9 }] },
  { name: 'new summary and opaque empty user identity', expected: 'remove', before: { ...standard,
    participation: new Map([['s', new Set(['', 'new', 'new'])]]) }, id: 's',
    expectedHistory: [...standard.history, { userId: '', removedSocialSpaceCount: 1 }, { userId: 'new', removedSocialSpaceCount: 1 }] },
  { name: 'absent participation creates no summary', expected: 'remove', before: { ...standard,
    participation: new Map() }, id: 's', expectedHistory: standard.history },
  { name: 'empty participation creates no summary', expected: 'remove', before: { ...standard,
    participation: new Map([['s', new Set()]]) }, id: 's', expectedHistory: standard.history },
  { name: 'zero count increments', expected: 'remove', before: { ...standard,
    history: [{ userId: 'guest', removedSocialSpaceCount: 0 }] }, id: 's',
    expectedHistory: [{ userId: 'guest', removedSocialSpaceCount: 1 }] },
  { name: 'maximum safe result', expected: 'remove', before: { ...standard,
    history: [{ userId: 'guest', removedSocialSpaceCount: Number.MAX_SAFE_INTEGER - 1 }] }, id: 's',
    expectedHistory: [{ userId: 'guest', removedSocialSpaceCount: Number.MAX_SAFE_INTEGER }] },
  { name: 'unrelated maximum count is preserved', expected: 'remove', before: { ...standard,
    history: [{ userId: 'unrelated', removedSocialSpaceCount: Number.MAX_SAFE_INTEGER }] }, id: 's',
    expectedHistory: [{ userId: 'unrelated', removedSocialSpaceCount: Number.MAX_SAFE_INTEGER },
      { userId: 'guest', removedSocialSpaceCount: 1 }] },
  ...[Number.MAX_SAFE_INTEGER, -1, 0.5, Number.MAX_SAFE_INTEGER + 1, Infinity].map(count => ({
    name: `invalid or overflowing count ${count} rejects atomically after another participant`,
    expected: 'reject' as const, before: { ...standard,
      participation: new Map([['s', new Set(['new', 'guest'])]]),
      history: [{ userId: 'guest', removedSocialSpaceCount: count }] }, id: 's',
  })),
  { name: 'missing space', expected: 'reject', before: standard, id: 'missing' },
  { name: 'missing associated event', expected: 'reject', before: missingEvent, id: 's' },
  { name: 'would orphan descendant hierarchy node', expected: 'reject', before: descendant, id: 's' },
];

// @relation(DD-005, scope=range_end)
// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
