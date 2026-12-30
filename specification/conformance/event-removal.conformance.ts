import { removeCompletedEvent } from '../../domain/event-removal.ts';
import { EVENT_REMOVAL_CASES, type EventRemovalTestSnapshot } from './event-removal.cases.ts';
import { observe } from './cel.ts';

// @relation(RF-007, scope=range_start)
// @relation(RN-023, scope=range_start)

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

export function eventRemovalObservations() {
  return EVENT_REMOVAL_CASES.map(testCase => {
    const input = structuredClone(testCase.before);
    const actual = observe(input, () => removeCompletedEvent(input, testCase.id, testCase.referenceTime));
    const inputBefore = capture(actual.inputBefore);
    const inputAfter = capture(actual.inputAfter);
    const returnedCapture = actual.returned === null ? null : capture(actual.returned);
    const exception = actual.exception === null ? '' :
      actual.exception instanceof Error ? actual.exception.name : typeof actual.exception;
    const after = returnedCapture ?? inputAfter;
    const state = {
      id: testCase.id, reference: testCase.referenceTime,
      before: inputBefore.events, after: after.events,
      input_before: inputBefore, input_after: inputAfter,
      returned: returnedCapture ?? {}, exception, error: exception,
      interests_before: inputBefore.interests, interests_after: after.interests,
      spaces_before: inputBefore.spaces, spaces_after: after.spaces,
      communities_before: inputBefore.communities, communities_after: after.communities,
      subscriptions_before: inputBefore.subscriptions, subscriptions_after: after.subscriptions,
      history_before: inputBefore.history, history_after: after.history,
    };
    return { name: testCase.name, expected: testCase.expected, actual, state };
  });
}

// @relation(RN-023, scope=range_end)
// @relation(RF-007, scope=range_end)
