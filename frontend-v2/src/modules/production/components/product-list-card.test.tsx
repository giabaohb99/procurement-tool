import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import type { ReactNode } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Product } from '../types/product'
import { ProductListCard } from './product-list-card'

const apiGet = vi.hoisted(() => vi.fn())
vi.mock('@/core/api', () => ({ apiGet }))

const base: Product = { id: 1, code: 'THUUI-1', name: 'Nhãn chai 500ml', is_active: true }

function renderCard(product: Product) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const wrap = (node: ReactNode) => <QueryClientProvider client={client}>{node}</QueryClientProvider>
  return render(wrap(<ProductListCard product={product} />))
}

describe('ProductListCard', () => {
  beforeEach(() => {
    apiGet.mockReset()
    apiGet.mockResolvedValue({ items: [{ id: 7, name: 'Dego Care' }] })
  })

  it('shows code, name, role, status and every filled fact', async () => {
    renderCard({
      ...base,
      item_role: 1,
      item_role_label: 'Vật tư bao bì',
      biz_status: 1,
      biz_status_label: 'Đang dùng',
      item_group: 'Nhãn',
      brand_id: 7,
      unit: 'Cái',
      hh_code: 'TP-01',
      hh_name: 'Dầu gội 500ml',
      invoice_name: 'Nhãn chai hóa đơn',
      specs: 'Giấy decal 80 micron',
      legal_status: 2,
      legal_status_label: 'Đủ',
      design_status: 3,
      design_status_label: 'Đã duyệt',
      shelf_life_days: 365,
      track_lot: true,
      updated_at: '2026-12-10T08:00:00',
    })
    expect(screen.getByText('THUUI-1')).toBeInTheDocument()
    expect(screen.getByText('Vật tư bao bì')).toBeInTheDocument()
    expect(screen.getByText('Đang dùng')).toBeInTheDocument()
    expect(screen.getByText('Nhãn')).toBeInTheDocument()
    expect(await screen.findByText('Dego Care')).toBeInTheDocument()
    expect(screen.getByText('Cái')).toBeInTheDocument()
    expect(screen.getByText('TP-01 · Dầu gội 500ml')).toBeInTheDocument()
    expect(screen.getByText('Nhãn chai hóa đơn')).toBeInTheDocument()
    expect(screen.getByText('Giấy decal 80 micron')).toBeInTheDocument()
    // Nhãn pháp lý là nhãn tay của người phụ trách — thẻ phải nói rõ điều đó.
    expect(screen.getByText(/Pháp lý \(tay\): Đủ/)).toBeInTheDocument()
    expect(screen.getByText(/Thiết kế: Đã duyệt/)).toBeInTheDocument()
    expect(screen.getByText('365 ngày')).toBeInTheDocument()
    expect(screen.getByText(/Quản lý lô/)).toBeInTheDocument()
  })

  it('drops empty fields instead of printing dashes; role 0 and "not applicable" states are not chips', () => {
    renderCard({
      ...base,
      item_role: 0,
      item_role_label: 'Chưa phân loại',
      design_status: 0,
      design_status_label: 'Không áp dụng',
      legal_status: 0,
      legal_status_label: 'Không áp dụng',
      invoice_name: base.name,
      specs: '   ',
      shelf_life_days: null,
    })
    expect(screen.queryByText('Chưa phân loại')).not.toBeInTheDocument()
    expect(screen.queryByText(/Không áp dụng/)).not.toBeInTheDocument()
    expect(screen.queryByText(/ĐVT|Thành phẩm|Tên hóa đơn|Thông số|HSD/)).not.toBeInTheDocument()
    expect(screen.queryByText('—')).not.toBeInTheDocument()
    expect(apiGet).not.toHaveBeenCalled()
  })

  it('does not print a raw id when the brand catalog fails or lacks the brand', async () => {
    apiGet.mockRejectedValue(new Error('403'))
    renderCard({ ...base, brand_id: 99 })
    await Promise.resolve()
    expect(screen.queryByText('99')).not.toBeInTheDocument()
  })

  it('clamps a 200-character name and a very long spec to a bounded height', () => {
    const longName = `${'Tên rất dài '.repeat(17)}x`.slice(-200)
    const longSpecs = `${'Thông số dài '.repeat(40)}x`
    renderCard({ ...base, name: longName, specs: longSpecs })
    expect(screen.getByText(longName)).toHaveClass('line-clamp-2')
    expect(screen.getByText(longSpecs)).toHaveClass('truncate')
  })

  it('shows Ngưng for a stopped code and Ngừng for a legacy row that only has is_active=false', () => {
    const { unmount } = renderCard({ ...base, biz_status: 3 })
    expect(screen.getByText('Ngưng')).toBeInTheDocument()
    unmount()
    renderCard({ ...base, is_active: false })
    expect(screen.getByText('Ngừng')).toBeInTheDocument()
  })

  //  duoc-CR-824 (đợt 3b): hai thông tin mới của bảng, gọn thành hai chip.
  it('hiện chip Có định mức và nhãn pháp lý máy chủ trả', () => {
    renderCard({ ...base, has_active_bom: true, legal_display: 4, legal_display_label: 'Sắp hết hạn' })
    expect(screen.getByText('Có định mức')).toBeInTheDocument()
    expect(screen.getByText('Sắp hết hạn')).toBeInTheDocument()
  })

  it('không có chip khi chưa có định mức hoặc máy chủ không trả pháp lý (thiếu quyền)', () => {
    renderCard({ ...base, has_active_bom: false, legal_display: null, legal_display_label: null })
    expect(screen.queryByText('Có định mức')).toBeNull()
    expect(screen.queryByText('Sắp hết hạn')).toBeNull()
  })
})
