import { describe, expect, it } from 'vitest'

import { PRODUCT_STATUS_CHANGE_STATE_CODE as S } from '@/shared/constants/statuses'
import type { ProductStatusChange } from '../types/product'
import { buildStatusThreads } from './status-history'

function change(id: number, state: number, extra: Partial<ProductStatusChange> = {}): ProductStatusChange {
  return {
    id,
    product_id: 1,
    from_status_id: 1,
    from_status_name: 'Đang hoạt động',
    to_status_id: 2,
    to_status_name: 'Tạm ngưng',
    reason: `lý do ${id}`,
    state,
    source: 1,
    requested_by: 10,
    requested_by_name: 'Người gửi',
    requested_at: `2026-12-08T09:0${id}:00`,
    decided_by: state === S.PENDING ? 0 : 20,
    decided_by_name: 'Trưởng phòng',
    decided_at: state === S.PENDING ? null : `2026-12-08T09:0${id}:30`,
    decision_note: '',
    ...extra,
  }
}

describe('buildStatusThreads', () => {
  it('trả về rồi gửi lại là một mục; bước mới nhất trước', () => {
    const threads = buildStatusThreads([change(2, S.APPLIED), change(1, S.RETURNED)])
    expect(threads).toHaveLength(1)
    expect(threads[0].latest.id).toBe(2)
    expect(threads[0].steps.map((s) => s.key)).toEqual(['2-d', '2-r', '1-d', '1-r'])
  })

  it('lượt thường mỗi lượt một mục, mục mới nhất trước', () => {
    const threads = buildStatusThreads([change(1, S.APPLIED), change(2, S.REJECTED)])
    expect(threads.map((t) => t.key)).toEqual(['2', '1'])
  })

  it('người khác gửi sau lượt bị trả về thì là mục riêng', () => {
    const threads = buildStatusThreads([change(1, S.RETURNED), change(2, S.PENDING, { requested_by: 99 })])
    expect(threads).toHaveLength(2)
  })

  it('đổi ngay không có bước xử lý; người gửi tự hủy bỏ có bước xử lý của chính người gửi', () => {
    const now = change(1, S.APPLIED, { decided_by: 10 })
    const cancelled = change(2, S.CANCELLED, { decided_by: 10 })
    const [t2, t1] = buildStatusThreads([now, cancelled])
    expect(t1.steps.map((s) => s.kind)).toEqual(['request'])
    expect(t2.steps.map((s) => s.kind)).toEqual(['decision', 'request'])
  })
})
