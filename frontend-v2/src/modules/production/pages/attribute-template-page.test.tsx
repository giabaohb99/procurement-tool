import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest'

import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'
import type { Attribute } from '../types/attribute'
import { productionModule } from '../routes'

const state = vi.hoisted(() => ({ denied: [] as string[] }))
const api = vi.hoisted(() => ({ list: vi.fn(), listUsage: vi.fn(), listGroupRefs: vi.fn(), listUnits: vi.fn(), addOption: vi.fn() }))
const templateApi = vi.hoisted(() => ({ list: vi.fn(), create: vi.fn(), replace: vi.fn(), remove: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => !state.denied.includes(`${entity}.${action}`) }),
}))
vi.mock('@/shared/audit', () => ({ AuditTimeline: () => null }))
vi.mock('../api/attribute-api', () => ({ attributeApi: api }))
vi.mock('../api/attribute-template-api', () => ({ attributeTemplateApi: templateApi }))

const attribute = (id: number, name: string, labels: string[] = []): Attribute => ({
  id, code: `a${id}`, name, data_type: labels.length > 0 ? 4 : 1, data_type_label: 'Chữ', unit_id: null, unit_name: '', is_system: false, sort_order: id, is_active: true,
  options: labels.map((label, i) => ({ id: id * 10 + i, attribute_id: id, code: label, label, sort_order: i, is_active: true })),
})
const material = attribute(1, 'Chất liệu', ['PET', 'HDPE'])
const shape = attribute(2, 'Hình dạng')
const note = attribute(3, 'Ghi chú')
const cap = { id: 1, name: 'Nắp PET', item_role: 1, item_group: 'Nắp', can_manage: true, items: [{ attribute_id: 1, option_id: 10 }, { attribute_id: 3 }] }
const foreign = { ...cap, id: 2, name: 'Của người khác', can_manage: false }

const LIST = '/production/attributes?view=template'
const show = (path = LIST) => {
  const router = createMemoryRouter(productionModule.routes.filter((r) => r.path?.startsWith('/production/attributes')), { initialEntries: [path] })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
      <ConfirmDialogHost />
    </QueryClientProvider>,
  )
  return router
}
const waitForForm = async () => {
  await screen.findByLabelText('Tên mẫu')
  await screen.findByRole('group', { name: 'Chất liệu' })
}
const setName = (value: string) => fireEvent.change(screen.getByLabelText('Tên mẫu'), { target: { value } })
const getSave = () => screen.getByRole('button', { name: 'Lưu mẫu' })

describe('template management', () => {
  //  Hai trang nạp rời (danh sách, trang mẫu): nạp trước ở đây để lượt biên dịch đầu (máy chậm, chạy cả bộ
  //  mất 10 đến 20 giây) không tính vào thời hạn của bài đầu tiên.
  beforeAll(async () => {
    await Promise.all([import('./attribute-list-page'), import('./attribute-template-page')])
  }, 120_000)

  beforeEach(() => {
    state.denied = []
    vi.clearAllMocks()
    api.list.mockImplementation(async (params: { item_group_id?: number }) => (params.item_group_id ? [material, shape] : [material, shape, note]))
    api.listUsage.mockResolvedValue([])
    api.listUnits.mockResolvedValue([])
    api.listGroupRefs.mockResolvedValue([{ id: 5, name: 'Nắp' }, { id: 6, name: 'NL' }])
    templateApi.list.mockResolvedValue([cap, foreign])
    templateApi.replace.mockResolvedValue({ id: 1 })
    templateApi.create.mockResolvedValue({ id: 3 })
    templateApi.remove.mockResolvedValue(null)
  })

  it('opens a row on its own page, renames it and keeps the box left blank on purpose', async () => {
    const router = show()
    //  Trang nạp rời, lượt đầu tiên chờ lâu hơn mức mặc định.
    fireEvent.click(await screen.findByText('Nắp PET', {}, { timeout: 5000 }))
    await waitForForm()
    expect(router.state.location.pathname).toBe('/production/attributes/templates/1')
    expect(getSave()).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: 'HDPE' }))
    setName(' Nắp HDPE ')
    fireEvent.click(getSave())
    fireEvent.click(getSave())
    //  Lưu xong thì về danh sách ngay, không bị hỏi *chưa lưu*.
    await waitFor(() => expect(router.state.location.search).toBe('?view=template'))
    expect(templateApi.replace).toHaveBeenCalledTimes(1)
    expect(templateApi.replace).toHaveBeenCalledWith(1, { name: 'Nắp HDPE', item_role: 1, item_group: 'Nắp', items: [{ attribute_id: 1, option_id: 11 }, { attribute_id: 3 }] })
  })

  it('duplicates into a new template and refuses a name that is taken', async () => {
    const router = show('/production/attributes/templates/1')
    await waitForForm()
    fireEvent.click(screen.getByRole('link', { name: 'Nhân bản' }))
    await screen.findByRole('heading', { name: 'Thêm mẫu' })
    await waitForForm()
    setName('nap  pet')
    expect(screen.getByRole('alert')).toHaveTextContent('Đã có mẫu tên này')
    expect(getSave()).toBeDisabled()
    setName('Nắp PET 2')
    fireEvent.click(getSave())
    await waitFor(() => expect(templateApi.create).toHaveBeenCalledWith(expect.objectContaining({ name: 'Nắp PET 2', items: cap.items })))
    expect(templateApi.replace).not.toHaveBeenCalled()
    await waitFor(() => expect(router.state.location.search).toBe('?view=template'))
  })

  it('adds from an empty page, taking the item role from the chosen group', async () => {
    const router = show()
    fireEvent.click(await screen.findByRole('button', { name: 'Thêm mẫu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe('/production/attributes/templates/new'))
    fireEvent.change(await screen.findByLabelText('Tên mẫu'), { target: { value: 'Mẫu mới' } })
    fireEvent.click(screen.getByLabelText('Phân loại hàng'))
    fireEvent.click(await screen.findByRole('button', { name: 'Nắp' }))
    expect(getSave()).toBeDisabled()
    fireEvent.click(await screen.findByRole('button', { name: 'PET' }))
    fireEvent.click(getSave())
    await waitFor(() => expect(templateApi.create).toHaveBeenCalledWith({ name: 'Mẫu mới', item_role: 1, item_group: 'Nắp', items: [{ attribute_id: 1, option_id: 10 }] }))
  })

  it('asks before leaving with unsaved changes', async () => {
    const router = show('/production/attributes/templates/1')
    await waitForForm()
    setName('Đang gõ dở')
    fireEvent.click(screen.getByRole('link', { name: /Danh sách/ }))
    fireEvent.click(await screen.findByRole('button', { name: 'Ở lại' }))
    expect(router.state.location.pathname).toBe('/production/attributes/templates/1')
    expect(screen.getByLabelText('Tên mẫu')).toHaveValue('Đang gõ dở')
  })

  it('opens somebody else\'s template as a copy, never for editing', async () => {
    show('/production/attributes/templates/2')
    await waitForForm()
    expect(screen.getByRole('heading', { name: 'Thêm mẫu' })).toBeInTheDocument()
    expect(screen.getByLabelText('Tên mẫu')).toHaveValue('Của người khác (bản sao)')
    expect(screen.queryByRole('button', { name: 'Xóa' })).toBeNull()
  })

  it('deletes only after confirming, then goes back to the list', async () => {
    const router = show('/production/attributes/templates/1')
    await waitForForm()
    fireEvent.click(screen.getByRole('button', { name: 'Xóa' }))
    const question = within(await screen.findByRole('alertdialog').catch(() => screen.getByRole('dialog')))
    expect(templateApi.remove).not.toHaveBeenCalled()
    templateApi.list.mockResolvedValue([foreign])
    fireEvent.click(question.getByRole('button', { name: /Xóa/ }))
    await waitFor(() => expect(templateApi.remove).toHaveBeenCalledWith(1))
    await waitFor(() => expect(router.state.location.search).toBe('?view=template'))
  })

  it('does not let a reader add or open templates, not even by address', async () => {
    state.denied = ['product.write']
    const router = show()
    fireEvent.click(await screen.findByText('Nắp PET'))
    expect(router.state.location.search).toBe('?view=template')
    expect(screen.queryByRole('button', { name: 'Thêm mẫu' })).toBeNull()
    await router.navigate('/production/attributes/templates/1')
    expect(await screen.findByText('Bạn chưa có quyền sửa mẫu')).toBeInTheDocument()
  })
})
