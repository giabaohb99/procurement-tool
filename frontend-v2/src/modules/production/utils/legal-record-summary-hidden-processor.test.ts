import { describe, expect, it } from 'vitest'

import { describeScopes, HIDDEN_PROCESSOR_SCOPE, UNLIMITED_SCOPE } from './legal-record-summary'
import { canSeeProcessors } from './processor-visibility'

describe('processors hidden by permission (duoc-CR-939)', () => {
  it('never says a limited record is unlimited', () => {
    expect(describeScopes([], true)).toEqual([HIDDEN_PROCESSOR_SCOPE])
    expect(describeScopes([], false)).toEqual([UNLIMITED_SCOPE])
  })

  it('shows processors to key holders and legal editors only', () => {
    const allow = (...held: string[]) => (e: string, a: string) => held.includes(`${e}.${a}`)
    expect(canSeeProcessors(allow('allowed_processor.read'))).toBe(true)
    expect(canSeeProcessors(allow('legal_name.write'))).toBe(true)
    expect(canSeeProcessors(allow('legal_name.read'))).toBe(false)
  })
})
