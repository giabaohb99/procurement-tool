import { describe, expect, it } from 'vitest'

import {
  ALL,
  buildMatrixParams,
  EMPTY_FILTERS,
  expandLines,
  formatCompactMoney,
  isFiltering,
  moneyText,
  qtyText,
  stockStatus,
} from './stock-matrix'

describe('qtyText / moneyText', () => {
  it('ô số lượng 0, rỗng, chuỗi hỏng thì để trống; số lẻ giữ phần thập phân', () => {
    expect(qtyText(0)).toBe('')
    expect(qtyText('0.000')).toBe('')
    expect(qtyText(null)).toBe('')
    expect(qtyText('abc')).toBe('')
    expect(qtyText('350.5')).toBe('350,5')
    expect(qtyText(-30)).toBe('-30')
  })

  it('ô tiền: null rỗng (thiếu quyền), 0 vẫn là 0', () => {
    expect(moneyText(null)).toBe('')
    expect(moneyText(0)).toBe('0')
    expect(moneyText('34072500')).toBe('34.072.500')
  })
})

describe('formatCompactMoney', () => {
  it('từ 10 triệu ghi theo tỷ hai chữ số lẻ, nhỏ hơn ghi đủ, null là gạch', () => {
    expect(formatCompactMoney(4_120_000_000)).toBe('4,12 tỷ')
    expect(formatCompactMoney(180_000_000)).toBe('0,18 tỷ')
    expect(formatCompactMoney(20_000_000)).toBe('0,02 tỷ')
    expect(formatCompactMoney(9_999_999)).toBe('9.999.999')
    expect(formatCompactMoney(0)).toBe('0')
    expect(formatCompactMoney(null)).toBe('-')
    expect(formatCompactMoney(undefined)).toBe('-')
  })
})

describe('stockStatus', () => {
  it('có mức và thiếu thì Thiếu N, không thiếu thì Đủ', () => {
    expect(stockStatus({ min_qty: 12000, short_qty: 600 })).toEqual({ tone: 'short', text: 'Thiếu 600' })
    expect(stockStatus({ min_qty: '8000', short_qty: '0' })).toEqual({ tone: 'ok', text: 'Đủ' })
    expect(stockStatus({ min_qty: 8000, short_qty: -500 })).toEqual({ tone: 'ok', text: 'Đủ' })
  })

  it('chưa đặt mức: chỉ có hàng chờ kiểm thì Chờ kiểm, còn lại Chưa đặt mức', () => {
    expect(stockStatus({ min_qty: null, pending_qc_qty: 200, usable_qty: null })).toEqual({ tone: 'pending', text: 'Chờ kiểm' })
    expect(stockStatus({ min_qty: 0, pending_qc_qty: 200, usable_qty: 10 })).toEqual({ tone: 'none', text: 'Chưa đặt mức' })
    expect(stockStatus({})).toEqual({ tone: 'none', text: 'Chưa đặt mức' })
  })
})

describe('buildMatrixParams', () => {
  it('bộ lọc trống không gửi gì', () => {
    expect(buildMatrixParams(EMPTY_FILTERS)).toEqual({})
    expect(isFiltering(EMPTY_FILTERS)).toBe(false)
  })

  it('gửi đủ ô đang chọn; thương hiệu 0 (dùng chung) và công ty 0 (Dego Organic) vẫn gửi, kho 0 và số hỏng thì bỏ', () => {
    const params = buildMatrixParams({
      q: '  CHA ',
      companyId: '0',
      itemRole: '1',
      brandId: '0',
      siteId: '0',
      subKind: 'x3',
      shortOnly: true,
      defectOnly: true,
    })
    expect(params).toEqual({ q: 'CHA', company_id: 0, product_group: 1, brand_id: 0, short: 1, defect: 1 })
  })

  it('isFiltering bắt được từng ô', () => {
    expect(isFiltering({ ...EMPTY_FILTERS, q: ' ' })).toBe(false)
    expect(isFiltering({ ...EMPTY_FILTERS, siteId: '5' })).toBe(true)
    expect(isFiltering({ ...EMPTY_FILTERS, companyId: '0' })).toBe(true)
    expect(isFiltering({ ...EMPTY_FILTERS, shortOnly: true })).toBe(true)
    expect(isFiltering({ ...EMPTY_FILTERS, brandId: ALL, defectOnly: true })).toBe(true)
  })
})

describe('expandLines', () => {
  it('gộp kho con theo kho vật lý; Hủy và Giữ hộ trong ngoặc; số 0 bỏ; phiếu đang chuyển một dòng', () => {
    const lines = expandLines({
      subs: [
        { site_name: 'Dego CT', sub_name: 'Bao bì', sub_kind: 1, qty: '8400' },
        { site_name: 'Dego CT', sub_name: 'Lỗi', sub_kind: 3, qty: 150 },
        { site_name: 'Dego CT', sub_name: 'Hủy', sub_kind: 5, qty: 30 },
        { site_name: 'Dego CT', sub_name: 'Chờ kiểm', sub_kind: 2, qty: 0 },
        { site_name: 'Agri', sub_name: 'Giữ hộ', sub_kind: 4, qty: 5 },
      ],
      transit: [{ doc_code: 'PCK00041', from_name: 'Dego CT', to_name: 'Agri', shipped_at: '2026-12-10', qty: 1000 }],
    })
    expect(lines).toEqual([
      'Dego CT › Bao bì 8.400 · Lỗi 150 · (Hủy 30)',
      'Agri › (Giữ hộ 5)',
      'Vận chuyển › PCK00041 Dego CT → Agri, xuất 10/12 (1.000)',
    ])
  })

  it('không còn số ở đâu thì báo một dòng', () => {
    expect(expandLines({ subs: [], transit: [] })).toEqual(['Mã này không còn số ở kho con nào.'])
  })
})
