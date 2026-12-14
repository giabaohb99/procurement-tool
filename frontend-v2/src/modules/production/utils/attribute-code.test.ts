import { describe, expect, it } from 'vitest'

import { buildAttributeCode } from './attribute-code'

describe('buildAttributeCode', () => {
  it('bỏ dấu tiếng Việt, đ thành d, khoảng trắng thành gạch dưới', () => {
    expect(buildAttributeCode('Màu sắc nắp')).toBe('mau_sac_nap')
    expect(buildAttributeCode('Độ dày (mm)')).toBe('do_day_mm')
  })

  it('tên không có ký tự hợp lệ thì trả rỗng', () => {
    expect(buildAttributeCode('  ---  ')).toBe('')
    expect(buildAttributeCode('')).toBe('')
  })

  it('cắt còn 50 ký tự và không để gạch dưới ở cuối', () => {
    const code = buildAttributeCode('a'.repeat(49) + ' b c')
    expect(code.length).toBeLessThanOrEqual(50)
    expect(code.endsWith('_')).toBe(false)
  })
})
