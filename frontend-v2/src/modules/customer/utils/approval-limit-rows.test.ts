import { describe, expect, it } from 'vitest'

import type { SalesOrderApprover } from '../types/sales-order'
import { buildApprovalLimitRows } from './approval-limit-rows'

const approver = (user_id: number, name: string): SalesOrderApprover => ({
  employee_id: user_id + 100,
  code: `NV${user_id}`,
  name,
  roles: [{ role: 'Trưởng phòng KD', scope: 'dept', scope_label: 'Phòng ban' }],
  user_id,
  max_amount: null,
})

describe('buildApprovalLimitRows', () => {
  it('shows an approver without a limit row as unlimited (null), not as a zero limit', () => {
    const rows = buildApprovalLimitRows([approver(1, 'An')], [])
    expect(rows[0]).toMatchObject({ user_id: 1, max_amount: null, no_longer_approver: false })
  })

  it('keeps a zero limit as a real limit — zero blocks every order', () => {
    const rows = buildApprovalLimitRows([approver(1, 'An')], [{ user_id: 1, user_name: 'An', max_amount: 0, note: '' }])
    expect(rows[0].max_amount).toBe(0)
  })

  it('keeps the limit of someone who lost approve rights so it can still be removed', () => {
    const rows = buildApprovalLimitRows([approver(1, 'An')], [{ user_id: 9, user_name: '', max_amount: 5, note: 'cũ' }])
    expect(rows).toHaveLength(2)
    expect(rows[1]).toMatchObject({ user_id: 9, name: 'Tài khoản #9', no_longer_approver: true, note: 'cũ' })
  })

  it('is empty when there is neither approver nor limit', () => {
    expect(buildApprovalLimitRows([], [])).toEqual([])
  })
})
