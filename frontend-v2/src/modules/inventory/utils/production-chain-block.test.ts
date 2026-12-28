import { describe, expect, it } from 'vitest'

import { productionChainBlock } from './production-chain-block'

describe('productionChainBlock: phiếu kho thuộc chuỗi Đơn hàng sản xuất', () => {
  const chain = 'Phiếu do Đơn hàng sản xuất DHSX00031 sinh ra, muốn sửa thì sửa ở đơn'

  it('nhận câu chuỗi Sản xuất trong cancel_block', () => {
    expect(productionChainBlock({ cancel_block: chain })).toBe(chain)
  })

  it('câu luật 4 mắt hay không có câu: không khóa', () => {
    expect(productionChainBlock({ cancel_block: 'Người lập không tự hủy phiếu này' })).toBeNull()
    expect(productionChainBlock({ cancel_block: null })).toBeNull()
    expect(productionChainBlock(null)).toBeNull()
  })

  it('máy chủ có cờ edit_block thì dùng thẳng', () => {
    expect(productionChainBlock({ edit_block: 'Khóa theo đơn', cancel_block: null })).toBe('Khóa theo đơn')
  })
})
