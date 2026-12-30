import { describe, expect, it } from 'vitest'

import { listScopeChoices } from './scope-choices'

const SCOPES = ['own', 'assigned', 'dept', 'company', 'all'].map((key) => ({ key, label: key }))
const keys = (ownerOnly: boolean, current: string) => listScopeChoices(SCOPES, ownerOnly, current).map((s) => s.key)

describe('listScopeChoices', () => {
  it('offers only mine and all to entities filtered by creator', () => {
    expect(keys(true, 'own')).toEqual(['own', 'all'])
    expect(keys(false, 'own')).toHaveLength(SCOPES.length)
  })
  it('keeps a saved level that is no longer offered, so the select is not blank', () => {
    expect(keys(true, 'dept')).toEqual(['own', 'dept', 'all'])
    expect(keys(true, 'removed')).toEqual(['own', 'all'])
  })
})
