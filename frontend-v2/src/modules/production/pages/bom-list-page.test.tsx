import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomListPage } from './bom-list-page'

const state = vi.hoisted(() => ({ list: vi.fn(), canCreate: false }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => e === 'bom' && (a === 'read' || (a === 'create' && state.canCreate)) }) }))
vi.mock('../api/bom-api', () => ({ bomApi: { list: (...a: unknown[]) => state.list(...a) } }))
vi.mock('../hooks/use-legal-ref-options', () => ({
  useLegalProcessorOptions: () => ({ options: [{ value: '7', label: 'Nơi gia công A' }], isError: false }),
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
  state.canCreate = false
  state.list.mockReset().mockResolvedValue({ total: 1, items: [bom(1)] })
})

describe('BomListPage (B05)', () => {
  it('lists boms and sends no filter and no sort key by default (server sorts by updated_at desc)', async () => {
    renderPage()
    expect(await screen.findByText('BDM_TP1_01')).toBeInTheDocument()
    expect(lastParams()).toEqual({ page: 1, page_size: expect.any(Number) })
  })

  it('people who may create a bom can start one here and pick the product in the dialog', async () => {
    renderPage()
    await screen.findByText('BDM_TP1_01')
    expect(screen.queryByRole('button', { name: 'Lập bản mới' })).not.toBeInTheDocument()
    state.canCreate = true
    renderPage()
    await userEvent.click(await screen.findByRole('button', { name: 'Lập bản mới' }))
    expect(within(await screen.findByRole('dialog')).getByText('Chọn sản phẩm cần lập định mức')).toBeInTheDocument()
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

  it('maps validity, component, carton, waste set and the validity range from the URL (CR-943)', async () => {
    renderPage('/production/boms?validity=expired&component=55&carton=20&waste_set=3&valid_from=2026-01-01&valid_to=2026-02-01')
    await screen.findByText('BDM_TP1_01')
    expect(lastParams()).toMatchObject({ validity: 'expired', component_id: 55, carton_qty: 20, waste_set_id: 3, valid_from: '2026-01-01', valid_to: '2026-02-01' })
    expect(screen.getByRole('button', { name: /Lọc thêm/ })).toHaveTextContent('4')
  })

  it('ignores hand-typed junk in the URL instead of sending it (no 422)', async () => {
    renderPage('/production/boms?status=9,x&role=77&unnamed=maybe&from=hôm-nay&processor=abc&validity=x&component=-1&carton=2.5&waste_set=a&valid_to=mai')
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

  it('has exactly one "Xóa lọc" button, only while filtering, and it clears the URL filters (CR-837)', async () => {
    renderPage('/production/boms?status=1&purpose=2')
    await screen.findByText('BDM_TP1_01')
    const buttons = screen.getAllByRole('button', { name: 'Xóa lọc' })
    expect(buttons).toHaveLength(1)
    await userEvent.click(buttons[0])
    await waitFor(() => expect(screen.getByTestId('where').textContent).toBe('/production/boms'))
    expect(screen.queryByRole('button', { name: 'Xóa lọc' })).toBeNull()
  })

  it('shows the count of advanced filters as a badge on "Lọc thêm" (CR-837)', async () => {
    renderPage('/production/boms?role=1&unnamed=true')
    await screen.findByText('BDM_TP1_01')
    expect(screen.getByRole('button', { name: /Lọc thêm/ })).toHaveTextContent('2')
  })

  it('opens the bom page on row click', async () => {
    renderPage()
    await userEvent.click(await screen.findByText('BDM_TP1_01'))
    expect(screen.getByTestId('where').textContent).toBe('/production/boms/1')
  })

  //  Rà mã 2a N2: ô tìm của thanh công cụ điện thoại quên kéo về trang 1, đang ở ?page=3 gõ từ khóa là rơi vào trang trống.
  it.each([
    ['wide toolbar', false],
    ['phone toolbar', true],
  ])('typing in the search box of the %s drops back to page 1', async (_name, phone) => {
    if (phone) {
      vi.stubGlobal('matchMedia', (query: string) => ({
        matches: true, media: query, onchange: null, addEventListener: () => {}, removeEventListener: () => {},
        addListener: () => {}, removeListener: () => {}, dispatchEvent: () => false,
      }))
    }
    try {
      renderPage('/production/boms?page=3')
      await screen.findByText('BDM_TP1_01')
      const box = screen.getAllByRole('textbox').find((el) => /Tìm mã/.test(el.getAttribute('placeholder') ?? ''))
      expect(box).toBeTruthy()
      await userEvent.type(box as HTMLElement, 'ab')
      expect(screen.getByTestId('where').textContent).not.toContain('page=3')
    } finally {
      vi.unstubAllGlobals()
    }
  })

  //  Rà mã 2a N4: bản có processor_id mà tên rỗng (nơi gia công bị xóa) không được hiện như làm trong nhà.
  it('shows "Nơi gia công số N" when the processor has an id but no name, and "Làm trong nhà" only when there is none', async () => {
    state.list.mockResolvedValue({ total: 2, items: [bom(1, { processor_id: 51, processor_name: '' }), bom(2)] })
    renderPage()
    expect((await screen.findAllByText('Nơi gia công số 51')).length).toBeGreaterThan(0)
    expect(screen.getAllByText('Làm trong nhà').length).toBeGreaterThan(0)
  })

  it('ticking two boms enables "So hai bản" and opens the compare page with the older version first', async () => {
    state.list.mockResolvedValue({ total: 2, items: [bom(1, { product_id: 9, version_no: 2 }), bom(2, { product_id: 9, version_no: 1 })] })
    renderPage()
    await screen.findByText('BDM_TP1_01')
    await userEvent.click(screen.getAllByRole('checkbox', { name: 'Chọn BDM_TP1_01 để so sánh' })[0])
    expect(screen.getByRole('button', { name: /So hai bản/ })).toBeDisabled()
    await userEvent.click(screen.getAllByRole('checkbox', { name: 'Chọn BDM_TP2_01 để so sánh' })[0])
    await userEvent.click(screen.getByRole('button', { name: /So hai bản/ }))
    expect(screen.getByTestId('where').textContent).toBe('/production/boms/compare?a=2&b=1')
  })

  it('ticking a third bom drops the oldest tick instead of growing past two', async () => {
    state.list.mockResolvedValue({ total: 3, items: [bom(1), bom(2), bom(3)] })
    renderPage()
    await screen.findByText('BDM_TP1_01')
    for (const n of [1, 2, 3]) await userEvent.click(screen.getAllByRole('checkbox', { name: `Chọn BDM_TP${n}_01 để so sánh` })[0])
    expect(screen.getByRole('status')).toHaveTextContent('BDM_TP2_01')
    expect(screen.getByRole('status')).toHaveTextContent('BDM_TP3_01')
    expect(screen.getByRole('status')).not.toHaveTextContent('BDM_TP1_01')
  })
})
