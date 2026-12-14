import { describe, expect, it } from 'vitest'

import { PENDING_ROW } from './warehouse-site-fixture'
import { getSubStockRowId } from './sub-stock-row'

describe('getSubStockRowId', () => {
  it('tells apart two stock lines of the same product that differ only by company or by owner', () => {
    const otherCompany = { ...PENDING_ROW, company_id: 2 }
    const owner7 = { ...PENDING_ROW, owner_type: 2, owner_id: 7 }
    const owner8 = { ...PENDING_ROW, owner_type: 2, owner_id: 8 }
    const ids = [PENDING_ROW, otherCompany, owner7, owner8].map(getSubStockRowId)
    expect(new Set(ids).size).toBe(4)
    expect(getSubStockRowId({ ...PENDING_ROW })).toBe(getSubStockRowId(PENDING_ROW))
  })
})
