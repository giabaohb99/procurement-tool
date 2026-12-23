import { act, renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ListParams } from '@/shared/types/api'
import { useApprovalListFilters } from './use-approval-list-filters'

let canApprove = true
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (_entity: string, action: string) => (action === 'approve' ? canApprove : true),
  }),
}))

function setup(url: string) {
  const wrapper = ({ children }: { children: ReactNode }) => (
    <MemoryRouter initialEntries={[url]}>{children}</MemoryRouter>
  )
  return renderHook(
    () => ({ approval: useApprovalListFilters('purchase_request'), location: useLocation() }),
    { wrapper },
  )
}

function search(result: { current: { location: { search: string } } }) {
  return new URLSearchParams(result.current.location.search)
}

beforeEach(() => {
  canApprove = true
})

describe('useApprovalListFilters — bao-CR-821', () => {
  it('reads both params from the URL and writes them into the API params', () => {
    const { result } = setup('/x?my_approval=pending&approver_employee_id=7')
    const params: ListParams = {}
    result.current.approval.applyTo(params)

    expect(params).toEqual({ my_approval: 'pending', approver_employee_id: 7 })
    expect(result.current.approval.activeCount).toBe(2)
  })

  it('picking Duyệt của tôi clears the approver and the status filter in ONE write', () => {
    const { result } = setup('/x?approver_employee_id=7&status=approved&company_id=3')
    act(() => result.current.approval.setMyApproval('approved'))

    const params = search(result)
    expect(params.get('my_approval')).toBe('approved')
    expect(params.get('approver_employee_id')).toBeNull()
    expect(params.get('status')).toBeNull()
    expect(params.get('company_id')).toBe('3')
  })

  it('picking an approver clears Duyệt của tôi', () => {
    const { result } = setup('/x?my_approval=pending')
    act(() => result.current.approval.setApprover('9'))

    expect(search(result).get('approver_employee_id')).toBe('9')
    expect(search(result).get('my_approval')).toBeNull()
  })

  it('picking a status clears Duyệt của tôi; back to all only drops the status', () => {
    const { result } = setup('/x?my_approval=pending')
    act(() => result.current.approval.setStatus('submitted'))
    expect(search(result).get('status')).toBe('submitted')
    expect(search(result).get('my_approval')).toBeNull()

    act(() => result.current.approval.setMyApproval('pending'))
    act(() => result.current.approval.setStatus('all'))
    expect(search(result).get('status')).toBeNull()
    expect(search(result).get('my_approval')).toBe('pending')
  })

  it('ignores my_approval for a user without the approve permission', () => {
    canApprove = false
    const { result } = setup('/x?my_approval=pending')
    const params: ListParams = {}
    result.current.approval.applyTo(params)

    expect(result.current.approval.canApprove).toBe(false)
    expect(params).toEqual({})
  })
})
