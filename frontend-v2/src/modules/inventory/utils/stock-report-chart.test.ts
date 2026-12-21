import { describe, expect, it } from 'vitest'

import {
  bucketLabel,
  bucketTitle,
  categoryAxisWidth,
  endLabelKey,
  endLabelPoint,
  endLabelSpace,
  formatChartExact,
  formatChartValue,
  NARROW_PLOT_WIDTH,
  narrowValueTicks,
  stackedBarRows,
  stackShares,
  tileText,
} from './stock-report-chart'
import { flowRange } from './stock-item-flow'

describe('stock report chart helpers', () => {
  it('labels time columns by day, week and month without collapsing a one-week period', () => {
    expect(bucketLabel('2026-12-02', 'day')).toBe('02/12')
    expect(bucketLabel('2026-12-02', 'week')).toBe('02/12')
    expect(bucketLabel('2026-12-02', 'month')).toBe('12/2026')
    expect(bucketLabel('', 'month')).toBe('')
    expect(bucketTitle('2026-12-02', '2026-12-02', 'day')).toBe('Ngày 02/12')
    expect(bucketTitle('2026-12-02', '2026-12-08', 'week')).toBe('02/12 đến 08/12')
    expect(bucketTitle('2026-12-15', '2026-12-21', 'month')).toBe('Tháng 12/2026')
  })

  //  N16 (soát 21/12): cột tên giữ cứng 150px làm thẻ hẹp ở 1024 mất hết thanh.
  it('sizes the name axis to the longest label within 56 to 150 px', () => {
    expect(categoryAxisWidth([])).toBe(56)
    expect(categoryAxisWidth(['ADU'])).toBe(56)
    expect(categoryAxisWidth(['Đang vận chuyển', 'ADU'])).toBe(113)
    expect(categoryAxisWidth(['x'.repeat(200)])).toBe(150)
  })

  //  N17 (soát Báo cáo kho 21/12): lề phải cứng 60px, nhãn 285,1 tr đ của thanh dài nhất xuống dòng ở thẻ hẹp.
  it('reserves right space for the longest bar total within 48 to 120px', () => {
    expect(endLabelSpace([])).toBe(48)
    expect(endLabelSpace(['5 tr đ'])).toBe(52)
    expect(endLabelSpace(['5 tr đ', '285,1 tr đ'])).toBe(78)
    expect(endLabelSpace(['9'.repeat(40)])).toBe(120)
  })

  //  N18 (soát Báo cáo kho 21/12): thẻ hẹp ở trang tổng quan 1024 chỉ còn mốc 75 và 300 tr đ, thiếu 0 và 150.
  it('gives a narrow bar chart three even round ticks from zero and leaves wide charts to recharts', () => {
    expect(narrowValueTicks(285_500_000, 130)).toEqual([0, 150_000_000, 300_000_000])
    expect(narrowValueTicks(4_800_000, 120)).toEqual([0, 2_500_000, 5_000_000])
    expect(narrowValueTicks(675_000, 120)).toEqual([0, 400_000, 800_000])
    expect(narrowValueTicks(100, 120)).toEqual([0, 50, 100])
    expect(narrowValueTicks(7, 120)).toEqual([0, 4, 8])
    expect(narrowValueTicks(1, 120)).toEqual([0, 0.5, 1])
    //  Mốc cuối luôn phủ hết thanh dài nhất.
    for (const max of [1, 9, 11, 99, 101, 999_999, 1_000_001, 123_456_789]) {
      const ticks = narrowValueTicks(max, 200) ?? []
      expect(ticks).toHaveLength(3)
      expect(ticks[2]).toBeGreaterThanOrEqual(max)
      expect(ticks[1] * 2).toBe(ticks[2])
    }
  })

  it('keeps recharts ticks for wide or unmeasured charts and a single zero tick when nothing is in stock', () => {
    expect(narrowValueTicks(285_500_000, NARROW_PLOT_WIDTH)).toBeUndefined()
    expect(narrowValueTicks(285_500_000, 800)).toBeUndefined()
    expect(narrowValueTicks(285_500_000, 0)).toBeUndefined()
    expect(narrowValueTicks(285_500_000, -40)).toBeUndefined()
    expect(narrowValueTicks(285_500_000, Number.NaN)).toBeUndefined()
    expect(narrowValueTicks(0, 120)).toEqual([0])
    expect(narrowValueTicks(-5, 120)).toEqual([0])
    expect(narrowValueTicks(Number.NaN, 120)).toEqual([0])
    expect(narrowValueTicks(Number.POSITIVE_INFINITY, 120)).toEqual([0])
  })

  //  N17 lượt đầu trên dev 21/12: dùng thẳng x, y của phần thanh nên nhãn nằm ở đầu thanh, phía trên.
  it('places the total after the end of the bar part, vertically centred', () => {
    expect(endLabelPoint({ x: 100, y: 20, width: 185, height: 22 })).toEqual({ x: 290, y: 31 })
    expect(endLabelPoint({ x: '100', y: '20', width: '0', height: '22' })).toEqual({ x: 105, y: 31 })
    expect(endLabelPoint({ x: 100, y: 20, width: -3, height: 22 })).toEqual({ x: 105, y: 31 })
    expect(endLabelPoint({})).toEqual({ x: 5, y: 0 })
    expect(endLabelPoint({ x: 'abc', y: undefined, width: Number.NaN })).toEqual({ x: 5, y: 0 })
  })

  //  Soát Báo cáo kho 21/12: nhãn tổng gắn vào dãy cuối (Chờ hủy) mất hết khi dãy đó bằng 0 ở mọi kho.
  it('puts the bar total on the last non-zero part so a zero last series does not hide every total', () => {
    const series = [{ key: 'usable' }, { key: 'defect' }, { key: 'scrap' }]
    const rows = stackedBarRows(
      [
        { label: 'Cần Thơ', values: { usable: '280', defect: 5, scrap: 0 } },
        { label: 'Lab', values: { usable: 14, defect: 0, scrap: '0' } },
        { label: 'Rỗng', values: { usable: 0, defect: null, scrap: undefined } },
        { label: 'Hủy', values: { usable: 0, defect: 0, scrap: 7 } },
      ],
      series,
    )
    const ends = rows.map((row) => series.filter((s) => row[endLabelKey(s.key)] !== null).map((s) => [s.key, row[endLabelKey(s.key)]]))
    expect(ends).toEqual([[['defect', 285]], [['usable', 14]], [], [['scrap', 7]]])
    expect(rows[0].usable).toBe(280)
  })

  it('splits a stack bar and treats an all-zero bar as empty', () => {
    expect(stackShares([{ key: 'a', label: 'A', value: '30' }, { key: 'b', label: 'B', value: 90 }]).map((s) => s.share)).toEqual([0.25, 0.75])
    expect(stackShares([{ key: 'a', label: 'A', value: 0 }]).map((s) => s.share)).toEqual([0])
  })

  it('formats money compactly and tiles by kind', () => {
    //  Trục và nhãn ghi rõ đơn vị (soát 21/12/2026: chủ dự án không đọc được "286 tr" là tiền hay số lượng).
    expect(formatChartValue(1_675_469_039, 'money')).toBe('1,7 tỷ đ')
    expect(formatChartValue(286_000_000, 'money')).toBe('286 tr đ')
    expect(formatChartValue(0, 'money')).toBe('0 đ')
    expect(formatChartValue(-2_500_000, 'money')).toBe('-2,5 tr đ')
    expect(formatChartExact(6_109_047.61, 'money')).toBe('6.109.048 đ')
    expect(formatChartExact(1200, 'count')).toBe('1.200')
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
