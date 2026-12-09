import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { SEAL_STATUS, type SealRequest } from '../types/seal-request'
import { SealWorkflowActions } from './seal-workflow-actions'

//  duoc-CR-806 lượt 2: ba nút duyệt chỉ cho NGƯỜI ĐƯỢC GIAO duyệt phiếu đó (trước đây
//  ai có quyền `approve` cũng thấy), Hủy yêu cầu chỉ cho người yêu cầu. Mock ở tầng
//  `@/core/api` để đi qua đúng hook + api của phân hệ.
const apiGet = vi.fn()
const apiPost = vi.fn()
vi.mock('@/core/api', async (importOriginal) => ({
  ...(await importOriginal<Record<string, unknown>>()),
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
}))

function makeRequest(patch: Partial<SealRequest>): SealRequest {
  return {
    id: 872,
    code: 'DD872',
    purpose: 'HĐ 20261205',
    status: SEAL_STATUS.pending,
    approval_running: false,
    approval_instance_id: null,
    ...patch,
  } as SealRequest
}

function renderActions(request: SealRequest) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <SealWorkflowActions request={request} />
    </QueryClientProvider>,
  )
}

const tasksWith = (items: unknown[]) => ({ total: items.length, items })

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  apiGet.mockResolvedValue(tasksWith([]))
  apiPost.mockResolvedValue({})
})

describe('SealWorkflowActions — người được giao duyệt', () => {
  it('one-step path shows approve trio only to the designated approver', () => {
    renderActions(makeRequest({ is_designated_approver: true }))
    expect(screen.getByRole('button', { name: /Duyệt/ })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Yêu cầu chỉnh sửa/ })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Từ chối/ })).toBeInTheDocument()
  })

  it('hides the trio from anyone else, even with the approve permission', () => {
    renderActions(makeRequest({ is_designated_approver: false }))
    expect(screen.queryByRole('button', { name: /Duyệt/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Từ chối/ })).not.toBeInTheDocument()
  })

  it('a stale designated flag never shows the trio on a non-pending request', () => {
    renderActions(makeRequest({ status: SEAL_STATUS.approved, is_designated_approver: true }))
    expect(screen.queryByRole('button', { name: /Yêu cầu chỉnh sửa/ })).not.toBeInTheDocument()
  })

  it('multi-step path shows the trio when the engine holds a pending task of mine', async () => {
    apiGet.mockResolvedValue(tasksWith([{ id: 9, entity: 'seal_request', entity_id: 872 }]))
    renderActions(makeRequest({ approval_running: true, approval_instance_id: 55 }))
    expect(await screen.findByRole('button', { name: /Duyệt/ })).toBeInTheDocument()
  })

  it('multi-step path ignores my tasks on other requests', async () => {
    apiGet.mockResolvedValue(tasksWith([{ id: 9, entity: 'seal_request', entity_id: 871 }]))
    renderActions(makeRequest({ approval_running: true, approval_instance_id: 55 }))
    await waitFor(() => expect(apiGet).toHaveBeenCalled())
    expect(screen.queryByRole('button', { name: /Duyệt/ })).not.toBeInTheDocument()
  })

  it('multi-step reject goes to the approval engine, not the legacy endpoint', async () => {
    const user = userEvent.setup()
    apiGet.mockResolvedValue(tasksWith([{ id: 9, entity: 'seal_request', entity_id: 872 }]))
    renderActions(makeRequest({ approval_running: true, approval_instance_id: 55 }))
    await user.click(await screen.findByRole('button', { name: /Từ chối/ }))
    await user.type(screen.getByRole('textbox'), 'Sai mẫu dấu đóng')
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(apiPost).toHaveBeenCalledWith(expect.stringMatching(/\/55\/reject$/), { reason: 'Sai mẫu dấu đóng' })
    expect(apiPost).not.toHaveBeenCalledWith(expect.stringContaining('/api/seal-requests/'), expect.anything())
  })
})

describe('SealWorkflowActions — người yêu cầu', () => {
  it('shows Hủy yêu cầu only when the backend grants can_cancel', () => {
    const { unmount } = renderActions(makeRequest({ can_cancel: true }))
    expect(screen.getByRole('button', { name: /Hủy yêu cầu/ })).toBeInTheDocument()
    unmount()
    renderActions(makeRequest({}))
    expect(screen.queryByRole('button', { name: /Hủy yêu cầu/ })).not.toBeInTheDocument()
  })

  it('cancel needs a reason and posts it to the cancel endpoint', async () => {
    const user = userEvent.setup()
    renderActions(makeRequest({ can_cancel: true }))
    await user.click(screen.getByRole('button', { name: /Hủy yêu cầu/ }))
    const confirmButton = screen.getByRole('button', { name: 'Xác nhận' })
    expect(confirmButton).toBeDisabled()
    await user.click(confirmButton)
    expect(apiPost).not.toHaveBeenCalled()
    await user.type(screen.getByRole('textbox'), 'Lập nhầm phiếu')
    await user.click(confirmButton)
    expect(apiPost).toHaveBeenCalledWith('/api/seal-requests/872/cancel', { reason: 'Lập nhầm phiếu' })
  })
})

//  duoc-CR-806 lượt 3 (phản hồi DEMOTP trên deverp): lý do Từ chối / Yêu cầu chỉnh sửa
//  bắt buộc, tối thiểu 10 ký tự; hai nút Quay lại · Xác nhận.
describe('SealWorkflowActions — lý do tối thiểu 10 ký tự', () => {
  it.each([
    ['Từ chối', '/api/seal-requests/872/reject'],
    ['Yêu cầu chỉnh sửa', '/api/seal-requests/872/return'],
  ])('%s keeps Xác nhận disabled until 10 non-blank characters', async (action, url) => {
    const user = userEvent.setup()
    renderActions(makeRequest({ is_designated_approver: true }))
    await user.click(screen.getByRole('button', { name: action }))
    expect(screen.getByRole('button', { name: 'Quay lại' })).toBeInTheDocument()
    const confirmButton = screen.getByRole('button', { name: 'Xác nhận' })
    const box = screen.getByRole('textbox')
    //  9 ký tự thật bọc khoảng trắng — khoảng trắng không được tính.
    await user.type(box, '   123456789   ')
    expect(confirmButton).toBeDisabled()
    expect(screen.getByText('Đã nhập 9/10 ký tự tối thiểu.')).toBeInTheDocument()
    await user.type(box, '0')
    expect(confirmButton).toBeEnabled()
    await user.click(confirmButton)
    expect(apiPost).toHaveBeenCalledWith(url, { reason: '123456789   0' })
  })

  it('cancel by the requester has no 10-character floor', async () => {
    const user = userEvent.setup()
    renderActions(makeRequest({ can_cancel: true }))
    await user.click(screen.getByRole('button', { name: /Hủy yêu cầu/ }))
    await user.type(screen.getByRole('textbox'), 'Nhầm')
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(apiPost).toHaveBeenCalledWith('/api/seal-requests/872/cancel', { reason: 'Nhầm' })
  })
})
