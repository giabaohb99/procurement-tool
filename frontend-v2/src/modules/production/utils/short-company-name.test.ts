import { describe, expect, it } from 'vitest'

import { shortenCompanyName } from './short-company-name'

describe('shortenCompanyName', () => {
  it.each([
    ['CÔNG TY TNHH BAO BÌ HNS', 'BAO BÌ HNS'],
    ['CÔNG TY TNHH SẢN XUẤT- THƯƠNG MẠI- DỊCH VỤ TÂN ĐỨC', 'TÂN ĐỨC'],
    ['CÔNG TY TNHH THƯƠNG MẠI VÀ DỊCH VỤ AMG GROUP', 'AMG GROUP'],
    ['Công ty Cổ phần Agama', 'Agama'],
    ['CÔNG TY TNHH TMDV LADYBUG VIỆT NAM', 'LADYBUG VIỆT NAM'],
    ['CPN Hải Bình', 'CPN Hải Bình'],
    ['Grab', 'Grab'],
    ['', ''],
  ])('%s', (name, expected) => {
    expect(shortenCompanyName(name)).toBe(expected)
  })

  it('tên chỉ gồm chữ chung vẫn còn chữ để hiện', () => {
    expect(shortenCompanyName('CÔNG TY TNHH THƯƠNG MẠI')).toBe('THƯƠNG MẠI')
  })
})
