import { describe, expect, it } from 'vitest'

import { takerOptions } from './leave-taker-options'

const EMPLOYEES = [
  { id: 7, full_name: 'Nguyễn Demo', code: 'NV007' },
  { id: 8, full_name: 'Trần Demo', code: 'NV008' },
]

describe('ô Người nghỉ: tên khi người đang chọn nằm ngoài danh bạ theo phạm vi', () => {
  it('người nghỉ có trong danh bạ: giữ danh sách như cũ', () => {
    expect(takerOptions(EMPLOYEES, 7, {})).toHaveLength(2)
  })

  it('người nghỉ ngoài danh bạ (NP013 hiện "260"): thêm lựa chọn mang tên máy chủ trả ở đơn', () => {
    const options = takerOptions(EMPLOYEES, 260, { request: 'Nhân viên Demo' })
    expect(options[0]).toEqual({ value: '260', label: 'Nhân viên Demo' })
    expect(options.map((o) => o.label)).not.toContain('260')
  })

  it('ưu tiên tên vừa chọn, rồi tên ở đơn, rồi tên chính mình; không có tên nào thì Nhân sự #id', () => {
    expect(takerOptions([], 5, { picked: 'A', request: 'B', self: 'C' })[0].label).toBe('A')
    expect(takerOptions([], 5, { request: 'B', self: 'C' })[0].label).toBe('B')
    expect(takerOptions([], 5, { self: 'C' })[0].label).toBe('C')
    expect(takerOptions([], 5, {})[0].label).toBe('Nhân sự #5')
  })

  it('chưa có người nghỉ: không thêm gì', () => {
    expect(takerOptions(EMPLOYEES, 0, { self: 'C' })).toHaveLength(2)
  })
})
