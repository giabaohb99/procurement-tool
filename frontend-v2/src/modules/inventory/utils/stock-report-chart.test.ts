import { describe, expect, it } from 'vitest'

import { formatChartValue, stackShares, tileText, waterfallBars } from './stock-report-chart'
import { flowRange } from './stock-item-flow'

describe('stock report chart helpers', () => {
  it('builds a waterfall that ends on the closing total', () => {
    const bars = waterfallBars([
      { key: 'opening', label: 'Đầu kỳ', value: '100', total: true },
      { key: 'in', label: 'Nhập', value: '30' },
      { key: 'out', label: 'Xuất', value: '-50' },
      { key: 'closing', label: 'Cuối kỳ', value: '80', total: true },
    ])
    expect(bars.map((b) => [b.key, b.base, b.size])).toEqual([
      ['opening', 0, 100],
      ['in', 100, 30],
      ['out', 80, 50],
      ['closing', 0, 80],
    ])
  })

  it('splits a stack bar and treats an all-zero bar as empty', () => {
    expect(stackShares([{ key: 'a', label: 'A', value: '30' }, { key: 'b', label: 'B', value: 90 }]).map((s) => s.share)).toEqual([0.25, 0.75])
    expect(stackShares([{ key: 'a', label: 'A', value: 0 }]).map((s) => s.share)).toEqual([0])
  })

  it('formats money compactly and tiles by kind', () => {
    expect(formatChartValue(1_675_469_039, 'money')).toBe('1,7 tỷ')
    expect(formatChartValue(286_000_000, 'money')).toBe('286 tr')
    expect(formatChartValue(1200, 'count')).toBe('1.200')
    expect(tileText({ key: 'v', label: 'Giá trị', value: '1500000', kind: 'money' })).toBe('1.500.000 đ')
    expect(tileText({ key: 'd', label: 'Nằm lâu nhất', value: 12, kind: 'days' })).toBe('12 ngày')
    expect(tileText({ key: 'd', label: 'Nằm lâu nhất', value: null, kind: 'days' })).toBe('—')
  })
})

describe('item flow range', () => {
  const today = new Date(2026, 11, 19)
  it('defaults to the last 90 days and knows the presets', () => {
    expect(flowRange('90', today)).toEqual({ from: '2026-09-21', to: '2026-12-19' })
    expect(flowRange('quarter', today)).toEqual({ from: '2026-10-01', to: '2026-12-19' })
    expect(flowRange('year', today)).toEqual({ from: '2026-01-01', to: '2026-12-19' })
    expect(flowRange('custom', today, '2026-03-01', '2026-04-30')).toEqual({ from: '2026-03-01', to: '2026-04-30' })
    expect(flowRange('custom', today, '2026-03-01')).toEqual(flowRange('90', today))
  })
})
