import { describe, expect, it } from 'vitest'

import { fromBinLabel, reasonBinErrors, toBinLabel } from './stock-reason-bins'

/** Chữ ô trống và luật ngăn của loại nhập xuất (A1 19/12, cùng luật `PATCH /api/stock/reasons/{id}`). */
describe('stock reason bins', () => {
  it('labels empty bins by doc type', () => {
    expect(fromBinLabel({ doc_type: 2, from_sub_kind: null, to_sub_kind: null })).toBe('Người lập chọn')
    expect(toBinLabel({ doc_type: 2, from_sub_kind: 1, to_sub_kind: null })).toBe('Ra khỏi kho')
    expect(toBinLabel({ doc_type: 3, from_sub_kind: null, to_sub_kind: null })).toBe('Kho đến người lập chọn')
    expect(fromBinLabel({ doc_type: 1, from_sub_kind: null, to_sub_kind: null })).toBe('Vào từ ngoài')
    expect(fromBinLabel({ doc_type: 3, from_sub_kind: 2, to_sub_kind: 1 })).toBe('Chờ kiểm')
    expect(toBinLabel({ doc_type: 3, from_sub_kind: 2, to_sub_kind: 1 })).toBe('Dùng được')
  })

  it('blocks a receipt from-bin, a non-transfer to-bin and the same bin on both sides', () => {
    expect(reasonBinErrors(1, 1, null)).toEqual(['Loại phiếu nhập không có ngăn đi'])
    expect(reasonBinErrors(2, 1, 3)).toEqual(['Chỉ loại phiếu chuyển mới có ngăn đến'])
    expect(reasonBinErrors(3, 3, 3)).toEqual(['Ngăn đi và ngăn đến không được trùng nhau'])
    expect(reasonBinErrors(3, null, null)).toEqual([])
    expect(reasonBinErrors(3, 2, 1)).toEqual([])
  })
})
