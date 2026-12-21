import { describe, expect, it } from 'vitest'

import { deletedBrandLabel, findDefaultBrandId, formatBrandName, NO_BRAND_LABEL, withLineBrands } from './stock-brand'

describe('formatBrandName', () => {
  it('keeps the server label and writes Chưa có thương hiệu only when it is empty', () => {
    expect(formatBrandName('DEGO')).toBe('DEGO')
    expect(formatBrandName('')).toBe(NO_BRAND_LABEL)
    expect(formatBrandName(null)).toBe('Chưa có thương hiệu')
  })
})

describe('findDefaultBrandId', () => {
  it('finds DEGO by code, case-insensitive, lowest id like the server', () => {
    expect(findDefaultBrandId([{ id: 9, code: 'ABA' }, { id: 7, code: 'dego ' }, { id: 3, code: 'DEGO' }])).toBe(3)
  })

  it('returns null when the catalog has no DEGO or is empty', () => {
    expect(findDefaultBrandId([{ id: 9, code: 'ABA' }])).toBeNull()
    expect(findDefaultBrandId([])).toBeNull()
  })
})

describe('withLineBrands', () => {
  const catalog = [{ id: 1, code: 'DEGO', name: 'DEGO' }]

  it('adds the names the server sends per line when the catalog lacks them, keeps catalog names first', () => {
    const merged = withLineBrands(catalog, [
      { brand_id: 1, brand_name: 'Tên cũ', to_brand_id: 4, to_brand_name: 'Thương hiệu B' },
      { brand_id: 3, brand_name: 'Thương hiệu C', to_brand_id: null },
      { brand_id: 3, brand_name: 'Thương hiệu C', to_brand_id: null },
      { brand_id: 7, brand_name: '', to_brand_id: null },
    ])
    expect(merged.map((b) => [b.id, b.name])).toEqual([
      [1, 'DEGO'],
      [4, 'Thương hiệu B'],
      [3, 'Thương hiệu C'],
    ])
  })

  it('works without the catalog (viewer lacks product.read)', () => {
    expect(withLineBrands([], [{ brand_id: 1, brand_name: 'DEGO', to_brand_id: null }])).toEqual([{ id: 1, code: '', name: 'DEGO' }])
  })
})

describe('deletedBrandLabel', () => {
  it('names a deleted brand without a bare #id', () => {
    expect(deletedBrandLabel(1)).toBe('Thương hiệu đã xóa (mã 1)')
  })
})
