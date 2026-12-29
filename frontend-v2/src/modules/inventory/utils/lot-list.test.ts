import { describe, expect, it } from 'vitest'

import {
  buildLotReportUrl,
  lotReportSearch,
  LOT_LIST_SORT_KEYS,
  LOT_MOVES_SORT_KEYS,
  lotSitesText,
  lotStatus,
  parseLotState,
  toServerSort,
} from './lot-list'

const product = { id: 5, code: 'DEMO-NAP01', name: 'Nắp DEMO', unit: 'Cái' }

describe('lotStatus: cột Tình trạng của lô', () => {
  it('hết hàng đứng trước mọi tình trạng khác', () => {
    expect(lotStatus({ qty: 0, is_usable: false, days_left: -3 })).toEqual({ text: 'Hết hàng', tone: 'muted' })
  })

  it('không dùng được, đã hết hạn, sắp hết hạn, dùng được', () => {
    expect(lotStatus({ qty: 5, is_usable: false, days_left: 200 }).text).toBe('Không dùng được')
    expect(lotStatus({ qty: 5, is_usable: false, days_left: -2 }).text).toBe('Không dùng được, đã hết hạn')
    expect(lotStatus({ qty: 5, is_usable: false, days_left: 10 }).text).toBe('Không dùng được, sắp hết hạn')
    expect(lotStatus({ qty: 5, is_usable: true, days_left: -1 }).text).toBe('Đã hết hạn')
    expect(lotStatus({ qty: 5, is_usable: true, days_left: 0 }).text).toBe('Sắp hết hạn')
    expect(lotStatus({ qty: 5, is_usable: true, days_left: 30 }).text).toBe('Sắp hết hạn')
    expect(lotStatus({ qty: 5, is_usable: true, days_left: 31 }).text).toBe('Dùng được')
    expect(lotStatus({ qty: 5, is_usable: true, days_left: null }).text).toBe('Dùng được')
  })
})

describe('lotSitesText: cột Đang ở', () => {
  it('một kho ghi tên kho, hai kho ghi 2 kho, rê chuột thấy từng kho kèm số', () => {
    expect(lotSitesText({ product, site_count: 1, sites: [{ id: 5, name: 'Kho A', qty: 297 }] }).text).toBe('Kho A')
    const two = lotSitesText({
      product,
      site_count: 2,
      sites: [
        { id: 5, name: 'Kho A', qty: 1200 },
        { id: 7, name: 'Kho B', qty: 80 },
      ],
    })
    expect(two.text).toBe('2 kho')
    expect(two.title).toBe('Kho A: 1.200 Cái\nKho B: 80 Cái')
  })

  it('hết hàng ở mọi kho thì để trống', () => {
    expect(lotSitesText({ product, site_count: 0, sites: [] })).toEqual({ text: '', title: '' })
  })
})

describe('buildLotReportUrl: Xuất Excel sang KB05 cùng bộ lọc', () => {
  const specs = [
    { key: 'warehouse_id', label: 'Kho', type: 'warehouse' as const },
    { key: 'company_id', label: 'Công ty', type: 'company' as const },
    { key: 'supplier_id', label: 'Nơi làm ra', type: 'supplier' as const },
    { key: 'q', label: 'Tìm', type: 'text' as const },
  ]

  it('đặt tham số theo loại ô lọc của báo cáo', () => {
    const url = new URL(buildLotReportUrl(specs, { q: 'L01', warehouseId: 5, companyId: 2, productId: 3 }), 'http://x')
    expect(url.pathname).toBe('/inventory/reports/KB05')
    //  Không mang Nơi làm ra dù KB05 có ô đó (mục 9 điểm 9).
    expect(Object.fromEntries(url.searchParams)).toEqual({ warehouse_id: '5', company_id: '2', q: 'L01' })
  })

  it('chưa có danh sách ô lọc hoặc không lọc gì thì chỉ mở báo cáo', () => {
    expect(buildLotReportUrl(undefined, { warehouseId: 5 })).toBe('/inventory/reports/KB05')
    expect(buildLotReportUrl(specs, {})).toBe('/inventory/reports/KB05')
  })
})

describe('lotReportSearch: chữ tìm mang sang KB05 (L-3)', () => {
  const items = [{ lot_no: 'DEMO-L01', product: { id: 5, code: 'DEMO-NAP01', name: 'Nắp', unit: 'Cái' } }]

  it('đúng số lô thì mang sang làm số lô', () => {
    expect(lotReportSearch(' demo-l01 ', items)).toEqual({ q: 'demo-l01' })
  })

  it('đúng mã hàng thì mang theo mã hàng', () => {
    expect(lotReportSearch('demo-nap01', items)).toEqual({ productId: 5 })
  })

  it('chữ khác (một phần, tên hàng) thì không mang', () => {
    expect(lotReportSearch('DEMO', items)).toEqual({})
    expect(lotReportSearch('Nắp', items)).toEqual({})
    expect(lotReportSearch(undefined, items)).toEqual({})
  })
})

describe('toServerSort', () => {
  it('dấu trừ là giảm, không chọn cột thì để máy chủ xếp mặc định', () => {
    expect(toServerSort('qty', 'desc')).toBe('-qty')
    expect(toServerSort('lot_no', 'asc')).toBe('lot_no')
    expect(toServerSort('', 'desc')).toBeUndefined()
  })

  it('bỏ tên cột ngoài danh sách cho phép', () => {
    expect(toServerSort('abc', 'asc', LOT_LIST_SORT_KEYS)).toBeUndefined()
    expect(toServerSort('qty', 'desc', LOT_LIST_SORT_KEYS)).toBe('-qty')
    expect(toServerSort('qty', 'desc', LOT_MOVES_SORT_KEYS)).toBeUndefined()
  })
})

describe('parseLotState', () => {
  it('chỉ nhận năm giá trị của hợp đồng', () => {
    expect(parseLotState('expiring')).toBe('expiring')
    expect(parseLotState('all')).toBeUndefined()
    expect(parseLotState('xoa')).toBeUndefined()
  })
})
