import { describe, expect, it } from 'vitest'

import { INSTANCE_STATUS, TASK_STATUS } from '@/modules/approval/types/approval'
import type { ApprovalTrail } from '@/modules/approval/types/approval'
import { canWithdrawStockReview } from './stock-review-withdraw'

function makeTrail(status: number, startedBy: number, taskStatuses: number[]): ApprovalTrail {
  return {
    instance: { id: 4, status, started_by_employee_id: startedBy } as ApprovalTrail['instance'],
    lines: [],
    tasks: taskStatuses.map((taskStatus, index) => ({ id: index + 1, status: taskStatus }) as ApprovalTrail['tasks'][number]),
  }
}

describe('canWithdrawStockReview', () => {
  it('lets the starter withdraw a running session nobody has signed', () => {
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.running, 2, [TASK_STATUS.pending]), 2)).toBe(true)
  })

  it('also allows a blocked session, the moment the starter needs it most', () => {
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.blocked, 2, []), 2)).toBe(true)
  })

  it('refuses once any stage is approved', () => {
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.running, 2, [TASK_STATUS.approved, TASK_STATUS.pending]), 2)).toBe(false)
  })

  it('refuses someone who did not start the session', () => {
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.running, 2, [TASK_STATUS.pending]), 3)).toBe(false)
  })

  //  employee_id 0 / trống = tài khoản chưa gắn hồ sơ: không được khớp với phiên cũng chưa gắn người trình.
  it('refuses a viewer without an employee profile, even against a session started by 0', () => {
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.running, 0, []), 0)).toBe(false)
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.running, 2, []), undefined)).toBe(false)
  })

  it('refuses finished or withdrawn sessions and a missing trail', () => {
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.approved, 2, []), 2)).toBe(false)
    expect(canWithdrawStockReview(makeTrail(INSTANCE_STATUS.withdrawn, 2, []), 2)).toBe(false)
    expect(canWithdrawStockReview(undefined, 2)).toBe(false)
  })
})
