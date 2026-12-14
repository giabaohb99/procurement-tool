import { describe, expect, it } from 'vitest'

import { OUTSOURCE_ORDER_STATUS_CODE as S } from '@/shared/constants/statuses'
import { deriveOutsourceSteps, resumeStatusOf } from './outsource-steps'

const steps = (status: number, qty_produced = 0, expected_date: string | null = null) =>
  deriveOutsourceSteps({ status, qty_produced, expected_date })

describe('deriveOutsourceSteps', () => {
  it('năm bước luồng chính theo sort_order của bộ mã sinh từ backend', () => {
    expect(steps(S.NOT_SENT).map((s) => s.value)).toEqual([S.NOT_SENT, S.NO_SCHEDULE, S.IN_PRODUCTION, S.READY, S.DONE])
  })

  it('lệnh đang SX: hai bước trước xong, bước hiện tại đang làm', () => {
    expect(steps(S.IN_PRODUCTION).map((s) => s.state)).toEqual(['done', 'done', 'current', 'pending', 'pending'])
  })

  it('lệnh Hoàn thành: mọi bước xong, không bước nào "đang làm"', () => {
    expect(steps(S.DONE).every((s) => s.state === 'done')).toBe(true)
  })

  it('tạm ngưng sau khi NCC đã có hàng: đứng ở Đủ điều kiện nhận hàng + bước chặn Tạm ngưng ở cuối', () => {
    const out = steps(S.PAUSED, 50, '2026-12-20')
    expect(out.find((s) => s.state === 'current')?.value).toBe(S.READY)
    expect(out.at(-1)).toMatchObject({ value: S.PAUSED, state: 'blocked' })
  })

  it('hủy: không biết đã đi tới đâu nên luồng chính chưa tới hết, bước chặn mang nhãn Hủy', () => {
    const out = steps(S.CANCELLED)
    expect(out.slice(0, -1).every((s) => s.state === 'pending')).toBe(true)
    expect(out.at(-1)?.state).toBe('blocked')
    expect(out.at(-1)?.label).toBeTruthy()
  })

  it('mã lạ (không có trong bộ mã) thì không bước nào sáng, không sập', () => {
    expect(steps(99).every((s) => s.state === 'pending')).toBe(true)
  })
})

describe('resumeStatusOf — khớp luật chạy lại của máy chủ', () => {
  it('đã có hàng thắng ngày hẹn', () => expect(resumeStatusOf({ qty_produced: 1, expected_date: '2026-12-01' })).toBe(S.READY))
  it('có ngày hẹn, chưa có hàng', () => expect(resumeStatusOf({ qty_produced: 0, expected_date: '2026-12-01' })).toBe(S.IN_PRODUCTION))
  it('chưa có gì', () => expect(resumeStatusOf({ qty_produced: 0, expected_date: null })).toBe(S.NO_SCHEDULE))
})
