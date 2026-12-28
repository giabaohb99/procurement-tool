import { describe, expect, it } from 'vitest'

import { productionChainBlock } from './production-chain-block'

describe('productionChainBlock: phiếu kho thuộc chuỗi Đơn hàng sản xuất', () => {
  const chain = 'Phiếu do Đơn hàng sản xuất DHSX00031 sinh ra, muốn sửa thì sửa ở đơn'

  it('đọc thẳng edit_block của máy chủ', () => {
    expect(productionChainBlock({ edit_block: chain })).toBe(chain)
  })

  it('phiếu thường (chuỗi rỗng), máy chủ cũ (vắng) hay chưa tải: không khóa', () => {
    expect(productionChainBlock({ edit_block: '' })).toBeNull()
    expect(productionChainBlock({})).toBeNull()
    expect(productionChainBlock(null)).toBeNull()
  })
})
