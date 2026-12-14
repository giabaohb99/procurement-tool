import { describe, expect, it } from 'vitest'

import { isLegacySubRow, keeperPlace } from './site-keepers'

describe('site keeper rows', () => {
  it('a row on the site itself covers every sub-warehouse', () => {
    expect(isLegacySubRow({ warehouse_id: 10 }, 10)).toBe(false)
    expect(keeperPlace({ warehouse_id: 10, warehouse_name: 'Dego Cần Thơ' }, 10)).toBe('Cả kho (mọi kho con)')
  })

  it('an old row still on a sub-warehouse names that sub-warehouse', () => {
    expect(isLegacySubRow({ warehouse_id: 12 }, 10)).toBe(true)
    expect(keeperPlace({ warehouse_id: 12, warehouse_name: 'Chờ kiểm' }, 10)).toBe('Kho con Chờ kiểm (dòng gán cũ)')
  })

  it('falls back to the id when the server sends no name', () => {
    expect(keeperPlace({ warehouse_id: 12 }, 10)).toBe('Kho con #12 (dòng gán cũ)')
  })
})
