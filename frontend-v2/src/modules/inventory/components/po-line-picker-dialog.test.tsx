import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import type { PoLine } from '../types/po-line'
import type { StockDocHeaderDraft, StockDocLineDraft } from '../types/stock-doc'
import { emptyHeader, emptyLine } from '../utils/stock-doc-form'
import { PoLinePickerDialog } from './po-line-picker-dialog'

const apiGet = vi.fn()
const apiPost = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), warning: vi.fn(), error: vi.fn() } }))

const LINE_45: PoLine = {
  po_id: 45,
  po_code: 'PO00045',
  supplier_id: 501,
  supplier_name: 'Bao bì Phương Nam',
  po_item_id: 7,
  product_id: 900,
  product_code: 'VT001',
  product_name: 'Hộp giấy',
  unit: 'Thùng',
  warehouse_code: 'GCBD',
  qty_order: 100,
  deliveries: [
    {
      id: 31,
      delivery_no: 1,
      effective_warehouse_code: 'GCBD',
      po_unit: 'Thùng',
      ship_qty: 100,
      received_qty: 40,
      created_source: 1,
      created_source_label: 'Kế hoạch',
    },
  ],
}
const LINE_46: PoLine = { ...LINE_45, po_id: 46, po_code: 'PO00046', po_item_id: 8, deliveries: [] }

/** Máy chủ trả `unit_plan` cho dòng và từng lần giao (đơn vị tồn của mã, hệ số gợi ý). */
function withPlan(line: PoLine, stockUnit: string, suggested: number | null): PoLine {
  const plan = (poUnit: string) => ({
    po_unit: poUnit,
    stock_unit: stockUnit,
    needs_factor: stockUnit.toLowerCase() !== poUnit.toLowerCase(),
    suggested_factor: suggested,
  })
  return {
    ...line,
    unit_plan: plan(line.unit),
    deliveries: line.deliveries.map((d) => ({ ...d, unit_plan: plan(d.po_unit) })),
  }
}

function routeApi(stockUnit = 'Thùng', suggested: number | null = null) {
  apiGet.mockImplementation((url: string, config?: { params?: { po_id?: number } }) => {
    if (url === '/api/stock/po-lines') {
      const items = [LINE_45, LINE_46]
        .map((line) => withPlan(line, stockUnit, suggested))
        .filter((line) => !config?.params?.po_id || line.po_id === config.params.po_id)
      return Promise.resolve({ total: items.length, items })
    }
    return Promise.resolve({ items: [], total: 0 })
  })
}

function renderPicker(header: Partial<StockDocHeaderDraft> = {}, lines: StockDocLineDraft[] = [], docType: number = STOCK_DOC_TYPE_CODE.RECEIPT) {
  const onAdd = vi.fn()
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <PoLinePickerDialog
        open
        onOpenChange={vi.fn()}
        docType={docType}
        header={{ ...emptyHeader(docType, '2026-12-12'), company_id: 2, warehouse_id: 32, ...header }}
        lines={lines}
        units={[
          { id: 1, name: 'Cái' },
          { id: 2, name: 'Thùng' },
        ]}
        onAdd={onAdd}
      />
    </QueryClientProvider>,
  )
  return onAdd
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  routeApi()
})

describe('PoLinePickerDialog', () => {
  it('asks the server for lines of the document company only', async () => {
    renderPicker()
    await screen.findByRole('button', { name: 'PO00045' })
    const call = apiGet.mock.calls.find(([url]) => url === '/api/stock/po-lines')
    expect(call?.[1]).toMatchObject({ params: { company_id: 2, page: 1 } })
  })

  it('adds a line pointing at the delivery with the missing quantity, and sets the order as source', async () => {
    const onAdd = renderPicker()
    await userEvent.click(await screen.findByRole('button', { name: 'PO00045' }))
    expect(screen.getByLabelText(/Số lượng/)).toHaveValue('60')
    await userEvent.click(screen.getByRole('button', { name: 'Thêm vào phiếu' }))
    await waitFor(() => expect(onAdd).toHaveBeenCalledTimes(1))
    const [patch, line] = onAdd.mock.calls[0]
    //  Phiếu nhập có ô nhà cung cấp: điền NCC của đơn theo `supplier_id` máy chủ trả.
    expect(patch).toEqual({ source_type: 1, source_id: 45, source_code: 'PO00045', partner_id: 501 })
    expect(line).toMatchObject({ product_id: 900, qty: 60, unit_cost: null, preserved: { source_line_id: 31 } })
    expect(apiPost).not.toHaveBeenCalled()
    //  Đơn vị tồn lấy từ `unit_plan` của máy chủ: không gọi API mã hàng (đòi quyền product.read).
    expect(apiGet.mock.calls.some(([url]) => String(url).startsWith('/api/products'))).toBe(false)
  })

  it('creates a new unplanned delivery first when the user picks Lan nhan moi', async () => {
    apiPost.mockResolvedValue({ ...LINE_45.deliveries[0], id: 77, delivery_no: 2, ship_qty: 0, received_qty: 0 })
    const onAdd = renderPicker()
    await userEvent.click(await screen.findByRole('button', { name: 'PO00046' }))
    //  Dòng không có lần giao nào: mặc định là lần nhận mới, số 0 phải gõ.
    await userEvent.type(screen.getByLabelText(/Số lượng/), '5')
    await userEvent.tab()
    await userEvent.click(screen.getByRole('button', { name: 'Thêm vào phiếu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/stock/po-lines/8/deliveries', { warehouse_id: 32 }))
    await waitFor(() => expect(onAdd).toHaveBeenCalledTimes(1))
    expect(onAdd.mock.calls[0][1]).toMatchObject({ qty: 5, preserved: { source_line_id: 77 } })
  })

  it('asks for the factor when the PO unit differs from the stock unit and refuses to add without it', async () => {
    routeApi('Cái')
    const onAdd = renderPicker()
    await userEvent.click(await screen.findByRole('button', { name: 'PO00045' }))
    const factor = await screen.findByLabelText(/Hệ số: 1 Thùng = \? Cái/)
    await userEvent.click(screen.getByRole('button', { name: 'Thêm vào phiếu' }))
    expect(await screen.findByText('Nhập hệ số: 1 Thùng bằng bao nhiêu Cái')).toBeInTheDocument()
    expect(onAdd).not.toHaveBeenCalled()
    await userEvent.type(factor, '24')
    await userEvent.tab()
    await userEvent.click(screen.getByRole('button', { name: 'Thêm vào phiếu' }))
    await waitFor(() => expect(onAdd).toHaveBeenCalledTimes(1))
    expect(onAdd.mock.calls[0][1]).toMatchObject({ qty: 1440, entry_unit_id: 2, entry_qty: 60, entry_factor: 24 })
  })

  it('prefills the server-suggested factor and says where it came from', async () => {
    routeApi('Cái', 12)
    renderPicker()
    await userEvent.click(await screen.findByRole('button', { name: 'PO00045' }))
    expect(await screen.findByLabelText(/Hệ số: 1 Thùng = \? Cái/)).toHaveValue('12')
    expect(screen.getByText(/Hệ số gợi ý theo lần quy đổi trước/)).toBeInTheDocument()
  })

  it('shows only lines of the order the document already follows, filtered by the server before paging', async () => {
    renderPicker({ source_type: 1, source_id: 45, source_code: 'PO00045' }, [emptyLine({ product_id: 900, preserved: { source_line_id: 31 } })])
    await screen.findByRole('button', { name: 'PO00045' })
    expect(screen.queryByRole('button', { name: 'PO00046' })).toBeNull()
    expect(screen.getByText(/Phiếu đang theo đơn PO00045/)).toBeInTheDocument()
    const call = apiGet.mock.calls.find(([url]) => url === '/api/stock/po-lines')
    expect(call?.[1]).toMatchObject({ params: { company_id: 2, po_id: 45 } })
  })

  it('keeps a supplier the user already chose while the document follows the same order', async () => {
    const onAdd = renderPicker({ source_type: 1, source_id: 45, source_code: 'PO00045', partner_id: 9 })
    await userEvent.click(await screen.findByRole('button', { name: 'PO00045' }))
    await userEvent.click(screen.getByRole('button', { name: 'Thêm vào phiếu' }))
    await waitFor(() => expect(onAdd).toHaveBeenCalledTimes(1))
    expect(onAdd.mock.calls[0][0]).not.toHaveProperty('partner_id')
  })

  it('offers no new delivery on a supplier return', async () => {
    renderPicker({}, [], STOCK_DOC_TYPE_CODE.ISSUE)
    await userEvent.click(await screen.findByRole('button', { name: 'PO00045' }))
    expect(screen.getByLabelText(/Số lượng/)).toHaveValue('40')
    await userEvent.click(screen.getByRole('combobox', { name: 'Lần giao' }))
    const listbox = await screen.findByRole('listbox')
    expect(within(listbox).queryByText(/Lần nhận mới/)).toBeNull()
  })

  it('shows no price anywhere', async () => {
    renderPicker()
    await userEvent.click(await screen.findByRole('button', { name: 'PO00045' }))
    expect(screen.queryByText(/đơn giá|thành tiền|tỷ giá/i)).toBeNull()
  })
})
