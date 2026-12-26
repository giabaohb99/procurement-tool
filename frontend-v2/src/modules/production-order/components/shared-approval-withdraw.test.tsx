import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { INSTANCE_STATUS, TASK_STATUS } from '@/modules/approval/types/approval'

const state = vi.hoisted(() => ({
  employeeId: 7 as number | null,
  trail: null as unknown,
  mutate: vi.fn(),
}))

vi.mock('@/core/auth/auth-store', () => ({
  useAuthStore: (pick: (s: { user: { employee_id: number | null } }) => unknown) => pick({ user: { employee_id: state.employeeId } }),
}))
vi.mock('@/modules/approval/components/approval-trail-card', () => ({
  ApprovalTrailCard: () => <div>dòng thời gian duyệt</div>,
}))
vi.mock('@/modules/approval/hooks/use-approvals', () => ({
  useEntityApproval: () => ({ data: { id: 9 }, isLoading: false }),
  useApprovalTrail: () => ({ data: state.trail }),
  useApprovalAction: () => ({ mutate: state.mutate, isPending: false }),
}))

import { DATA_SOURCE } from '../api/data-source'
import { canWithdrawApproval } from '../utils/approval-withdraw'
import { SharedApprovalCard } from './shared-approval-card'

DATA_SOURCE.order = 'api'

function trail(status: number, startedBy: number, taskStatuses: number[]) {
  return {
    instance: { id: 9, status, started_by_employee_id: startedBy },
    lines: [],
    tasks: taskStatuses.map((s, i) => ({ id: i + 1, status: s })),
  }
}

function renderCard() {
  render(
    <QueryClientProvider client={new QueryClient()}>
      <SharedApprovalCard entity="production_order" entityId={5} area="order" />
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  state.employeeId = 7
  state.mutate = vi.fn()
})

describe('plan điều 54: Rút lại và Chưa có người duyệt', () => {
  it('hàm điều kiện: người gửi, chưa ai duyệt, phiên chạy hoặc kẹt', () => {
    expect(canWithdrawApproval(trail(INSTANCE_STATUS.running, 7, [TASK_STATUS.pending]) as never, 7)).toBe(true)
    expect(canWithdrawApproval(trail(INSTANCE_STATUS.blocked, 7, []) as never, 7)).toBe(true)
    expect(canWithdrawApproval(trail(INSTANCE_STATUS.running, 7, [TASK_STATUS.approved, TASK_STATUS.pending]) as never, 7)).toBe(false)
    expect(canWithdrawApproval(trail(INSTANCE_STATUS.running, 8, [TASK_STATUS.pending]) as never, 7)).toBe(false)
    expect(canWithdrawApproval(trail(INSTANCE_STATUS.approved, 7, []) as never, 7)).toBe(false)
    expect(canWithdrawApproval(trail(INSTANCE_STATUS.running, 0, []) as never, 0)).toBe(false)
    expect(canWithdrawApproval(null, 7)).toBe(false)
  })

  it('người gửi thấy nút Rút lại; bấm thì hỏi xác nhận rồi mới gọi rút', () => {
    state.trail = trail(INSTANCE_STATUS.running, 7, [TASK_STATUS.pending])
    renderCard()
    fireEvent.click(screen.getByRole('button', { name: /Rút lại/ }))
    const dialog = screen.getByRole('dialog')
    expect(dialog).toHaveTextContent('Đơn về nháp')
    //  Máy chủ bắt buộc lý do: bấm khi trống thì báo tại ô, chưa gọi rút.
    fireEvent.click(within(dialog).getByRole('button', { name: 'Rút lại' }))
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    expect(state.mutate).not.toHaveBeenCalled()
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: 'Chọn nhầm nơi gia công' } })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Rút lại' }))
    expect(state.mutate).toHaveBeenCalledWith({ kind: 'withdraw', text: 'Chọn nhầm nơi gia công' }, expect.anything())
  })

  it('người khác không thấy nút', () => {
    state.employeeId = 8
    state.trail = trail(INSTANCE_STATUS.running, 7, [TASK_STATUS.pending])
    renderCard()
    expect(screen.queryByRole('button', { name: /Rút lại/ })).toBeNull()
  })

  it('đã có một bộ phận duyệt thì không còn nút', () => {
    state.trail = trail(INSTANCE_STATUS.running, 7, [TASK_STATUS.approved, TASK_STATUS.pending])
    renderCard()
    expect(screen.queryByRole('button', { name: /Rút lại/ })).toBeNull()
  })

  it('phiên kẹt: ghi Chưa có người duyệt kèm gợi ý, người gửi rút được', () => {
    state.trail = trail(INSTANCE_STATUS.blocked, 7, [])
    renderCard()
    expect(screen.getByText('Chưa có người duyệt')).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveTextContent('nhờ quản trị gán người duyệt')
    fireEvent.click(screen.getByRole('button', { name: /Rút lại/ }))
    const dialog = screen.getByRole('dialog')
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: 'Phòng chưa có trưởng phòng' } })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Rút lại' }))
    expect(state.mutate).toHaveBeenCalledTimes(1)
  })

  it('phiên kẹt mà người xem không phải người gửi: vẫn ghi Chưa có người duyệt, không có nút', () => {
    state.employeeId = 8
    state.trail = trail(INSTANCE_STATUS.blocked, 7, [])
    renderCard()
    expect(screen.getByText('Chưa có người duyệt')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Rút lại/ })).toBeNull()
  })
})
