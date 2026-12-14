import { describe, expect, it } from 'vitest'

import { buildPurchaseItems, defaultPurchaseQty, isPurchasable } from './material-request'

describe('defaultPurchaseQty', () => {
  it('lấy đề xuất mua của máy chủ khi có', () => expect(defaultPurchaseQty({ shortage: 10.4, suggest_buy: 12 })).toBe(12))
  it('máy chủ chưa đề xuất mà vẫn thiếu thì lấy số thiếu làm tròn LÊN (không mua hụt 0,4)', () =>
    expect(defaultPurchaseQty({ shortage: 10.4, suggest_buy: 0 })).toBe(11))
  it('không thiếu thì 0, kể cả số âm lọt về', () => {
    expect(defaultPurchaseQty({ shortage: 0, suggest_buy: 0 })).toBe(0)
    expect(defaultPurchaseQty({ shortage: -5, suggest_buy: -1 })).toBe(0)
  })
})

describe('isPurchasable', () => {
  it('thiếu hoặc có đề xuất thì chọn được; đủ hàng thì không', () => {
    expect(isPurchasable({ shortage: 1, suggest_buy: 0 })).toBe(true)
    expect(isPurchasable({ shortage: 0, suggest_buy: 3 })).toBe(true)
    expect(isPurchasable({ shortage: 0, suggest_buy: 0 })).toBe(false)
  })
})

describe('buildPurchaseItems', () => {
  it('bỏ dòng SL 0 / trống / âm / không phải số', () => {
    expect(
      buildPurchaseItems(['A', 'B', 'C', 'D', 'E'], { A: 5, B: 0, C: -2, D: Number.NaN }),
    ).toEqual([{ material_code: 'A', qty: 5 }])
  })

  it('mã chọn trùng chỉ tính MỘT lần, không nhân đôi số mua', () => {
    expect(buildPurchaseItems(['A', 'A'], { A: 7 })).toEqual([{ material_code: 'A', qty: 7 }])
  })

  it('không chọn gì thì mảng rỗng (nơi gọi khóa nút Lập)', () => {
    expect(buildPurchaseItems([], { A: 5 })).toEqual([])
  })
})
