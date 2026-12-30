import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { canAccessRoute, visibleNavItems, type CanFn } from '@/app/router/module-visibility'
import type { SystemAuditLogItem } from '@/modules/system/api/audit-log-api'
import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from '../routes'
import { ProductLogPage } from './product-log-page'

const useAuditLogs = vi.hoisted(() => vi.fn())
vi.mock('@/modules/system/hooks/use-audit-logs', () => ({ useAuditLogs }))
const granted = vi.hoisted(() => ({ keys: [] as string[] }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => granted.keys.includes(`${entity}.${action}`) }),
}))

const log = (over: Partial<SystemAuditLogItem> = {}): SystemAuditLogItem => ({
  id: 9, entity: 'bom', entity_id: 12, action: 'bom_change', action_label: 'Sửa định mức', message: 'Sửa bản SP9', by: 'Nguyễn A', by_id: 1, at: '2026-12-26T08:00:00', ...over,
})

function renderPage(url: string = appRoutes.production.productLogs, items = [log()]) {
  useAuditLogs.mockReturnValue({ data: { items, total: items.length, page: 1, page_size: 20 }, isLoading: false, isError: false, refetch: vi.fn() })
  return render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[url]}><ProductLogPage /></MemoryRouter>
    </QueryClientProvider>,
  )
}
const lastParams = () => useAuditLogs.mock.lastCall?.[0]

beforeEach(() => {
  useAuditLogs.mockReset()
  granted.keys = ['product.read', 'bom.read']
})

describe('ProductLogPage', () => {
  it('asks only for the fixed product entities, never the whole system log', () => {
    renderPage()
    const sent = String(lastParams().entity__in).split(',')
    expect(sent).toEqual(expect.arrayContaining(['product', 'bom', 'legal_name', 'product_brand', 'attribute']))
    expect(sent.length).toBeLessThanOrEqual(20)
    expect(lastParams().entity).toBeUndefined()
  })

  it('narrows to one entity and reads action, dates and keyword from the URL', () => {
    renderPage(`${appRoutes.production.productLogs}?entity=bom&action=formula_view&from=2026-12-01&to=2026-12-26&q=SP9`)
    expect(lastParams()).toMatchObject({ entity__in: 'bom', action: 'formula_view', from_date: '2026-12-01', to_date: '2026-12-26', search: 'SP9' })
  })

  it.each(['auth', 'legal_name'])('ignores an entity the viewer cannot pick (%s)', (entity) => {
    renderPage(`${appRoutes.production.productLogs}?entity=${entity}&action=drop`)
    expect(String(lastParams().entity__in)).toContain('product,')
    expect(lastParams().action).toBeUndefined()
  })

  it('opens the detail with a link to the record, but not for a deleted one', () => {
    renderPage(undefined, [log(), log({ id: 10, action: 'delete', action_label: 'Xóa', message: 'Xóa bản SP10' })])
    fireEvent.click(screen.getByText('Sửa bản SP9'))
    expect(screen.getByRole('button', { name: /Mở trang Định mức #12/ })).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /close|đóng/i }))
    fireEvent.click(screen.getByText('Xóa bản SP10'))
    expect(screen.queryByRole('button', { name: /Mở trang/ })).toBeNull()
  })

  it('shows the record name, falls back to its id, and marks an empty content', () => {
    renderPage(undefined, [log({ entity: 'product', entity_id: 1038, entity_label: 'SP9 · Chai 500ml' }), log({ id: 10, entity_id: 307, action: 'delete', message: '' })])
    expect(screen.getByText('SP9 · Chai 500ml')).toBeInTheDocument()
    expect(screen.queryByText('#1038')).toBeNull()
    expect(screen.getByText('#307')).toBeInTheDocument()
    expect(screen.getByText('—')).toBeInTheDocument()
    expect(screen.getAllByRole('columnheader').map((h) => h.textContent)).toEqual(['Thời gian', 'Người thực hiện', 'Hành động', 'Đối tượng', 'Nội dung'])
  })

  it('tells an empty filter result apart from an empty log', () => {
    renderPage(`${appRoutes.production.productLogs}?action=print`, [])
    expect(screen.getByText('Không có nhật ký nào khớp bộ lọc.')).toBeInTheDocument()
  })
})

describe('Nhật ký sản phẩm menu item', () => {
  const only = (...keys: string[]): CanFn => (entity, action) => keys.includes(`${entity}.${action}`)

  it('opens with the history permission and sits last in its group', () => {
    const can = only('product.read', 'bom.read', 'product_history.read')
    expect(canAccessRoute(productionModule, appRoutes.production.productLogs, can)).toBe(true)
    expect(visibleNavItems(productionModule, can).filter((i) => i.group === 'Sản phẩm').at(-1)?.label).toBe('Nhật ký sản phẩm')
  })

  it('stays closed for people who only read products, boms or legal names (duoc-CR-940)', () => {
    expect(canAccessRoute(productionModule, appRoutes.production.productLogs, only('product.read', 'bom.read', 'legal_name.read'))).toBe(false)
  })
})
