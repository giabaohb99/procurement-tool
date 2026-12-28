import { describe, expect, it } from 'vitest'

import { taskDateText } from './task-date-text'

describe('Việc cần làm: ngày kèm nhãn theo loại việc', () => {
  it('việc chờ duyệt ghi Hạn xử lý, không để đọc nhầm thành ngày lập', () => {
    expect(taskDateText('sign', '2026-12-30')).toBe('Hạn xử lý: 30/12/2026')
  })

  it('YCMH, khảo sát, ĐMH ghi Ngày lập; công nợ ghi Hạn trả; hợp đồng ghi Hết hạn', () => {
    expect(taskDateText('pr', '2026-12-20')).toBe('Ngày lập: 20/12/2026')
    expect(taskDateText('po', '2026-12-20')).toBe('Ngày lập: 20/12/2026')
    expect(taskDateText('payable', '2026-12-25')).toBe('Hạn trả: 25/12/2026')
    expect(taskDateText('contract', '2027-01-31')).toBe('Hết hạn: 31/01/2027')
  })

  it('loại lạ thì chỉ ghi ngày như cũ', () => {
    expect(taskDateText('khac', '2026-12-20')).toBe('20/12/2026')
  })
})
