import { describe, expect, it } from 'vitest'

import { fromBinLabel, reasonBinErrors, reasonExample, reasonTextErrors, toBinLabel } from './stock-reason-bins'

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

  it('builds the example sentence from the picked bins for each doc type', () => {
    expect(reasonExample(3, 3, 1)).toBe('Ví dụ: lập phiếu 10 chai ở kho Agama thì trừ 10 ở ngăn Lỗi, cộng 10 vào ngăn Dùng được cùng kho.')
    expect(reasonExample(3, null, null)).toContain('ngăn người lập chọn (chưa chọn là Dùng được), cộng 10 vào kho đến người lập chọn.')
    expect(reasonExample(2, 5, null)).toContain('trừ 10 ở ngăn Chờ hủy, 10 chai ra khỏi kho.')
    expect(reasonExample(1, null, null)).toContain('cộng 10 vào kho, vào ngăn theo tình trạng hàng của từng dòng.')
    expect(reasonExample(4, 2, null)).toContain('tăng hoặc giảm 10 ở ngăn Chờ kiểm.')
  })

  it('blocks an empty or too long name and a too long description', () => {
    expect(reasonTextErrors('  ', '')).toEqual(['Tên không được để trống'])
    expect(reasonTextErrors('a'.repeat(101), '')).toEqual(['Tên tối đa 100 ký tự'])
    expect(reasonTextErrors(' Tên ', 'a'.repeat(256))).toEqual(['Mô tả tối đa 255 ký tự'])
    expect(reasonTextErrors('a'.repeat(100), ' '.repeat(300))).toEqual([])
  })
})
