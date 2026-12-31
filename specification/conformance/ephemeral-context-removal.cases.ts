import { createCommunity } from '../../domain/communities.ts';
import { incorporateEvent } from '../../domain/events.ts';
import { createSocialSpace } from '../../domain/social-spaces.ts';
import type { EphemeralContextSnapshot } from '../../domain/ephemeral-context-removal.ts';
import type { InvitationStatus } from '../../domain/restricted-access.ts';

// @relation(RF-008, scope=range_start)
// @relation(RF-016, scope=range_start)
// @relation(DD-002, scope=range_start)

export interface EphemeralRemovalCase {
  readonly name: string;
  readonly expected: 'remove' | 'reject';
  readonly before: EphemeralContextSnapshot;
  readonly id: string;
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
    history: [{ userId: 'guest', summary: 'existing' }],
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
  { name: 'remove local context data only', expected: 'remove', before: standard, id: 's' },
  { name: 'missing space', expected: 'reject', before: standard, id: 'missing' },
  { name: 'missing associated event', expected: 'reject', before: missingEvent, id: 's' },
  { name: 'would orphan descendant hierarchy node', expected: 'reject', before: descendant, id: 's' },
];

// @relation(DD-002, scope=range_end)
// @relation(RF-016, scope=range_end)
// @relation(RF-008, scope=range_end)
