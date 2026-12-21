import { describe, expect, it } from 'vitest'

import { isLegacySubRow, formatKeeperPlace } from './site-keepers'

describe('site keeper rows', () => {
  it('a row on the site itself covers every sub-warehouse', () => {
    expect(isLegacySubRow({ warehouse_id: 10 }, 10)).toBe(false)
    expect(formatKeeperPlace({ warehouse_id: 10, warehouse_name: 'Dego Cần Thơ' }, 10)).toBe('Cả kho (mọi ngăn)')
  })

  it('an old row still on a sub-warehouse names that sub-warehouse', () => {
    expect(isLegacySubRow({ warehouse_id: 12 }, 10)).toBe(true)
    expect(formatKeeperPlace({ warehouse_id: 12, warehouse_name: 'Chờ kiểm' }, 10)).toBe('Ngăn Chờ kiểm (dòng gán cũ)')
  })

  it('falls back to the id when the server sends no name', () => {
    expect(formatKeeperPlace({ warehouse_id: 12 }, 10)).toBe('Ngăn đã xóa (mã 12) (dòng gán cũ)')
  })
})
