import { cleanup, render as reactRender, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { toApiPayload } from '@/shared/crud/field-values'
import { ITEM_ROLE, PRODUCT_BIZ_STATUS } from '@/shared/constants/statuses'
import { PRODUCT_CRUD_CONFIG } from './product-crud'
import { PRODUCT_TABS } from './product-detail-tabs'
import type { Product } from '../types/product'
import { ALL_ITEM_ROLES } from '../utils/item-roles'

/**
 * duoc-CR-823: ba ô lọc nhanh của danh sách sản phẩm phải gửi THẬT tham số backend đã mở
 * (`biz_status`, `brand_id`, `item_group_id`), không còn lọc nhóm bằng chữ (LIKE khớp nhầm "Nhóm 3" với "Nhóm 30").
 */
describe('PRODUCT_CRUD_CONFIG lọc nhanh', () => {
  const byKey = (key: string) => PRODUCT_CRUD_CONFIG.quickFilters?.find((q) => q.key === key)

  it('ô Trạng thái lọc theo biz_status với đủ mã 1, 2, 3 (không còn is_active nhị phân)', () => {
    const filter = byKey('biz_status')
    expect(filter?.label).toBe('Trạng thái')
    expect(filter?.options?.map((o) => o.value)).toEqual(PRODUCT_BIZ_STATUS.map((s) => s.value))
    expect(filter?.options?.map((o) => o.value)).toEqual(['1', '2', '3'])
    expect(byKey('is_active')).toBeUndefined()
  })

  it('ô Thương hiệu nạp từ /api/product-brands và lọc theo brand_id', () => {
    expect(byKey('brand_id')).toMatchObject({ type: 'select', sourceUrl: '/api/product-brands' })
  })

  it('ô Phân loại lọc theo item_group_id (id, không phải tên) và ẩn khi thiếu quyền đọc danh mục', () => {
    expect(byKey('item_group_id')).toMatchObject({
      type: 'select',
      sourceUrl: '/api/item-groups',
      permission: { entity: 'item_group', action: 'read' },
    })
  })

  it('bộ lọc nâng cao có thêm trạng thái thiết kế và pháp lý', () => {
    const names = PRODUCT_CRUD_CONFIG.filterConfig?.fields.map((f) => f.name) ?? []
    expect(names).toEqual(expect.arrayContaining(['design_status', 'legal_status', 'is_active']))
  })

  it('danh sách coi là tươi 60 giây', () => {
    expect(PRODUCT_CRUD_CONFIG.listStaleTime).toBe(60_000)
  })

  it('keeps the big parts as tabs and folds the small ones into Info', () => {
    const tabs = PRODUCT_CRUD_CONFIG.tabs ?? []
    const sectionsOf = (host: string) => tabs.filter((t) => t.sectionOf === host).map((t) => t.key)
    expect(tabs.filter((t) => !t.sectionOf).map((t) => t.key)).toEqual(['bom', 'where-used', 'stock', 'purchase-history', 'change-history'])
    expect(sectionsOf('info')).toEqual(['supplier-codes', 'legal', 'files'])
  })

  it('preloads nothing on hover, because reading where-used is logged as a formula view', () => {
    expect(PRODUCT_TABS.some((t) => t.prefetch)).toBe(false)
  })
})

/** duoc-CR-824: danh sách mã thấy đủ sáu loại (kể cả 5.390 thành phẩm) mà bộ lọc nâng cao *hoặc* không bung ra cả bảng. */
describe('PRODUCT_CRUD_CONFIG đủ loại mã', () => {
  it('tham số cố định là khóa TRẦN item_role (không chứa __) và liệt kê đủ sáu loại', () => {
    const fixed = PRODUCT_CRUD_CONFIG.fixedListParams ?? {}
    expect(Object.keys(fixed)).toEqual(['item_role', 'include'])
    expect(Object.keys(fixed).some((k) => k.includes('__'))).toBe(false)
    expect(fixed.item_role).toBe(ALL_ITEM_ROLES)
    expect(ALL_ITEM_ROLES.split(',')).toEqual(ITEM_ROLE.map((r) => r.value))
  })

  it('ô lọc nhanh Loại mã dùng cùng khóa, cột Loại mã xếp được, tiêu đề đổi thành Mã hàng / Tên hàng', () => {
    const quick = PRODUCT_CRUD_CONFIG.quickFilters?.find((q) => q.key === 'item_role')
    expect(quick?.options?.map((o) => o.value)).toEqual(['0', '1', '2', '3', '4', '5'])
    const col = PRODUCT_CRUD_CONFIG.columns.find((c) => c.key === 'item_role')
    expect(col).toMatchObject({ header: 'Loại mã', sortable: true })
    expect(PRODUCT_CRUD_CONFIG.columns.find((c) => c.key === 'code')?.header).toBe('Mã hàng')
    expect(PRODUCT_CRUD_CONFIG.columns.find((c) => c.key === 'name')?.header).toBe('Tên hàng')
  })

  it('ô chữ Tên pháp lý ẩn khi mã đã gắn tên', () => {
    const field = PRODUCT_CRUD_CONFIG.formFields instanceof Array
      ? PRODUCT_CRUD_CONFIG.formFields.find((f) => f.name === 'legal_name')
      : undefined
    expect(field?.showWhen?.({ legal_name_id: 5 })).toBe(false)
    expect(field?.showWhen?.({ legal_name_id: null })).toBe(true)
  })
})

/** duoc-CR-824 (đợt 3b): hai cột Có định mức, Pháp lý và lọc nhanh Định mức. */
describe('PRODUCT_CRUD_CONFIG cột định mức, pháp lý', () => {
  const col = (key: string) => PRODUCT_CRUD_CONFIG.columns.find((c) => c.key === key)
  const render = (key: string, p: Partial<Product>) =>
    reactRender(<>{col(key)?.cell({ id: 1, code: 'A', name: 'B', is_active: true, ...p })}</>)

  it('gửi include=bom,legal cho máy chủ', () => {
    expect(PRODUCT_CRUD_CONFIG.fixedListParams?.include).toBe('bom,legal')
  })

  it('hai cột có mặt và KHÔNG bật xếp (máy chủ không nhận khóa xếp theo giá trị tính)', () => {
    expect(col('has_active_bom')?.header).toBe('Định mức')
    expect(col('legal_display')?.header).toBe('Pháp lý')
    expect(col('has_active_bom')?.sortable).toBeFalsy()
    expect(col('legal_display')?.sortable).toBeFalsy()
  })

  it('Có định mức: dấu tích khi có bản hiệu lực, gạch khi chưa có hoặc máy chủ không trả', () => {
    render('has_active_bom', { has_active_bom: true })
    expect(screen.getByLabelText('Có định mức')).toBeInTheDocument()
    cleanup()
    render('has_active_bom', { has_active_bom: false })
    expect(screen.queryByLabelText('Có định mức')).toBeNull()
    expect(screen.getByText('—')).toBeInTheDocument()
  })

  it('Pháp lý: hiện nhãn máy chủ trả; trống (gạch) khi null do thiếu quyền, không lỗi', () => {
    render('legal_display', { legal_display: 4, legal_display_label: 'Sắp hết hạn' })
    expect(screen.getByText('Sắp hết hạn')).toBeInTheDocument()
    cleanup()
    render('legal_display', { legal_display: null, legal_display_label: null })
    expect(screen.getByText('—')).toBeInTheDocument()
  })

  it('lọc nhanh Định mức gửi has_active_bom=true|false', () => {
    const filter = PRODUCT_CRUD_CONFIG.quickFilters?.find((q) => q.key === 'has_active_bom')
    expect(filter?.options?.map((o) => o.value)).toEqual(['true', 'false'])
    expect(filter?.type).toBe('select')
  })

  it('ẩn khối Hoạt động ở trang chi tiết, có nút xuất ở thanh công cụ rộng lẫn gọn', () => {
    expect(PRODUCT_CRUD_CONFIG.hideActivity).toBe(true)
    expect(PRODUCT_CRUD_CONFIG.renderToolbarExtra).toBeTypeOf('function')
    expect(PRODUCT_CRUD_CONFIG.renderMobileToolbarExtra).toBeTypeOf('function')
  })

  it('có tab Tệp đính kèm không nạp trước', () => {
    const tab = PRODUCT_TABS.find((t) => t.key === 'files')
    expect(tab?.label).toBe('Tệp đính kèm')
    expect(tab?.prefetch).toBeUndefined()
  })
})

it('đặt ảnh ở đầu thẻ Thông tin và bỏ thẻ ảnh riêng', () => {
  expect(PRODUCT_CRUD_CONFIG.tabs?.some((tab) => tab.key === 'images')).toBe(false)
  expect(PRODUCT_CRUD_CONFIG.renderFormHeader?.({ id: 17 } as Product)).toMatchObject({
    props: { productId: 17 },
  })
})

/** bao-CR-810 (biên bản 21/12/2026): ô Loại mã, hai ô Dùng cho thành phẩm, nhãn đầu trang, tên danh mục thống nhất. */
describe('PRODUCT_CRUD_CONFIG tạo mã và loại mã', () => {
  const fields = PRODUCT_CRUD_CONFIG.formFields instanceof Array ? PRODUCT_CRUD_CONFIG.formFields : []
  const field = (name: string) => fields.find((f) => f.name === name)

  it('puts a required code type field first, with all six generated types on the detail page', () => {
    expect(fields[0]?.name).toBe('item_role')
    expect(field('item_role')).toMatchObject({ type: 'select', required: true })
    expect(field('item_role')?.options?.map((o) => o.value)).toEqual(ITEM_ROLE.map((r) => r.value))
    expect(field('item_role')?.options?.[0]?.label).toBe('Chưa phân loại')
  })

  it('renames the two HH fields to Used for finished goods and hides them for finished goods only', () => {
    expect(field('hh_code')?.label).toBe('Dùng cho thành phẩm (mã)')
    expect(field('hh_name')?.label).toBe('Dùng cho thành phẩm (tên)')
    for (const name of ['hh_code', 'hh_name']) {
      expect(field(name)?.showWhen?.({ item_role: '4' })).toBe(false)
      expect(field(name)?.showWhen?.({ item_role: 4 })).toBe(false)
      expect(field(name)?.showWhen?.({ item_role: '1' })).toBe(true)
      expect(field(name)?.showWhen?.({ item_role: '' })).toBe(true)
      expect(field(name)?.showWhen?.({})).toBe(true)
    }
  })

  it('locks the code on edit and draws code and item group as custom fields in one column', () => {
    expect(field('code')).toMatchObject({ type: 'custom', readonlyOnEdit: true, fitColumn: true, defaultValue: '' })
    expect(field('item_group')).toMatchObject({ type: 'custom', fitColumn: true, label: 'Phân loại hàng' })
  })

  it('sends the code type as a number and leaves an empty one alone', () => {
    const build = PRODUCT_CRUD_CONFIG.buildPayload
    expect(build?.({ item_role: '2', code: 'A' })).toEqual({ item_role: 2, code: 'A' })
    expect(build?.({ item_role: 0 })).toEqual({ item_role: 0 })
    expect(build?.({ item_role: '' })).toEqual({ item_role: '' })
  })

  it('header chips say Used for and show the code type, never Finished goods: X', () => {
    const chips = PRODUCT_CRUD_CONFIG.chips?.({
      id: 1, code: 'NHAN01', name: 'Nhãn', is_active: true, hh_code: 'TP01', item_role_label: 'Vật tư bao bì', item_group: 'Nhãn Decal',
    } as Product) ?? []
    const texts = chips.map((c) => c.text)
    expect(texts).toContain('Dùng cho: TP01')
    expect(texts).toContain('Loại mã: Vật tư bao bì')
    expect(texts).toContain('Phân loại hàng: Nhãn Decal')
    expect(texts.some((t) => t.startsWith('Thành phẩm:'))).toBe(false)
  })

  //  duoc-CR-854: chip hạn dùng chỉ khi có số ngày dương; 0 và null đều nghĩa là không tự tính hạn nên không hiện.
  it('header shows shelf life in days only when it is set and above zero', () => {
    const textsOf = (shelf: number | null) =>
      (PRODUCT_CRUD_CONFIG.chips?.({ id: 1, code: 'NL01', name: 'Nguyên liệu', is_active: true, shelf_life_days: shelf } as Product) ?? []).map((c) => c.text)
    expect(textsOf(1095)).toContain('Hạn dùng: 1.095 ngày')
    expect(textsOf(0).some((t) => t.startsWith('Hạn dùng'))).toBe(false)
    expect(textsOf(null).some((t) => t.startsWith('Hạn dùng'))).toBe(false)
  })

  //  duoc-CR-881: mã Tạm ngưng vẫn is_active = true nên từng bị ghi nhầm Đang dùng; công tắc cũ không chọn được trạng thái này.
  it('has no on/off switch in the form and shows a suspended code as Tạm ngưng in the list', () => {
    expect(fields.some((f) => f.name === 'is_active')).toBe(false)
    const status = PRODUCT_CRUD_CONFIG.columns.find((c) => c.header === 'Trạng thái')
    reactRender(<>{status?.cell({ id: 1, code: 'A', name: 'B', is_active: true, biz_status: 2 } as Product)}</>)
    expect(screen.getByText('Tạm ngưng')).toBeInTheDocument()
    expect(status?.key).toBe('biz_status')
  })

  it('has a stock tracking switch, on by default and hidden for fees and services', () => {
    const stock = field('is_stock_item')
    expect(stock).toMatchObject({ type: 'switch', label: 'Có quản tồn kho', defaultValue: true })
    expect(stock?.showWhen?.({ item_role: '5' })).toBe(false)
    expect(stock?.showWhen?.({ item_role: 5 })).toBe(false)
    expect(stock?.showWhen?.({ item_role: '4' })).toBe(true)
    expect(stock?.showWhen?.({})).toBe(true)
    expect(PRODUCT_CRUD_CONFIG.buildPayload?.({ item_role: '1', is_stock_item: false })).toEqual({ item_role: 1, is_stock_item: false })
  })

  it('header has a stock chip slot so the product page links to Kho', () => {
    expect(PRODUCT_CRUD_CONFIG.chipsSuffix).toBeTypeOf('function')
  })

  //  Cụm D lô: máy chủ nhận shelf_life_days 0..36500 hoặc null (xóa). Ô trống phải gửi null, không gửi 0 hay chuỗi rỗng (422).
  it('sends shelf life days as a number, and null when the box is empty, so it can be cleared', () => {
    expect(field('shelf_life_days')).toMatchObject({
      label: 'Số ngày hạn dùng',
      type: 'number',
      nullWhenEmpty: true,
      defaultValue: '',
    })
    const shelf = fields.filter((f) => f.name === 'shelf_life_days')
    expect(toApiPayload(shelf, { shelf_life_days: '730' })).toEqual({ shelf_life_days: 730 })
    expect(toApiPayload(shelf, { shelf_life_days: '0' })).toEqual({ shelf_life_days: 0 })
    expect(toApiPayload(shelf, { shelf_life_days: '' })).toEqual({ shelf_life_days: null })
    expect(toApiPayload(shelf, { shelf_life_days: null })).toEqual({ shelf_life_days: null })
    expect(field('shelf_life_days')?.hint).toContain('ngày sản xuất')
  })

  it('uses the same catalog name on the quick filter and the column', () => {
    expect(PRODUCT_CRUD_CONFIG.quickFilters?.find((q) => q.key === 'item_group_id')?.label).toBe('Phân loại hàng')
    expect(PRODUCT_CRUD_CONFIG.columns.find((c) => c.key === 'item_group')?.header).toBe('Phân loại hàng')
  })
})

