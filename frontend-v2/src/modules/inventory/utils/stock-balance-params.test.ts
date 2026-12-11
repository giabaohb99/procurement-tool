import { describe, expect, it } from 'vitest'

import { buildStockBalanceParams, HAS_STOCK_ONLY, SHARED_BRAND_FILTER } from './stock-balance-params'

const ALL = 'all'
const base = { warehouseId: ALL, companyId: ALL, brandId: ALL, condition: ALL, hasStock: HAS_STOCK_ONLY, q: '' }

describe('buildStockBalanceParams', () => {
  it('shows only lines with stock by default', () => {
    expect(buildStockBalanceParams(base, ALL)).toEqual({ has_stock: 1 })
    expect(buildStockBalanceParams({ ...base, hasStock: '0' }, ALL)).toEqual({})
  })

  it('sends brand 0 for shared goods, a real filter, not "all"', () => {
    expect(buildStockBalanceParams({ ...base, brandId: SHARED_BRAND_FILTER }, ALL)).toMatchObject({ brand_id: 0 })
  })

  it('drops warehouse 0 and non-numeric values the server would reject', () => {
    const params = buildStockBalanceParams({ ...base, warehouseId: '0', companyId: '1x', condition: '-2' }, ALL)
    expect(params).toEqual({ has_stock: 1 })
  })

  it('passes a group warehouse id through untouched, the server adds its children', () => {
    expect(buildStockBalanceParams({ ...base, warehouseId: '12', q: ' VT ' }, ALL)).toEqual({
      warehouse_id: 12,
      has_stock: 1,
      q: 'VT',
    })
  })
})
