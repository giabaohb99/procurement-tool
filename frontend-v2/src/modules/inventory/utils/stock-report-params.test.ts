import { describe, expect, it } from 'vitest'

import type { StockReportFilterSpec } from '../types/stock-report'
import {
  applyReportFilterChanges,
  buildLedgerDrillUrl,
  buildReportFilterParams,
  formatReportValue,
  getStockReportPath,
  getTileReportUrl,
  isReportFiltering,
  readLedgerLotId,
  readReportFilterValues,
} from './stock-report-params'

const LEDGER_FILTERS: StockReportFilterSpec[] = [
  { key: 'date_from', label: 'Từ ngày', type: 'date_from', required: true, default: '2026-12-01' },
  { key: 'date_to', label: 'Đến ngày', type: 'date_to', required: true, default: '2026-12-31' },
  { key: 'warehouse_id', label: 'Kho', type: 'warehouse' },
  { key: 'product_id', label: 'Mã hàng', type: 'product' },
  { key: 'brand_id', label: 'Thương hiệu', type: 'brand' },
  { key: 'condition', label: 'Tình trạng', type: 'condition' },
  { key: 'only_short', label: 'Chỉ dòng cần đặt', type: 'bool', default: true },
  { key: 'expire_days', label: 'Hết hạn trong', type: 'number' },
  { key: 'mismatch', label: 'Loại lệch', type: 'select', options: [{ value: 'qty', label: 'Số lượng khác' }] },
  { key: 'q', label: 'Số phiếu', type: 'text' },
]

describe('readReportFilterValues', () => {
  it('falls back to the server default when the param is absent or empty, as the server itself does', () => {
    const values = readReportFilterValues(LEDGER_FILTERS, new URLSearchParams('date_from=&warehouse_id=4&q='))
    expect(values.date_from).toBe('2026-12-01')
    expect(values.date_to).toBe('2026-12-31')
    expect(values.warehouse_id).toBe('4')
    expect(values.only_short).toBe('1')
    expect(values.q).toBe('')
  })

  it('reads a boolean false default as the off value, not as empty', () => {
    const values = readReportFilterValues([{ key: 'b', label: 'B', type: 'bool', default: false }], new URLSearchParams())
    expect(values.b).toBe('0')
  })
})

describe('applyReportFilterChanges', () => {
  it('drops empty values and values equal to the default, keeps the switch turned off and the sort', () => {
    const next = applyReportFilterChanges(new URLSearchParams('sort_by=qty&warehouse_id=3&date_from=2026-11-01'), LEDGER_FILTERS, {
      date_from: '',
      date_to: '2026-12-31',
      warehouse_id: '',
      only_short: '0',
    })
    expect(next.has('date_from')).toBe(false)
    expect(next.has('date_to')).toBe(false)
    expect(next.has('warehouse_id')).toBe(false)
    expect(next.get('only_short')).toBe('0')
    expect(next.get('sort_by')).toBe('qty')
  })
})

describe('report filters under a URL prefix (report inside a detail-page tab)', () => {
  it('reads only the prefixed params and ignores the bare ones of other tables on the same page', () => {
    const values = readReportFilterValues(
      LEDGER_FILTERS,
      new URLSearchParams('q=PNK-khac&ledger.q=PNK-01&product_id=9&ledger.date_from=2026-10-01'),
      'ledger.',
    )
    expect(values.q).toBe('PNK-01')
    expect(values.product_id).toBe('')
    expect(values.date_from).toBe('2026-10-01')
  })

  it('writes and clears only prefixed params, leaving the bare ones and the tab param intact', () => {
    const next = applyReportFilterChanges(
      new URLSearchParams('tab=ledger&q=giu-nguyen&ledger.product_id=5'),
      LEDGER_FILTERS,
      { q: 'PNK', product_id: '' },
      'ledger.',
    )
    expect(next.get('ledger.q')).toBe('PNK')
    expect(next.has('ledger.product_id')).toBe(false)
    expect(next.get('q')).toBe('giu-nguyen')
    expect(next.get('tab')).toBe('ledger')
  })
})

describe('buildReportFilterParams', () => {
  it('sends shared brand 0 but drops id 0 for every other catalog filter', () => {
    const params = buildReportFilterParams(LEDGER_FILTERS, {
      warehouse_id: '0',
      product_id: '0',
      brand_id: '0',
      condition: '0',
    })
    expect(params).toEqual({ brand_id: 0 })
  })

  it('drops hand-edited garbage instead of sending it to the server', () => {
    const params = buildReportFilterParams(LEDGER_FILTERS, {
      date_from: '01/12/2026',
      date_to: '2026-12-31; drop table',
      warehouse_id: '-3',
      product_id: '12abc',
      expire_days: '1e5',
      only_short: 'yes',
      mismatch: 'price',
      q: '   ',
    })
    expect(params).toEqual({})
  })

  it('does not send a date equal to its default, so a tab left open past midnight does not freeze yesterday', () => {
    const params = buildReportFilterParams(LEDGER_FILTERS, { date_from: '2026-12-01', date_to: '2026-12-15' })
    expect(params).toEqual({ date_to: '2026-12-15' })
  })

  it('treats the group warehouse filter as an id filter', () => {
    const specs: StockReportFilterSpec[] = [{ key: 'warehouse_id', label: 'Kho tổng', type: 'warehouse_group', required: true }]
    expect(buildReportFilterParams(specs, { warehouse_id: '5' })).toEqual({ warehouse_id: 5 })
    expect(buildReportFilterParams(specs, { warehouse_id: '0' })).toEqual({})
    expect(buildReportFilterParams(specs, { warehouse_id: 'abc' })).toEqual({})
  })

  it('keeps valid values with the right type', () => {
    const params = buildReportFilterParams(LEDGER_FILTERS, {
      date_from: '2026-11-01',
      warehouse_id: '7',
      expire_days: '-5',
      only_short: '0',
      mismatch: 'qty',
      q: '  PN-0012 ',
    })
    expect(params).toEqual({
      date_from: '2026-11-01',
      warehouse_id: 7,
      expire_days: -5,
      only_short: 0,
      mismatch: 'qty',
      q: 'PN-0012',
    })
  })

  it('sends nothing for an empty filter list', () => {
    expect(buildReportFilterParams([], { warehouse_id: '7' })).toEqual({})
  })
})

describe('isReportFiltering', () => {
  it('treats the server defaults as not filtering, so the empty message says the report has no rows', () => {
    const values = readReportFilterValues(LEDGER_FILTERS, new URLSearchParams())
    expect(isReportFiltering(LEDGER_FILTERS, values)).toBe(false)
    expect(isReportFiltering(LEDGER_FILTERS, { ...values, only_short: '0' })).toBe(true)
  })
})

describe('buildLedgerDrillUrl', () => {
  it('maps a stock row onto the ledger filter keys by filter type', () => {
    const url = buildLedgerDrillUrl(
      [
        { key: 'wh', label: 'Kho', type: 'warehouse' },
        { key: 'sku', label: 'Mã', type: 'product' },
        { key: 'br', label: 'Thương hiệu', type: 'brand' },
        { key: 'cond', label: 'Tình trạng', type: 'condition' },
      ],
      { warehouseId: 3, productId: 41, brandId: null, condition: 4 },
    )
    expect(url).toBe('/inventory/ledger?wh=3&sku=41&br=0&cond=4')
  })

  it('returns null while the ledger filters are not loaded, so the number stays plain text', () => {
    expect(buildLedgerDrillUrl(undefined, { warehouseId: 1, productId: 1, brandId: 1, condition: 1 })).toBeNull()
    expect(buildLedgerDrillUrl([], { warehouseId: 1, productId: 1, brandId: 1, condition: 1 })).toBeNull()
    expect(
      buildLedgerDrillUrl([{ key: 'q', label: 'Số phiếu', type: 'text' }], {
        warehouseId: 1,
        productId: 1,
        brandId: 1,
        condition: 1,
      }),
    ).toBeNull()
  })
})

describe('formatReportValue', () => {
  it('formats each kind and leaves empty or broken values blank instead of NaN', () => {
    expect(formatReportValue('qty', '1234.5000')).toBe('1.234,5')
    expect(formatReportValue('money', 1234567.8)).toBe('1.234.568')
    expect(formatReportValue('price', '12.34567')).toBe('12,3457')
    expect(formatReportValue('percent', 12.5)).toBe('12,5%')
    expect(formatReportValue('date', '2026-12-01')).toBe('01/12/2026')
    expect(formatReportValue('bool', true)).toBe('Có')
    expect(formatReportValue('bool', false)).toBe('Không')
    expect(formatReportValue('bool', 0)).toBe('Không')
    expect(formatReportValue('bool', 'maybe')).toBe('')
    expect(formatReportValue('qty', 'abc')).toBe('')
    expect(formatReportValue('money', null)).toBe('')
    expect(formatReportValue('text', { a: 1 })).toBe('')
  })

  it('shows a breakdown compactly and skips zero parts', () => {
    expect(formatReportValue('breakdown', { 'Kho A': 10, 'Kho B': '0', 'Kho C': '2.5' })).toBe('Kho A: 10 · Kho C: 2,5')
    expect(formatReportValue('breakdown', [1, 2])).toBe('')
    expect(formatReportValue('breakdown', {})).toBe('')
  })
})

describe('getStockReportPath', () => {
  it('sends KB02 to the ledger menu entry and other codes to the report page', () => {
    expect(getStockReportPath('KB02')).toBe('/inventory/ledger')
    expect(getStockReportPath('KB03')).toBe('/inventory/reports/KB03')
  })
})

describe('readLedgerLotId', () => {
  it('reads a positive integer on the ledger only', () => {
    expect(readLedgerLotId('KB02', new URLSearchParams('lot_id=7'))).toBe(7)
    expect(readLedgerLotId('KB02', new URLSearchParams('t_lot_id=9'), 't_')).toBe(9)
    expect(readLedgerLotId('KB05', new URLSearchParams('lot_id=7'))).toBeNull()
  })

  it('ignores missing, zero, negative and non-numeric values', () => {
    for (const raw of ['', 'lot_id=', 'lot_id=0', 'lot_id=-3', 'lot_id=abc', 'lot_id=7.5']) {
      expect(readLedgerLotId('KB02', new URLSearchParams(raw))).toBeNull()
    }
  })
})

describe('getTileReportUrl', () => {
  it('opens the report as is when the tile has no filter, and nothing when it has no report', () => {
    expect(getTileReportUrl({ report: 'KB06' })).toBe('/inventory/reports/KB06')
    expect(getTileReportUrl({ report: 'KB06', filter: {} })).toBe('/inventory/reports/KB06')
    expect(getTileReportUrl({})).toBeUndefined()
  })

  it('puts the tile filter on the URL, skipping empty and false values (đối chiếu vòng 2 mục B11)', () => {
    expect(getTileReportUrl({ report: 'KB05', filter: { expiring_days: 30 } })).toBe('/inventory/reports/KB05?expiring_days=30')
    expect(getTileReportUrl({ report: 'KB05', filter: { only_low: true, q: '', hidden: false } })).toBe(
      '/inventory/reports/KB05?only_low=1',
    )
  })
})
