import { describe, expect, it } from 'vitest'

import type { FinderCondition } from '../types/product-finder'
import { getConditionError, isActiveCondition, MAX_FINDER_CONDITIONS, readConditions, replaceCondition } from './product-finder-conditions'

const attributes = [{ id: 1, data_type: 4 }, { id: 2, data_type: 2 }, { id: 3, data_type: 6 }, { id: 4, data_type: 1 }]
const read = (value: unknown) => readConditions(JSON.stringify(value), attributes)

describe('product finder conditions', () => {
  it('keeps well formed conditions of the current item group', () => {
    const good = [
      { attribute_id: 1, kind: 'option_in', option_ids: [5, 6] },
      { attribute_id: 2, kind: 'num_between', min: 0.5, unit_id: 7 },
      { attribute_id: 3, kind: 'bool', state: 'unset' },
    ]
    expect(read(good)).toEqual(good)
  })

  it('drops hand typed junk instead of sending it', () => {
    for (const raw of [null, '', '{', '{}', 'null', '[1,null]']) expect(readConditions(raw, attributes)).toEqual([])
    expect(read([
      { attribute_id: 99, kind: 'bool', state: 'yes' },
      { attribute_id: 1, kind: 'bool', state: 'yes' },
      { attribute_id: 4, kind: 'option_in', option_ids: [1] },
      { attribute_id: 1, kind: 'option_in', option_ids: ['5', -1] },
      { attribute_id: 3, kind: 'bool', state: 'maybe' },
    ])).toEqual([])
    expect(read([{ attribute_id: 2, kind: 'num_between', min: -1, max: 1e12 }]).some(isActiveCondition)).toBe(false)
  })

  it('keeps only one condition per attribute', () => {
    expect(read([{ attribute_id: 3, kind: 'bool', state: 'yes' }, { attribute_id: 3, kind: 'bool', state: 'no' }])).toHaveLength(1)
    const one: FinderCondition[] = [{ attribute_id: 3, kind: 'bool', state: 'yes' }]
    expect(replaceCondition(one, 3, { attribute_id: 3, kind: 'bool', state: 'no' })).toEqual([{ attribute_id: 3, kind: 'bool', state: 'no' }])
    expect(replaceCondition(one, 3, null)).toEqual([])
  })

  it('explains reversed ranges and too many conditions', () => {
    expect(getConditionError([{ attribute_id: 2, kind: 'num_between', min: 5, max: 5 }])).toBe('')
    expect(getConditionError([{ attribute_id: 2, kind: 'num_between', min: 5, max: 1 }])).toContain('lớn hơn')
    const many = Array.from({ length: MAX_FINDER_CONDITIONS + 1 }, (_, i): FinderCondition => ({ attribute_id: i + 1, kind: 'bool', state: 'yes' }))
    expect(getConditionError(many)).toContain(String(MAX_FINDER_CONDITIONS))
  })
})
