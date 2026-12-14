import { describe, expect, it } from 'vitest'

import { splitCartons } from './carton-split'

describe('splitCartons', () => {
  it('quy ra thùng chẵn cộng phần lẻ', () => {
    expect(splitCartons(53, 24)).toEqual({ cartons: 2, loose: 5 })
  })

  it('vừa đủ thùng thì phần lẻ bằng 0', () => {
    expect(splitCartons(48, 24)).toEqual({ cartons: 2, loose: 0 })
  })

  it('chưa khai quy cách thùng thì không quy được', () => {
    expect(splitCartons(53, 0)).toBeNull()
    expect(splitCartons(53, -1)).toBeNull()
  })

  it('tồn âm giữ dấu', () => {
    expect(splitCartons(-30, 24)).toEqual({ cartons: -1, loose: -6 })
  })

  it('số lẻ thập phân không lòi sai số dấu phẩy động', () => {
    expect(splitCartons(24.3, 24)).toEqual({ cartons: 1, loose: 0.3 })
  })
})
