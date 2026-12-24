import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { ReactNode } from 'react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { AttributeDetail } from '../types/attribute'
import { AttributeCreateDialog } from './attribute-create-dialog'
import { AttributeGroupDialog } from './attribute-group-dialog'
import { AttributeOptionList } from './attribute-option-list'

const state = vi.hoisted(() => ({ denied: [] as string[] }))
const api = vi.hoisted(() => ({
  listGroupRefs: vi.fn(), listUnits: vi.fn(), listOfGroup: vi.fn(), replaceOfGroup: vi.fn(), create: vi.fn(), addOption: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => !state.denied.includes(`${entity}.${action}`) }),
}))
vi.mock('../api/attribute-api', () => ({ attributeApi: api }))

const option = (id: number, label: string, product_count: number) => ({ id, attribute_id: 1, code: `o${id}`, label, sort_order: 0, is_active: true, product_count })
const attribute = {
  id: 1, code: 'a', name: 'Chất liệu', data_type: 4, data_type_label: 'Chọn một', unit_id: null, unit_name: '', is_system: false, sort_order: 0, is_active: true,
  options: [option(11, 'Nhôm', 0), option(12, 'PET', 20)], product_count: 20, groups: [{ id: 5, name: 'Chai' }],
} as AttributeDetail

const show = (node: ReactNode) =>
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MemoryRouter>{node}</MemoryRouter></QueryClientProvider>)

beforeEach(() => {
  state.denied = []
  vi.clearAllMocks()
  api.listGroupRefs.mockResolvedValue([{ id: 5, name: 'Chai' }, { id: 6, name: 'Nắp Pet' }, { id: 7, name: 'Nắp Hdpe' }])
  api.replaceOfGroup.mockResolvedValue([])
})

describe('AttributeOptionList', () => {
  it('puts the most used option first and adds the typed one with Enter', async () => {
    api.addOption.mockResolvedValue({ id: 13 })
    show(<AttributeOptionList attribute={attribute} onOpenOption={vi.fn()} />)
    expect(screen.getAllByRole('listitem').map((li) => li.textContent)).toEqual(['PET20', 'Nhôm0'])
    await userEvent.type(screen.getByLabelText('Tìm hoặc thêm lựa chọn'), 'HDPE{Enter}')
    expect(api.addOption).toHaveBeenCalledWith(1, 'HDPE')
  })

  it('refuses a duplicate that differs only by case', async () => {
    show(<AttributeOptionList attribute={attribute} onOpenOption={vi.fn()} />)
    await userEvent.type(screen.getByLabelText('Tìm hoặc thêm lựa chọn'), 'pet{Enter}')
    expect(screen.getByText('Đã có lựa chọn này.')).toBeInTheDocument()
    expect(api.addOption).not.toHaveBeenCalled()
  })

  it('offers delete only for an unused option, and nothing but viewing without approve', async () => {
    const onOpen = vi.fn()
    const { unmount } = show(<AttributeOptionList attribute={attribute} onOpenOption={onOpen} />)
    await userEvent.click(screen.getByRole('button', { name: 'PET, 20 mã' }))
    expect(screen.queryByRole('menuitem', { name: 'Xóa' })).toBeNull()
    await userEvent.click(screen.getByRole('menuitem', { name: 'Xem 20 mã đang dùng' }))
    expect(onOpen).toHaveBeenCalledWith(12)
    unmount()
    state.denied = ['product.approve']
    show(<AttributeOptionList attribute={attribute} onOpenOption={onOpen} />)
    await userEvent.click(screen.getByRole('button', { name: 'Nhôm, 0 mã' }))
    expect(screen.getAllByRole('menuitem')).toHaveLength(1)
  })
})

describe('AttributeGroupDialog', () => {
  it('keeps the other fields of each changed group and leaves untouched groups alone', async () => {
    api.listOfGroup.mockImplementation(async (id: number) => (id === 5 ? [{ attribute_id: 1 }, { attribute_id: 2 }] : [{ attribute_id: 3 }]))
    const onClose = vi.fn()
    show(<AttributeGroupDialog attribute={attribute} onClose={onClose} />)
    await userEvent.click(await screen.findByRole('checkbox', { name: 'Chai' }))
    await userEvent.click(screen.getByRole('checkbox', { name: 'Nắp Pet' }))
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(api.replaceOfGroup.mock.calls).toEqual([[5, [2], undefined], [6, [3, 1], undefined]])
  })

  it('ticks every group left after searching', async () => {
    show(<AttributeGroupDialog attribute={attribute} onClose={vi.fn()} />)
    await screen.findByRole('checkbox', { name: 'Chai' })
    await userEvent.type(screen.getByLabelText('Tìm phân loại'), 'nap')
    await userEvent.click(screen.getByRole('checkbox', { name: 'Tất cả 2 phân loại đang hiện' }))
    expect(screen.getByText('Đang chọn 3')).toBeInTheDocument()
  })
})

describe('AttributeCreateDialog', () => {
  it('saves name, options (even the one not entered yet) and groups in one go', async () => {
    api.create.mockResolvedValue({ id: 30 })
    api.addOption.mockResolvedValue({})
    api.listOfGroup.mockResolvedValue([{ attribute_id: 3 }])
    show(<AttributeCreateDialog onClose={vi.fn()} />)
    await userEvent.type(screen.getByLabelText(/Tên thuộc tính/), 'Kiểu nắp')
    await userEvent.type(screen.getByLabelText('Các giá trị'), 'Nắp vặn{Enter}Nắp bật')
    await userEvent.click(screen.getByRole('button', { name: /Chọn phân loại/ }))
    await userEvent.click(await screen.findByRole('button', { name: 'Nắp Pet' }))
    await userEvent.keyboard('{Escape}')
    await userEvent.click(screen.getByRole('button', { name: 'Thêm' }))
    await waitFor(() => expect(api.replaceOfGroup).toHaveBeenCalledWith(6, [3, 30], undefined))
    expect(api.create).toHaveBeenCalledTimes(1)
    expect(api.addOption.mock.calls).toEqual([[30, 'Nắp vặn'], [30, 'Nắp bật']])
  })
})
