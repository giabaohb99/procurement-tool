import { describe, expect, it } from 'vitest'

import { leaveDecidedOutcome } from './leave-decided-outcome'

const http = (status: number) => ({ response: { status } })

describe('đơn nghỉ: người duyệt ký xong, đọc lại bị chặn', () => {
  it('duyệt xong mà đọc lại 404 hoặc 403: hiện Bạn đã duyệt đơn này', () => {
    expect(leaveDecidedOutcome('approve', http(404))?.title).toBe('Bạn đã duyệt đơn này')
    expect(leaveDecidedOutcome('approve', http(403))?.title).toBe('Bạn đã duyệt đơn này')
  })

  it('trả về, từ chối: câu theo đúng quyết định vừa bấm', () => {
    expect(leaveDecidedOutcome('return', http(404))?.title).toBe('Bạn đã trả về đơn này')
    expect(leaveDecidedOutcome('reject', http(403))?.title).toBe('Bạn đã từ chối đơn này')
  })

  it('chưa ra quyết định, hoặc đọc lại vẫn được / lỗi khác (502): không thay màn', () => {
    expect(leaveDecidedOutcome(null, http(404))).toBeNull()
    expect(leaveDecidedOutcome('approve', null)).toBeNull()
    expect(leaveDecidedOutcome('approve', http(502))).toBeNull()
  })

  it('phiếu nghỉ bù, phiếu thanh toán nghỉ phép ghi chữ phiếu', () => {
    expect(leaveDecidedOutcome('approve', http(404), 'phiếu')?.title).toBe('Bạn đã duyệt phiếu này')
    expect(leaveDecidedOutcome('return', http(403), 'phiếu')?.title).toBe('Bạn đã trả về phiếu này')
  })

  it('dòng phụ theo quyết định, không nói chuyển bước sau', () => {
    expect(leaveDecidedOutcome('return', http(404))?.detail).toBe('Đơn đã quay về người lập để chỉnh sửa')
    expect(leaveDecidedOutcome('reject', http(403))?.detail).toBe('Đơn đã kết thúc')
    expect(leaveDecidedOutcome('approve', http(404))?.detail).toBe('Hệ thống đã ghi nhận, bạn không cần làm gì thêm')
    expect(leaveDecidedOutcome('return', http(403), 'phiếu')?.detail).toBe('Phiếu đã quay về người lập để chỉnh sửa')
    expect(leaveDecidedOutcome('reject', http(404), 'phiếu')?.detail).toBe('Phiếu đã kết thúc')
  })
})
