import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { useStockLot } from '../hooks/use-stock-lots'
import { useStockReports } from '../hooks/use-stock-reports'
import type { StockLot } from '../types/stock-lot'
import { StockLotDialog } from './stock-lot-dialog'

/** Nút *Xem mọi phiếu của lô* trong hộp Chi tiết lô (G2 hợp đồng quản theo lô đợt 1). */

vi.mock('../hooks/use-stock-lots', () => ({
  useStockLot: vi.fn(),
  useUpdateStockLot: () => ({ isPending: false, mutateAsync: vi.fn() }),
}))
vi.mock('../hooks/use-stock-reports', () => ({ useStockReports: vi.fn() }))
vi.mock('../hooks/use-stock-catalog', () => ({ useSupplierSearch: () => ({ data: undefined, isFetching: false }) }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => false }) }))

const KB02_FILTERS = [
  { key: 'date_from', label: 'Từ ngày', type: 'date_from' },
  { key: 'date_to', label: 'Đến ngày', type: 'date_to' },
  { key: 'q', label: 'Tìm', type: 'text' },
  { key: 'product_id', label: 'Mã hàng', type: 'product' },
  { key: 'lot_no', label: 'Số lô', type: 'text' },
]

const lot: StockLot = {
  id: 7,
  product_id: 501,
  product_code: 'DEMO-01',
  lot_no: 'L-05/12 A',
  supplier_id: null,
  supplier_name: '',
  mfg_date: null,
  exp_date: null,
  cas_no: null,
  lab_note: null,
  is_usable: true,
  note: null,
  first_doc_date: '2026-11-20',
}

function build(data: StockLot, filters: unknown[] | undefined = KB02_FILTERS) {
  vi.mocked(useStockLot).mockReturnValue({ data, isLoading: false, isError: false, error: null } as unknown as ReturnType<typeof useStockLot>)
  vi.mocked(useStockReports).mockReturnValue({
    data: filters ? { items: [{ code: 'KB02', filters }] } : undefined,
  } as unknown as ReturnType<typeof useStockReports>)
  render(
    <MemoryRouter>
      <StockLotDialog lotId={data.id} onClose={vi.fn()} />
    </MemoryRouter>,
  )
}

beforeEach(() => {
  vi.mocked(useStockLot).mockReset()
  vi.mocked(useStockReports).mockReset()
})

describe('Xem mọi phiếu của lô', () => {
  it('opens the ledger with product, lot number and the first document date', () => {
    build(lot)
    const link = screen.getByRole('link', { name: /Xem mọi phiếu của lô/ })
    const url = new URL(link.getAttribute('href') ?? '', 'http://x')
    expect(url.pathname).toBe('/inventory/ledger')
    expect(url.searchParams.get('product_id')).toBe('501')
    expect(url.searchParams.get('lot_no')).toBe('L-05/12 A')
    expect(url.searchParams.get('date_from')).toBe('2026-11-20')
    //  Khớp đúng lô này, không ra cả lô cùng phần đầu số.
    expect(url.searchParams.get('lot_id')).toBe('7')
    //  Ô tìm `q` cũng là kiểu text nhưng không được điền số lô.
    expect(url.searchParams.has('q')).toBe(false)
  })

  it('has no button when the lot has no document yet', () => {
    build({ ...lot, first_doc_date: null })
    expect(screen.queryByRole('link', { name: /Xem mọi phiếu của lô/ })).not.toBeInTheDocument()
  })

  it('has no button with an old server: no date field, or no lot filter in KB02', () => {
    const { first_doc_date: _date, ...old } = lot
    build(old)
    expect(screen.queryByRole('link', { name: /Xem mọi phiếu của lô/ })).not.toBeInTheDocument()
  })

  it('has no button when KB02 has no lot filter yet', () => {
    build(lot, KB02_FILTERS.filter((spec) => spec.key !== 'lot_no'))
    expect(screen.queryByRole('link', { name: /Xem mọi phiếu của lô/ })).not.toBeInTheDocument()
  })
})

describe('Mở trang lô (màn Lô hàng, plan 261229)', () => {
  it('links the dialog opened from KB05 to the lot page', () => {
    build(lot)
    expect(screen.getByRole('link', { name: /Mở trang lô/ })).toHaveAttribute('href', '/inventory/lots/7')
  })

  it('has no link when the dialog is opened on the lot page itself', () => {
    vi.mocked(useStockLot).mockReturnValue({ data: lot, isLoading: false, isError: false, error: null } as unknown as ReturnType<typeof useStockLot>)
    vi.mocked(useStockReports).mockReturnValue({ data: undefined } as unknown as ReturnType<typeof useStockReports>)
    render(
      <MemoryRouter>
        <StockLotDialog lotId={lot.id} onClose={vi.fn()} showPageLink={false} />
      </MemoryRouter>,
    )
    expect(screen.queryByRole('link', { name: /Mở trang lô/ })).not.toBeInTheDocument()
  })
})
