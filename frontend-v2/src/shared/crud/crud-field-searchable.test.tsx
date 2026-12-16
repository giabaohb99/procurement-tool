import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useForm } from 'react-hook-form'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudField } from './crud-field'
import { buildFormDefaults } from './field-values'
import type { CrudFormField } from './types'

const apiGet = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))

const GROUPS = [
  { id: 1, name: 'Bao bì giấy' },
  { id: 2, name: 'Nhãn chai' },
  { id: 3, name: 'Nguyên liệu thô' },
]

function makeField(extra: Partial<CrudFormField> = {}): CrudFormField {
  return {
    name: 'item_group',
    label: 'Phân loại',
    type: 'select',
    source: { url: '/api/item-groups', valueKey: 'name', labelKey: 'name' },
    placeholder: 'Chọn phân loại',
    ...extra,
  }
}

function Harness({ field, item, onSubmit }: { field: CrudFormField; item?: Record<string, unknown>; onSubmit: (v: Record<string, unknown>) => void }) {
  const { register, control, handleSubmit, formState: { errors } } = useForm<Record<string, unknown>>({
    defaultValues: buildFormDefaults([field], item),
  })
  return (
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <form onSubmit={handleSubmit(onSubmit)}>
        <CrudField field={field} register={register} control={control} errors={errors} />
        <button type="submit">Lưu</button>
      </form>
    </QueryClientProvider>
  )
}

beforeEach(() => {
  apiGet.mockReset()
  apiGet.mockResolvedValue({ items: GROUPS })
})

describe('CrudField — ô chọn có tìm kiếm (duoc-CR-831)', () => {
  it('mặc định giữ nguyên ô chọn cũ: không có ô tìm kiếm', async () => {
    render(<Harness field={makeField()} onSubmit={vi.fn()} />)
    const box = await screen.findByRole('combobox', { name: 'Phân loại' })
    await userEvent.click(box)
    expect(screen.queryByPlaceholderText('Tìm phân loại…')).toBeNull()
  })

  it('gõ không dấu lọc danh sách, chọn xong ghi đúng giá trị', async () => {
    const saved = vi.fn()
    render(<Harness field={makeField({ searchable: true })} onSubmit={saved} />)
    const box = await screen.findByRole('combobox', { name: 'Phân loại' })
    await waitFor(() => expect(box).not.toBeDisabled())
    await userEvent.click(box)
    await userEvent.type(screen.getByPlaceholderText('Tìm phân loại…'), 'nhan')
    expect(screen.queryByText('Bao bì giấy')).toBeNull()
    await userEvent.click(screen.getByText('Nhãn chai'))
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(saved).toHaveBeenCalled())
    expect(saved.mock.calls[0][0].item_group).toBe('Nhãn chai')
  })

  it('không có kết quả thì báo rỗng', async () => {
    render(<Harness field={makeField({ searchable: true })} onSubmit={vi.fn()} />)
    const box = await screen.findByRole('combobox', { name: 'Phân loại' })
    await waitFor(() => expect(box).not.toBeDisabled())
    await userEvent.click(box)
    await userEvent.type(screen.getByPlaceholderText('Tìm phân loại…'), 'zzzz')
    expect(screen.getByText('Không có kết quả.')).toBeInTheDocument()
  })

  it('ô không bắt buộc xóa được lựa chọn, ô bắt buộc thì không có nút xóa', async () => {
    const saved = vi.fn()
    const { unmount } = render(<Harness field={makeField({ searchable: true })} item={{ item_group: 'Nhãn chai' }} onSubmit={saved} />)
    await userEvent.click(await screen.findByRole('button', { name: 'Xóa lựa chọn' }))
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(saved).toHaveBeenCalled())
    expect(saved.mock.calls[0][0].item_group).toBe('')
    unmount()

    render(<Harness field={makeField({ searchable: true, required: true })} item={{ item_group: 'Nhãn chai' }} onSubmit={vi.fn()} />)
    await screen.findByRole('combobox', { name: /Phân loại/ })
    expect(screen.queryByRole('button', { name: 'Xóa lựa chọn' })).toBeNull()
  })

  it('giá trị cũ ngoài danh sách vẫn hiện nguyên văn', async () => {
    render(<Harness field={makeField({ searchable: true })} item={{ item_group: 'Loại đã gỡ' }} onSubmit={vi.fn()} />)
    expect(await screen.findByRole('combobox', { name: 'Phân loại' })).toHaveTextContent('Loại đã gỡ')
  })
})
