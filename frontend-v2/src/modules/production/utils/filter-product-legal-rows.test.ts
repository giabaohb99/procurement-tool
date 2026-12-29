import { describe, expect, it } from 'vitest'

import { buildLegalFilterOptions, filterProductLegalRows, NO_LEGAL_FILTER, sortProductLegalRows } from './filter-product-legal-rows'
import type { ProductLegalRow } from './product-legal-rows'

const doc = (doc_type: number, doc_no: string) => ({ id: doc_type, doc_type, doc_no, valid_to: null, state: 1, state_label: 'Còn hạn' })
const row = (id: number, over: Partial<ProductLegalRow> = {}): ProductLegalRow => ({
  id, name: `Tên ${id}`, company: '', code: '', recordId: id, documents: [], state: 1, stateLabel: 'Còn hạn', stateNote: '', stopped: '', exclusion: '', canAddRecord: false, ...over,
})
const rows = [
  row(1, { name: 'Đạm xanh', company: 'CÔNG TY A', documents: [doc(1, 'UQ-1'), doc(2, 'DK-9')] }),
  row(2, { company: 'CÔNG TY B', state: 5, stateLabel: 'Hết hạn', documents: [doc(1, 'UQ-2')] }),
  row(3, { stateNote: 'Không dùng cho mã này', exclusion: 'Chỉ dùng cho mã SP8', documents: [doc(2, 'DK-10')] }),
]
const idsOf = (keyword: string, over = {}) => filterProductLegalRows(rows, keyword, { ...NO_LEGAL_FILTER, ...over }).map((r) => r.id)

describe('filterProductLegalRows', () => {
  it('searches name, company and paper number without accents, and ignores papers that are not shown', () => {
    expect(idsOf('dam XANH')).toEqual([1])
    expect(idsOf('cong ty b')).toEqual([2])
    expect(idsOf('dk-9')).toEqual([1])
    expect(idsOf('dk-10')).toEqual([])
    expect(idsOf('  ')).toEqual([1, 2, 3])
  })

  it('filters by the state shown, paper type and company, combined', () => {
    expect(idsOf('', { state: 'Hết hạn' })).toEqual([2])
    expect(idsOf('', { state: 'Không dùng cho mã này' })).toEqual([3])
    expect(idsOf('', { docType: '1' })).toEqual([1, 2])
    expect(idsOf('', { docType: '1', company: 'CÔNG TY A' })).toEqual([1])
    expect(idsOf('', { company: 'none' })).toEqual([3])
  })

  it('offers only values that exist, with counts', () => {
    const options = buildLegalFilterOptions(rows)
    expect(options.docType.map((o) => o.value).sort()).toEqual(['1', '2'])
    expect(options.docType.find((o) => o.value === '1')?.label).toMatch(/\(2\)$/)
    expect(options.company.at(-1)).toEqual({ value: 'none', label: 'Chưa ghi (1)' })
  })
})

describe('sortProductLegalRows', () => {
  const dated = (id: number, valid_to: string | null, state: number, over = {}) => row(id, { state, documents: [{ ...doc(1, `S-${id}`), valid_to, state }], ...over })
  const items = [dated(1, null, 1), dated(2, '2026-11-09', 5), dated(3, '2028-12-08', 1), dated(4, '2020-01-01', 1, { stateNote: 'Không dùng cho mã này', exclusion: 'Chỉ dùng cho mã SP8' })]
  const sorted = (by: string, dir: 'asc' | 'desc') => sortProductLegalRows(items, by, dir).map((r) => r.id)

  it('sorts papers by the expiry date shown, rows without a shown date last both ways', () => {
    expect(sorted('papers', 'asc')).toEqual([2, 3, 1, 4])
    expect(sorted('papers', 'desc')).toEqual([3, 2, 1, 4])
  })

  it('sorts state from valid to expired and keeps the original order when no column is chosen', () => {
    expect(sorted('state', 'asc')).toEqual([1, 3, 2, 4])
    expect(sorted('', 'asc')).toEqual([1, 2, 3, 4])
  })
})
