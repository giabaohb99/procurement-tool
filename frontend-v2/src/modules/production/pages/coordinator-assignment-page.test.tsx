import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import type { CoordinatorAssignment } from '../types/production-board'
import { CoordinatorAssignmentPage } from './coordinator-assignment-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiPut = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPut: (...args: unknown[]) => apiPut(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => '',
}))

const row: CoordinatorAssignment = {
  id: 1,
  supplier_id: 10,
  supplier_code: 'NCC010',
  supplier_name: 'Công ty Gia công Bình Minh',
  employee_id: 7,
  employee_name: 'Nguyễn Điều Phối',
  backup_employee_id: 0,
  backup_employee_name: '',
  department_id: 4,
  department_name: 'Phòng Sản xuất',
  note: '',
  is_active: true,
  open_lines: 3,
  updated_at: '2026-12-11T08:00:00',
}

function renderPage(canEdit: boolean, items: CoordinatorAssignment[] = [row]) {
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/production/coordinator-assignments') return Promise.resolve({ items, can_edit: canEdit })
    if (url === '/api/production-orders/coordinator-options') return Promise.resolve([{ id: 7, code: 'NV007', name: 'Nguyễn Điều Phối' }])
    return Promise.resolve({ total: 0, items: [] })
  })
  useAuthStore.setState({
    user: {
      id: 1,
      permissions: { production_dispatch: { read: true, approve: canEdit }, production_order: { read: true } },
    } as unknown as AuthUser,
  })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter>
        <CoordinatorAssignmentPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  apiPut.mockReset()
  apiPut.mockResolvedValue({ id: 1 })
  apiPost.mockResolvedValue({ created: ['NCC020'] })
})
afterEach(() => useAuthStore.setState({ user: null }))

describe('CoordinatorAssignmentPage', () => {
  it('máy chủ báo không sửa được thì chỉ xem: không Thêm, không Tạo tự động, không nút Sửa / Xóa', async () => {
    renderPage(false)
    expect(await screen.findByText('Công ty Gia công Bình Minh')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Thêm phân công/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Tạo phân công tự động/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Sửa phân công/ })).not.toBeInTheDocument()
  })

  it('sửa một dòng: nút Lưu khóa tới khi có thay đổi, rồi gửi PUT theo NCC kèm phòng giữ nguyên', async () => {
    renderPage(true)
    fireEvent.click(await screen.findByRole('button', { name: 'Sửa phân công NCC010' }))
    const dialog = await screen.findByRole('dialog', { name: 'Sửa phân công chuyên viên điều phối' })
    const save = within(dialog).getByRole('button', { name: 'Lưu' })
    expect(save).toBeDisabled()
    fireEvent.click(within(dialog).getByRole('switch'))
    expect(save).toBeEnabled()
    fireEvent.click(save)
    await vi.waitFor(() => expect(apiPut).toHaveBeenCalled())
    expect(apiPut).toHaveBeenCalledWith('/api/production/coordinator-assignments/10', {
      employee_id: 7,
      backup_employee_id: 0,
      department_id: 4,
      note: '',
      is_active: false,
    })
  })

  it('Tạo phân công tự động gọi đúng đường', async () => {
    renderPage(true)
    fireEvent.click(await screen.findByRole('button', { name: /Tạo phân công tự động/ }))
    await vi.waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/production/coordinator-assignments/auto'))
  })

  it('bảng rỗng nói rõ cách tạo cho người sửa được', async () => {
    renderPage(true, [])
    expect(await screen.findByText(/Tạo phân công tự động để lấy từ CVSX phụ trách/)).toBeInTheDocument()
  })
})
