import { CelScalar, celEnv, isCelError, parse, plan, type CelInput } from '@bufbuild/cel';

// Verification-only conversion: JS numbers are CEL doubles; integral numbers
// must become bigint for the existing CEL int/safe-integer contracts.
export function celInput(value: unknown): CelInput {
  if (typeof value === 'number') return Number.isInteger(value) ? BigInt(value) : value;
  if (value === null || typeof value === 'string' || typeof value === 'boolean' || typeof value === 'bigint') return value;
  if (Array.isArray(value)) return value.map(celInput);
  if (typeof value === 'object' && (Object.getPrototypeOf(value) === Object.prototype || Object.getPrototypeOf(value) === null)) {
    return new Map(Object.entries(value).map(([key, item]) => [key, celInput(item)]));
  }
  throw new Error(`Unsupported CEL input: ${typeof value}`);
}

// Read only the folded-string constraint mapping used by RF-007, not general
// YAML. Reject unsupported syntax rather than silently changing a predicate.
export function constraintsFromYaml(source: string): Record<string, string> {
  const constraints: Record<string, string> = {};
  let current = '';
  let mapping = false;
  for (const line of source.split(/\r?\n/)) {
    if (!line.trim() || line.trimStart().startsWith('#')) continue;
    if (line === 'constraints:' && !mapping) { mapping = true; continue; }
    const key = /^  ([a-z_]+): >-$/.exec(line);
    if (mapping && key && !(key[1] in constraints)) {
      current = key[1]; constraints[current] = ''; continue;
    }
    if (!current || !/^ {4,}\S/.test(line)) throw new Error(`Unsupported constraint YAML: ${line}`);
    constraints[current] += `${line.trim()} `;
  }
  if (!Object.keys(constraints).length || Object.values(constraints).some(value => !value.trim())) throw new Error('Empty CEL constraints');
  return constraints;
}

export function conformance(constraints: Record<string, string>) {
  const env = celEnv({ variables: { state: CelScalar.DYN } });
  const programs = new Map(Object.entries(constraints).map(([name, expression]) => [name, plan(env, parse(expression))]));
  return (name: string, state: unknown): void => {
    const program = programs.get(name);
    if (!program) throw new Error(`Unknown CEL contract: ${name}`);
    const result = program({ state: celInput(state) });
    if (result !== true) throw new Error(`Actual outcome violates CEL ${name}: ${isCelError(result) ? result.message : String(result)}`);
  };
}

declare function structuredClone<T>(value: T): T;

// Capture the original input separately from the adapter's CEL projection.
export function observe<Input, Result>(input: Input, invoke: () => Result) {
  const inputBefore = structuredClone(input);
  let returned: Result | null = null;
  let exception: unknown = null;
  try { returned = invoke(); } catch (error) { exception = error; }
  return { inputBefore, inputAfter: structuredClone(input), returned, exception };
}
