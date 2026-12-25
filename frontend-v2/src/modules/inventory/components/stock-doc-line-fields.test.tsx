import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import { apiGet } from '@/core/api'
import type { ProductBrandOption } from '../api/stock-catalog-api'
import { emptyLine, type LineStockView } from '../utils/stock-doc-form'
import type { ReceiptRouteLine } from '../types/stock-doc'
import { LOT_SOURCE } from '../types/stock-lot'
import {
  buildStockDocLineColumns,
  getStockDocLineLayout,
  renderStockDocLineField,
  type StockDocLineFieldContext,
} from './stock-doc-line-fields'

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
//  Ô chọn mã thay bằng hai nút chọn sẵn: mã B chưa có thương hiệu, mã C thương hiệu ABA (id 4). Chỉ cần xem dòng nhận gì.
vi.mock('./stock-product-picker', () => ({
  StockProductPicker: ({ onPick }: { onPick: (p: Record<string, unknown>) => void }) => (
    <>
      <button type="button" onClick={() => onPick({ id: 2, code: 'VT002', name: 'Mã B', unit: 'cái', brand_id: null })}>
        Chọn mã B
      </button>
      <button type="button" onClick={() => onPick({ id: 3, code: 'VT003', name: 'Mã C', unit: 'cái', brand_id: 4 })}>
        Chọn mã C
      </button>
    </>
  ),
}))

const BRANDS: ProductBrandOption[] = [
  { id: 1, code: 'DEGO', name: 'DEGO' },
  { id: 4, code: 'ABA', name: 'ABA' },
]

function renderCell(
  key: string,
  line = emptyLine(),
  stock?: LineStockView,
  {
    docType = STOCK_DOC_TYPE_CODE.RECEIPT as number,
    editable = true,
    brands = [] as ProductBrandOption[],
  } = {},
) {
  const update = vi.fn()
  const ctx: StockDocLineFieldContext = {
    layout: getStockDocLineLayout(docType, [line], editable, false),
    editable,
    brands,
    units: [],
    rowLabel: 'dòng 1',
    entryOpen: true,
    onOpenEntry: vi.fn(),
    onCloseEntry: vi.fn(),
    update,
    stock,
  }
  render(<QueryClientProvider client={new QueryClient()}>{renderStockDocLineField(key, line, ctx)}</QueryClientProvider>)
  return update
}

const linked = emptyLine({ product_id: 900, product_code: 'VT001', product_name: 'Hộp giấy', preserved: { source_line_id: 31 } })

describe('PO-linked line on a draft receipt (doc Kho 03 section 6.3)', () => {
  it('lets nobody type a price: the server fills the PO price at confirm time', () => {
    renderCell('unit_cost', linked)
    expect(screen.getByText('Giá ĐMH, máy điền lúc xác nhận')).toBeInTheDocument()
    expect(screen.queryByRole('textbox')).toBeNull()
  })

  it('hides the entry unit price input too', () => {
    renderCell('entry_unit_cost', linked)
    expect(screen.queryByRole('textbox')).toBeNull()
  })

  it('locks the product, since changing it would break the link with the delivery', () => {
    renderCell('product', linked)
    expect(screen.getByText('VT001')).toBeInTheDocument()
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(screen.queryByRole('button')).toBeNull()
  })

  it('shows the price of a free line on a draft as read-only text, no input (D19)', () => {
    renderCell('unit_cost', emptyLine({ product_id: 5, unit_cost: 4200 }))
    expect(screen.queryByLabelText('Đơn giá dòng 1')).not.toBeInTheDocument()
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument()
    expect(screen.getByText('4.200')).toBeInTheDocument()
  })

  it('has no VAT input on a draft either (D19)', () => {
    renderCell('vat_rate', emptyLine({ product_id: 5, vat_rate: 8 }))
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument()
    expect(screen.getByText('8%')).toBeInTheDocument()
  })
})

describe('receipt price updated from the PO (D19, price_updated_at)', () => {
  const posted = (over: Parameters<typeof emptyLine>[0]) => emptyLine({ product_id: 5, qty: 10, ...over })

  it('shows the current unit price and keeps the receipt price in small text below', () => {
    renderCell('unit_cost', posted({ unit_cost: 4200, current_unit_cost: 4500 }))
    expect(screen.getByText('4.500')).toBeInTheDocument()
    expect(screen.getByText('lúc nhập 4.200')).toBeInTheDocument()
  })

  it('shows the current amount and keeps the receipt amount below', () => {
    renderCell('amount', posted({ unit_cost: 4200, amount: 42000, current_unit_cost: 4500, current_amount: 45000 }))
    expect(screen.getByText('45.000')).toBeInTheDocument()
    expect(screen.getByText('lúc nhập 42.000')).toBeInTheDocument()
  })

  it('shows one price only when the price did not change', () => {
    renderCell('unit_cost', posted({ unit_cost: 4200, current_unit_cost: 4200 }))
    expect(screen.getByText('4.200')).toBeInTheDocument()
    expect(screen.queryByText(/lúc nhập/)).not.toBeInTheDocument()
  })

  it('shows nothing, not a zero, when the server hides the money', () => {
    renderCell('amount', posted({ unit_cost: null, amount: null, current_unit_cost: null, current_amount: null }))
    expect(screen.queryByText(/^0$|lúc nhập|kế toán/)).not.toBeInTheDocument()
  })
})

describe('stock before / after from the preview (hidden as null since aaf2b15b9)', () => {
  const hidden: LineStockView = { before: null, after: null, shortage: 0 }

  it('writes a dash, not 0, and reports no shortage', () => {
    renderCell('qty_before', emptyLine(), hidden)
    renderCell('qty_after', emptyLine(), hidden)
    expect(screen.getAllByText('—')).toHaveLength(2)
    expect(screen.getAllByTitle('Không có quyền xem tồn kho này')).toHaveLength(2)
    expect(screen.queryByText(/thiếu/)).not.toBeInTheDocument()
  })

  it('still flags a real shortage', () => {
    renderCell('qty_after', emptyLine(), { before: 3, after: -2, shortage: 2 })
    expect(screen.getByText(/thiếu 2/)).toBeInTheDocument()
    expect(screen.queryByTitle('Không có quyền xem tồn kho này')).not.toBeInTheDocument()
  })
})

describe('count line whose book quantity the server hides (null on a saved line)', () => {
  const hiddenBook = emptyLine({ id: 41, is_count_line: true, book_qty: null, counted_qty: 7 })

  it('writes a dash with the hover sentence in Tồn sổ, and leaves the difference blank', () => {
    renderCell('book_qty', hiddenBook)
    expect(screen.getByTitle('Không có quyền xem tồn kho này')).toHaveTextContent('—')
    renderCell('qty', hiddenBook)
    expect(screen.queryByText(/Lưu để tính|^0$|^-7$/)).not.toBeInTheDocument()
  })

  it('still shows the book quantity and the difference when the server sends them', () => {
    renderCell('book_qty', { ...hiddenBook, book_qty: 10 })
    renderCell('qty', { ...hiddenBook, book_qty: 10 })
    expect(screen.getByText('10')).toBeInTheDocument()
    expect(screen.getByText('-3')).toBeInTheDocument()
    expect(screen.queryByTitle('Không có quyền xem tồn kho này')).not.toBeInTheDocument()
  })

  it('keeps Lưu để tính for a new count line not saved yet', () => {
    renderCell('qty', emptyLine({ is_count_line: true, book_qty: null, counted_qty: 7 }))
    expect(screen.getByText('Lưu để tính')).toBeInTheDocument()
  })
})

describe('brand cell under the new brand rule (product brand, else DEGO)', () => {
  it('receipt draft left blank: the hint is the empty item, no Dùng chung, and another brand can be picked', async () => {
    const user = userEvent.setup()
    const update = renderCell('brand', emptyLine({ brand_id: null }), undefined, { brands: BRANDS })
    const select = screen.getByRole('combobox', { name: 'Thương hiệu dòng 1' })
    expect(select).toHaveTextContent('Theo mã (chưa có thì DEGO)')
    await user.click(select)
    const options = await screen.findAllByRole('option')
    expect(options.map((o) => o.textContent)).toEqual(['Theo mã (chưa có thì DEGO)', 'DEGO', 'ABA'])
    await user.click(screen.getByRole('option', { name: 'ABA' }))
    expect(update).toHaveBeenCalledWith({ brand_id: 4 })
  })

  it('picking the hint item sends brand_id null, never 0 or an empty string', async () => {
    const user = userEvent.setup()
    const update = renderCell('brand', emptyLine({ brand_id: 1 }), undefined, { brands: BRANDS })
    await user.click(screen.getByRole('combobox', { name: 'Thương hiệu dòng 1' }))
    await user.click(await screen.findByRole('option', { name: 'Theo mã (chưa có thì DEGO)' }))
    expect(update).toHaveBeenCalledWith({ brand_id: null })
  })

  it('confirmed receipt with no brand (stock went to the empty brand): Chưa có thương hiệu, not the hint', () => {
    renderCell('brand', emptyLine({ id: 9, brand_id: null }), undefined, { editable: false })
    expect(screen.getByText('Chưa có thương hiệu')).toBeInTheDocument()
    expect(screen.queryByText(/Theo mã|DEGO/)).not.toBeInTheDocument()
  })

  it('issue line on an old stock row without brand: Chưa có thương hiệu', () => {
    renderCell('brand', emptyLine({ brand_id: null }), undefined, { docType: STOCK_DOC_TYPE_CODE.ISSUE, editable: false })
    expect(screen.getByText('Chưa có thương hiệu')).toBeInTheDocument()
    expect(screen.queryByText(/Dùng chung|DEGO/)).not.toBeInTheDocument()
  })

  it('receipt: switching to a product without brand clears the brand of the previous product', async () => {
    const user = userEvent.setup()
    const update = renderCell('product', emptyLine({ product_id: 1, product_code: 'VT001', brand_id: 4 }))
    await user.click(screen.getByRole('button', { name: 'Chọn mã B' }))
    expect(update).toHaveBeenCalledWith(expect.objectContaining({ product_id: 2, brand_id: null }))
  })

  it('issue: a product without brand defaults to DEGO from the catalog, since its stock sits on the DEGO line', async () => {
    const user = userEvent.setup()
    const update = renderCell('product', emptyLine({ product_id: 1, product_code: 'VT001', brand_id: 4 }), undefined, {
      docType: STOCK_DOC_TYPE_CODE.ISSUE,
      brands: BRANDS,
    })
    await user.click(screen.getByRole('button', { name: 'Chọn mã B' }))
    expect(update).toHaveBeenCalledWith(expect.objectContaining({ product_id: 2, brand_id: 1 }))
  })

  it('transfer: a product with its own brand takes that brand, not DEGO', async () => {
    const user = userEvent.setup()
    const update = renderCell('product', emptyLine({ product_id: 1, product_code: 'VT001', brand_id: 1 }), undefined, {
      docType: STOCK_DOC_TYPE_CODE.TRANSFER,
      brands: BRANDS,
    })
    await user.click(screen.getByRole('button', { name: 'Chọn mã C' }))
    expect(update).toHaveBeenCalledWith(expect.objectContaining({ product_id: 3, brand_id: 4 }))
  })

  it('adjustment: without the brand catalog (no product.read) the brand stays empty instead of guessing an id', async () => {
    const user = userEvent.setup()
    const update = renderCell('product', emptyLine({ product_id: 1, product_code: 'VT001', brand_id: 4 }), undefined, {
      docType: STOCK_DOC_TYPE_CODE.ADJUSTMENT,
    })
    await user.click(screen.getByRole('button', { name: 'Chọn mã B' }))
    expect(update).toHaveBeenCalledWith(expect.objectContaining({ product_id: 2, brand_id: null }))
  })

  it('issue: Chưa có thương hiệu stays pickable for old stock lines without brand', async () => {
    const user = userEvent.setup()
    const update = renderCell('brand', emptyLine({ brand_id: 1 }), undefined, { docType: STOCK_DOC_TYPE_CODE.ISSUE, brands: BRANDS })
    await user.click(screen.getByRole('combobox', { name: 'Thương hiệu dòng 1' }))
    const options = await screen.findAllByRole('option')
    expect(options.map((o) => o.textContent)).toEqual(['Chưa có thương hiệu', 'DEGO', 'ABA'])
    await user.click(screen.getByRole('option', { name: 'Chưa có thương hiệu' }))
    expect(update).toHaveBeenCalledWith({ brand_id: null })
  })

  it('transfer: the empty item of the receiving brand reads Giữ thương hiệu nguồn', async () => {
    const user = userEvent.setup()
    renderCell('to_brand', emptyLine({ brand_id: null, to_brand_id: null }), undefined, {
      docType: STOCK_DOC_TYPE_CODE.TRANSFER,
      brands: BRANDS,
    })
    const select = screen.getByRole('combobox', { name: 'Thương hiệu nhận dòng 1' })
    expect(select).toHaveTextContent('Giữ thương hiệu nguồn')
    await user.click(select)
    expect(await screen.findByRole('option', { name: 'Giữ thương hiệu nguồn' })).toBeInTheDocument()
  })
})

describe('receipt placed at a physical site (bao-CR-810, plan 261216)', () => {
  function renderRouted(
    key: string,
    line: ReturnType<typeof emptyLine>,
    route?: ReceiptRouteLine,
    docType: number = STOCK_DOC_TYPE_CODE.RECEIPT,
    routing = true,
  ) {
    const update = vi.fn()
    const layout = getStockDocLineLayout(docType, [line], true, false, false, false, true)
    const ctx: StockDocLineFieldContext = {
      layout,
      editable: true,
      brands: [],
      units: [],
      rowLabel: 'dòng 1',
      entryOpen: false,
      onOpenEntry: vi.fn(),
      onCloseEntry: vi.fn(),
      update,
      route,
      routing,
    }
    render(<QueryClientProvider client={new QueryClient()}>{renderStockDocLineField(key, line, ctx)}</QueryClientProvider>)
    return { update, layout }
  }
  const NL: ReceiptRouteLine = {
    index: 0,
    product_id: 7,
    warehouse_id: 11,
    warehouse_code: 'DCT-NL',
    warehouse_name: 'Nguyên liệu',
    sub_kind: 1,
    uses_stock_ledger: true,
    error: '',
  }
  const picked = emptyLine({ product_id: 7, product_code: 'NL0012' })

  it('adds the read-only Vào ngăn column right after Tình trạng hàng, only for receipts', () => {
    const keys = buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.RECEIPT, [], true, false, false, false, true)).map(
      (c) => c.key,
    )
    expect(keys.slice(keys.indexOf('condition'), keys.indexOf('condition') + 2)).toEqual(['condition', 'target_sub'])
    for (const docType of [STOCK_DOC_TYPE_CODE.ISSUE, STOCK_DOC_TYPE_CODE.TRANSFER, STOCK_DOC_TYPE_CODE.ADJUSTMENT]) {
      const other = buildStockDocLineColumns(getStockDocLineLayout(docType, [], true, false, false, false, true)).map((c) => c.key)
      expect(other).not.toContain('target_sub')
    }
    expect(buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.RECEIPT, [], true, false)).map((c) => c.key)).not.toContain(
      'target_sub',
    )
  })

  it('shows the sub the server picked', () => {
    renderRouted('target_sub', picked, NL)
    expect(screen.getByText('Nguyên liệu')).toBeInTheDocument()
  })

  it('shows the server error in red on the line itself when the site lacks the needed sub', () => {
    renderRouted('target_sub', picked, { ...NL, warehouse_id: null, warehouse_name: '', error: 'Kho Dego Cần Thơ chưa có kho con Lỗi' })
    expect(screen.getByRole('alert')).toHaveTextContent('Kho Dego Cần Thơ chưa có kho con Lỗi')
  })

  it('reads Đang xếp while waiting, and nothing before a product is picked', () => {
    renderRouted('target_sub', picked)
    expect(screen.getByText('Đang xếp')).toBeInTheDocument()
    const { container } = render(<>{renderStockDocLineField('target_sub', emptyLine(), {} as StockDocLineFieldContext)}</>)
    expect(container).toBeEmptyDOMElement()
  })

  it('shows a dash, not Đang xếp forever, when the screen cannot ask the server (no stock_doc.create)', () => {
    renderRouted('target_sub', picked, undefined, STOCK_DOC_TYPE_CODE.RECEIPT, false)
    expect(screen.getByText('—')).toBeInTheDocument()
    expect(screen.queryByText('Đang xếp')).toBeNull()
  })

  //  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 4): bỏ cả Chờ kiểm, chỉ còn Dùng được và Lỗi.
  it('offers only Dùng được and Lỗi in the condition select and sends the code picked', async () => {
    const user = userEvent.setup()
    const { update } = renderRouted('condition', picked)
    await user.click(screen.getByRole('combobox', { name: 'Tình trạng hàng dòng 1' }))
    const options = await screen.findAllByRole('option')
    expect(options.map((o) => o.textContent)).toEqual(['Dùng được', 'Lỗi'])
    await user.click(screen.getByRole('option', { name: 'Lỗi' }))
    expect(update).toHaveBeenCalledWith({ condition: 2 })
  })

  it('keeps an old Chờ kiểm value on the line so the cell does not go blank', async () => {
    const user = userEvent.setup()
    renderRouted('condition', { ...picked, condition: 4 })
    await user.click(screen.getByRole('combobox', { name: 'Tình trạng hàng dòng 1' }))
    expect((await screen.findAllByRole('option')).map((o) => o.textContent)).toEqual(['Dùng được', 'Lỗi', 'Chờ kiểm'])
  })

  it('adds a read-only Loại mã column before Đơn vị on a routed receipt, and shows the role the server sent', () => {
    const keys = buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.RECEIPT, [], true, false, false, false, true)).map(
      (c) => c.key,
    )
    expect(keys).toContain('item_role')
    expect(buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.RECEIPT, [], true, false)).map((c) => c.key)).not.toContain(
      'item_role',
    )
    renderRouted('item_role', picked, { ...NL, item_role: 2, item_role_label: 'Nguyên liệu', item_group: 'Hương liệu' })
    expect(screen.getByText('Nguyên liệu')).toBeInTheDocument()
  })

  it('keeps all four conditions for a receipt at a legacy warehouse', async () => {
    const user = userEvent.setup()
    renderCell('condition', picked)
    await user.click(screen.getByRole('combobox', { name: 'Tình trạng hàng dòng 1' }))
    expect((await screen.findAllByRole('option')).length).toBe(4)
  })
})

/**
 * Plan 261219: phiếu xuất / chuyển / điều chỉnh có ô Lấy từ ở đầu phiếu, cả phiếu một ngăn, máy chủ ghi tình trạng dòng theo
 * ngăn đó. Ô Tình trạng ở dòng thành chỉ xem; phiếu nhập giữ ô chọn (một lần nhận có cả hàng đạt và hàng lỗi).
 */
describe('condition cell follows the doc source bin outside receipts', () => {
  const others = [STOCK_DOC_TYPE_CODE.ISSUE, STOCK_DOC_TYPE_CODE.TRANSFER, STOCK_DOC_TYPE_CODE.ADJUSTMENT]

  it.each(others)('doc type %i: a saved line shows the server condition as text, no select', (docType) => {
    renderCell('condition', emptyLine({ id: 5, product_id: 7, condition: 2 }), undefined, { docType })
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(screen.getByText('Lỗi')).toBeInTheDocument()
  })

  it.each(others)('doc type %i: an unsaved line says it follows Lấy từ instead of guessing Dùng được', (docType) => {
    renderCell('condition', emptyLine({ product_id: 7 }), undefined, { docType })
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(screen.getByText('Theo ô Lấy từ')).toBeInTheDocument()
    expect(screen.queryByText('Dùng được')).toBeNull()
  })

  it('a receipt keeps the condition select', () => {
    renderCell('condition', emptyLine({ product_id: 7 }))
    expect(screen.getByRole('combobox', { name: 'Tình trạng hàng dòng 1' })).toBeInTheDocument()
  })
})

/** A1 chốt 19/12/2026 (phương án A): Tình trạng nhận của phiếu chuyển cũng chỉ xem, máy chủ ghi theo ngăn đến. */
describe('to_condition cell on a transfer follows the target bin', () => {
  it('a saved line shows the server value as text, no select', () => {
    renderCell('to_condition', emptyLine({ id: 5, product_id: 7, condition: 1, to_condition: 2 }), undefined, {
      docType: STOCK_DOC_TYPE_CODE.TRANSFER,
    })
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(screen.getByText('Lỗi')).toBeInTheDocument()
  })

  it('an unsaved line says it follows the target bin', () => {
    renderCell('to_condition', emptyLine({ product_id: 7 }), undefined, { docType: STOCK_DOC_TYPE_CODE.TRANSFER })
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(screen.getByText('Theo ngăn đến')).toBeInTheDocument()
  })

  it('a saved line with no to_condition reads the sending condition, not blank', () => {
    renderCell('to_condition', emptyLine({ id: 5, product_id: 7, condition: 2, to_condition: null }), undefined, {
      docType: STOCK_DOC_TYPE_CODE.TRANSFER,
      editable: false,
    })
    expect(screen.getByText('Lỗi')).toBeInTheDocument()
  })
})

/** Ô Số seri của dòng phiếu (thiết kế 08 mục 3.6, hợp đồng seri P1, P3, P4, N4). */
describe('serial cell on a doc line', () => {
  const issueLine = emptyLine({ id: 3, product_id: 7, product_code: 'VT01', qty: 2 })

  function renderSerials(
    line = issueLine,
    { docType = STOCK_DOC_TYPE_CODE.ISSUE as number, editable = true, route }: { docType?: number; editable?: boolean; route?: ReceiptRouteLine } = {},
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
      route,
    }
    render(<QueryClientProvider client={new QueryClient()}>{renderStockDocLineField('serials', line, ctx)}</QueryClientProvider>)
    return update
  }

  const columnKeys = (docType: number, lines = [issueLine], editable = true) =>
    buildStockDocLineColumns(getStockDocLineLayout(docType, lines, editable, false)).map((c) => c.key)

  it('adds the Số seri column right after Lô on an editable doc', () => {
    const keys = columnKeys(STOCK_DOC_TYPE_CODE.ISSUE)
    expect(keys[keys.indexOf('lot') + 1]).toBe('serials')
  })

  it('has no serial column on a stock count, nor on a read-only doc without any serial', () => {
    const count = emptyLine({ id: 4, product_id: 7, is_count_line: true, book_qty: 5 })
    expect(columnKeys(STOCK_DOC_TYPE_CODE.ADJUSTMENT, [count])).not.toContain('serials')
    expect(columnKeys(STOCK_DOC_TYPE_CODE.ISSUE, [issueLine], false)).not.toContain('serials')
    expect(columnKeys(STOCK_DOC_TYPE_CODE.ISSUE, [{ ...issueLine, serial_nos: ['SN-1'] }], false)).toContain('serials')
  })

  it('has no serial column on a two-step transfer (T1: the receiving step does not carry serials)', () => {
    const layout = getStockDocLineLayout(STOCK_DOC_TYPE_CODE.TRANSFER, [issueLine], true, false, false, false, false, true)
    expect(buildStockDocLineColumns(layout).map((c) => c.key)).not.toContain('serials')
  })

  it('saves what was scanned and marks the line so the list is sent (P4)', async () => {
    const update = renderSerials()
    await userEvent.click(screen.getByRole('button', { name: 'Số seri dòng 1' }))
    await userEvent.type(screen.getByLabelText('Quét mã vạch'), 'SN-9{Enter}')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(update).toHaveBeenCalledWith({ serial_nos: ['SN-9'], serials_changed: true })
  })

  it('fills an empty Số thực with the number of serials, keeps a typed one (N23)', async () => {
    const update = renderSerials({ ...issueLine, qty: 0 })
    await userEvent.click(screen.getByRole('button', { name: 'Số seri dòng 1' }))
    await userEvent.type(screen.getByLabelText('Quét mã vạch'), 'SN-1{Enter}SN-2{Enter}')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(update).toHaveBeenCalledWith({ serial_nos: ['SN-1', 'SN-2'], serials_changed: true, qty: 2 })
  })

  it('keeps a typed Số thực when serials are saved (N23)', async () => {
    const update = renderSerials({ ...issueLine, qty: 5 })
    await userEvent.click(screen.getByRole('button', { name: 'Số seri dòng 1' }))
    await userEvent.type(screen.getByLabelText('Quét mã vạch'), 'SN-1{Enter}SN-2{Enter}')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(update).toHaveBeenCalledWith({ serial_nos: ['SN-1', 'SN-2'], serials_changed: true })
  })

  it('says how the machine picks lots for a line with serials, under the button and in the dialog (P1)', async () => {
    renderSerials({ ...issueLine, serial_nos: ['SN-1', 'SN-2'] })
    expect(screen.getByRole('button', { name: 'Số seri dòng 1' })).toHaveTextContent('2 seri')
    const note = 'Seri đã có lô thì lấy lô của seri; phần còn lại máy chia lô theo hạn dùng.'
    expect(screen.getByText(note)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Số seri dòng 1' }))
    expect(within(screen.getByRole('dialog')).getByText(note)).toBeInTheDocument()
  })

  it('does not repeat that note on a receipt line', () => {
    renderSerials({ ...issueLine, serial_nos: ['SN-1'] }, { docType: STOCK_DOC_TYPE_CODE.RECEIPT })
    expect(screen.queryByText(/phần còn lại máy chia lô/)).toBeNull()
  })

  it('offers no serial input when the receipt line goes to a sub without the stock ledger (N4)', () => {
    const route = {
      index: 0,
      product_id: 7,
      warehouse_id: 30,
      warehouse_code: 'K1',
      warehouse_name: 'Kho cũ',
      sub_kind: null,
      uses_stock_ledger: false,
      error: '',
    } as ReceiptRouteLine
    renderSerials(issueLine, { docType: STOCK_DOC_TYPE_CODE.RECEIPT, route })
    expect(screen.getByText('Kho chưa dùng sổ kho, không ghi seri')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Số seri dòng 1' })).toBeNull()
  })

  it('shows only the count on a read-only doc, no button', () => {
    renderSerials({ ...issueLine, serial_nos: ['SN-1', 'SN-2'] }, { editable: false })
    expect(screen.getByText('2 seri')).toBeInTheDocument()
    expect(screen.queryByRole('button')).toBeNull()
  })
})

/** Hộp chọn seri đang trong kho (thiết kế 08 mục 3.6, hợp đồng seri mục 4). */
describe('picking serials in stock for an outgoing line', () => {
  const line = emptyLine({ id: 3, product_id: 7, product_code: 'VT01', qty: 2, brand_id: 4, lot_id: 9, lot_source: LOT_SOURCE.USER, serial_nos: ['sn-1'] })
  const row = (id: number, serial: string) => ({
    id, serial_no: serial, status: 1, lot_no: 'L01', site_name: 'Kho A', warehouse_name: 'Dùng được',
  })
  const serialCalls = () => vi.mocked(apiGet).mock.calls.filter(([url]) => url === '/api/stock/serials')

  beforeEach(() => {
    vi.mocked(apiGet).mockClear()
    vi.mocked(apiGet).mockResolvedValue({ items: [row(1, 'SN-1'), row(2, 'SN-2'), row(3, 'SN-3')], total: 350 })
  })

  async function openBox({ docType = STOCK_DOC_TYPE_CODE.ISSUE as number, canSeeStock = true, used = line } = {}) {
    const update = vi.fn()
    const ctx: StockDocLineFieldContext = {
      layout: getStockDocLineLayout(docType, [used], true, false),
      editable: true,
      brands: [],
      units: [],
      rowLabel: 'dòng 1',
      entryOpen: false,
      onOpenEntry: vi.fn(),
      onCloseEntry: vi.fn(),
      update,
      lotWarehouseId: 5,
      stockCompanyId: 2,
      canSeeStock,
    }
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(<QueryClientProvider client={client}>{renderStockDocLineField('serials', used, ctx)}</QueryClientProvider>)
    await userEvent.click(screen.getByRole('button', { name: 'Số seri dòng 1' }))
    return update
  }

  it('asks only for serials in stock under the key of the line', async () => {
    await openBox()
    await screen.findByLabelText('Chọn seri SN-2')
    expect(serialCalls()[0][1]).toMatchObject({
      params: { company_id: 2, product_id: 7, warehouse_id: 5, brand_id: 4, lot_id: 9, owner_type: line.owner_type, owner_id: 0, status: 1, page: 1, page_size: 200 },
    })
    expect(screen.getByText(/Đang hiện 3 trong 350 seri/)).toBeInTheDocument()
  })

  it.each([
    ['any lot while nobody picked one', LOT_SOURCE.NONE, null, undefined],
    ['any lot when the machine picked the lot (T3: the lot follows the serials)', LOT_SOURCE.AUTO, 9, undefined],
    ['goods without lot once the user picked Không lô', LOT_SOURCE.USER, null, 0],
  ])('asks for unbranded goods and %s', async (_name, lot_source, lot_id, lotId) => {
    await openBox({ used: { ...line, brand_id: null, lot_id, lot_source } })
    await screen.findByLabelText('Chọn seri SN-2')
    const params = (serialCalls()[0][1] as { params: Record<string, unknown> }).params
    expect(params.brand_id).toBe(0)
    expect(params.lot_id).toBe(lotId)
  })

  it('ticks add, unticks remove, ignoring letter case', async () => {
    const update = await openBox()
    expect(await screen.findByLabelText('Chọn seri SN-1')).toBeChecked()
    await userEvent.click(screen.getByLabelText('Chọn seri SN-1'))
    await userEvent.click(screen.getByLabelText('Chọn seri SN-3'))
    await userEvent.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(update).toHaveBeenCalledWith({ serial_nos: ['SN-3'], serials_changed: true })
  })

  it('takes all the shown ones without repeating what the line already has', async () => {
    const update = await openBox()
    await userEvent.click(await screen.findByRole('button', { name: 'Chọn cả 2 seri đang hiện' }))
    await userEvent.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(update).toHaveBeenCalledWith({ serial_nos: ['sn-1', 'SN-2', 'SN-3'], serials_changed: true })
  })

  it.each([
    ['a receipt line', { docType: STOCK_DOC_TYPE_CODE.RECEIPT as number }],
    ['a viewer without stock.read', { canSeeStock: false }],
  ])('offers typing only for %s', async (_name, options) => {
    await openBox(options)
    expect(screen.getByLabelText('Quét mã vạch')).toBeInTheDocument()
    expect(screen.queryByLabelText('Chọn seri đang trong kho')).toBeNull()
    expect(serialCalls()).toHaveLength(0)
  })

  it('still takes a scanned number when the serial book cannot be read', async () => {
    vi.mocked(apiGet).mockRejectedValue(new Error('404'))
    const update = await openBox()
    expect(await screen.findByText(/Chưa tra được sổ seri/)).toBeInTheDocument()
    await userEvent.type(screen.getByLabelText('Quét mã vạch'), 'SN-9{Enter}')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(update).toHaveBeenCalledWith({ serial_nos: ['sn-1', 'SN-9'], serials_changed: true })
  })
})
