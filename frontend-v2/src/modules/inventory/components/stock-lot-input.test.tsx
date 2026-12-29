import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import type { StockDocLineDraft } from '../types/stock-doc'
import { readLotConflict } from '../api/stock-lot-api'
import { buildDocPayload, emptyHeader, emptyLine, relotForSupplier, withLotConflict } from '../utils/stock-doc-form'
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

//  Ô chọn mã hàng thay bằng một nút chọn sẵn mã khác.
vi.mock('./stock-product-picker', () => ({
  StockProductPicker: ({ onPick }: { onPick: (p: Record<string, unknown>) => void }) => (
    <button type="button" onClick={() => onPick({ id: 9, code: 'TP0009', name: 'Mã khác', unit: 'Chai', brand_id: null })}>
      Đổi mã hàng
    </button>
  ),
}))

const MATCH = '/api/stock/lots/match'
const lot = (id: number, lot_no: string, supplier: { id: number; name: string } | null, exp_date: string | null = null) => ({
  id, lot_no, supplier, exp_date,
})
let match: { exact: unknown[]; similar: unknown[] }

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  match = { exact: [], similar: [] }
  apiGet.mockImplementation((url: string) =>
    Promise.resolve(url === MATCH ? match : url === '/api/stock/lots' ? [{ id: 21, lot_no: 'A2612-07', exp_date: null, supplier_id: 7 }] : { items: [], total: 0 }),
  )
})

/** Dòng nhập trong một bảng có ô kế, giữ nháp như trang phiếu. Đọc nháp hiện tại qua `draft()`, gói gửi lên qua `payload()`. */
function renderLine({
  supplierId = 7 as number | null,
  docType = STOCK_DOC_TYPE_CODE.RECEIPT as number,
  qty = 10,
  line: extra = {} as Partial<StockDocLineDraft>,
} = {}) {
  let current = emptyLine({
    ...extra,
    product_id: 3, product_code: 'TP0001', product_name: 'Chai', qty })
  function Harness() {
    const [line, setLine] = useState<StockDocLineDraft>(current)
    const ctx: StockDocLineFieldContext = {
      layout: getStockDocLineLayout(docType, [line], true, false),
      editable: true,
      brands: [],
      units: [],
      rowLabel: 'dòng 1',
      entryOpen: false,
      onOpenEntry: vi.fn(),
      onCloseEntry: vi.fn(),
      update: (patch) => {
        current = { ...line, ...patch }
        setLine(current)
      },
      lotWarehouseId: 5,
      canSeeStock: true,
      lotSupplierId: supplierId,
    }
    return (
      <table>
        <tbody>
          <tr>
            <td>{renderStockDocLineField('product', line, ctx)}</td>
            <td>{renderStockDocLineField('lot', line, ctx)}</td>
            <td>
              <input aria-label="Ô kế" />
            </td>
          </tr>
        </tbody>
      </table>
    )
  }
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <Harness />
    </QueryClientProvider>,
  )
  return {
    draft: () => current,
    payload: () => (buildDocPayload(emptyHeader(docType, '2026-12-29'), [current], false) as { lines: Record<string, unknown>[] }).lines[0],
  }
}

const box = () => screen.getByRole('textbox', { name: 'Lô dòng 1' })
const matchCalls = () => apiGet.mock.calls.filter(([url]) => url === MATCH)

describe('ô Lô gõ thẳng ở dòng nhập (plan 261229 mục 4)', () => {
  it('gõ số lô rồi Enter: sang ô kế, hỏi máy chủ đúng một lần, không tạo lô lúc gõ', async () => {
    const user = userEvent.setup()
    const { payload } = renderLine()
    await user.type(box(), ' LO  2912 {Enter}')
    expect(screen.getByRole('textbox', { name: 'Ô kế' })).toHaveFocus()
    expect(await screen.findByText('Lô mới')).toBeInTheDocument()
    expect(matchCalls()).toHaveLength(1)
    expect(matchCalls()[0][1]).toMatchObject({ params: { product_id: 3, lot_no: 'LO 2912', supplier_id: 7 } })
    expect(apiPost).not.toHaveBeenCalled()
    expect(payload()).toMatchObject({ lot_id: null, lot_no: 'LO 2912', lot_mfg_date: null, lot_exp_date: null, lot_source: 1 })
    expect(payload()).not.toHaveProperty('lot_create_new')
  })

  it('bấm Lưu ngay khi đang gõ dở thì số lô vẫn nằm trong gói gửi lên', async () => {
    const user = userEvent.setup()
    const { payload } = renderLine()
    await user.type(box(), 'N2612-01')
    expect(payload()).toMatchObject({ lot_no: 'N2612-01' })
    expect(matchCalls()).toHaveLength(0)
  })

  it('trùng lô của đúng nhà cung cấp: báo lô đã có kèm hạn dùng, không hiện ô ngày', async () => {
    const user = userEvent.setup()
    match = { exact: [lot(11, 'N2612-01', { id: 7, name: 'Nhà A' }, '2099-01-10')], similar: [] }
    renderLine()
    await user.type(box(), 'n2612-01')
    await user.tab()
    expect(await screen.findByText('Lô đã có')).toBeInTheDocument()
    expect(screen.getByText('10/01/2099')).toBeInTheDocument()
    expect(screen.queryByText('Ngày sản xuất')).toBeNull()
  })

  it('trùng số ở nơi khác: cho chọn, không tự gắn; chọn lô nào gửi id lô đó', async () => {
    const user = userEvent.setup()
    match = { exact: [lot(11, 'N2612-01', { id: 9, name: 'Nhà B' }), lot(12, 'N2612-01', null)], similar: [] }
    const { payload, draft } = renderLine()
    await user.type(box(), 'N2612-01{Enter}')
    expect(await screen.findByText('Số lô này đã có ở nơi khác. Chọn một:')).toBeInTheDocument()
    expect(draft().lot_id).toBeNull()
    expect(screen.getByRole('button', { name: 'Dùng lô chưa ghi nơi làm ra' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Dùng lô của Nhà B' }))
    expect(payload()).toMatchObject({ lot_id: 11 })
    expect(payload()).not.toHaveProperty('lot_no')
    expect(screen.queryByRole('status')).toBeNull()
  })

  it('trùng số ở nơi khác, chọn tạo mới: gửi lot_create_new; sửa số thì bỏ lựa chọn đó', async () => {
    const user = userEvent.setup()
    match = { exact: [lot(11, 'N2612-01', { id: 9, name: 'Nhà B' })], similar: [] }
    const { payload } = renderLine()
    await user.type(box(), 'N2612-01{Enter}')
    await user.click(await screen.findByRole('button', { name: 'Tạo lô mới cho nơi này' }))
    expect(await screen.findByText('Lô mới')).toBeInTheDocument()
    expect(payload()).toMatchObject({ lot_id: null, lot_no: 'N2612-01', lot_create_new: true })
    await user.type(box(), '2')
    expect(payload()).toMatchObject({ lot_no: 'N2612-012' })
    expect(payload()).not.toHaveProperty('lot_create_new')
  })

  it('phiếu không có nhà cung cấp mà trùng hai lô: không có nút tạo mới', async () => {
    const user = userEvent.setup()
    match = { exact: [lot(11, 'N1', { id: 9, name: 'Nhà B' }), lot(12, 'N1', { id: 7, name: 'Nhà A' })], similar: [] }
    renderLine({ supplierId: null })
    await user.type(box(), 'N1{Enter}')
    expect(await screen.findByRole('button', { name: 'Dùng lô của Nhà A' })).toBeInTheDocument()
    expect(screen.getByText('Số lô này có ở nhiều nơi làm ra. Chọn một:')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Tạo lô mới cho nơi này' })).toBeNull()
  })

  it('gần giống một lô đã có: nhắc, vẫn coi là lô mới tới khi người dùng bấm dùng lô cũ', async () => {
    const user = userEvent.setup()
    match = { exact: [], similar: [lot(31, 'L-0512', { id: 7, name: 'Nhà A' })] }
    const { payload } = renderLine()
    await user.type(box(), 'L0512{Enter}')
    expect(await screen.findByText(/Có phải lô L-0512 không\?/)).toBeInTheDocument()
    expect(payload()).toMatchObject({ lot_no: 'L0512' })
    await user.click(screen.getByRole('button', { name: 'Dùng L-0512' }))
    expect(box()).toHaveValue('L-0512')
    expect(payload()).toMatchObject({ lot_id: 31 })
  })

  it('xóa trắng thì là không lô; đổi số thì bỏ lô đang gắn', async () => {
    const user = userEvent.setup()
    const { payload, draft } = renderLine()
    await user.click(screen.getByRole('button', { name: 'Chọn lô đã có, Lô dòng 1' }))
    await user.click(await screen.findByRole('option', { name: /A2612-07/ }))
    expect(draft()).toMatchObject({ lot_id: 21, lot_no: 'A2612-07' })
    await user.type(box(), 'X')
    expect(draft()).toMatchObject({ lot_id: null, lot_no: 'A2612-07X' })
    await user.clear(box())
    expect(payload()).toMatchObject({ lot_id: null, lot_source: 1 })
    expect(payload()).not.toHaveProperty('lot_no')
  })

  it('hỏi lô bị lỗi thì vẫn lưu được như thường, không hiện lời nhắc nào', async () => {
    const user = userEvent.setup()
    apiGet.mockRejectedValue(new Error('500'))
    const { payload } = renderLine()
    await user.type(box(), 'N9{Enter}')
    await waitFor(() => expect(matchCalls()).toHaveLength(1))
    expect(screen.queryByText('Lô mới')).toBeNull()
    expect(payload()).toMatchObject({ lot_no: 'N9' })
  })

  it('phiếu điều chỉnh: dòng tăng gõ số lô được, dòng giảm chỉ chọn lô đang có hàng', () => {
    renderLine({ docType: STOCK_DOC_TYPE_CODE.ADJUSTMENT, qty: 5 })
    expect(box()).toBeInTheDocument()
  })

  it('phiếu điều chỉnh: dòng giảm không có ô gõ', () => {
    renderLine({ docType: STOCK_DOC_TYPE_CODE.ADJUSTMENT, qty: -5 })
    expect(screen.queryByRole('textbox', { name: 'Lô dòng 1' })).toBeNull()
    expect(screen.getByRole('button', { name: 'Lô dòng 1' })).toBeInTheDocument()
  })
})

describe('máy chủ trả 409 lot_ambiguous lúc lưu', () => {
  const error = {
    response: {
      data: {
        error: {
          code: 'lot_ambiguous',
          details: { line_no: 2, lot_no: 'N1', candidates: [lot(11, 'N1', { id: 9, name: 'Nhà B' })], can_create_new: true },
        },
      },
    },
  }

  it('gắn các lô vào đúng dòng, bỏ qua dòng chưa chọn mã khi đếm', () => {
    const found = readLotConflict(error)!
    const lines = [emptyLine({ product_id: 1 }), emptyLine(), emptyLine({ product_id: 2 })]
    expect(withLotConflict(lines, found.lineNo, found.conflict).map((l) => Boolean(l.lot_conflict))).toEqual([false, false, true])
    expect(readLotConflict(new Error('khác'))).toBeNull()
  })

  it('dòng đang ghi Lô mới đổi sang cho chọn; chọn tạo mới thì gửi lot_create_new', async () => {
    const user = userEvent.setup()
    const { payload } = renderLine({ line: { lot_no: 'N1', lot_conflict: { ...readLotConflict(error)!.conflict, supplierId: 7 } } })
    expect(screen.getByRole('button', { name: 'Dùng lô của Nhà B' })).toBeInTheDocument()
    expect(screen.queryByText('Lô mới')).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Tạo lô mới cho nơi này' }))
    expect(payload()).toMatchObject({ lot_no: 'N1', lot_create_new: true })
    expect(await screen.findByText('Lô mới')).toBeInTheDocument()
  })

  it('đổi nhà cung cấp của phiếu thì bỏ danh sách lô của lần lưu trước, hỏi lại theo nhà mới', async () => {
    renderLine({ supplierId: 8, line: { lot_no: 'N1', lot_conflict: { ...readLotConflict(error)!.conflict, supplierId: 7 } } })
    expect(await screen.findByText('Lô mới')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Dùng lô của Nhà B' })).toBeNull()
  })

  //  L-2 (Agent 4 bấm dev 29/12): danh sách lô của mã cũ còn treo, bấm vào là dòng mang lô của mã khác.
  it('đổi mã hàng của dòng thì bỏ mọi thứ của lô cũ, kể cả danh sách lô trùng', async () => {
    const user = userEvent.setup()
    const { draft, payload } = renderLine({
      line: {
        lot_no: 'N1',
        lot_mfg_date: '2026-12-01',
        lot_create_new: true,
        lot_conflict: { ...readLotConflict(error)!.conflict, supplierId: 7 },
      },
    })
    expect(screen.getByRole('button', { name: 'Dùng lô của Nhà B' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Đổi mã hàng' }))
    expect(screen.queryByRole('button', { name: 'Dùng lô của Nhà B' })).toBeNull()
    expect(box()).toHaveValue('')
    expect(draft()).toMatchObject({ product_id: 9, lot_id: null, lot_no: '', lot_conflict: null, lot_create_new: false, lot_mfg_date: '' })
    expect(payload()).not.toHaveProperty('lot_no')
  })
})

describe('đổi nhà cung cấp của phiếu (A1 giao soát 29/12)', () => {
  const { RECEIPT, ISSUE, ADJUSTMENT } = STOCK_DOC_TYPE_CODE
  const attached = { product_id: 3, lot_id: 11, lot_no: 'N1', lot_source: 1, exp_date: '2027-01-01', qty: 5 }

  it('dòng nhập: lô của nhà cũ về lại số gõ thẳng để hỏi theo nhà mới, giữ ngày đã gõ, bỏ lựa chọn tạo mới', () => {
    const typed = { product_id: 3, lot_no: 'N2', lot_mfg_date: '2026-12-01', lot_create_new: true, qty: 5 }
    const [a, b, c] = relotForSupplier([emptyLine(attached), emptyLine(typed), emptyLine({ product_id: 3, qty: 5 })], RECEIPT)
    expect(a).toMatchObject({ lot_id: null, lot_no: 'N1', exp_date: null, lot_source: 1 })
    expect(b).toMatchObject({ lot_no: 'N2', lot_mfg_date: '2026-12-01', lot_create_new: false })
    expect(c).toMatchObject({ lot_id: null, lot_no: '', lot_source: 0 })
  })

  it('phiếu xuất, dòng giảm, dòng theo ĐMH, dòng đếm giữ nguyên lô', () => {
    const keep = (line: Partial<StockDocLineDraft>, docType: number) => {
      const draft = emptyLine({ ...attached, ...line })
      expect(relotForSupplier([draft], docType)[0]).toBe(draft)
    }
    keep({}, ISSUE)
    keep({ qty: -5 }, ADJUSTMENT)
    keep({ is_count_line: true }, ADJUSTMENT)
    keep({ preserved: { source_line_id: 9 } }, RECEIPT)
    expect(relotForSupplier([emptyLine(attached)], ADJUSTMENT)[0].lot_id).toBeNull()
  })
})
