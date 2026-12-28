import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, renderHook, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

const apiPatch = vi.fn(async () => ({ id: 3 }))
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(),
  apiPost: vi.fn(),
  apiPut: vi.fn(),
  apiDelete: vi.fn(),
  apiPatch: (...args: unknown[]) => apiPatch(...(args as [])),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }))
const confirmMock = vi.hoisted(() => ({ answer: true, calls: [] as unknown[] }))
vi.mock('@/shared/ui/confirm-dialog', () => ({
  confirm: async (options: unknown) => {
    confirmMock.calls.push(options)
    return confirmMock.answer
  },
}))

import { useUpdateRole } from '@/modules/hr/hooks/use-roles'
import { RoleSourceLimitField, sourceLimitOptions } from './role-source-limit-field'

describe('ô Phạm vi công nợ và thanh toán của vai (plan Sản xuất điều 55)', () => {
  it('lựa chọn: Tất cả + nguồn máy chủ trả; máy chủ cũ thì dự phòng Chỉ phần Gia công; giá trị lạ giữ nguyên', () => {
    expect(sourceLimitOptions('').map((o) => o.label)).toEqual(['Tất cả', 'Chỉ phần Gia công'])
    expect(sourceLimitOptions('', [{ key: 'goods', label: 'Chỉ hàng mua' }]).map((o) => o.label)).toEqual(['Tất cả', 'Chỉ hàng mua'])
    expect(sourceLimitOptions('goods,shipping').map((o) => o.key)).toContain('goods,shipping')
  })

  it('người chỉ đọc vai: ô khóa, hiện nhãn dễ hiểu, không lộ mã kỹ thuật', () => {
    render(<RoleSourceLimitField value="production" readOnly onChange={vi.fn()} />)
    expect(screen.getByText('Chỉ phần Gia công')).toBeInTheDocument()
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(screen.getByText('Người có thêm vai khác không giới hạn thì vẫn thấy tất cả.')).toBeInTheDocument()
  })

  it('chọn Chỉ phần Gia công thì lưu production; chọn Tất cả thì lưu rỗng', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    const { rerender } = render(<RoleSourceLimitField value="" readOnly={false} onChange={onChange} />)
    await user.click(screen.getByRole('combobox', { name: 'Phạm vi công nợ và thanh toán' }))
    await user.click(await screen.findByRole('option', { name: 'Chỉ phần Gia công' }))
    expect(onChange).toHaveBeenLastCalledWith('production')
    //  Chọn một nguồn (siết) thì không hỏi.
    expect(confirmMock.calls).toHaveLength(0)
    rerender(<RoleSourceLimitField value="production" readOnly={false} onChange={onChange} />)
    confirmMock.answer = true
    await user.click(screen.getByRole('combobox', { name: 'Phạm vi công nợ và thanh toán' }))
    await user.click(await screen.findByRole('option', { name: 'Tất cả' }))
    await waitFor(() => expect(onChange).toHaveBeenLastCalledWith(''))
    expect(JSON.stringify(confirmMock.calls[0])).toContain('Người giữ vai này sẽ thấy mọi khoản công nợ')
  })

  it('đổi từ một nguồn sang Tất cả mà bấm Bỏ qua: không lưu, cờ giữ nguyên', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    confirmMock.answer = false
    confirmMock.calls = []
    render(<RoleSourceLimitField value="production" readOnly={false} onChange={onChange} />)
    await user.click(screen.getByRole('combobox', { name: 'Phạm vi công nợ và thanh toán' }))
    await user.click(await screen.findByRole('option', { name: 'Tất cả' }))
    await waitFor(() => expect(confirmMock.calls).toHaveLength(1))
    expect(onChange).not.toHaveBeenCalled()
    confirmMock.answer = true
  })

  it('đổi tên vai mà không đụng ô này: gói gửi máy chủ không có source_limit, cờ đang có giữ nguyên', async () => {
    const wrapper = ({ children }: { children: ReactNode }) => (
      <QueryClientProvider client={new QueryClient()}>{children}</QueryClientProvider>
    )
    const { result } = renderHook(() => useUpdateRole(), { wrapper })
    result.current.mutate({ roleId: 3, name: 'Quản lý sản xuất' })
    await waitFor(() => expect(apiPatch).toHaveBeenCalled())
    const [url, payload] = apiPatch.mock.calls[0] as unknown as [string, object]
    expect(url).toBe('/api/roles/3')
    //  Axios gửi JSON: ô undefined rơi khỏi gói, máy chủ (`exclude_unset`) không sửa cột source_limit.
    expect(JSON.parse(JSON.stringify(payload))).toEqual({ name: 'Quản lý sản xuất' })
  })
})
