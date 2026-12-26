import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { canAccessRoute, visibleNavItems } from '@/app/router/module-visibility'
import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from '../routes'
import { ProductFinderPage } from './product-finder-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), calls: [] as { url: string; params: Record<string, unknown> }[], rows: [] as unknown[] }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('@/core/api', async (load) => {
  const attribute = (id: number, name: string, data_type: number, extra = {}) => ({ id, name, data_type, is_active: true, options: [], unit_id: null, unit_name: '', ...extra })
  const answers: Record<string, () => unknown> = {
    '/api/product-attributes/search-groups': () => ({ items: [
      { id: 1, name: 'Chai', product_count: 1200, filled_count: 3, attribute_names: ['Dung tích', 'Có ganty', 'Mô tả', 'Cổ chai'] },
      { id: 2, name: 'Hộp', product_count: 5, filled_count: 0, attribute_names: [] },
      { id: 3, name: 'Lon', product_count: 0, filled_count: 0, attribute_names: [] },
      { id: 4, name: 'Hàng sẵn kho ncc', product_count: 9, filled_count: 0, attribute_names: [] },
    ] }),
    '/api/product-brands': () => ({ items: [], total: 0 }),
    '/api/units': () => ({ items: [], total: 0 }),
    '/api/attributes': () => ({ items: [attribute(11, 'Dung tích', 2, { unit_id: 5, unit_name: 'ML' }), attribute(12, 'Có ganty', 6), attribute(13, 'Mô tả', 1)] }),
    '/api/product-attributes/search': () => ({ items: state.rows, total: state.rows.length }),
  }
  return {
    ...(await load<object>()),
    apiGet: (url: string, options?: { params?: Record<string, unknown> }) => {
      state.calls.push({ url, params: options?.params ?? {} })
      return Promise.resolve(answers[url]?.() ?? null)
    },
  }
})

const renderPage = (query = '') =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[`${appRoutes.production.productFinder}${query}`]}><ProductFinderPage /></MemoryRouter>
    </QueryClientProvider>,
  )
const searches = () => state.calls.filter((c) => c.url === '/api/product-attributes/search').map((c) => c.params)

describe('ProductFinderPage (duoc-CR-915)', () => {
  beforeEach(() => {
    state.perms = new Set(['product.read', 'unit.read'])
    state.calls = []
    state.rows = [{
      id: 7, code: 'CHAI500', name: 'Chai 500', brand_id: null, brand_name: '', item_group: 'Chai', biz_status: 1, biz_status_label: 'Đang dùng', design_status: 0,
      design_status_label: 'Không áp dụng', is_active: true, thumbnail_url: '', thumbnail_link_id: null,
      values: { 11: { number: 500, input_number: '0.5000', unit_name: 'Lít' }, 12: { flag: false } },
    }]
  })

  it('opens with item groups as cards and searches only after one is picked', async () => {
    renderPage()
    const card = await screen.findByRole('button', { name: /^Chai/ })
    expect(card).toHaveTextContent('1.200 mã')
    expect(card).toHaveTextContent('Dung tích, Có ganty, Mô tả và 1 thuộc tính khác')
    expect(screen.queryByText('Hàng sẵn kho ncc')).not.toBeInTheDocument()
    expect(searches()).toEqual([])
    fireEvent.click(card)
    expect(await screen.findByText('CHAI500')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Tất cả phân loại' }))
    expect(await screen.findByRole('button', { name: /^Hộp/ })).toBeInTheDocument()
  })

  it('hides groups without products until asked', async () => {
    renderPage()
    await screen.findByRole('button', { name: /^Chai/ })
    expect(screen.queryByRole('button', { name: /^Lon/ })).not.toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Xem 1 phân loại chưa có mã' }))
    expect(screen.getByRole('button', { name: /^Lon/ })).toBeInTheDocument()
  })

  it('typing a description searches every group and shows declared attributes', async () => {
    renderPage()
    await screen.findByRole('button', { name: /^Chai/ })
    fireEvent.change(screen.getByRole('textbox', { name: 'Gõ đặc điểm cần tìm' }), { target: { value: 'chai 0,5 lít' } })
    expect(await screen.findByText('CHAI500')).toBeInTheDocument()
    expect(searches().at(-1)).toEqual({ q: 'chai 0,5 lít', page: 1, page_size: 20 })
    expect(screen.getByText('0,5 Lít')).toBeInTheDocument()
    fireEvent.change(screen.getByRole('textbox', { name: 'Gõ đặc điểm cần tìm' }), { target: { value: '' } })
    expect(await screen.findByRole('button', { name: /^Chai/ })).toBeInTheDocument()
  })

  it('runs an example in one click', async () => {
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'nắp cổ 28 đỏ' }))
    await waitFor(() => expect(searches().at(-1)?.q).toBe('nắp cổ 28 đỏ'))
  })

  it('shows one column per attribute, but filters only for filterable ones', async () => {
    renderPage('?group=1')
    expect(await screen.findByText('CHAI500')).toBeInTheDocument()
    expect(screen.getByText('0,5 Lít')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /Mô tả/ })).toBeInTheDocument()
    expect(screen.getByRole('group', { name: 'Dung tích' })).toBeInTheDocument()
    expect(screen.queryByRole('group', { name: 'Mô tả' })).not.toBeInTheDocument()
    expect(searches()).toEqual([{ item_group_id: 1, page: 1, page_size: 20 }])
  })

  it('sends the typed range as conditions', async () => {
    renderPage('?group=1')
    await screen.findByText('CHAI500')
    fireEvent.change(screen.getByRole('textbox', { name: 'Dung tích từ' }), { target: { value: '500' } })
    await waitFor(() => expect(searches().at(-1)?.conditions).toBe('[{"attribute_id":11,"kind":"num_between","min":500}]'))
  })

  it('restores filters and sort from the link, ignoring a sort on an unfiltered attribute', async () => {
    const f = encodeURIComponent(JSON.stringify([{ attribute_id: 11, kind: 'num_between', max: 900 }]))
    const view = renderPage(`?group=1&f=${f}&sort_by=attr_11&sort_dir=desc&brand=-1&status=2`)
    await waitFor(() => expect(searches().at(-1)).toMatchObject({ sort_by: 'attr_11', sort_dir: 'desc', brand_id: -1, biz_status: 2 }))
    view.unmount()
    state.calls = []
    renderPage('?group=1&sort_by=attr_11&sort_dir=desc')
    await waitFor(() => expect(searches()).toHaveLength(1))
    expect(searches()[0].sort_by).toBeUndefined()
  })

  it('does not search while a range is reversed', async () => {
    const f = encodeURIComponent(JSON.stringify([{ attribute_id: 11, kind: 'num_between', min: 9, max: 1 }]))
    renderPage(`?group=1&f=${f}`)
    const field = await screen.findByRole('group', { name: 'Dung tích' })
    expect(within(field).getByRole('alert')).toBeInTheDocument()
    await new Promise((done) => setTimeout(done, 500))
    expect(searches()).toEqual([])
  })

  it('distinguishes no match from an empty item group', async () => {
    state.rows = []
    const view = renderPage('?group=1&status=2')
    expect(await screen.findByText('Không có mã nào khớp bộ lọc.')).toBeInTheDocument()
    view.unmount()
    renderPage('?group=1')
    expect(await screen.findByText('Phân loại này chưa có mã nào.')).toBeInTheDocument()
  })

  it('is guarded by product.read in the menu, right below the product list', () => {
    const can = (entity: string, action: string) => entity === 'product' && action === 'read'
    const labels = visibleNavItems(productionModule, can).map((i) => i.label)
    expect(labels.indexOf('Tra theo thuộc tính')).toBe(labels.indexOf('Sản phẩm & Vật tư') + 1)
    expect(canAccessRoute(productionModule, appRoutes.production.productFinder, can)).toBe(true)
    expect(canAccessRoute(productionModule, appRoutes.production.productFinder, () => false)).toBe(false)
    expect(productionModule.routes.map((r) => r.path)).toContain(appRoutes.production.productFinder)
  })
})
