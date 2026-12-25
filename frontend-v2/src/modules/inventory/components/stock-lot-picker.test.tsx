import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import { LOT_SOURCE } from '../types/stock-lot'
import type { StockDocLineDraft } from '../types/stock-doc'
import { buildDocPayload, emptyHeader, emptyLine } from '../utils/stock-doc-form'
import { getStockDocLineLayout, renderStockDocLineField, type StockDocLineFieldContext } from './stock-doc-line-fields'

const apiGet = vi.fn()
const apiPost = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'Lỗi máy chủ',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

/** Ví dụ thiết kế 08 mục 3.3: hai dòng tồn cùng lô B0910 (hai ngăn) gộp làm một mục; lô hết hạn cuối, chữ đỏ. */
const BALANCES = [
  { id: 1, lot_id: 11, lot_no: 'B0910', exp_date: '2099-01-10', qty: '100' },
  { id: 2, lot_id: 11, lot_no: 'B0910', exp_date: '2099-01-10', qty: '20' },
  { id: 3, lot_id: 12, lot_no: 'B1015', exp_date: '2099-06-15', qty: '300' },
  { id: 4, lot_id: null, lot_no: '', exp_date: null, qty: '40' },
  { id: 5, lot_id: 13, lot_no: 'B0503', exp_date: '2020-05-03', qty: '10' },
]

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/stock/balances') return Promise.resolve({ items: BALANCES, total: BALANCES.length })
    if (url === '/api/stock/lots') return Promise.resolve([{ id: 21, lot_no: 'A2612-07', exp_date: null }])
    return Promise.resolve({ items: [], total: 0 })
  })
})

function renderLot(
  line: StockDocLineDraft,
  {
    docType = STOCK_DOC_TYPE_CODE.ISSUE as number,
    canSeeStock = true,
    editable = true,
    supplierId = null as number | null,
    docLines = undefined as StockDocLineDraft[] | undefined,
  } = {},
) {
  const update = vi.fn()
  const ctx: StockDocLineFieldContext = {
    layout: getStockDocLineLayout(docType, [line], editable, false),
    editable,
    brands: [],
    units: [],
    rowLabel: 'dòng 1',
    entryOpen: false,
    onOpenEntry: vi.fn(),
    onCloseEntry: vi.fn(),
    update,
    lotWarehouseId: 5,
    canSeeStock,
    lotSupplierId: supplierId,
    docLines,
  }
  render(<QueryClientProvider client={new QueryClient()}>{renderStockDocLineField('lot', line, ctx)}</QueryClientProvider>)
  return update
}

const product = { product_id: 3, product_code: 'TP0001', product_name: 'Chai' }

describe('ô Lô của dòng phiếu (thiết kế lô 08 mục 3.2, 3.3)', () => {
  it('phiếu xuất: hộp đọc tồn theo hạn ở kho của phiếu, gộp cùng lô, chọn là người chọn', async () => {
    const user = userEvent.setup()
    const update = renderLot(emptyLine({ ...product, qty: 250 }))
    await user.click(screen.getByRole('button', { name: 'Lô dòng 1' }))
    const options = await screen.findAllByRole('option')
    expect(options.map((o) => o.textContent)).toEqual([
      expect.stringContaining('B0910'),
      expect.stringContaining('B1015'),
      expect.stringContaining('Không lô'),
      expect.stringContaining('B0503'),
    ])
    expect(options[0]).toHaveTextContent('Còn 120')
    expect(options[3]).toHaveTextContent('đã hết hạn')
    expect(apiGet).toHaveBeenCalledWith('/api/stock/balances', expect.objectContaining({
      params: expect.objectContaining({ warehouse_id: 5, product_id: 3, order: 'expiry', has_stock: 1 }),
    }))
    await user.click(options[1])
    expect(update).toHaveBeenCalledWith({ lot_id: 12, lot_no: 'B1015', lot_source: LOT_SOURCE.USER, exp_date: '2099-06-15' })
  })

  it('trừ số các dòng khác của phiếu đã lấy cùng lô khỏi Còn (rà N22, T6)', async () => {
    const user = userEvent.setup()
    const line = emptyLine({ ...product, qty: 5 })
    const others = [
      emptyLine({ ...product, qty: 30, lot_id: 11 }),
      //  Nhập theo đơn vị khác: 2 Thùng × 24 là 48 theo đơn vị tồn, không phải số 2 người gõ.
      emptyLine({ ...product, qty: 0, lot_id: 12, entry_unit_id: 4, entry_qty: 2, entry_factor: 24 }),
      //  Chưa chọn lô: máy chủ tự lấy lô hạn gần nhất, không trừ vào Không lô.
      emptyLine({ ...product, qty: 50, lot_id: null }),
      //  Người chọn hẳn Không lô thì mới trừ vào Không lô.
      emptyLine({ ...product, qty: 15, lot_id: null, lot_source: LOT_SOURCE.USER }),
      emptyLine({ product_id: 9, product_code: 'KHAC', product_name: 'Mã khác', qty: 7, lot_id: 11 }),
    ]
    renderLot(line, { docLines: [line, ...others] })
    await user.click(screen.getByRole('button', { name: 'Lô dòng 1' }))
    const options = await screen.findAllByRole('option')
    expect(options[0]).toHaveTextContent('Còn 90')
    expect(options[1]).toHaveTextContent('Còn 252')
    expect(options[2]).toHaveTextContent('Còn 25')
  })

  it('người thiếu quyền xem tồn: hộp chỉ gợi ý số lô, không hiện số còn', async () => {
    const user = userEvent.setup()
    renderLot(emptyLine({ ...product, qty: 5 }), { canSeeStock: false })
    await user.click(screen.getByRole('button', { name: 'Lô dòng 1' }))
    expect(await screen.findByRole('option', { name: /A2612-07/ })).not.toHaveTextContent('Còn')
    expect(apiGet.mock.calls.some(([url]) => url === '/api/stock/balances')).toBe(false)
  })

  //  S-LO (A1 soát dev 22/12): nhãn *máy chọn* đứng cạnh số lô làm số lô chỉ còn *DE...*, hai lô nhìn giống nhau.
  it('puts the auto label under the lot number, next to the expiry date, and gives the full number on hover', () => {
    renderLot(emptyLine({ ...product, qty: 5, lot_id: 11, lot_no: 'DEMO-L01', exp_date: '2099-01-10', lot_source: LOT_SOURCE.AUTO }))
    const button = screen.getByRole('button', { name: 'Lô dòng 1' })
    expect(button).toHaveTextContent(/^DEMO-L01$/)
    expect(screen.getByTitle('DEMO-L01')).toBeInTheDocument()
    expect(screen.getByText('máy chọn').parentElement).toHaveTextContent('10/01/2099')
  })

  it('chọn Không lô cũng là người chọn: gửi lên lot_source 1 để máy không chọn lại', async () => {
    const user = userEvent.setup()
    const line = emptyLine({ ...product, qty: 5, lot_id: 11, lot_no: 'B0910', lot_source: LOT_SOURCE.AUTO })
    const update = renderLot(line, { canSeeStock: false })
    expect(screen.getByText('máy chọn')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /Lô dòng 1/ }))
    await screen.findByRole('option', { name: /A2612-07/ })
    await user.click(screen.getByRole('button', { name: 'Không lô' }))
    const picked = update.mock.calls[0][0]
    expect(picked).toEqual({ lot_id: null, lot_no: '', lot_source: LOT_SOURCE.USER, exp_date: null })
    const header = emptyHeader(STOCK_DOC_TYPE_CODE.ISSUE, '2026-12-21')
    const payload = buildDocPayload(header, [{ ...line, ...picked }], false) as { lines: Record<string, unknown>[] }
    expect(payload.lines[0]).toMatchObject({ lot_id: null, lot_source: LOT_SOURCE.USER })
  })

  it('phiếu nhập: gõ số lô mới, ghi hạn dùng, bấm Tạo lô', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue({ id: 30, lot_no: 'N2612-01', exp_date: null })
    const update = renderLot(emptyLine({ ...product, qty: 10 }), { docType: STOCK_DOC_TYPE_CODE.RECEIPT })
    await user.click(screen.getByRole('button', { name: 'Lô dòng 1' }))
    await screen.findByRole('option', { name: /A2612-07/ })
    await user.type(screen.getByLabelText('Số lô'), ' N2612-01 ')
    await user.click(screen.getByRole('button', { name: /Tạo lô N2612-01/ }))
    await waitFor(() => expect(update).toHaveBeenCalled())
    expect(apiPost).toHaveBeenCalledWith(
      '/api/stock/lots',
      { product_id: 3, supplier_id: null, lot_no: 'N2612-01', mfg_date: null, exp_date: null },
      expect.anything(),
    )
    expect(update).toHaveBeenCalledWith({ lot_id: 30, lot_no: 'N2612-01', lot_source: LOT_SOURCE.USER, exp_date: null })
  })

  it('phiếu nhập có đối tác: gợi ý chỉ lô của nhà cung cấp đó; cùng số lô của nhà cung cấp khác vẫn tạo được lô mới', async () => {
    const user = userEvent.setup()
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/lots'
          ? [
              { id: 21, lot_no: 'A2612-07', exp_date: null, supplier_id: 7 },
              { id: 22, lot_no: 'N2612-01', exp_date: null, supplier_id: 9 },
              { id: 23, lot_no: 'K0101', exp_date: null, supplier_id: null },
            ]
          : { items: [], total: 0 },
      ),
    )
    apiPost.mockResolvedValue({ id: 30, lot_no: 'N2612-01', exp_date: null })
    renderLot(emptyLine({ ...product, qty: 10 }), { docType: STOCK_DOC_TYPE_CODE.RECEIPT, supplierId: 7 })
    await user.click(screen.getByRole('button', { name: 'Lô dòng 1' }))
    await screen.findByRole('option', { name: /A2612-07/ })
    expect(screen.getAllByRole('option')).toHaveLength(1)
    await user.type(screen.getByLabelText('Số lô'), 'N2612-01')
    await user.click(screen.getByRole('button', { name: /Tạo lô N2612-01/ }))
    await waitFor(() => expect(apiPost).toHaveBeenCalled())
    expect(apiPost.mock.calls[0][1]).toMatchObject({ product_id: 3, supplier_id: 7, lot_no: 'N2612-01' })
  })

  it('dòng theo ĐMH giữ lô của màn nhận hàng: chỉ xem, kèm hạn dùng', () => {
    renderLot(
      emptyLine({ ...product, qty: 10, lot_id: 11, lot_no: 'B0910', exp_date: '2020-01-01', preserved: { source_line_id: 9 } }),
      { docType: STOCK_DOC_TYPE_CODE.RECEIPT },
    )
    expect(screen.queryByRole('button', { name: /Lô dòng 1/ })).toBeNull()
    expect(screen.getByText('B0910')).toBeInTheDocument()
    expect(screen.getByText('01/01/2020 (đã hết hạn)')).toBeInTheDocument()
  })
})
