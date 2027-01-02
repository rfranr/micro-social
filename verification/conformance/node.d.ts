// Minimal verification-only declaration; no additional typings dependency.
declare module 'node:assert/strict' {
  export function deepStrictEqual(actual: unknown, expected: unknown): void;
}
