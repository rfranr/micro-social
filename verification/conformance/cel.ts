import { deepStrictEqual } from 'node:assert/strict';
import { parse as parseYaml } from 'yaml';
import { CelScalar, celEnv, isCelError, parse, plan, type CelInput } from '@bufbuild/cel';

// Verification-only normalization. Ordered key/value entries retain Map order
// and identity without requiring operation-specific snapshot projections.
export function celInput(value: unknown): CelInput {
  if (typeof value === 'number') return Number.isInteger(value) ? BigInt(value) : value;
  if (value === null || typeof value === 'string' || typeof value === 'boolean' || typeof value === 'bigint') return value;
  if (value instanceof Map) return [...value].map(([key, item]) => celInput({ key, value: item }));
  if (value instanceof Set) return [...value].map(celInput);
  if (Array.isArray(value)) return value.map(celInput);
  if (typeof value === 'object' && (Object.getPrototypeOf(value) === Object.prototype || Object.getPrototypeOf(value) === null)) {
    return new Map(Object.entries(value).map(([key, item]) => [key, celInput(item)]));
  }
  throw new Error(`Unsupported CEL input: ${typeof value}`);
}

export function constraintsFromYaml(source: string): Record<string, string> {
  const document = parseYaml(source);
  const constraints: unknown = document?.constraints;
  if (!constraints || typeof constraints !== 'object' || Array.isArray(constraints) ||
      !Object.keys(constraints).length || Object.values(constraints).some(value => typeof value !== 'string' || !value.trim())) {
    throw new Error('Expected a nonempty YAML constraints mapping of CEL strings');
  }
  return constraints as Record<string, string>;
}

export interface Observation<Request, Input, Result> {
  readonly request: Request;
  readonly inputBefore: Input;
  readonly inputAfter: Input;
  readonly result: Result | null;
  readonly error: unknown;
}

declare function structuredClone<T>(value: T): T;

export function observe<Request, Input, Result>(request: Request, input: Input,
  invoke: (input: Input, request: Request) => Result): Observation<Request, Input, Result> {
  const working = structuredClone(input);
  const capturedRequest = structuredClone(request);
  const inputBefore = structuredClone(working);
  let result: Result | null = null;
  let error: unknown = null;
  try { result = invoke(working, structuredClone(capturedRequest)); } catch (caught) { error = caught; }
  return { request: capturedRequest, inputBefore, inputAfter: structuredClone(working), result: structuredClone(result), error };
}

export function conformance(constraints: Record<string, string>) {
  const env = celEnv({ variables: { state: CelScalar.DYN } });
  const programs = new Map(Object.entries(constraints).map(([name, expression]) => [name, plan(env, parse(expression))]));
  return <Request, Input, Result>(name: string, request: Request, input: Input, invoke: (input: Input, request: Request) => Result) => {
    const program = programs.get(name);
    if (!program) throw new Error(`Unknown CEL contract: ${name}`);
    const observation = observe(request, input, invoke);
    const error = observation.error;
    const state = { ...observation, error: error === null ? null : {
      name: error instanceof Error ? error.name : typeof error, message: String(error),
      plain: error instanceof Error && error.constructor === Error,
    } };
    const outcome = program({ state: celInput(state) });
    if (outcome !== true) throw new Error(`Actual outcome violates CEL ${name}: ${isCelError(outcome) ? outcome.message : String(outcome)}`);
    deepStrictEqual(observation.inputAfter, observation.inputBefore);
    return observation;
  };
}
