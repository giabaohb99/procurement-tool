import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ITEM_KIND_CODE } from '@/shared/constants/statuses'
import type { Product } from '../types/product'
import { ProductPurchaseBlock } from './product-purchase-block'

const can = vi.fn()
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can }) }))
vi.mock('./product-outsource-history', () => ({
  ProductOutsourceHistory: ({ productId }: { productId: number }) => <div>gia-cong-{productId}</div>,
}))
vi.mock('./purchase-history-table', () => ({
  PurchaseHistoryTable: ({ productCode }: { productCode: string }) => <div>mua-{productCode}</div>,
}))

const product = (kind: number) => ({ id: 7, code: 'HH3930', item_kind: kind }) as unknown as Product

describe('ProductPurchaseBlock', () => {
  beforeEach(() => can.mockReset())

  it('thành phẩm + có quyền lệnh gia công: hiện Nhận hàng gia công trước sổ mua hàng', () => {
    can.mockReturnValue(true)
    render(<ProductPurchaseBlock product={product(ITEM_KIND_CODE.FINISHED_GOOD)} />)
    expect(screen.getByText('Nhận hàng gia công')).toBeInTheDocument()
    expect(screen.getByText('gia-cong-7')).toBeInTheDocument()
    expect(screen.getByText('mua-HH3930')).toBeInTheDocument()
    expect(can).toHaveBeenCalledWith('outsource_order', 'read')
  })

  it('thiếu quyền lệnh gia công: chỉ còn sổ mua hàng, không gọi phần gia công', () => {
    can.mockReturnValue(false)
    render(<ProductPurchaseBlock product={product(ITEM_KIND_CODE.FINISHED_GOOD)} />)
    expect(screen.queryByText('Nhận hàng gia công')).toBeNull()
    expect(screen.queryByText('gia-cong-7')).toBeNull()
    expect(screen.getByText('mua-HH3930')).toBeInTheDocument()
  })

  it('vật tư bao bì: chỉ sổ mua hàng dù có quyền', () => {
    can.mockReturnValue(true)
    render(<ProductPurchaseBlock product={product(ITEM_KIND_CODE.PACKAGING)} />)
    expect(screen.queryByText('Nhận hàng gia công')).toBeNull()
    expect(screen.getByText('mua-HH3930')).toBeInTheDocument()
  })
})
