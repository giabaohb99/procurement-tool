import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { canAccessRoute, visibleNavItems, type CanFn } from '@/app/router/module-visibility'
import { appRoutes } from '@/shared/constants/app-routes'
import { CrudDetailPage } from '@/shared/crud'
import { ProductBrandListCard } from '../components/product-brand-list-card'
import { productionModule } from '../routes'
import { PRODUCT_BRAND_CRUD_CONFIG } from './product-brand-crud'

const api = vi.hoisted(() => ({ get: vi.fn(), patch: vi.fn(), canReadDept: true, canReadCompany: true }))
vi.mock('@/core/api', async (orig) => ({
  ...(await orig<object>()),
  apiGet: (...a: unknown[]) => api.get(...a),
  apiPatch: (...a: unknown[]) => api.patch(...a),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string) => entity === 'brand' ? api.canReadDept : entity === 'company' ? api.canReadCompany : true }),
}))

const row = { id: 5, code: 'DEGO', name: 'DEGO AGROCHEM', order_dept_code: 'PBA01', default_company_id: 9, default_company_name: 'Công ty A', is_active: true }

function renderDetail() {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={['/b/5']}>
        <Routes><Route path="/b/:id" element={<CrudDetailPage config={PRODUCT_BRAND_CRUD_CONFIG} />} /></Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('product brand catalog (duoc-CR-915)', () => {
  beforeEach(() => {
    api.canReadDept = true
    api.canReadCompany = true
    api.patch.mockReset().mockResolvedValue(row)
    api.get.mockReset().mockImplementation(async (url: string) => {
      if (url === '/api/product-brands/5') return row
      if (url === '/api/brands') return { total: 1, items: [{ id: 1, code: 'PBA01', department: 'Phòng Dego' }] }
      if (url === '/api/companies') return { total: 1, items: [{ id: 2, code: 'B', name: 'Công ty B' }] }
      return url.includes('audit') ? [] : { total: 0, items: [] }
    })
  })

  it('is gated by product.read, and brand.read of purchasing does not open it', () => {
    const only = (entity: string): CanFn => (e, a) => e === entity && a === 'read'
    for (const url of [appRoutes.production.productBrands, appRoutes.production.productBrandDetail(5)]) {
      expect(canAccessRoute(productionModule, url, only('product'))).toBe(true)
      expect(canAccessRoute(productionModule, url, only('brand'))).toBe(false)
    }
    expect(visibleNavItems(productionModule, only('product')).map((n) => n.label)).toContain('Thương hiệu hàng hóa')
    const paths = productionModule.routes.map((r) => r.path)
    expect(paths).toEqual(expect.arrayContaining([appRoutes.production.productBrands, `${appRoutes.production.productBrands}/:id`]))
  })

  it('shows the department name of the stored code and saves the switch', async () => {
    renderDetail()
    expect(await screen.findByRole('heading', { name: 'DEGO AGROCHEM' })).toBeInTheDocument()
    await waitFor(() => expect(screen.getByLabelText('Bộ phận đặt hàng')).toHaveTextContent('Phòng Dego'))
    expect(screen.queryByText('Mã thương hiệu')).toBeNull()
    fireEvent.click(screen.getByRole('switch', { name: 'Đang dùng' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(api.patch).toHaveBeenCalled())
    expect(api.patch.mock.calls[0]?.[1]).toMatchObject({ is_active: false, order_dept_code: 'PBA01' })
  })

  it('shows only the stored code without calling the department catalog when brand.read is missing', async () => {
    api.canReadDept = false
    renderDetail()
    expect(await screen.findByText('PBA01')).toBeInTheDocument()
    expect(api.get.mock.calls.some(([url]) => url === '/api/brands')).toBe(false)
  })

  it('keeps the stored company name when it is outside the pickable list, and sends its id back unchanged', async () => {
    renderDetail()
    await waitFor(() => expect(screen.getByLabelText('Công ty mặc định')).toHaveTextContent('Công ty A'))
    fireEvent.click(screen.getByRole('switch', { name: 'Đang dùng' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(api.patch).toHaveBeenCalled())
    expect(api.patch.mock.calls[0]?.[1]).toMatchObject({ default_company_id: 9 })
  })

  it('shows only the company name without calling the company catalog when company.read is missing', async () => {
    api.canReadCompany = false
    renderDetail()
    expect(await screen.findByText('Công ty A')).toBeInTheDocument()
    expect(api.get.mock.calls.some(([url]) => url === '/api/companies')).toBe(false)
  })

  it('phone card hides a code equal to the name and shows the stopped badge', () => {
    render(<ProductBrandListCard brand={{ ...row, code: 'ABA', name: 'ABA', order_dept_code: '', is_active: false }} />)
    expect(screen.getAllByText('ABA')).toHaveLength(1)
    expect(screen.getByText('Ngừng')).toBeInTheDocument()
  })
})
