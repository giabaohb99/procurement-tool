import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import type { ComponentProps, ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import type { StockDocLineDraft } from '../types/stock-doc'
import { emptyLine, type LineStockView } from '../utils/stock-doc-form'
import { StockDocLineDialog } from './stock-doc-line-dialog'
import { buildStockDocLineColumns, getStockDocLineLayout } from './stock-doc-line-fields'

/** Dòng tiêu đề của hộp sửa dòng phiếu khi tồn bị giấu (aaf2b15b9): dấu gạch kèm câu di chuột, không ghi chữ thiếu. */
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/modules/procurement/components/line-attachments', () => ({ LineAttachments: () => null }))

const HINT = 'Không có quyền xem tồn kho này'
const HIDDEN: LineStockView = { before: null, after: null, shortage: 0 }
const line = emptyLine({ id: 21, product_id: 7, product_code: 'VT01', product_name: 'Hộp giấy', unit_name: 'cái', qty: 4 })

function wrap(node: ReactNode) {
  return render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)
}

describe('StockDocLineDialog title, hidden stock', () => {
  it('dialog title: writes a dash with the hover sentence', () => {
    wrap(
      <StockDocLineDialog
        line={line}
        index={0}
        docType={STOCK_DOC_TYPE_CODE.RECEIPT}
        lines={[line]}
        editable={false}
        saleLine={false}
        brands={[]}
        units={[]}
        stock={HIDDEN}
        onOpenChange={vi.fn()}
        onChange={vi.fn()}
        onDelete={vi.fn()}
      />,
    )
    //  Dòng tiêu đề và hai ô Tồn trước / Tồn sau trong thân hộp đều mang câu di chuột.
    const marked = screen.getAllByTitle(HINT)
    expect(marked.map((node) => node.textContent?.trim())).toEqual(['· Tồn trước — · Tồn sau —', '—', '—'])
    expect(screen.queryByText(/thiếu/)).not.toBeInTheDocument()
  })
})

type DialogProps = ComponentProps<typeof StockDocLineDialog>

function renderDialog(overrides: Partial<DialogProps> & { line: StockDocLineDraft }) {
  const props: DialogProps = {
    index: 0,
    docType: STOCK_DOC_TYPE_CODE.RECEIPT,
    lines: [overrides.line],
    editable: true,
    saleLine: false,
    brands: [],
    units: [{ id: 3, name: 'Thùng' }],
    onOpenChange: vi.fn(),
    onChange: vi.fn(),
    onDelete: vi.fn(),
    ...overrides,
  }
  wrap(<StockDocLineDialog {...props} />)
  return props
}

/** Chữ của mọi nhãn ô trong hộp (bỏ dấu sao bắt buộc). Hộp mở qua portal nên đọc cả `document.body`. */
function dialogLabels(): string[] {
  return Array.from(document.body.querySelectorAll('label')).map((node) => (node.textContent ?? '').replace('*', '').trim())
}

/**
 * Luật popup dòng (soát dev 19/12/2026, PX00021 dòng 1): hộp chi tiết thiếu Tồn trước / Tồn sau, Số theo đơn vị giao dịch,
 * Hệ số mà bảng ngoài có. Hộp phải có ĐỦ mọi cột của bảng, với mọi loại phiếu, cả khi chưa có số tồn và khi phần nhập theo
 * đơn vị khác đang đóng.
 */
describe('StockDocLineDialog shows every column the lines table has', () => {
  const cases: { name: string; docType: number; editable: boolean; saleLine: boolean; routeBySite: boolean; line: StockDocLineDraft }[] = [
    {
      name: 'receipt draft at a site, sale price, expense split',
      docType: STOCK_DOC_TYPE_CODE.RECEIPT,
      editable: true,
      saleLine: true,
      routeBySite: true,
      line: { ...line, unit_cost: 10, amount: 40, expense_amount: 5 },
    },
    { name: 'posted issue, stock not computed', docType: STOCK_DOC_TYPE_CODE.ISSUE, editable: false, saleLine: false, routeBySite: false, line },
    { name: 'transfer draft', docType: STOCK_DOC_TYPE_CODE.TRANSFER, editable: true, saleLine: false, routeBySite: false, line },
    {
      name: 'adjustment with a count line',
      docType: STOCK_DOC_TYPE_CODE.ADJUSTMENT,
      editable: true,
      saleLine: false,
      routeBySite: false,
      line: { ...line, is_count_line: true, book_qty: 5, counted_qty: 3 },
    },
  ]

  it.each(cases)('$name', ({ docType, editable, saleLine, routeBySite, line: row }) => {
    renderDialog({ line: row, docType, editable, saleLine, routeBySite, lines: [row] })
    const layout = getStockDocLineLayout(docType, [row], editable, saleLine, false, false, routeBySite)
    const expected = buildStockDocLineColumns(layout)
      .filter((column) => column.key !== 'product')
      .map((column) => column.header.replace(/ \*$/, ''))
    expect(expected.length).toBeGreaterThan(10)
    const labels = dialogLabels()
    for (const header of expected) expect(labels).toContain(header)
  })

  it('stock not computed yet: says so instead of dropping the two fields', () => {
    renderDialog({ line, docType: STOCK_DOC_TYPE_CODE.ISSUE, editable: false })
    expect(dialogLabels()).toEqual(expect.arrayContaining(['Tồn trước', 'Tồn sau']))
    expect(screen.getAllByText('Chưa tính')).toHaveLength(2)
  })
})

describe('StockDocLineDialog, entering in another unit', () => {
  it('a line entered in boxes has a labelled way back to the stock unit, keeping the converted quantity', () => {
    const boxed = { ...line, unit_name: 'chai', qty: 0, entry_unit_id: 3, entry_unit_name: 'Thùng', entry_qty: 2, entry_factor: 24 }
    const props = renderDialog({ line: boxed })
    fireEvent.click(screen.getByRole('button', { name: 'Quay lại nhập theo đơn vị kho (chai)' }))
    expect(props.onChange).toHaveBeenCalledWith(
      expect.objectContaining({ qty: 48, entry_unit_id: null, entry_unit_name: '', entry_qty: null, entry_factor: 1 }),
    )
  })

  it('opening the other-unit part then going back restores the open button', () => {
    renderDialog({ line: { ...line, unit_name: 'chai' } })
    fireEvent.click(screen.getByRole('button', { name: 'Nhập theo đơn vị khác' }))
    fireEvent.click(screen.getByRole('button', { name: 'Quay lại nhập theo đơn vị kho (chai)' }))
    expect(screen.getByRole('button', { name: 'Nhập theo đơn vị khác' })).toBeInTheDocument()
  })

  //  Quy đổi đơn vị đợt 2: số vào kho của dòng nhập theo Thùng sửa tay được, hiện câu lệch và nút Tính lại.
  it('lets the stock quantity of a carton line be fixed by hand, with the gap and a way to recompute', () => {
    const boxed = { ...line, unit_name: 'Chai', qty: 240, entry_unit_id: 3, entry_unit_name: 'Thùng', entry_qty: 10, entry_factor: 24 }
    const props = renderDialog({ line: boxed })
    const qty = screen.getByRole('textbox', { name: 'Số thực dòng 1' })
    expect(qty).toHaveValue('240')
    fireEvent.change(qty, { target: { value: '238' } })
    fireEvent.blur(qty)
    expect(props.onChange).toHaveBeenLastCalledWith(expect.objectContaining({ qty: 238, qty_overridden: true }))
  })

  it('shows the gap on a hand-fixed carton line and recomputes on Tính lại', () => {
    const fixed = { ...line, unit_name: 'Chai', qty: 238, qty_overridden: true, entry_unit_id: 3, entry_unit_name: 'Thùng', entry_qty: 10, entry_factor: 24 }
    const props = renderDialog({ line: fixed })
    expect(screen.getByText('Đã sửa tay: lệch -2 so với 10 × 24 = 240')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Tính lại dòng 1' }))
    expect(props.onChange).toHaveBeenLastCalledWith(expect.objectContaining({ qty_overridden: false }))
  })

  it('shows the server shortage text on a posted carton line', () => {
    const posted = {
      ...line,
      unit_name: 'Chai',
      qty: 238,
      qty_overridden: true,
      entry_unit_id: 3,
      entry_unit_name: 'Thùng',
      entry_qty: 10,
      entry_factor: 24,
      pack_diff_text: 'Thiếu 2 Chai so với 10 Thùng × 24',
    }
    renderDialog({ line: posted, editable: false })
    expect(screen.getByText('Thiếu 2 Chai so với 10 Thùng × 24')).toBeInTheDocument()
    expect(screen.getByText('1 Thùng = 24 Chai')).toBeInTheDocument()
  })

  it('hard fields carry a hover explanation with a number example', () => {
    renderDialog({ line })
    for (const field of ['Đơn vị giao dịch', 'Số theo đơn vị giao dịch', 'Quy cách', 'Số thùng', 'Quy cách thùng']) {
      expect(screen.getByRole('button', { name: `${field} nghĩa là gì` })).toBeInTheDocument()
    }
  })
})

/** Ô Số seri trong hộp dòng (thiết kế 08 mục 3.6; T1 bản rà seri). */
describe('StockDocLineDialog serial field', () => {
  it('has the Số seri field on a one-step transfer', () => {
    renderDialog({ line, docType: STOCK_DOC_TYPE_CODE.TRANSFER })
    expect(dialogLabels()).toContain('Số seri')
  })

  it('drops the field on a two-step transfer and says why in the header', () => {
    renderDialog({ line, docType: STOCK_DOC_TYPE_CODE.TRANSFER, serialsOff: true })
    expect(dialogLabels()).not.toContain('Số seri')
    expect(screen.getByText(/Chuyển hai bước chưa ghi seri/)).toBeInTheDocument()
  })
})

/** Soát dev 21/12/2026 (Agent 3, PX00009): popup dòng phiếu đã xác nhận. */
describe('StockDocLineDialog on a posted doc (dev check 21/12)', () => {
  it('2-2: a posted line with no ledger row says so, without advising to save', () => {
    renderDialog({ line, docType: STOCK_DOC_TYPE_CODE.ISSUE, editable: false, closed: true })
    expect(screen.getAllByText('Không có trên sổ kho')).toHaveLength(2)
    expect(screen.queryByText('Chưa tính')).not.toBeInTheDocument()
    expect(document.body.innerHTML).not.toContain('lưu phiếu rồi kiểm tồn')
  })

  it('2-2: a cancelled doc shows the stock at confirm time with the note', () => {
    renderDialog({
      line,
      docType: STOCK_DOC_TYPE_CODE.ISSUE,
      editable: false,
      closed: true,
      stock: { before: 10, after: 6, shortage: 0 },
      stockNote: 'Phiếu đã hủy: Tồn trước, Tồn sau là số tại lúc xác nhận phiếu.',
    })
    expect(document.body.textContent).toContain('Tồn trước 10 · Tồn sau 6 · Phiếu đã hủy')
  })

  it('2-1: an empty requested quantity reads as a dash, not an empty box', () => {
    renderDialog({ line: { ...line, qty_requested: null }, docType: STOCK_DOC_TYPE_CODE.ISSUE, editable: false, closed: true })
    const label = Array.from(document.body.querySelectorAll('label')).find((node) => node.textContent?.trim() === 'Số yêu cầu')
    expect(label?.parentElement?.parentElement?.textContent).toContain('—')
  })
})

describe('Số yêu cầu column (demo 21/12)', () => {
  it('N7: a count doc has no Số yêu cầu column', () => {
    const countLine = { ...line, is_count_line: true, book_qty: 10, counted_qty: null }
    const headers = buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.ADJUSTMENT, [countLine], true, false)).map((c) => c.header)
    expect(headers).not.toContain('Số yêu cầu')
    const issue = buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.ISSUE, [line], true, false)).map((c) => c.header)
    expect(issue).toContain('Số yêu cầu')
  })

  it('N8: an empty Số yêu cầu box reads as equal to Số thực, not 0', () => {
    renderDialog({ line: { ...line, qty_requested: null }, docType: STOCK_DOC_TYPE_CODE.ISSUE, editable: true })
    const box = screen.getByLabelText('Số yêu cầu dòng 1')
    expect(box).toHaveValue('')
    expect(box).toHaveAttribute('placeholder', 'Bằng số thực')
  })
})

describe('line columns of a posted doc (dev check 21/12)', () => {
  const posted = { ...line, unit_cost: 12.5, amount: 50 }

  it('4-1: no required star once the lines cannot be edited', () => {
    const headers = buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.ISSUE, [posted], false, false)).map((c) => c.header)
    expect(headers.filter((h) => h.endsWith(' *'))).toEqual([])
    const draft = buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.ISSUE, [line], true, false)).map((c) => c.header)
    expect(draft).toEqual(expect.arrayContaining(['Mã hàng *', 'Số thực *']))
  })

  it('e: a posted issue shows the read-only unit price next to the amount', () => {
    const keys = buildStockDocLineColumns(getStockDocLineLayout(STOCK_DOC_TYPE_CODE.ISSUE, [posted], false, false)).map((c) => c.key)
    expect(keys.indexOf('unit_cost')).toBe(keys.indexOf('amount') - 1)
  })

  it('e: no unit price column for a viewer who may not see money, nor on a draft issue', () => {
    const hidden = getStockDocLineLayout(STOCK_DOC_TYPE_CODE.ISSUE, [posted], false, false, false, true)
    expect(buildStockDocLineColumns(hidden).map((c) => c.key)).not.toContain('unit_cost')
    const draft = getStockDocLineLayout(STOCK_DOC_TYPE_CODE.ISSUE, [posted], true, false)
    expect(buildStockDocLineColumns(draft).map((c) => c.key)).not.toContain('unit_cost')
  })
})
