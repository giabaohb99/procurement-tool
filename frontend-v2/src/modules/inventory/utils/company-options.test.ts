import { describe, expect, it } from 'vitest'

import { buildCompanyOptions } from './company-options'

describe('buildCompanyOptions', () => {
  //  F5 bấm thử 15/12: hai pháp nhân cùng tên, ô đã chọn không phân biệt được.
  it('tags same-name companies with their code so the picked one is visible', () => {
    const options = buildCompanyOptions([
      { id: 1, name: 'CÔNG TY TNHH DEGO HOLDING', code: 'DEGO', short_name: 'DEGO' },
      { id: 2, name: 'Công ty TNHH Dego Holding ', code: 'DGH', short_name: 'DEGO HOLDING' },
      { id: 3, name: 'AGRI', code: 'AGRI', short_name: 'AGRI' },
    ])
    expect(options.map((o) => o.label)).toEqual([
      'CÔNG TY TNHH DEGO HOLDING (DEGO)',
      'Công ty TNHH Dego Holding  (DGH)',
      'AGRI',
    ])
    expect(options[0]).toMatchObject({ value: '1', hint: 'DEGO' })
  })

  //  Soát lại F5 15/12 (A1): id 1 và id 16 trùng CẢ tên ngắn *DEGO Holding*, chỉ mã khác; bản đầu dùng tên ngắn nên hai nhãn
  //  vẫn y hệt nhau.
  it('still tells them apart when the short names collide too', () => {
    const options = buildCompanyOptions([
      { id: 1, name: 'CÔNG TY TNHH DEGO HOLDING', code: 'DEGO', short_name: 'DEGO Holding' },
      { id: 16, name: 'CÔNG TY TNHH DEGO HOLDING', code: 'DEGO HOLDING', short_name: 'DEGO Holding' },
    ])
    const labels = options.map((o) => o.label)
    expect(labels).toEqual(['CÔNG TY TNHH DEGO HOLDING (DEGO)', 'CÔNG TY TNHH DEGO HOLDING (DEGO HOLDING)'])
    expect(new Set(labels).size).toBe(2)
  })

  it('falls back to the id when the code is blank', () => {
    const options = buildCompanyOptions([
      { id: 5, name: 'X', code: ' ', short_name: 'X' },
      { id: 6, name: 'X' },
    ])
    expect(options.map((o) => o.label)).toEqual(['X (id 5)', 'X (id 6)'])
  })

  it('returns nothing for an empty list', () => {
    expect(buildCompanyOptions([])).toEqual([])
  })
})
