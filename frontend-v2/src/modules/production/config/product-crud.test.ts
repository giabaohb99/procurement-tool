import { describe, expect, it } from 'vitest'

import { PRODUCT_BIZ_STATUS } from '@/shared/constants/statuses'
import { PRODUCT_CRUD_CONFIG } from './product-crud'
import { PRODUCT_P4_P6_TABS } from './product-detail-tabs'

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

  it('tab Định mức nạp trước khi rê, các tab khác không tự nạp (chi tiết bản ghi dấu xem công thức)', () => {
    const withPrefetch = PRODUCT_P4_P6_TABS.filter((t) => t.prefetch).map((t) => t.key)
    expect(withPrefetch).toEqual(['bom'])
  })
})
