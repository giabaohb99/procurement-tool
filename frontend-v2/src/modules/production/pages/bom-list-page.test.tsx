import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomListPage } from './bom-list-page'

const state = vi.hoisted(() => ({ list: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => e === 'bom' && a === 'read' }) }))
vi.mock('../api/bom-api', () => ({ bomApi: { list: (...a: unknown[]) => state.list(...a) } }))
vi.mock('../hooks/use-bom-ref-options', () => ({
  useBomRefOptions: () => ({ processorOptions: [{ value: '7', label: 'Nơi gia công A' }], unitOptions: [], companyOptions: [] }),
}))

const bom = (id: number, patch: Record<string, unknown> = {}) => ({
  id, code: `BDM_TP${id}_01`, product_id: id, product_code: `TP${id}`, product_name: `Thành phẩm ${id}`, version_no: 1, replaces_bom_id: null,
  status: 3, status_label: 'Hiệu lực', is_default: true, processor_id: null, processor_name: '', carton_qty: 24, box_qty: 0, base_qty: 1,
  base_unit_id: 1, base_unit_name: 'Chai', density: null, purpose: 1, purpose_label: 'Nội bộ', company_id: null, company_name: '',
  valid_from: '2026-01-02', valid_to: null, note: '', line_count: 4, unnamed_line_count: 1, created_at: '2026-01-01T00:00:00', updated_at: '2026-02-01T00:00:00', ...patch,
})

function Where() {
  const { pathname, search } = useLocation()
  return <span data-testid="where">{pathname + search}</span>
}

const renderPage = (url = '/production/boms') =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}>
        <BomListPage />
        <Where />
      </MemoryRouter>
    </QueryClientProvider>,
  )

const lastParams = () => state.list.mock.calls[state.list.mock.calls.length - 1][0]

beforeEach(() => {
  state.list.mockReset().mockResolvedValue({ total: 1, items: [bom(1)] })
})

describe('BomListPage (B05)', () => {
  it('lists boms and sends no filter and no sort key by default (server sorts by updated_at desc)', async () => {
    renderPage()
    expect(await screen.findByText('BDM_TP1_01')).toBeInTheDocument()
    expect(lastParams()).toEqual({ page: 1, page_size: expect.any(Number) })
  })

  it('"Làm trong nhà" is processor_id=0 and "all" sends nothing', async () => {
    renderPage('/production/boms?processor=0')
    await screen.findByText('BDM_TP1_01')
    expect(lastParams().processor_id).toBe(0)
    state.list.mockClear()
    renderPage('/production/boms')
    await screen.findAllByText('BDM_TP1_01')
    expect(lastParams()).not.toHaveProperty('processor_id')
  })

  it('maps the four advanced filters and statuses from the URL to the API params', async () => {
    renderPage('/production/boms?status=1,3&role=4&unnamed=true&revision=false&from=2026-01-01&to=2026-02-01&default=true&purpose=2')
    await screen.findByText('BDM_TP1_01')
    expect(lastParams()).toMatchObject({
      status: [1, 3], item_role: 4, has_unnamed_lines: true, is_revision: false, updated_from: '2026-01-01', updated_to: '2026-02-01', is_default: true, purpose: 2,
    })
  })

  it('ignores hand-typed junk in the URL instead of sending it (no 422)', async () => {
    renderPage('/production/boms?status=9,x&role=77&unnamed=maybe&from=hôm-nay&processor=abc')
    await screen.findByText('BDM_TP1_01')
    expect(lastParams()).toEqual({ page: 1, page_size: expect.any(Number) })
  })

  it('a one-character search is not sent, two characters are', async () => {
    renderPage('/production/boms?q=a')
    await screen.findByText('BDM_TP1_01')
    expect(lastParams().q).toBeUndefined()
    renderPage('/production/boms?q=ab')
    await waitFor(() => expect(state.list.mock.calls.some((c) => c[0].q === 'ab')).toBe(true))
  })

  it('sends the URL sort to the server', async () => {
    renderPage('/production/boms?sort_by=code&sort_dir=asc')
    await screen.findByText('BDM_TP1_01')
    expect(lastParams()).toMatchObject({ sort_by: 'code', sort_dir: 'asc' })
  })

  it('toggling a status chip writes the URL and goes back to page 1', async () => {
    renderPage('/production/boms?page=3')
    await screen.findByText('BDM_TP1_01')
    await userEvent.click(screen.getAllByRole('button', { name: 'Nháp' })[0])
    expect(screen.getByTestId('where').textContent).toBe('/production/boms?status=1')
  })

  it('the empty sentence differs between "no bom yet" and "filter matches nothing"', async () => {
    state.list.mockResolvedValue({ total: 0, items: [] })
    const { unmount } = renderPage()
    expect(await screen.findByText('Chưa có bản định mức nào.')).toBeInTheDocument()
    unmount()
    renderPage('/production/boms?role=4')
    expect(await screen.findByText('Không có bản định mức nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('opens the bom page on row click', async () => {
    renderPage()
    await userEvent.click(await screen.findByText('BDM_TP1_01'))
    expect(screen.getByTestId('where').textContent).toBe('/production/boms/1')
  })
})
