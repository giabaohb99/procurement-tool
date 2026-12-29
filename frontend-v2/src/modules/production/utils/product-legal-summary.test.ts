import { describe, expect, it } from 'vitest'

import type { LegalCheckDocument, LegalCheckRecord, LegalScope } from '../types/legal'
import { describeExclusion, sortDocumentsByUrgency } from './product-legal-summary'

const doc = (over: Partial<LegalCheckDocument> = {}): LegalCheckDocument => ({ id: 1, doc_type: 1, doc_no: 'A', valid_to: '2027-12-24', state: 1, state_label: 'Còn hạn', ...over })
const record = (over: Partial<LegalCheckRecord> = {}): LegalCheckRecord => ({ id: 1, legal_name_id: 5, legal_name: 'Tên thử', legal_name_code: 'PL-5', record_no: 1, biz_status: 1, state: 1, state_label: 'Còn hạn', applies: true, excluded_by: [], documents: [doc()], ...over })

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

describe('sortDocumentsByUrgency', () => {
  it('puts the worst state first, then the earliest expiry, and papers without a date last', () => {
    const papers = [doc({ id: 1, valid_to: null }), doc({ id: 2 }), doc({ id: 3, state: 5, valid_to: '2026-01-01' }), doc({ id: 4, state: null, valid_to: null }), doc({ id: 5, valid_to: '2027-01-01' })]
    expect(sortDocumentsByUrgency(papers).map((d) => d.id)).toEqual([3, 5, 2, 1, 4])
    expect(sortDocumentsByUrgency([])).toEqual([])
  })
})
