import { QueryClient } from '@tanstack/react-query'
import { describe, expect, it } from 'vitest'

import { queryKeys } from '@/shared/constants/query-keys'
import { invalidateProductData } from './invalidate-production'

describe('invalidateProductData', () => {
  it('invalidates both the list and the detail under a root, plus the history', async () => {
    const qc = new QueryClient()
    const k = queryKeys.production
    qc.setQueryData(k.boms({ product_id: 1 }), 'list')
    qc.setQueryData(k.bom(5), 'detail')
    qc.setQueryData(k.productHistory('product', 1, 'none'), 'history')
    qc.setQueryData(k.supplierCodes({}), 'codes')
    await invalidateProductData(qc, k.allBoms)
    expect(qc.getQueryState(k.boms({ product_id: 1 }))?.isInvalidated).toBe(true)
    expect(qc.getQueryState(k.bom(5))?.isInvalidated).toBe(true)
    expect(qc.getQueryState(k.productHistory('product', 1, 'none'))?.isInvalidated).toBe(true)
    expect(qc.getQueryState(k.supplierCodes({}))?.isInvalidated).toBe(false)
  })

  it('keeps supplier-code writes from touching the BOM roots', async () => {
    const qc = new QueryClient()
    const k = queryKeys.production
    qc.setQueryData(k.bom(5), 'detail')
    qc.setQueryData(k.supplierCodes({}), 'codes')
    await invalidateProductData(qc, k.allSupplierCodes)
    expect(qc.getQueryState(k.supplierCodes({}))?.isInvalidated).toBe(true)
    expect(qc.getQueryState(k.bom(5))?.isInvalidated).toBe(false)
  })
})
