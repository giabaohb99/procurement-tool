import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { StockScanPage } from './stock-scan-page'

const state = vi.hoisted(() => ({ isMobile: false, canCreate: true, get: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (_: string, action: string) => action !== 'create' || state.canCreate }) }))
vi.mock('@/core/api', () => ({ apiGet: state.get, apiPost: vi.fn(), fetchBlobUrl: vi.fn(), extractErrorMessage: () => 'Mất mạng' }))
vi.mock('@/shared/hooks/use-mobile', () => ({ useIsMobile: () => state.isMobile }))
vi.mock('@/shared/scan/camera-code-scanner', () => ({
  CameraCodeScanner: ({ onDetect }: { onDetect: (value: string) => void }) => <button type="button" onClick={() => onDetect('NAP1')}>camera</button>,
}))

const product = { id: 7, code: 'NAP1', name: 'Nắp đỏ', matched_by: 'code', biz_status: 1, biz_status_label: 'Đang dùng' }
const serial = { id: 1, serial_no: 'SR01', product_code: 'NAP1', product_name: 'Nắp đỏ', status: 1, status_label: 'Trong kho', site_name: 'Kho Cần Thơ' }
const stock = {
  product: { id: 7, code: 'NAP1', unit_name: 'Cái', group_name: 'Nắp Hdpe' },
  kpi: { qty: '1200.000', usable_qty: '1150.000', defect_qty: '50.000', transit_qty: '0', incoming_qty: null, min_qty: '2000', short_qty: '800' },
  can_see_incoming: false,
  subs: [
    { site_name: 'Kho trống', sub_id: 3, qty: '0' },
    { site_name: 'Kho Cần Thơ', sub_id: 1, sub_kind: 3, qty: '50.000' },
    { site_name: 'Kho Cần Thơ', sub_id: 2, sub_kind: 1, qty: '1150.000', last_in_date: '2026-12-02', last_in_doc_id: 20, last_in_doc_code: 'PN2' },
  ],
  moves: [1, 2, 3, 4].map((id) => ({ id, date: '2026-12-0' + id, doc_code: `PN${id}`, doc_id: id * 10, reason: `Phiếu ${id}`, in_qty: id === 4 ? '0' : '10', out_qty: id === 4 ? '5' : '0' })),
}

function answer({ found = {}, serials = [], lots = [] }: { found?: Record<string, unknown>; serials?: unknown[]; lots?: unknown[] }) {
  state.get.mockImplementation((url: string, config?: { params?: { value?: string } }) => {
    if (url === '/api/products/scan') return Promise.resolve(found[config?.params?.value ?? ''] ?? null)
    if (url === '/api/stock/serials') return Promise.resolve({ items: serials, total: serials.length })
    if (url === '/api/stock/balances') return Promise.resolve({ items: lots, total: lots.length })
    return Promise.resolve(stock)
  })
}

function show(path = '/inventory/scan') {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[path]}><StockScanPage /></MemoryRouter>
    </QueryClientProvider>,
  )
}
const scan = (value: string) => userEvent.type(screen.getByLabelText('Mã vừa quét hoặc gõ tay'), `${value}{Enter}`)

describe('StockScanPage', () => {
  beforeEach(() => {
    Object.assign(state, { isMobile: false, canCreate: true })
    state.get.mockReset()
    sessionStorage.clear()
  })

  it('shows the stock, where it is and the newest movements of the scanned product', async () => {
    answer({ found: { NAP1: product } })
    show()
    await scan('NAP1')
    expect(await screen.findByRole('heading', { name: 'NAP1' })).toBeInTheDocument()
    expect(screen.getByText('Thiếu 800')).toBeInTheDocument()
    const places = within(screen.getByRole('region', { name: 'Đang nằm ở' })).getAllByRole('listitem')
    expect(places).toHaveLength(3)
    expect(places[0]).toHaveTextContent('Kho Cần Thơ1.200')
    expect(places[1]).toHaveTextContent('1.150')
    expect(places[2]).toHaveTextContent('50')
    expect(screen.getByText('Mức tối thiểu').parentElement).toHaveTextContent('2.000')
    expect(screen.queryByRole('region', { name: 'Lô và hạn dùng' })).toBeNull()
    const moves = within(screen.getByRole('region', { name: /Nhập xuất/ })).getAllByRole('listitem')
    expect(moves).toHaveLength(3)
    expect(moves[0]).toHaveTextContent('Phiếu 4')
    expect(moves[0]).toHaveTextContent('Xuất 5 Cái')
    expect(moves[1]).toHaveTextContent('Nhập 10 Cái')
    expect(screen.getByRole('link', { name: 'Mở phiếu PN4' })).toHaveAttribute('href', '/inventory/docs/40')
    expect(screen.getByRole('link', { name: 'PN2' })).toHaveAttribute('href', '/inventory/docs/20')
    expect(screen.getByRole('link', { name: 'Xem toàn bộ' })).toHaveAttribute('href', '/inventory/items/NAP1')
    expect(screen.getByRole('link', { name: 'Mở trang sản phẩm NAP1' })).toHaveAttribute('href', '/production/products/7')
  })

  it('lists the lots with their expiry and skips stock without a lot', async () => {
    answer({ found: { NAP1: { ...product, specs: '500 ml', barcode: '893' } }, lots: [{ id: 1, lot_id: 3, lot_no: 'L01', exp_date: '2020-01-01', site_name: 'Kho Cần Thơ', qty: '20' }, { id: 2, lot_id: null, qty: '5' }] })
    show('/inventory/scan?q=NAP1')
    const lots = within(await screen.findByRole('region', { name: 'Lô và hạn dùng' })).getAllByRole('listitem')
    expect(lots).toHaveLength(1)
    expect(lots[0]).toHaveTextContent('01/01/2020 (đã hết hạn)')
    expect(screen.getByText('Quy cách').parentElement).toHaveTextContent('500 ml')
  })

  it('writes a dash, not zero, when the user may not see purchase orders', async () => {
    answer({ found: { NAP1: product } })
    show('/inventory/scan?q=NAP1')
    expect((await screen.findByText('Đơn mua đang về')).parentElement).toHaveTextContent('—')
  })

  it('opens the camera with one tap on a phone, closes it on a hit and reopens it for the next code', async () => {
    state.isMobile = true
    answer({ found: { NAP1: product } })
    show()
    expect(screen.queryByRole('button', { name: 'camera' })).toBeNull()
    expect(screen.queryByLabelText('Mã vừa quét hoặc gõ tay')).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: /Bấm để quét/ }))
    await userEvent.click(screen.getByRole('button', { name: 'camera' }))
    expect(await screen.findByRole('heading', { name: 'NAP1' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'camera' })).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Quét tiếp' }))
    expect(screen.getByRole('button', { name: 'camera' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Nắp đỏ/ })).toBeInTheDocument()
  })

  it('still lets a phone user type the code when the label is torn', async () => {
    state.isMobile = true
    answer({ found: { NAP1: product } })
    show()
    await userEvent.click(screen.getByRole('button', { name: 'Gõ mã bằng tay' }))
    await scan('NAP1')
    expect(await screen.findByRole('heading', { name: 'NAP1' })).toBeInTheDocument()
  })

  it('finds the product through a serial number, ignoring serials that only start the same', async () => {
    answer({ found: { NAP1: product }, serials: [serial, { ...serial, id: 2, serial_no: 'SR011', product_code: 'KHAC' }] })
    show()
    await scan('sr01')
    expect(await screen.findByText('SR01')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Xem toàn bộ' })).toHaveAttribute('href', '/inventory/items/NAP1?serial=SR01')
  })

  it('asks which product when one serial number belongs to several', async () => {
    answer({ serials: [serial, { ...serial, id: 2, product_code: 'KHAC', product_name: 'Khác' }] })
    show()
    await scan('SR01')
    expect(await screen.findByRole('link', { name: 'KHAC · Khác' })).toBeInTheDocument()
  })

  it('says the code is unknown and never keeps the previous numbers on screen', async () => {
    answer({ found: { NAP1: product } })
    show('/inventory/scan?q=NAP1')
    await screen.findByRole('heading', { name: 'NAP1' })
    await scan('LẠ')
    expect(await screen.findByRole('alert')).toHaveTextContent('LẠ')
    expect(screen.queryByRole('heading', { name: 'NAP1' })).toBeNull()
  })

  it('reads the stock again when the same code is scanned twice', async () => {
    answer({ found: { NAP1: product } })
    show('/inventory/scan?q=NAP1')
    await screen.findByRole('heading', { name: 'NAP1' })
    const before = state.get.mock.calls.length
    await scan('NAP1')
    await waitFor(() => expect(state.get.mock.calls.length).toBeGreaterThan(before))
  })

  it('offers another try when the request fails, and survives a broken history store', async () => {
    sessionStorage.setItem('stock-scan-history', '{hỏng')
    state.get.mockRejectedValue(new Error('x'))
    show()
    await scan('NAP1')
    expect(await screen.findByRole('alert')).toHaveTextContent('Mất mạng')
    expect(screen.getByRole('button', { name: 'Thử lại' })).toBeInTheDocument()
  })
})
