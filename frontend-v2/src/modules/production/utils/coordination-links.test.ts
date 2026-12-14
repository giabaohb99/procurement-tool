import { describe, expect, it } from 'vitest'

import { appRoutes } from '@/shared/constants/app-routes'
import { outsourceNewFromLine, readOutsourceNewParams } from './coordination-links'

describe('coordination-links', () => {
  it('đường lập lệnh từ dòng đơn mang đủ line + po', () => {
    expect(outsourceNewFromLine(5, 11)).toBe(`${appRoutes.production.outsourceOrderNew}?line=11&po=5`)
  })
  it('đọc lại đúng cặp id', () => {
    expect(readOutsourceNewParams(new URLSearchParams('line=11&po=5'))).toEqual({ lineId: 11, orderId: 5 })
  })
  it('thiếu một trong hai, số lạ, âm, lẻ đều về 0 cả hai — không gọi API với id rác', () => {
    for (const q of ['line=11', 'po=5', 'line=abc&po=5', 'line=-1&po=5', 'line=1.5&po=5', 'line=0&po=0', '']) {
      expect(readOutsourceNewParams(new URLSearchParams(q)), q).toEqual({ lineId: 0, orderId: 0 })
    }
  })
})
