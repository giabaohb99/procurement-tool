import { describe, expect, it } from 'vitest'

import { keepVatOnSubmit, vatPercent } from './order-vat'
import { readAdditions, updateAdditions } from './store'

describe('chốt thuế suất lúc gửi duyệt', () => {
  it('đơn đã gửi giữ thuế suất cũ khi hồ sơ nơi gia công đổi', () => {
    keepVatOnSubmit(901, '0.08')
    keepVatOnSubmit(901, '0.10')
    expect(readAdditions().vat[901]).toBe(8)
  })

  it('đã gõ riêng thì giữ số đã gõ, kể cả 0', () => {
    updateAdditions((draft) => { draft.vat[902] = 0 })
    keepVatOnSubmit(902, '0.08')
    expect(readAdditions().vat[902]).toBe(0)
  })

  it('không biết thuế suất thì không chốt; nơi không tính thuế thì chốt 0', () => {
    keepVatOnSubmit(903, undefined)
    keepVatOnSubmit(904, null)
    expect(readAdditions().vat[903]).toBeUndefined()
    expect(readAdditions().vat[904]).toBe(0)
    expect(vatPercent('0.055')).toBe(5.5)
  })
})
