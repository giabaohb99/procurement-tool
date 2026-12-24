import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ItemGroupDetailRelated } from './item-group-detail-related'
import { ItemGroupLeadTime } from './item-group-lead-time'

const state = vi.hoisted(() => ({ can: true, total: 0, items: [] as unknown[], list: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => state.can }) }))
vi.mock('@/shared/crud/use-crud', () => ({
  useCrudList: (...args: unknown[]) => { state.list(...args); return { data: { items: state.items, total: state.total }, isLoading: false } },
}))
vi.mock('@/shared/audit/use-audit-logs', () => ({ useAuditLogs: () => ({ data: [] }) }))
vi.mock('@/shared/audit', () => ({ AuditTimeline: () => <p>Lịch sử thao tác</p> }))

//  Thẻ ô thuộc tính có bài kiểm riêng; ở đây chỉ kiểm nó không dựng khi thiếu quyền.
vi.mock('./item-group-attribute-card', () => ({ ItemGroupAttributeCard: () => <p>Ô thuộc tính</p> }))

const group = { id: 31, code: 'PL031', name: 'Túi PA', is_active: true }
const show = () => render(<MemoryRouter><ItemGroupDetailRelated group={group} /></MemoryRouter>)

describe('ItemGroupDetailRelated', () => {
  beforeEach(() => { Object.assign(state, { can: true, total: 0, items: [] }); state.list.mockClear() })

  it('links to the product list filtered by the group when there are more than the preview', () => {
    Object.assign(state, { total: 40, items: [{ id: 7, code: 'TUI1', name: 'Túi 1kg' }] })
    show()
    expect(screen.getByRole('link', { name: /Túi 1kg/ })).toHaveAttribute('href', '/production/products/7')
    expect(screen.getByRole('link', { name: 'Xem tất cả' })).toHaveAttribute('href', '/production/products?item_group_id=31')
  })

  it('says so when the group has no product', () => {
    show()
    expect(screen.getByText('Chưa có sản phẩm nào gắn phân loại này.')).toBeInTheDocument()
    expect(screen.queryByRole('link')).toBeNull()
  })

  it('never calls the product API without product.read', () => {
    state.can = false
    show()
    expect(state.list).not.toHaveBeenCalled()
    expect(screen.queryByText('Ô thuộc tính')).toBeNull()
  })
})

describe('ItemGroupLeadTime', () => {
  it('shows only the declared marks, and a sentence when none is declared', () => {
    const { rerender } = render(<ItemGroupLeadTime group={{ ...group, std_days: '7', std_days_unavail: '' }} />)
    expect(screen.getByText('7 ngày')).toBeInTheDocument()
    expect(screen.queryByText(/Không sẵn/)).toBeNull()
    rerender(<ItemGroupLeadTime group={{ ...group, std_days: ' ', std_days_unavail: null }} />)
    expect(screen.getByText('Chưa khai ngày quy định')).toBeInTheDocument()
  })
})
