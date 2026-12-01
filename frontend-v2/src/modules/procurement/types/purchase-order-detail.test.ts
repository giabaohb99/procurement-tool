import { describe, expect, it } from 'vitest'

import { isLineUnordered, type PurchaseOrderItem } from './purchase-order-detail'

const line = (progress_status: string, status_before_pause = '') =>
  ({ progress_status, status_before_pause }) as PurchaseOrderItem

describe('isLineUnordered (bao-CR-804)', () => {
  it('Chưa đặt hàng, Hủy đơn, Tạm ngưng từ lúc chưa đặt là dòng chưa đặt', () => {
    expect(isLineUnordered(line('not_ordered'))).toBe(true)
    expect(isLineUnordered(line('cancelled'))).toBe(true)
    expect(isLineUnordered(line('paused', 'not_ordered'))).toBe(true)
    expect(isLineUnordered(line('paused'))).toBe(true)
    expect(isLineUnordered(line(''))).toBe(true)
  })

  it('đã đặt hàng trở đi, hoặc Tạm ngưng sau khi đã đặt, là dòng đã đặt', () => {
    for (const status of ['ordered', 'received', 'doc_pending', 'doc_sent', 'completed']) {
      expect(isLineUnordered(line(status))).toBe(false)
    }
    expect(isLineUnordered(line('paused', 'ordered'))).toBe(false)
  })
})
