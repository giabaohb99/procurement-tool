import { describe, expect, it } from 'vitest'

import type { LegalCheckDocument, LegalCheckRecord, LegalCheckResult, LegalScope } from '../types/legal'
import { describeExclusion, describeLegalRecord, needsReview, summarizeProductLegal } from './product-legal-summary'

const TODAY = '2026-12-24'
const doc = (over: Partial<LegalCheckDocument> = {}): LegalCheckDocument => ({ id: 1, doc_type: 1, doc_no: 'A', valid_to: '2027-12-24', state: 1, state_label: 'Còn hạn', ...over })
const record = (over: Partial<LegalCheckRecord> = {}): LegalCheckRecord => ({ id: 1, record_no: 1, biz_status: 1, state: 1, state_label: 'Còn hạn', applies: true, excluded_by: [], documents: [doc()], ...over })
const result = (over: Partial<LegalCheckResult> = {}): LegalCheckResult => ({ product_id: 7, display: 3, label: 'Còn hạn', warning: '', ...over })

describe('describeLegalRecord', () => {
  it('names the earliest document and skips papers without a date', () => {
    const r = record({ documents: [doc({ valid_to: '2030-01-01' }), doc({ id: 2, doc_type: 3, valid_to: null }), doc({ id: 3, doc_type: 2, valid_to: '2027-01-05' })] })
    expect(describeLegalRecord(r, TODAY)).toBe('Hết hạn sớm nhất: Giấy đăng ký, lưu hành, ngày 05/01/2027 (còn 12 ngày)')
  })

  it('names only the expired papers, not the good ones beside them', () => {
    const r = record({ state: 5, documents: [doc(), doc({ id: 2, doc_type: 5, valid_to: '2026-11-10', state: 5 })] })
    expect(describeLegalRecord(r, TODAY)).toBe('Đã hết hạn: Thông báo tiếp nhận hợp quy (10/11/2026)')
  })

  it('handles missing dates, no papers, papers without expiry, unknown type and exclusion', () => {
    expect(describeLegalRecord(record({ state: 3, documents: [doc({ state: 3, valid_to: null }), doc({ id: 2, state: 3, valid_to: null })] }), TODAY)).toBe('Chưa ghi ngày hết hạn: Ủy quyền')
    expect(describeLegalRecord(record({ state: 0, documents: [] }), TODAY)).toBe('Chưa nhập giấy tờ nào')
    expect(describeLegalRecord(record({ documents: [doc({ valid_to: null })] }), TODAY)).toBe('Các giấy không có thời hạn')
    expect(describeLegalRecord(record({ documents: [doc({ doc_type: 99, valid_to: TODAY })] }), TODAY)).toBe('Hết hạn sớm nhất: Giấy khác, ngày 24/12/2026 (hết hạn hôm nay)')
    expect(describeLegalRecord(record({ applies: false, excluded_by: ['brand', 'lạ'] }), TODAY)).toBe('Không dùng cho thương hiệu của mã này, lạ')
  })
})

describe('describeExclusion', () => {
  const scope = (over: Partial<LegalScope>): LegalScope => ({ id: 1, brand_id: null, company_id: null, supplier_id: null, product_id: null, relation_type: 0, relation_type_label: '', note: '', ...over })
  const excluded = (...dims: string[]) => record({ applies: false, excluded_by: dims })

  it('says who the record is for, only in the dimensions that excluded it, without repeating a name', () => {
    const scopes = [scope({ product_id: 1, product_code: 'A' }), scope({ product_id: 1, product_code: 'A' }), scope({ brand_id: 2, brand_name: 'X' })]
    expect(describeExclusion(excluded('product'), scopes)).toBe('Chỉ dùng cho mã A')
    expect(describeExclusion(excluded('product', 'brand'), scopes)).toBe('Chỉ dùng cho mã A; thương hiệu X')
  })

  it('shortens a long list and falls back to the id, then to the general sentence', () => {
    const many = [1, 2, 3, 4, 5].map((n) => scope({ product_id: n, product_code: n === 1 ? undefined : `P${n}` }))
    expect(describeExclusion(excluded('product'), many)).toBe('Chỉ dùng cho mã #1, P2, P3 và 2 mã khác')
    expect(describeExclusion(excluded('product'), [])).toBe('Không dùng cho mã này')
    expect(describeExclusion(excluded('product'), undefined)).toBe('Không dùng cho mã này')
  })
})

describe('needsReview', () => {
  it('counts only records in business, applying to the product, with a paper problem', () => {
    expect([2, 3, 4, 5].every((state) => needsReview(record({ state })))).toBe(true)
    expect([0, 1].some((state) => needsReview(record({ state })))).toBe(false)
    expect(needsReview(record({ state: 5, biz_status: 4 }))).toBe(false)
    expect(needsReview(record({ state: 5, applies: false }))).toBe(false)
  })
})

describe('summarizeProductLegal', () => {
  it('splits the deciding record from the others by id, whatever its position', () => {
    const s = summarizeProductLegal(result({ decided_record_id: 2, records: [record({ state: 5 }), record({ id: 2, record_no: 2 })] }), TODAY)
    expect(s.title).toBe('Giấy tờ còn hạn')
    expect(s.decided?.id).toBe(2)
    expect(s.others.map((r) => r.id)).toEqual([1])
  })

  it('says why there is no verdict instead of pretending the papers are fine', () => {
    expect(summarizeProductLegal(result({ display: 2 }), TODAY).detail).toBe('Tên này chưa có hồ sơ nào đang dùng.')
    expect(summarizeProductLegal(result({ display: 2, decided_record_id: null, records: [record({ state: 0, documents: [] })] }), TODAY)).toMatchObject({ title: 'Chưa có giấy tờ để theo dõi hạn', detail: 'Hồ sơ của tên này chưa nhập giấy tờ nào.', decided: undefined })
    expect(summarizeProductLegal(result({ display: 8, warning: 'loại bởi: mã', records: [record({ applies: false })] }), TODAY).detail).toMatch(/khai cho đối tượng khác/)
  })
})
