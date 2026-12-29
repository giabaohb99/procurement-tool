import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { canAccessRoute } from '@/app/router/module-visibility'
import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from '../routes'
import { ProductReportPage } from './product-report-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), issues: vi.fn(), core: vi.fn(), trend: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/product-report-api', () => ({
  productReportApi: { listIssues: (...a: unknown[]) => state.issues(...a), listSameCore: (...a: unknown[]) => state.core(...a), getTrend: (...a: unknown[]) => state.trend(...a) },
}))
vi.mock('../hooks/use-product-reports', async (orig) => ({ ...(await orig<object>()), useReportBrandOptions: () => [{ value: '2', label: 'IDA' }] }))

const issueRow = {
  id: 7, code: 'HH7', name: 'Chai thử', item_role: 4, item_role_label: 'Thành phẩm', item_group: '', brand_name: 'IDA', unit_name: 'Chai', stock_unit_id: 1, legal_name_id: 9,
  issue_count: 2, departments: ['Quản lý dữ liệu', 'Pháp lý'],
  issues: [
    { key: 'unnamed_lines', label: 'Định mức có dòng chưa có mã', department: 'Quản lý dữ liệu', detail: '3 dòng', bom_id: 55 },
    { key: 'bad_document', label: 'Giấy tờ hết hạn hoặc thiếu', department: 'Pháp lý', detail: 'Giấy đăng ký đã hết hạn', bom_id: null },
  ],
}
const coreRow = {
  id: 1, core_id: 3, core_code: 'BTP3', core_name: 'Ruột ba', has_core_code: true, product_id: 7, code: 'HH7', name: 'Chai thử', brand_name: 'IDA', legal_name: 'Tên A', legal_name_id: 9,
  qty_per_unit: 0.35, unit_name: 'Kg', base_unit_name: 'Chai', carton_qty: 20, processor_id: null, processor_name: '', bom_id: 55, bom_code: 'BDM_HH7_01', is_default: true,
}

function Where() {
  const { pathname, search } = useLocation()
  return <span data-testid="where">{pathname + search}</span>
}
const renderPage = (url = '/production/product-reports') =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}><ProductReportPage /><Where /></MemoryRouter>
    </QueryClientProvider>,
  )

beforeEach(() => {
  state.perms = new Set(['product.read', 'bom.read', 'bom_formula.read', 'legal_name.read'])
  state.issues.mockReset().mockResolvedValue({
    total: 1, items: [issueRow],
    charts: { scanned: 1500, affected: 1300, departments: [{ name: 'Quản lý dữ liệu', count: 1200 }, { name: 'Pháp lý', count: 90 }], issue_counts: [{ issues: 1, count: 1300 }] },
    summary: [
      { key: 'unnamed_lines', label: 'Định mức có dòng chưa có mã', department: 'Quản lý dữ liệu', count: 1200 },
      { key: 'bad_document', label: 'Giấy tờ hết hạn hoặc thiếu', department: 'Pháp lý', count: 90 },
      { key: 'suspended', label: 'Đang tạm ngưng', department: 'Quản lý dữ liệu', count: 0 },
    ],
  })
  state.trend.mockReset().mockResolvedValue({ available: true, points: [{ day: '2026-12-26', scanned: 1500, affected: 1420 }, { day: '2026-12-27', scanned: 1500, affected: 1300 }] })
  state.core.mockReset().mockResolvedValue({ total: 1, items: [coreRow], charts: { cores: 5, shared: 2, top: [{ core_id: 3, code: 'BTP3', name: 'Ruột ba', count: 4 }] } })
})

describe('ProductReportPage (duoc-CR-915)', () => {
  it('links every issue to the place where it is fixed', async () => {
    renderPage()
    expect(await screen.findByRole('link', { name: 'Định mức có dòng chưa có mã' })).toHaveAttribute('href', '/production/boms/55')
    expect(screen.getByRole('link', { name: 'Giấy tờ hết hạn hoặc thiếu' })).toHaveAttribute('href', '/production/legal-names/9')
    expect(state.issues.mock.lastCall?.[0]).toBe('readiness')
  })

  it('filters by clicking a count and hides issues without any product', async () => {
    renderPage()
    await userEvent.click(await screen.findByRole('button', { name: /Định mức có dòng chưa có mã.*1\.200/ }))
    expect(screen.getByTestId('where').textContent).toContain('issue=unnamed_lines')
    expect(state.issues.mock.lastCall?.[1]).toMatchObject({ issue: ['unnamed_lines'], page: 1 })
    expect(screen.queryByRole('button', { name: /Đang tạm ngưng/ })).toBeNull()
  })

  it('shows how many products are ready and filters by a whole department', async () => {
    renderPage()
    expect((await screen.findByText('Đủ điều kiện lên đơn (13%)')).parentElement).toHaveTextContent('200')
    await userEvent.click(await screen.findByRole('button', { name: /Pháp lý/ }))
    expect(state.issues.mock.lastCall?.[1]).toMatchObject({ issue: ['bad_document'] })
    await userEvent.click(screen.getByRole('button', { name: /Pháp lý/, pressed: true }))
    expect(screen.getByTestId('where').textContent).not.toContain('issue=')
  })

  it('says at a glance whether the missing products are going down, for the role on screen', async () => {
    renderPage()
    expect(await screen.findByText('Giảm 120 mã so với ngày 26/12')).toBeInTheDocument()
    expect(state.trend.mock.lastCall).toEqual(['readiness', 4])
  })

  it('explains the missing line on the first days and hides it from people without full access', async () => {
    state.trend.mockResolvedValue({ available: true, points: [{ day: '2026-12-26', scanned: 1500, affected: 1420 }] })
    const { unmount } = renderPage()
    expect(await screen.findByText(/Đã ghi số ngày 26\/12/)).toBeInTheDocument()
    unmount()
    state.trend.mockResolvedValue({ available: false, points: [] })
    renderPage()
    await screen.findByRole('link', { name: 'Định mức có dòng chưa có mã' })
    expect(screen.queryByRole('region', { name: 'Số mã còn thiếu theo ngày' })).toBeNull()
  })

  it('narrows the table to one core by clicking its bar', async () => {
    renderPage('/production/product-reports?view=same-core')
    await userEvent.click(await screen.findByRole('button', { name: /BTP3 · Ruột ba/ }))
    expect(state.core.mock.lastCall?.[0]).toMatchObject({ product_id: 3 })
  })

  it('drops the filters of the previous tab when switching reports', async () => {
    renderPage('/production/product-reports?issue=unnamed_lines&page=2')
    await userEvent.click(await screen.findByRole('combobox', { name: 'Báo cáo đang xem' }))
    await userEvent.click(await screen.findByRole('option', { name: 'Các mã cùng ruột' }))
    expect(screen.getByTestId('where').textContent).toBe('/production/product-reports?view=same-core')
    expect(await screen.findByText('0,35 Kg / Chai')).toBeInTheDocument()
  })

  it('offers only the reports the viewer may read', async () => {
    state.perms = new Set(['product.read'])
    renderPage('/production/product-reports?view=same-core')
    await userEvent.click(await screen.findByRole('combobox', { name: 'Báo cáo đang xem' }))
    expect(await screen.findByRole('option', { name: 'Dữ liệu chưa sạch' })).toBeInTheDocument()
    expect(screen.queryByRole('option', { name: 'Các mã cùng ruột' })).toBeNull()
    expect(state.core).not.toHaveBeenCalled()
  })

  it('offers the Excel export only with the export permission', async () => {
    renderPage()
    await screen.findByRole('link', { name: 'Định mức có dòng chưa có mã' })
    expect(screen.queryByRole('button', { name: 'Xuất Excel' })).toBeNull()
  })

  it('blocks the route for people who read neither products nor BOMs', () => {
    expect(canAccessRoute(productionModule, appRoutes.production.productReports, (e) => e === 'unit')).toBe(false)
    expect(canAccessRoute(productionModule, appRoutes.production.productReports, (e) => e === 'bom')).toBe(true)
  })
})
