import { SetterOrUpdater } from "recoil"

export interface TestState<T> {
  get: () => T
  set: SetterOrUpdater<T>
}

// Holds a value behind a Recoil style setter, so a test can call the utilities that only take a setter.
export const createTestState = <T>(initialValue: T): TestState<T> => {
  let value = initialValue

  const set: SetterOrUpdater<T> = (valueOrUpdater) => {
    value = typeof valueOrUpdater === "function" ? (valueOrUpdater as (currentValue: T) => T)(value) : valueOrUpdater
  }

  return { get: () => value, set }
}
