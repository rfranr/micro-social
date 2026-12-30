import { removeCompletedEvent } from '../../domain/event-removal.ts';
import { EVENT_REMOVAL_CASES, type EventRemovalTestSnapshot } from './event-removal.cases.ts';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)

declare const process: { stdout: { write(value: string): void } };
declare function structuredClone<T>(value: T): T;

interface CapturedSnapshot {
  readonly communities: readonly unknown[];
  readonly events: readonly unknown[];
  readonly interests: readonly unknown[];
  readonly spaces: readonly unknown[];
  readonly subscriptions: readonly unknown[];
  readonly history: readonly unknown[];
}

function capture(snapshot: EventRemovalTestSnapshot): CapturedSnapshot {
  return {
    communities: [...snapshot.communities].map(([id, value]) => ({ id, ...structuredClone(value) })),
    events: [...snapshot.events].map(([id, value]) => ({ id, ...structuredClone(value) })),
    interests: structuredClone(snapshot.interests),
    spaces: [...snapshot.spaces].map(([id, value]) => ({ id, ...structuredClone(value) })),
    subscriptions: structuredClone(snapshot.subscriptions),
    history: structuredClone(snapshot.history),
  };
}

const observations = EVENT_REMOVAL_CASES.map(testCase => {
  const inputBefore = capture(testCase.before);
  let returned: EventRemovalTestSnapshot | null = null;
  let exception: { name: string; message: string } | null = null;
  try {
    returned = removeCompletedEvent(testCase.before, testCase.id, testCase.referenceTime);
  } catch (error) {
    exception = { name: error instanceof Error ? error.name : typeof error, message: String(error) };
  }
  const inputAfter = capture(testCase.before);
  const returnedCapture = returned === null ? null : capture(returned);
  const after = returnedCapture ?? inputAfter;
  const reference = Number.isNaN(testCase.referenceTime) ? 'NaN' :
    testCase.referenceTime === Number.POSITIVE_INFINITY ? 'Infinity' : testCase.referenceTime;
  const state = {
    id: testCase.id, reference,
    before: inputBefore.events, after: after.events,
    input_before: inputBefore, input_after: inputAfter,
    returned: returnedCapture ?? {}, exception: exception?.name ?? '', error: exception?.name ?? '',
    interests_before: inputBefore.interests, interests_after: after.interests,
    spaces_before: inputBefore.spaces, spaces_after: after.spaces,
    communities_before: inputBefore.communities, communities_after: after.communities,
    subscriptions_before: inputBefore.subscriptions, subscriptions_after: after.subscriptions,
    history_before: inputBefore.history, history_after: after.history,
  };
  return {
    name: testCase.name, expected: testCase.expected,
    input_before: inputBefore, input_after: inputAfter,
    returned: returnedCapture, exception, state,
  };
});

const json = JSON.stringify(observations);
if (json === undefined) throw new Error('Unable to serialize event-removal observations');
process.stdout.write(`${json}\n`);

// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
