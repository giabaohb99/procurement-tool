import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import { SUPPLIER_ITEM_MAP_STATUS_CODE } from '@/shared/constants/statuses'
import type { SupplierItemMap } from '../types/supplier-item-map'
import { SupplierItemMapStatusCard } from './supplier-item-map-status-card'

const baseRow: SupplierItemMap = {
  id: 1,
  supplier_code: 'Hà Long',
  supplier_item_code: 'CHIDA00119',
  supplier_item_name: 'Chai 450ml',
  product_code: 'CPT0114',
  qty_per_unit: 1,
  item_kind: 0,
  status: SUPPLIER_ITEM_MAP_STATUS_CODE.DRAFT,
  confirmed_by: 0,
  note: '',
  created_by: 7,
  updated_by: 7,
  product_exists: true,
}

function renderAs(userId: number, row: SupplierItemMap = baseRow, approve = true) {
  useAuthStore.setState({
    user: { id: userId, permissions: { supplier_item_map: { read: true, approve } } } as unknown as AuthUser,
  })
  render(
    <QueryClientProvider client={new QueryClient()}>
      <SupplierItemMapStatusCard row={row} />
    </QueryClientProvider>,
  )
}

afterEach(() => useAuthStore.setState({ user: null }))

describe('SupplierItemMapStatusCard', () => {
  it('người nhập dòng không thấy nút Chốt mà thấy lời nhắc cần người khác chốt', () => {
    renderAs(7)
    expect(screen.queryByRole('button', { name: /Chốt cặp mã/ })).toBeNull()
    expect(screen.getByText(/cần người khác chốt/)).toBeTruthy()
  })

  it('người chốt khác người nhập thì thấy nút Chốt', () => {
    renderAs(9)
    expect(screen.getByRole('button', { name: /Chốt cặp mã/ })).toBeTruthy()
  })

  it('dòng đã chốt thì người nhập vẫn thấy nút Bỏ chốt nếu có quyền chốt', () => {
    renderAs(7, { ...baseRow, status: SUPPLIER_ITEM_MAP_STATUS_CODE.CONFIRMED, confirmed_by: 9 })
    expect(screen.getByRole('button', { name: /Bỏ chốt/ })).toBeTruthy()
  })

  it('không có quyền chốt thì không thấy nút lẫn lời nhắc', () => {
    renderAs(9, baseRow, false)
    expect(screen.queryByRole('button')).toBeNull()
    expect(screen.queryByText(/cần người khác chốt/)).toBeNull()
  })
})
