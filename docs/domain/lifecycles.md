# Lifecycles and temporal boundaries

## Event and Social Space

An event has a scheduled occurrence with a start and end. The social space is a separate virtual grouping with its own opening and closing times. Participation can begin before the underlying event takes place.

Illustrative timing (not a finalized state machine):

```text
Social Space: |---------- active social context ----------|
Event:                 |---- occurrence ----|
              pre-delta                      post-delta
```

Candidate expressions:

- open(space) = start(event) - preDelta(space)
- close(space) = end(event) + postDelta(space)

Pre-event separation is accepted. A configurable post-event period is proposed. Zero post-delta is possible. Exact delta defaults, allowed ranges, ownership of timing configuration, event rescheduling/cancellation and deletion ordering are unresolved.

The originally discussed event states (scheduled, in progress, finished, deleted) are a working vocabulary, not a formally accepted transition system.

## Bounded RF-010 scheduling

[RF-010](../../requirements/functional.md#rf-010) and the [approved scheduling contract](../../specification/scheduling.md#event-scheduling-contract) add a separate in-memory operation on an unscheduled incorporated event. This iteration requires safe-integer UTC epoch millisecond start/end/reference instants with `start > reference` and `end > start` at scheduling time. Required end times are not a universal rule for future event types. These comparisons are not ongoing state invariants: an existing schedule remains unchanged as time progresses or later scheduling calls supply a later reference. **Current v0.3 enforced behavior:** `scheduleEvent` throws a plain `Error` for a nonexistent event, an already scheduled event, any non-safe-integer reference/start/end, `start <= reference`, or `end <= start`. Rejection preserves the entire input state. These checks supersede the original identity/temporal caller-only preconditions in [OQ-014](../../discovery/open-questions.md#oq-014-rf-010-scheduling-semantics); otherwise valid snapshots and external eligibility still have no implemented/verified production guarantor. Repeated scheduling/rescheduling is rejected, not a lifecycle update. No lifecycle state machine, clock reading, timer, cancellation or deletion behavior is implied.

## Deletion

- Completed events are removed along with their event interest relationships. The approved bounded RF-007 operation is explicit: a scheduled event is eligible at safe-integer `referenceTime >= end`; removal rejects if any social space still references it, preserving the entire input. It does not cascade-delete spaces.
- Social spaces and contextual participation/interactions are ephemeral; they must not become permanent social relationships. RF-008 remains a separate functional iteration.
- Subscriptions and user identities survive event and social-space removal.
- Permitted individual aggregate activity summaries may survive; RF-016 remains a separate functional iteration.
- OQ-001 remains open for remaining lifecycle semantics, including cancellation/rescheduling effects, post-occurrence space lifetime and other deletion ordering.

No database cascade, TTL, background scheduler or physical erasure mechanism is selected.
