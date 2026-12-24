import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { useForm, useWatch } from 'react-hook-form'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { CrudRecord } from '@/shared/crud'
import type { Attribute, ProductAttribute } from '../types/attribute'
import { ATTRIBUTE_DRAFT_FIELD } from '../utils/product-attribute-draft'
import { ProductAttributeFields } from './product-attribute-fields'

const state = vi.hoisted(() => ({ denied: [] as string[] }))
const api = vi.hoisted(() => ({ list: vi.fn(), getOfProduct: vi.fn(), listGroupRefs: vi.fn(), listUnits: vi.fn(), addOption: vi.fn(), listUsage: vi.fn(), findSimilar: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => !state.denied.includes(`${entity}.${action}`) }),
}))
const toastSuccess = vi.hoisted(() => vi.fn())
vi.mock('sonner', () => ({ toast: { success: toastSuccess, error: vi.fn(), warning: vi.fn() } }))
const templateApi = vi.hoisted(() => ({ list: vi.fn(), create: vi.fn(), replace: vi.fn(), remove: vi.fn() }))
vi.mock('../api/attribute-api', () => ({ attributeApi: api }))
vi.mock('../api/attribute-template-api', () => ({ attributeTemplateApi: templateApi }))

const attribute = (id: number, name: string, over: Partial<Attribute> = {}): Attribute => ({
  id, code: `a${id}`, name, data_type: 1, data_type_label: 'Chữ', unit_id: null, unit_name: '', is_system: false, sort_order: id, is_active: true, options: [], ...over,
})
const material = attribute(1, 'Chất liệu', { data_type: 4, options: [{ id: 11, attribute_id: 1, code: 'pet', label: 'PET', sort_order: 0, is_active: true }] })
const shape = attribute(2, 'Hình dạng')
const old = attribute(3, 'Ghi chú cũ')

const seen = vi.fn()
const chosen = vi.fn()
const getForm = () => seen.mock.lastCall?.[0]
function Host({ group, disabled = false }: { group: string; disabled?: boolean }) {
  const { control, formState } = useForm<CrudRecord>({ defaultValues: { item_role: '', item_group: group, name: '', [ATTRIBUTE_DRAFT_FIELD]: {} } })
  seen({ draft: useWatch({ control, name: ATTRIBUTE_DRAFT_FIELD }), dirty: formState.isDirty })
  chosen({ role: useWatch({ control, name: 'item_role' }), group: useWatch({ control, name: 'item_group' }) })
  return <ProductAttributeFields control={control} name={ATTRIBUTE_DRAFT_FIELD} disabled={disabled} />
}
const show = (url: string, group = 'Chai', disabled = false) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}>
        <Routes>
          <Route path="/new" element={<Host group={group} disabled={disabled} />} />
          <Route path="/p/:id" element={<Host group={group} disabled={disabled} />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )

describe('ProductAttributeFields', () => {
  beforeEach(() => {
    state.denied = []
    vi.clearAllMocks()
    api.listGroupRefs.mockResolvedValue([{ id: 5, name: 'Chai' }])
    api.listUnits.mockResolvedValue([])
    api.listUsage.mockResolvedValue([])
    api.findSimilar.mockResolvedValue([])
    templateApi.list.mockResolvedValue([])
    api.list.mockImplementation(async (params: { item_group_id?: number }) => (params.item_group_id ? [material] : [material, shape, old]))
    const items: ProductAttribute[] = [{ ...old, in_group_set: false, value: { text: 'nhập tay' } }]
    api.getOfProduct.mockResolvedValue({ product_id: 9, item_group_id: 5, items })
  })

  it('shows the boxes of the chosen group plus values saved outside that set', async () => {
    show('/p/9')
    expect(await screen.findByLabelText('Chất liệu')).toBeInTheDocument()
    expect(await screen.findByLabelText('Ghi chú cũ')).toHaveValue('nhập tay')
    expect(screen.queryByLabelText('Hình dạng')).toBeNull()
  })

  it('returns to a clean form when the text is typed back to what was saved', async () => {
    show('/p/9')
    const input = await screen.findByLabelText('Ghi chú cũ')
    fireEvent.change(input, { target: { value: 'khác' } })
    expect(getForm()).toEqual({ draft: { 3: { text: 'khác' } }, dirty: true })
    fireEvent.change(input, { target: { value: 'nhập tay' } })
    expect(getForm()).toEqual({ draft: {}, dirty: false })
  })

  it('adds a missing option on the spot and picks it', async () => {
    api.addOption.mockResolvedValue({ id: 12, label: 'HDPE' })
    show('/new')
    fireEvent.click(await screen.findByRole('button', { name: 'Thêm lựa chọn cho Chất liệu' }))
    const input = screen.getByLabelText('Lựa chọn mới của Chất liệu')
    fireEvent.change(input, { target: { value: 'HDPE' } })
    fireEvent.keyDown(input, { key: 'Enter' })
    await waitFor(() => expect(getForm().draft).toEqual({ 1: { optionId: 12 } }))
    expect(api.addOption).toHaveBeenCalledWith(1, 'HDPE')
  })

  it('picks with one click and clears by clicking the same pill again', async () => {
    show('/new')
    const pill = await screen.findByRole('button', { name: 'PET' })
    fireEvent.click(pill)
    expect(getForm().draft).toEqual({ 1: { optionId: 11 } })
    fireEvent.click(pill)
    expect(getForm().draft).toEqual({ 1: { optionId: null } })
  })

  it('falls back to a searchable box when there are too many options for pills', async () => {
    const many = Array.from({ length: 6 }, (_, i) => ({ ...material.options[0]!, id: 20 + i, label: `Loại ${i}` }))
    api.list.mockResolvedValue([{ ...material, options: many }])
    show('/new')
    expect(await screen.findByRole('combobox', { name: 'Chất liệu' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Loại 0' })).toBeNull()

    //  Nút cộng cạnh ô chọn: thêm được ngay, không phải gõ tìm hụt trước (duoc-CR-898).
    api.addOption.mockResolvedValue({ id: 40, label: 'HDPE' })
    fireEvent.click(screen.getByRole('button', { name: 'Thêm lựa chọn cho Chất liệu' }))
    fireEvent.change(screen.getByLabelText('Lựa chọn mới của Chất liệu'), { target: { value: 'HDPE' } })
    fireEvent.click(screen.getByRole('button', { name: 'Thêm' }))
    await waitFor(() => expect(getForm().draft).toEqual({ 1: { optionId: 40 } }))
  })

  it('adds a box outside the group set with one click and removes it again', async () => {
    show('/new')
    fireEvent.click(await screen.findByRole('button', { name: 'Hình dạng' }))
    const box = screen.getByLabelText('Hình dạng')
    await waitFor(() => expect(box).toHaveFocus())
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ ô Hình dạng' }))
    expect(screen.queryByLabelText('Hình dạng')).toBeNull()
    expect(getForm()).toEqual({ draft: {}, dirty: false })
  })

  it('drops a box of the group set to the add row and brings it back without marking the form changed', async () => {
    show('/new')
    await screen.findByRole('button', { name: 'PET' })
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ ô Chất liệu' }))
    expect(screen.queryByRole('button', { name: 'PET' })).toBeNull()
    expect(screen.getByText(/Đã bỏ hết các ô/)).toBeInTheDocument()
    expect(getForm()).toEqual({ draft: {}, dirty: false })
    fireEvent.click(within(screen.getByRole('group', { name: 'Thêm thuộc tính' })).getByRole('button', { name: 'Chất liệu' }))
    expect(screen.getByRole('button', { name: 'PET' })).toBeInTheDocument()
    expect(getForm()).toEqual({ draft: {}, dirty: false })
  })

  it('clears a saved value only on save, says so, and restores it when the box is brought back', async () => {
    show('/p/9')
    await screen.findByLabelText('Ghi chú cũ')
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ ô Ghi chú cũ' }))
    expect(screen.queryByLabelText('Ghi chú cũ')).toBeNull()
    expect(getForm().draft).toEqual({ 3: { text: '' } })
    expect(screen.getByRole('status')).toHaveTextContent('Bấm Lưu sẽ xóa giá trị đang lưu của: Ghi chú cũ.')
    fireEvent.click(within(screen.getByRole('group', { name: 'Thêm thuộc tính' })).getByRole('button', { name: 'Ghi chú cũ' }))
    expect(screen.getByLabelText('Ghi chú cũ')).toHaveValue('nhập tay')
    expect(getForm()).toEqual({ draft: {}, dirty: false })
  })

  it('does not let a required box be dropped', async () => {
    api.list.mockResolvedValue([{ ...material, is_required: true }])
    show('/new')
    await screen.findByRole('button', { name: 'PET' })
    expect(screen.queryByRole('button', { name: 'Bỏ ô Chất liệu' })).toBeNull()
  })

  it('stays short with a thousand attributes: five most used as chips, the rest by typing', async () => {
    const many = Array.from({ length: 1000 }, (_, i) => attribute(100 + i, `Thông số ${i}`))
    api.list.mockImplementation(async (params: { item_group_id?: number }) => (params.item_group_id ? [material] : [material, ...many]))
    api.listUsage.mockResolvedValue([{ attribute_id: 1099, product_count: 7, groups: [], top_options: [] }])
    show('/new')
    const group = await screen.findByRole('group', { name: 'Thêm thuộc tính' })
    await waitFor(() => expect(within(group).getAllByRole('button').map((b) => b.textContent).slice(0, 2)).toEqual(['Thông số 999', 'Thông số 0']))
    expect(within(group).queryByRole('button', { name: 'Thông số 5' })).toBeNull()
    fireEvent.click(screen.getByLabelText('Tìm thuộc tính khác'))
    fireEvent.change(screen.getByPlaceholderText('Gõ tên thuộc tính…'), { target: { value: 'thong so 567' } })
    fireEvent.click(screen.getByRole('button', { name: 'Thông số 567' }))
    expect(await screen.findByLabelText('Thông số 567')).toBeInTheDocument()
  })

  describe('nothing to fill yet', () => {
    const groups = [{ id: 5, name: 'Chai' }, { id: 6, name: 'Nắp' }, { id: 7, name: 'NL' }]
    beforeEach(() => api.listUsage.mockResolvedValue([{ attribute_id: 1, product_count: 3, groups, top_options: ['PET', 'HDPE'] }]))

    it('offers groups as cards and picking one fills the group box and shows its attributes', async () => {
      show('/new', '')
      const cards = await screen.findByRole('group', { name: 'Hàng này thuộc loại nào?' })
      expect(screen.getByRole('button', { name: 'Mẫu có sẵn' })).toHaveTextContent('Chọn mẫu để điền nhanh…')
      fireEvent.click(within(cards).getByRole('button', { name: /^Chai/ }))
      expect(await screen.findByRole('button', { name: 'PET' })).toBeInTheDocument()
      expect(chosen.mock.lastCall?.[0]).toEqual({ role: '', group: 'Chai' })
      expect(screen.queryByRole('group', { name: 'Hàng này thuộc loại nào?' })).toBeNull()
    })

    it('lets a product outside every group fill the usual boxes straight away', async () => {
      show('/new', '')
      fireEvent.click(await screen.findByRole('button', { name: 'Không thuộc loại nào, tự điền' }))
      expect(screen.getByLabelText('Hình dạng')).toBeInTheDocument()
      expect(chosen.mock.lastCall?.[0]).toEqual({ role: '', group: '' })
    })

    it('shows the usual boxes when the chosen group has no set, and they stay put while typing', async () => {
      api.listGroupRefs.mockResolvedValue([{ id: 8, name: 'Can' }])
      api.list.mockImplementation(async (params: { item_group_id?: number }) => (params.item_group_id ? [] : [material, shape, old]))
      show('/new', 'Can')
      const box = await screen.findByLabelText('Hình dạng')
      expect(getForm()).toEqual({ draft: {}, dirty: false })
      fireEvent.change(box, { target: { value: 'Tròn' } })
      expect(getForm().draft).toEqual({ 2: { text: 'Tròn' } })
      //  Cùng một ô, không bị dựng lại hay đổi chỗ: đang gõ không mất con trỏ.
      expect(screen.getByLabelText('Hình dạng')).toBe(box)
      expect(screen.getByRole('button', { name: 'PET' }).compareDocumentPosition(box) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
      expect(screen.getByLabelText('Ghi chú cũ')).toBeInTheDocument()
    })
  })

  it('warns about an identical code only once three attributes are filled', async () => {
    api.list.mockResolvedValue([material, shape, old])
    api.findSimilar.mockResolvedValue([{ id: 77, code: 'CH077', name: 'Chai trùng' }])
    show('/new')
    fireEvent.click(await screen.findByRole('radio', { name: 'PET' }).catch(() => screen.getByRole('button', { name: 'PET' })))
    fireEvent.change(screen.getByLabelText('Hình dạng'), { target: { value: 'Tròn' } })
    await new Promise((resolve) => setTimeout(resolve, 500))
    expect(api.findSimilar).not.toHaveBeenCalled()
    fireEvent.change(screen.getByLabelText('Ghi chú cũ'), { target: { value: 'abc' } })
    expect(await screen.findByRole('link', { name: 'CH077' })).toHaveAttribute('href', '/production/products/77')
    expect(api.findSimilar).toHaveBeenCalledTimes(1)
    expect(api.findSimilar.mock.calls[0]?.[0]).toMatchObject({ item_group: 'Chai', brand_id: null, items: expect.arrayContaining([{ attribute_id: 1, option_id: 11 }]) })
  })

  it('reminds that a changed saved value usually means a new code, not when it is filled first or cleared', async () => {
    show('/p/9')
    const box = await screen.findByLabelText('Ghi chú cũ')
    fireEvent.change(box, { target: { value: 'khác' } })
    expect(screen.getByRole('link', { name: 'Nhân bản thành mã mới' })).toHaveAttribute('href', '/production/products/new?from=9')
    fireEvent.change(box, { target: { value: '' } })
    expect(screen.queryByRole('link', { name: 'Nhân bản thành mã mới' })).toBeNull()
    fireEvent.change(box, { target: { value: 'nhập tay' } })
    expect(screen.queryByRole('link', { name: 'Nhân bản thành mã mới' })).toBeNull()
  })

  it('does not ask for a product that does not exist yet', async () => {
    show('/new', '')
    expect(await screen.findByLabelText('Hình dạng')).toBeInTheDocument()
    expect(api.getOfProduct).not.toHaveBeenCalled()
  })

  it('shows plain values, no inputs, to someone without write', async () => {
    state.denied = ['product.write']
    show('/p/9')
    expect(await screen.findByText('nhập tay')).toBeInTheDocument()
    expect(screen.queryByRole('textbox')).toBeNull()
    expect(screen.queryByRole('combobox')).toBeNull()
  })

  describe('templates', () => {
    const template = { id: 1, name: 'Chai PET tròn', item_role: 1, item_group: 'Chai', can_manage: true, items: [{ attribute_id: 1, option_id: 11 }, { attribute_id: 2, value: 'Tròn' }] }
    const openPicker = async () => fireEvent.click(await screen.findByRole('button', { name: 'Đổi mẫu' }))

    it('fills role, group and every box in one pick, dropping earlier values, and can be undone', async () => {
      templateApi.list.mockResolvedValue([template])
      show('/new', '')
      fireEvent.change(await screen.findByLabelText('Ghi chú cũ'), { target: { value: 'gõ dở' } })
      await openPicker()
      fireEvent.click(await screen.findByRole('button', { name: /^Chai PET tròn/ }))
      expect(getForm().draft).toEqual({ 1: { optionId: 11 }, 2: { text: 'Tròn' } })
      expect(chosen.mock.lastCall?.[0]).toEqual({ role: '1', group: 'Chai' })
      const options = toastSuccess.mock.lastCall?.[1] as { action: { onClick: () => void } }
      act(() => options.action.onClick())
      expect(getForm().draft).toEqual({ 3: { text: 'gõ dở' } })
      expect(chosen.mock.lastCall?.[0]).toEqual({ role: '', group: '' })
    })

    it('folds the template row into a change button once picked, and offers none on a saved product', async () => {
      templateApi.list.mockResolvedValue([template, { ...template, id: 2, name: 'Nắp đỏ', items: [{ attribute_id: 2, value: 'Đỏ' }] }])
      const view = show('/new', '')
      await openPicker()
      fireEvent.click(await screen.findByRole('button', { name: /^Chai PET tròn/ }))
      expect(screen.queryByRole('button', { name: 'Mẫu có sẵn' })).toBeNull()
      expect(screen.getByText('Theo mẫu')).toHaveTextContent('Theo mẫu Chai PET tròn')
      //  Từng bị quên tên mẫu khi bỏ hết các ô mẫu điền (duoc-CR-898).
      for (const button of screen.getAllByRole('button', { name: /^Bỏ ô / })) fireEvent.click(button)
      expect(screen.queryAllByRole('button', { name: /^Bỏ ô / })).toHaveLength(0)
      expect(screen.getByText('Theo mẫu')).toHaveTextContent('Theo mẫu Chai PET tròn')
      fireEvent.click(screen.getByRole('button', { name: 'Đổi mẫu' }))
      fireEvent.click(await screen.findByRole('button', { name: /^Nắp đỏ/ }))
      expect(screen.getByText('Theo mẫu')).toHaveTextContent('Theo mẫu Nắp đỏ')
      expect(getForm().draft).toEqual({ 2: { text: 'Đỏ' } })
      act(() => (toastSuccess.mock.lastCall?.[1] as { action: { onClick: () => void } }).action.onClick())
      expect(screen.getByText('Theo mẫu')).toHaveTextContent('Theo mẫu Chai PET tròn')
      const options = toastSuccess.mock.calls[toastSuccess.mock.calls.length - 2]?.[1] as { action: { onClick: () => void } }
      act(() => options.action.onClick())
      expect(screen.queryByText('Theo mẫu')).toBeNull()
      expect(screen.getByText('Các ô hay dùng')).toBeInTheDocument()
      view.unmount()
      show('/p/9')
      expect(await screen.findByLabelText('Ghi chú cũ')).toBeInTheDocument()
      expect(screen.queryByRole('button', { name: 'Đổi mẫu' })).toBeNull()
    })

    it('skips attributes that are gone and leaves the box empty when its option is gone', async () => {
      templateApi.list.mockResolvedValue([{ ...template, items: [{ attribute_id: 1, option_id: 999 }, { attribute_id: 404, value: 'x' }] }])
      show('/new')
      await openPicker()
      fireEvent.click(await screen.findByRole('button', { name: /^Chai PET tròn/ }))
      expect(getForm().draft).toEqual({ 1: { optionId: null } })
    })

    it('saves only the ticked boxes', async () => {
      templateApi.create.mockResolvedValue({ id: 5 })
      show('/new')
      fireEvent.click(await screen.findByRole('button', { name: 'PET' }))
      fireEvent.click(await screen.findByRole('button', { name: 'Hình dạng' }))
      fireEvent.change(await screen.findByLabelText('Hình dạng'), { target: { value: 'Tròn' } })
      fireEvent.click(screen.getByRole('button', { name: 'Lưu thành mẫu' }))
      expect(screen.getByRole('button', { name: 'Lưu mẫu' })).toBeDisabled()
      fireEvent.change(screen.getByLabelText('Tên mẫu'), { target: { value: ' Chai PET ' } })
      fireEvent.click(screen.getByRole('checkbox', { name: /Hình dạng/ }))
      const saveButton = screen.getByRole('button', { name: 'Lưu mẫu' })
      fireEvent.click(saveButton)
      fireEvent.click(saveButton)
      await waitFor(() => expect(screen.queryByLabelText('Tên mẫu')).toBeNull())
      expect(templateApi.create).toHaveBeenCalledTimes(1)
      expect(templateApi.create).toHaveBeenCalledWith({ name: 'Chai PET', item_role: 0, item_group: 'Chai', items: [{ attribute_id: 1, option_id: 11 }] })
    })

    it('replaces my own template of the same name but not somebody else\'s', async () => {
      templateApi.list.mockResolvedValue([template, { ...template, id: 2, name: 'Của người khác', can_manage: false }])
      templateApi.replace.mockResolvedValue({ id: 1 })
      show('/p/9')
      expect(screen.queryByRole('button', { name: 'Mẫu có sẵn' })).toBeNull()
      fireEvent.click(await screen.findByRole('button', { name: 'Lưu thành mẫu' }))
      const name = screen.getByLabelText('Tên mẫu')
      fireEvent.change(name, { target: { value: 'cua nguoi khac' } })
      expect(await screen.findByText('Tên này là mẫu của người khác, hãy đặt tên khác.')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: 'Lưu mẫu' })).toBeDisabled()
      fireEvent.change(name, { target: { value: 'chai pet TRÒN' } })
      fireEvent.click(screen.getByRole('button', { name: 'Thay mẫu cũ' }))
      await waitFor(() => expect(templateApi.replace).toHaveBeenCalledWith(1, expect.objectContaining({ items: [{ attribute_id: 3, value: 'nhập tay' }] })))
    })
  })

  it('offers templates on an existing code with nothing saved, keeping its own group', async () => {
    api.getOfProduct.mockResolvedValue({ product_id: 9, item_group_id: 5, items: [] })
    templateApi.list.mockResolvedValue([{ id: 1, name: 'Nắp PET', item_role: 1, item_group: 'Nắp', can_manage: true, items: [{ attribute_id: 1, option_id: 11 }] }])
    show('/p/9')
    //  Đã có dãy ô của phân loại thì chỉ còn nút đổi, không hỏi chọn mẫu nữa.
    const change = await screen.findByRole('button', { name: 'Đổi mẫu' })
    expect(screen.getByText('Theo phân loại')).toHaveTextContent('Theo phân loại Chai')
    expect(screen.queryByLabelText('Mẫu có sẵn')).toBeNull()
    fireEvent.click(change)
    fireEvent.click(await screen.findByRole('button', { name: /Nắp PET/ }))
    await waitFor(() => expect(getForm().draft).toEqual({ 1: { optionId: 11 } }))
    expect(chosen.mock.lastCall?.[0]).toEqual({ role: '1', group: 'Chai' })
  })

  it('hides templates once the existing code has saved values', async () => {
    show('/p/9')
    expect(await screen.findByLabelText('Ghi chú cũ')).toBeInTheDocument()
    expect(screen.queryByLabelText('Mẫu có sẵn')).toBeNull()
    expect(screen.queryByRole('button', { name: 'Đổi mẫu' })).toBeNull()
  })
})
