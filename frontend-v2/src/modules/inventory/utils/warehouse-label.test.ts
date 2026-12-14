import { describe, expect, it } from 'vitest'

import { docWarehouseText, siteSubLabel, warehouseOptionLabel } from './warehouse-label'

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
