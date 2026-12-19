import { describe, expect, it } from 'vitest'

import type { StockReportMeta } from '../types/stock-report'
import { buildReportSections, parseReportPins, reportMatches, serializeReportPins, toggleReportPin } from './stock-report-picker'

const REPORTS: StockReportMeta[] = [
  { code: 'KB05', title: 'Tồn theo lô và hạn dùng', group: 'stock', keywords: ['hết hạn'], filters: [] },
  { code: 'KB07', title: 'Tuổi tồn và chi phí lưu kho', group: 'stock', filters: [] },
  { code: 'KB14', title: 'Bảng kê gửi kế toán', group: 'accounting', keywords: ['misa'], filters: [] },
  { code: 'KB15', title: 'Hàng lỗi và chờ tiêu hủy', group: 'control', filters: [] },
  { code: 'KB99', title: 'Báo cáo máy chủ mới chưa có nhóm', filters: [] },
]

describe('report pins', () => {
  it('parses, dedupes, uppercases and toggles', () => {
    expect(parseReportPins(' kb07, KB16,,KB07 ')).toEqual(['KB07', 'KB16'])
    expect(parseReportPins(undefined)).toEqual([])
    expect(serializeReportPins(toggleReportPin(['KB07'], 'KB16'))).toBe('KB07,KB16')
    expect(toggleReportPin(['KB07', 'KB16'], 'KB07')).toEqual(['KB16'])
  })
})

describe('report search', () => {
  it('matches title, code and keywords without diacritics', () => {
    expect(reportMatches(REPORTS[0], 'han dung')).toBe(true)
    expect(reportMatches(REPORTS[0], 'HET HAN')).toBe(true)
    expect(reportMatches(REPORTS[2], 'ke toan')).toBe(true)
    expect(reportMatches(REPORTS[2], 'kb14')).toBe(true)
    expect(reportMatches(REPORTS[1], 'ke toan')).toBe(false)
  })

  it('puts pins first in pin order, keeps server group order, sends unknown groups to Khác, drops empty groups', () => {
    const sections = buildReportSections(REPORTS, undefined, ['KB15', 'KB05'], '')
    expect(sections.map((s) => [s.label, s.items.map((r) => r.code)])).toEqual([
      ['Đã ghim', ['KB15', 'KB05']],
      ['Tồn', ['KB07']],
      ['Gửi kế toán', ['KB14']],
      ['Khác', ['KB99']],
    ])
    expect(buildReportSections(REPORTS, undefined, [], 'zzz')).toEqual([])
    expect(buildReportSections(REPORTS, [{ key: 'control', label: 'Kiểm soát' }], [], 'loi')[0].label).toBe('Kiểm soát')
  })
})
