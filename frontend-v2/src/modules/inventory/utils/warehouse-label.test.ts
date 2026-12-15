import { describe, expect, it } from 'vitest'

import { docWarehouseText, receivingWarehouseLabel, siteSubLabel, sortWarehousesBySite, warehouseOptionLabel } from './warehouse-label'

describe('siteSubLabel', () => {
  it('joins the physical site and the sub', () => {
    expect(siteSubLabel('Agama', 'Hàng DEGO')).toBe('Agama › Hàng DEGO')
  })

  it('keeps only the sub when the site is missing, blank or the same name', () => {
    expect(siteSubLabel(undefined, 'Hàng DEGO')).toBe('Hàng DEGO')
    expect(siteSubLabel('  ', 'Hàng DEGO')).toBe('Hàng DEGO')
    expect(siteSubLabel('Kho cảng', 'Kho cảng')).toBe('Kho cảng')
  })
})

describe('warehouseOptionLabel', () => {
  it('prefixes subs with their site, leaves sites as they are', () => {
    expect(warehouseOptionLabel({ name: 'Hàng DEGO', level: 2, parent_name: 'Agama' })).toBe('Agama › Hàng DEGO')
    expect(warehouseOptionLabel({ name: 'Agama', level: 1, parent_name: 'Kho tổng' })).toBe('Agama')
    expect(warehouseOptionLabel({ name: 'Kho cũ', parent_name: 'Kho tổng' })).toBe('Kho cũ')
  })
})

describe('docWarehouseText', () => {
  it('does not repeat the site for a transfer inside one site', () => {
    expect(
      docWarehouseText({
        warehouse_name: 'Bao bì',
        warehouse_site_name: 'Dego Cần Thơ',
        to_warehouse_name: 'Thành phẩm',
        to_warehouse_site_name: 'Dego Cần Thơ',
      }),
    ).toEqual({ from: 'Dego Cần Thơ › Bao bì', to: 'Thành phẩm' })
  })

  it('names both sites for a transfer between sites', () => {
    expect(
      docWarehouseText({
        warehouse_name: 'Hàng DEGO',
        warehouse_site_name: 'Agama',
        to_warehouse_name: 'Hàng DEGO',
        to_warehouse_site_name: 'Agrifuture',
      }),
    ).toEqual({ from: 'Agama › Hàng DEGO', to: 'Agrifuture › Hàng DEGO' })
  })

  it('falls back to the sub names when the server sends no site names', () => {
    expect(docWarehouseText({ warehouse_name: 'Hàng DEGO', to_warehouse_name: 'Lỗi' })).toEqual({
      from: 'Hàng DEGO',
      to: 'Lỗi',
    })
    expect(docWarehouseText({ warehouse_name: 'Hàng DEGO', warehouse_site_name: 'Agama' })).toEqual({
      from: 'Agama › Hàng DEGO',
      to: '',
    })
  })
})

describe('receivingWarehouseLabel (N4)', () => {
  it('names the site before the sub when the server sends it', () => {
    expect(receivingWarehouseLabel({ name: 'Chờ kiểm', parent_name: 'Kho Lab Dego' })).toBe('Kho Lab Dego › Chờ kiểm')
  })

  //  Máy chủ trả parent_name "" cho kho không cha (kho cũ chưa xếp cấp): chỉ ghi tên, không còn lùi về tên (mã).
  it('shows only the name for a warehouse without a parent, and marks defect warehouses', () => {
    expect(receivingWarehouseLabel({ name: 'Hàng DEGO', parent_name: '' })).toBe('Hàng DEGO')
    expect(receivingWarehouseLabel({ name: 'Hàng DEGO' })).toBe('Hàng DEGO')
    expect(receivingWarehouseLabel({ name: 'Lỗi', parent_name: '  ', is_defect: true })).toBe('Lỗi · Kho lỗi')
    expect(receivingWarehouseLabel({ name: 'Lỗi', parent_name: 'Agama', is_defect: true })).toBe('Agama › Lỗi · Kho lỗi')
  })

  it('does not repeat the site when the sub carries the same name', () => {
    expect(receivingWarehouseLabel({ name: 'Agama', parent_name: 'Agama' })).toBe('Agama')
  })
})

describe('sortWarehousesBySite (A1, 15/12)', () => {
  const w = (id: number, name: string, level: number, parentName?: string, subKind?: number) => ({
    id,
    name,
    level,
    parent_name: parentName,
    sub_kind: subKind,
  })

  //  Danh mục trả theo id giảm dần: Giữ hộ, Hủy của ADU đứng đầu ô chọn.
  it('groups by site name, the site first, then Dùng được, Chờ kiểm, Lỗi, Giữ hộ, Hủy', () => {
    const list = [
      w(320, 'Giữ hộ', 2, 'ADU', 4),
      w(319, 'Hủy', 2, 'ADU', 5),
      w(318, 'Lỗi', 2, 'ADU', 3),
      w(275, 'Chờ kiểm', 2, 'Agama', 2),
      w(257, 'ADU', 1),
      w(20, 'Hàng DEGO', 2, 'ADU', 1),
      w(1, 'Hàng DEGO', 2, 'Agama', 1),
    ]
    expect(sortWarehousesBySite(list).map((x) => x.id)).toEqual([257, 20, 318, 320, 319, 1, 275])
  })

  it('keeps an old warehouse without a parent under its own name and leaves the input untouched', () => {
    const list = [w(7, 'Zeta', 2, undefined, 1), w(8, 'Alpha', 2, '', 1)]
    expect(sortWarehousesBySite(list).map((x) => x.id)).toEqual([8, 7])
    expect(list.map((x) => x.id)).toEqual([7, 8])
  })

  it('puts an unknown sub kind after Hủy', () => {
    const list = [w(2, 'Lạ', 2, 'ADU', 99), w(3, 'Hủy', 2, 'ADU', 5)]
    expect(sortWarehousesBySite(list).map((x) => x.id)).toEqual([3, 2])
  })
})
