import { describe, expect, it } from 'vitest'

import { SEAL_STATUS, type SealRequest } from '../types/seal-request'
import { buildStampTrailEvents } from './build-stamp-trail-events'

function makeRequest(patch: Partial<SealRequest>): SealRequest {
  return { id: 870, code: 'DD869', status: SEAL_STATUS.approved, ...patch } as SealRequest
}

//  duoc-CR-806: phiếu DD869 trên deverp — luồng TBP → Pháp lý ký xong thì Lịch sử phê duyệt
//  ghi "Hệ thống đã kết thúc luồng", trong khi văn thư CHƯA đóng dấu. Người xem đọc ra là
//  phiếu xong rồi. Lịch sử phải có thêm mốc bước văn thư.
describe('buildStampTrailEvents', () => {
  it('approved ticket: waiting for the named clerk on top of the trail', () => {
    const [event] = buildStampTrailEvents(makeRequest({ stamp_clerk_names: ['Văn thư DEGOHOLDING'] }))
    expect(event).toMatchObject({ title: 'Đang chờ Văn thư đóng dấu', detail: 'Văn thư DEGOHOLDING' })
  })

  it('approved ticket with no clerk assigned says so — the ticket would sit forever', () => {
    for (const names of [[], undefined]) {
      const [event] = buildStampTrailEvents(makeRequest({ stamp_clerk_names: names }))
      expect(event.detail).toBe('Chưa phân công văn thư cho công ty này')
    }
  })

  it('completed ticket names who stamped and when; falls back to "Văn thư" when unknown', () => {
    const [event] = buildStampTrailEvents(
      makeRequest({ status: SEAL_STATUS.completed, completed_by_name: 'Văn thư DEGOHOLDING', completed_at: '2026-12-09T08:00:00' }),
    )
    expect(event).toMatchObject({ title: 'Văn thư DEGOHOLDING đã đóng dấu', time: '2026-12-09T08:00:00' })
    const [unknown] = buildStampTrailEvents(makeRequest({ status: SEAL_STATUS.completed, completed_by_name: '', completed_at: '' }))
    expect(unknown).toMatchObject({ title: 'Văn thư đã đóng dấu', time: null })
  })

  it('clerk return / reject after the flow finished reads as the clerk step outcome', () => {
    expect(buildStampTrailEvents(makeRequest({ status: SEAL_STATUS.returned }))[0].title).toBe(
      'Văn thư đã yêu cầu chỉnh sửa',
    )
    const [rejected] = buildStampTrailEvents(makeRequest({ status: SEAL_STATUS.rejected }))
    expect(rejected).toMatchObject({ title: 'Văn thư đã từ chối đóng dấu', emphasizeBad: true })
  })

  it('adds nothing for draft, pending or cancelled tickets', () => {
    for (const status of [SEAL_STATUS.draft, SEAL_STATUS.pending, SEAL_STATUS.cancelled]) {
      expect(buildStampTrailEvents(makeRequest({ status })), `mã ${status}`).toEqual([])
    }
  })
})
