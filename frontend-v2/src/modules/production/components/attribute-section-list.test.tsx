import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Attribute, AttributeSection } from '../types/attribute'
import { AttributeSectionDialog } from './attribute-section-dialog'
import { AttributeSectionList } from './attribute-section-list'

const { api, can, confirm } = vi.hoisted(() => ({
  api: { list: vi.fn(), create: vi.fn(), update: vi.fn(), reorder: vi.fn(), remove: vi.fn() }, can: vi.fn(), confirm: vi.fn(),
}))
vi.mock('../api/attribute-section-api', () => ({ attributeSectionApi: api }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can }) }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm }))

const look: AttributeSection = { id: 1, name: 'Đặc điểm', sort_order: 1 }
const size: AttributeSection = { id: 2, name: 'Kích thước', sort_order: 2 }
const attribute = (id: number, name: string, section: AttributeSection | null): Attribute => ({
  id, code: name, name, data_type: 1, data_type_label: 'Chữ', unit_id: null, unit_name: '', is_system: false, sort_order: id, is_active: true, options: [], section,
})
const attributes = [attribute(11, 'Màu sắc', look), attribute(12, 'Dài', size), attribute(13, 'Ghi chú', null)]
const show = (node: React.ReactNode) =>
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MemoryRouter>{node}</MemoryRouter></QueryClientProvider>)

describe('AttributeSectionList', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    can.mockReturnValue(true)
    api.list.mockResolvedValue([look, size])
    api.reorder.mockResolvedValue([])
    api.remove.mockResolvedValue(null)
    api.create.mockResolvedValue({ id: 9 })
    api.update.mockResolvedValue({ id: 2 })
  })

  it('lists each section with its attributes and the ungrouped ones last', async () => {
    show(<AttributeSectionList attributes={attributes} />)
    expect(within(await screen.findByRole('listitem', { name: 'Kích thước' })).getByText('Dài')).toBeInTheDocument()
    expect(within(screen.getByRole('listitem', { name: 'Khác' })).getByText('Ghi chú')).toBeInTheDocument()
  })

  it('sends every section when one moves, and cannot move past the ends', async () => {
    show(<AttributeSectionList attributes={attributes} />)
    expect(await screen.findByRole('button', { name: 'Đưa Đặc điểm lên' })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Đưa Kích thước xuống' })).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: 'Đưa Kích thước lên' }))
    await waitFor(() => expect(api.reorder).toHaveBeenCalledWith([2, 1]))
  })

  it('deletes only after confirming', async () => {
    confirm.mockResolvedValueOnce(false).mockResolvedValueOnce(true)
    show(<AttributeSectionList attributes={attributes} />)
    const button = await screen.findByRole('button', { name: 'Xóa Đặc điểm' })
    fireEvent.click(button)
    await waitFor(() => expect(confirm).toHaveBeenCalledTimes(1))
    expect(api.remove).not.toHaveBeenCalled()
    await waitFor(() => { fireEvent.click(button); expect(api.remove).toHaveBeenCalledWith(1) })
  })

  it('shows no edit buttons to someone without approve', async () => {
    can.mockReturnValue(false)
    show(<AttributeSectionList attributes={attributes} />)
    expect(await screen.findByText('Màu sắc')).toBeInTheDocument()
    expect(screen.queryAllByRole('button')).toHaveLength(0)
  })

  it('edits a section keeping its attributes, once even when Enter is hit twice', async () => {
    const onClose = vi.fn()
    show(<AttributeSectionDialog section={size} attributes={attributes} onClose={onClose} />)
    const name = screen.getByLabelText(/Tên nhóm/)
    fireEvent.change(name, { target: { value: ' Kích cỡ ' } })
    const save = screen.getByRole('button', { name: 'Lưu' })
    fireEvent.click(save)
    fireEvent.click(save)
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(api.update).toHaveBeenCalledTimes(1)
    expect(api.update).toHaveBeenCalledWith(2, { name: 'Kích cỡ', attribute_ids: [12] })
  })

  it('stays open when the server refuses, and blocks an empty name', async () => {
    api.create.mockRejectedValue(new Error('trùng tên'))
    const onClose = vi.fn()
    show(<AttributeSectionDialog section={null} attributes={attributes} onClose={onClose} />)
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeDisabled()
    fireEvent.change(screen.getByLabelText(/Tên nhóm/), { target: { value: 'Đặc điểm' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(api.create).toHaveBeenCalledWith({ name: 'Đặc điểm', attribute_ids: [] }))
    expect(onClose).not.toHaveBeenCalled()
  })
})
