import { describe, expect, it } from 'vitest'

import {
  ALL,
  allowedSort,
  buildMatrixParams,
  EMPTY_FILTERS,
  expandLines,
  formatCompactMoney,
  isFiltering,
  moneyText,
  qtyText,
  shownSort,
  stockStatus,
} from './stock-matrix'

describe('qtyText / moneyText', () => {
  it('leaves zero, empty and malformed quantities blank and keeps decimals', () => {
    expect(qtyText(0)).toBe('')
    expect(qtyText('0.000')).toBe('')
    expect(qtyText(null)).toBe('')
    expect(qtyText('abc')).toBe('')
    expect(qtyText('350.5')).toBe('350,5')
    expect(qtyText(-30)).toBe('-30')
  })

  it('leaves null money blank (no permission) but shows zero', () => {
    expect(moneyText(null)).toBe('')
    expect(moneyText(0)).toBe('0')
    expect(moneyText('34072500')).toBe('34.072.500')
  })
})

describe('formatCompactMoney', () => {
  it('writes amounts from 10 million in billions with two decimals, smaller ones in full, null as a dash', () => {
    expect(formatCompactMoney(4_120_000_000)).toBe('4,12 tỷ')
    expect(formatCompactMoney(180_000_000)).toBe('0,18 tỷ')
    expect(formatCompactMoney(20_000_000)).toBe('0,02 tỷ')
    expect(formatCompactMoney(9_999_999)).toBe('9.999.999 đ')
    expect(formatCompactMoney(0)).toBe('0 đ')
    expect(formatCompactMoney(null)).toBe('-')
    expect(formatCompactMoney(undefined)).toBe('-')
  })
})

describe('stockStatus', () => {
  it('reports the shortage when below the minimum and Đủ otherwise', () => {
    expect(stockStatus({ min_qty: 12000, short_qty: 600 })).toEqual({
      tone: 'short',
      text: 'Thiếu 600',
    })
    expect(stockStatus({ min_qty: '8000', short_qty: '0' })).toEqual({ tone: 'ok', text: 'Đủ' })
    expect(stockStatus({ min_qty: 8000, short_qty: -500 })).toEqual({ tone: 'ok', text: 'Đủ' })
  })

  it('without a minimum reports Chờ kiểm for pending-only rows and Chưa đặt mức otherwise', () => {
    expect(stockStatus({ min_qty: null, pending_qc_qty: 200, usable_qty: null })).toEqual({
      tone: 'pending',
      text: 'Chờ kiểm',
    })
    expect(stockStatus({ min_qty: null, pending_qc_qty: 200, usable_qty: 10 })).toEqual({
      tone: 'none',
      text: 'Chưa đặt mức',
    })
    expect(stockStatus({})).toEqual({ tone: 'none', text: 'Chưa đặt mức' })
  })
})

describe('stockStatus with a zero minimum', () => {
  //  Lượt rà phần C, gợi ý 6: mức 0 trước đây bị ghi *Chưa đặt mức*.
  it('treats a minimum of 0 as set, so a row without shortage reads Đủ', () => {
    expect(stockStatus({ min_qty: 0, short_qty: null })).toEqual({ tone: 'ok', text: 'Đủ' })
  })
})

describe('allowedSort', () => {
  it('drops money sort keys for viewers who cannot see money and keeps the rest', () => {
    expect(allowedSort('total_value', false)).toBe('')
    expect(allowedSort('avg_cost', false)).toBe('')
    expect(allowedSort('total_value', true)).toBe('total_value')
    expect(allowedSort('total_qty', false)).toBe('total_qty')
    expect(allowedSort('', true)).toBe('')
  })
})

describe('buildMatrixParams', () => {
  it('sends nothing for empty filters', () => {
    expect(buildMatrixParams(EMPTY_FILTERS)).toEqual({})
    expect(isFiltering(EMPTY_FILTERS)).toBe(false)
  })

  it('sends every chosen filter, keeps brand 0 and company 0, drops site 0 and malformed numbers', () => {
    const params = buildMatrixParams({
      q: '  CHA ',
      companyId: '0',
      itemRole: '1',
      itemGroup: '  Nhãn ',
      brandId: '0',
      siteId: '0',
      subKind: 'x3',
      shortOnly: true,
      defectOnly: true,
    })
    expect(params).toEqual({
      q: 'CHA',
      company_id: 0,
      item_role: 1,
      item_group: 'Nhãn',
      brand_id: 0,
      short: 1,
      defect: 1,
    })
  })

  //  bao-CR-810 rút gọn kho con: máy chủ bỏ `product_group`; gửi tên cũ là bộ lọc Loại mã mất tác dụng mà không ai hay.
  it('never sends the retired product_group key and keeps item role 0 as the unclassified filter', () => {
    const params = buildMatrixParams({ ...EMPTY_FILTERS, itemRole: '0' })
    expect(params).toEqual({ item_role: 0 })
    expect(params).not.toHaveProperty('product_group')
    expect(isFiltering({ ...EMPTY_FILTERS, itemRole: '0' })).toBe(true)
  })

  it('drops a blank or all item group and a malformed item role', () => {
    expect(buildMatrixParams({ ...EMPTY_FILTERS, itemGroup: '   ', itemRole: 'abc' })).toEqual({})
    expect(isFiltering({ ...EMPTY_FILTERS, itemGroup: 'Chai' })).toBe(true)
  })

  it('detects each active filter', () => {
    expect(isFiltering({ ...EMPTY_FILTERS, q: ' ' })).toBe(false)
    expect(isFiltering({ ...EMPTY_FILTERS, siteId: '5' })).toBe(true)
    expect(isFiltering({ ...EMPTY_FILTERS, companyId: '0' })).toBe(true)
    expect(isFiltering({ ...EMPTY_FILTERS, shortOnly: true })).toBe(true)
    expect(isFiltering({ ...EMPTY_FILTERS, brandId: ALL, defectOnly: true })).toBe(true)
  })
})

describe('expandLines', () => {
  const doc = {
    doc_code: 'PCK00041',
    from_name: 'Dego CT',
    to_name: 'Agri',
    shipped_at: '2026-12-10',
    qty: 1000,
  }

  it('groups subs by site, brackets scrap and held stock, drops zeros and lists transit docs on their own without a transit sub', () => {
    const lines = expandLines({
      subs: [
        { site_id: 1, site_name: 'Dego CT', sub_name: 'Bao bì', sub_kind: 1, qty: '8400' },
        { site_id: 1, site_name: 'Dego CT', sub_name: 'Lỗi', sub_kind: 3, qty: 150 },
        { site_id: 1, site_name: 'Dego CT', sub_name: 'Hủy', sub_kind: 5, qty: 30 },
        { site_id: 1, site_name: 'Dego CT', sub_name: 'Chờ kiểm', sub_kind: 2, qty: 0 },
        { site_id: 2, site_name: 'Agri', sub_name: 'Giữ hộ', sub_kind: 4, qty: 5 },
      ],
      transit: [doc],
    })
    expect(lines).toEqual([
      { text: 'Dego CT › Dùng được 8.400 · Lỗi 150 · (Hủy 30)' },
      { text: 'Agri › (Giữ hộ 5)' },
      { text: 'Vận chuyển › PCK00041 Dego CT → Agri, xuất 10/12 (1.000)' },
    ])
  })

  it('puts transit docs as uncounted detail lines right under the transit sub row', () => {
    const lines = expandLines({
      subs: [
        {
          site_id: 9,
          site_name: 'Đang vận chuyển',
          site_kind: 'transit',
          sub_name: 'Hàng đang đi đường',
          sub_kind: 0,
          qty: 1000,
        },
        { site_id: 1, site_name: 'Dego CT', sub_name: 'Bao bì', sub_kind: 1, qty: 8400 },
      ],
      transit: [doc],
    })
    expect(lines).toEqual([
      { text: 'Đang vận chuyển › Hàng đang đi đường 1.000' },
      { text: '└ PCK00041 Dego CT → Agri, xuất 10/12 (1.000)', detail: true },
      { text: 'Dego CT › Dùng được 8.400' },
    ])
  })

  it('keeps two sites with the same name on separate lines', () => {
    const lines = expandLines({
      subs: [
        { site_id: 1, site_name: 'Kho chính', sub_name: 'Bao bì', sub_kind: 1, qty: 10 },
        { site_id: 2, site_name: 'Kho chính', sub_name: 'Bao bì', sub_kind: 1, qty: 20 },
      ],
      transit: [],
    })
    expect(lines.map((l) => l.text)).toEqual(['Kho chính › Dùng được 10', 'Kho chính › Dùng được 20'])
  })

  it('returns a single message when nothing is left anywhere', () => {
    expect(expandLines({ subs: [], transit: [] })).toEqual([
      { text: 'Mã này không còn số ở ngăn nào.' },
    ])
  })
})

describe('shownSort: mũi tên tiêu đề cột theo cách xếp máy chủ đang dùng', () => {
  it('đã chọn cột mà máy chủ về mặc định thì theo máy chủ', () => {
    expect(shownSort('site_9', 'desc', { sort_by: 'product_code', sort_dir: 'asc' })).toEqual({ sortBy: 'product_code', sortDir: 'asc' })
  })

  it('chưa chọn cột, hoặc máy chủ cũ không trả, thì theo đường dẫn', () => {
    expect(shownSort('', 'asc', { sort_by: 'product_code', sort_dir: 'asc' })).toEqual({ sortBy: '', sortDir: 'asc' })
    expect(shownSort('qty', 'desc', {})).toEqual({ sortBy: 'qty', sortDir: 'desc' })
    expect(shownSort('qty', 'desc', undefined)).toEqual({ sortBy: 'qty', sortDir: 'desc' })
  })
})
