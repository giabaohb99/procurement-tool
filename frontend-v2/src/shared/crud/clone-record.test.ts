import { describe, expect, it } from 'vitest'

import { buildCloneRoute, buildCloneValues, parseCloneSourceId } from './clone-record'

describe('clone-record', () => {
  it('adds the source id to the create route', () => {
    expect(buildCloneRoute('/production/products/new', 12065)).toBe('/production/products/new?copyFrom=12065')
    expect(buildCloneRoute('/x/new?tab=a', '7')).toBe('/x/new?tab=a&copyFrom=7')
  })

  it('accepts only positive integer ids from the URL', () => {
    expect(parseCloneSourceId('12065')).toBe('12065')
    for (const bad of [null, '', '0', '-3', '12a', '1.5', '../1', ' ']) {
      expect(parseCloneSourceId(bad)).toBeUndefined()
    }
  })

  it('drops the key, audit stamps and omitted fields but keeps the rest', () => {
    const source = {
      id: 9,
      code: 'HH4690',
      name: 'Sản phẩm mẫu',
      unit: 'Gói',
      fixed_purchase_price: 3900,
      group_ids: [1, 2],
      created_at: '2026-12-01',
      updated_by: 3,
    }
    const values = buildCloneValues(source, ['code', 'fixed_purchase_price'])
    expect(values).toEqual({ name: 'Sản phẩm mẫu', unit: 'Gói', group_ids: [1, 2] })
    expect('code' in values).toBe(false)
    expect(source.code).toBe('HH4690')
  })
})
