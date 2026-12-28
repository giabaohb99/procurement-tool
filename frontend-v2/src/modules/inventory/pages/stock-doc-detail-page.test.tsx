import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import type { StockDoc, StockDocLine } from '../types/stock-doc'

const { toastError, toastWarning } = vi.hoisted(() => ({ toastError: vi.fn(), toastWarning: vi.fn() }))
vi.mock('sonner', () => ({ toast: { error: toastError, success: vi.fn(), info: vi.fn(), warning: toastWarning } }))
import { StockDocDetailPage } from './stock-doc-detail-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiPatch = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
//  Quyền bị rút để thử nút ẩn đúng lúc; mặc định có đủ quyền.
const deniedPermissions = new Set<string>()
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => !deniedPermissions.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))
//  Khối dùng chung có bài kiểm riêng; ở đây chỉ cần biết trang gắn đúng entity, đúng id.
vi.mock('@/modules/procurement/components/document-attachments-card', () => ({
  DocumentAttachmentsCard: (props: { entity: string; entityId: number; canManage: boolean }) => (
    <div>{`tệp ${props.entity} ${props.entityId} ${props.canManage ? 'sửa' : 'xem'}`}</div>
  ),
}))
vi.mock('@/modules/procurement/components/document-comments', () => ({
  DocumentComments: (props: { entity: string; entityId: number }) => <div>{`bình luận ${props.entity} ${props.entityId}`}</div>,
}))
vi.mock('@/shared/audit', () => ({
  AuditTimeline: (props: { entity: string; entityId: number; emptyText?: string }) => (
    <div>
      {`nhật ký ${props.entity} ${props.entityId}`}
      {props.emptyText && <span>{props.emptyText}</span>}
    </div>
  ),
}))
vi.mock('@/modules/procurement/components/line-attachments', () => ({
  LineAttachments: (props: { entity: string; lineId: number }) => <div>{`tệp dòng ${props.entity} ${props.lineId}`}</div>,
}))

function draftDoc(over: Partial<StockDoc> = {}): StockDoc {
  return {
    id: 5,
    code: 'PN00005',
    doc_no: null,
    doc_type: 1,
    status: 1,
    doc_date: '2026-12-11',
    reason_id: 7,
    company_id: 2,
    warehouse_id: 32,
    warehouse_name: 'Kho VTBB',
    to_warehouse_id: null,
    partner_id: null,
    reverses_doc_id: null,
    source_code: '',
    invoice_no: '',
    ext_order_code: '',
    sales_order_code: '',
    cost_note: '',
    driver_name: '',
    vehicle_no: '',
    receiver_name: '',
    deliverer_name: '',
    delivery_address: '',
    note: '',
    print_note: '',
    updated_at: '2026-12-11T06:00:00',
    can_see_value: true,
    lines: [
      {
        id: 85,
        line_no: 1,
        product_id: 6356,
        product_code: 'NHG4680',
        product_name: 'Nhãn',
        unit_name: 'Cái',
        brand_id: 6,
        condition: 1,
        lot_id: null,
        to_brand_id: null,
        to_condition: null,
        qty: 10,
        aged_from: '2026-05-05',
        note: '',
      },
    ],
    ...over,
  }
}

function renderPage() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={['/inventory/docs/5']}>
        <Routes>
          <Route path="/inventory/docs/:id" element={<StockDocDetailPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  toastError.mockReset()
  toastWarning.mockReset()
  apiPatch.mockReset()
  apiGet.mockImplementation((url: string) =>
    Promise.resolve(url === '/api/stock/docs/5' ? draftDoc() : { total: 0, items: [] }),
  )
  //  Lưu xong máy chủ trả phiếu có `updated_at` MỚI — đúng điều làm biểu mẫu dựng lại trước đây.
  apiPatch.mockImplementation(() => Promise.resolve(draftDoc({ note: 'sửa', updated_at: '2026-12-11T07:00:00' })))
  apiPost.mockImplementation(() =>
    Promise.resolve({
      posted: false,
      errors: [],
      warnings: [{ rule: 3, level: 'warning', message: 'Dòng NHG4680 chưa có giá.' }],
      lines: [{ line_id: 85, line_no: 1, product_id: 6356, warehouse_id: 32, brand_id: 6, condition: 1, qty_before: 0, qty_change: 10, qty_after: 10 }],
    }),
  )
})

describe('StockDocDetailPage', () => {
  it('keeps the confirm dialog open when confirming a doc with unsaved edits', async () => {
    //  Lỗi lượt rà 11/12/2026: sửa dở rồi bấm Xác nhận thì phiếu được lưu, biểu mẫu dựng lại theo `updated_at` mới và hộp
    //  xác nhận vừa mở biến mất.
    renderPage()
    const note = await screen.findByLabelText('Ghi chú')
    fireEvent.change(note, { target: { value: 'sửa' } })
    fireEvent.click(screen.getByRole('button', { name: /Xác nhận/ }))

    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText('Dòng NHG4680 chưa có giá.')).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Đồng ý xác nhận' })).toBeInTheDocument()
    expect(apiPatch).toHaveBeenCalledTimes(1)
    //  Lưu kèm dòng cũ giữ nguyên ngày hàng về (máy chủ chỉ ghi ô được gửi).
    const payload = apiPatch.mock.calls[0][1] as { note: string; lines: Record<string, unknown>[] }
    expect(payload.note).toBe('sửa')
    expect(payload.lines[0]).toMatchObject({ id: 85, aged_from: '2026-05-05' })
  })
})

//  R3 (rà lô 21/12): bấm Đồng ý xong máy chọn lại lô và có cảnh báo mới thì máy chủ trả `posted: false`, chưa ghi sổ.
describe('StockDocDetailPage, confirm answered with new warnings after the lots were re-picked (R3)', () => {
  const line = { line_id: 85, line_no: 1, product_id: 6356, warehouse_id: 32, brand_id: 6, condition: 1, qty_before: 10, qty_change: -10, qty_after: 0 }
  const expired = { rule: 14, level: 'warning', message: 'Lô L01 đã hết hạn.' }

  it('keeps the dialog open with the new warnings and a reminder, then posts on the second agree', async () => {
    let confirms = 0
    apiPost.mockImplementation((url: string) => {
      if (url.endsWith('/preview')) return Promise.resolve({ posted: false, errors: [], warnings: [], lines: [line] })
      confirms += 1
      return Promise.resolve(
        confirms === 1
          ? { posted: false, errors: [], warnings: [expired], lines: [line], lots_reassigned: true }
          : { posted: true, errors: [], warnings: [], lines: [line], doc: draftDoc({ status: 2, doc_no: 'PX00009' }) },
      )
    })
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: /Xác nhận/ }))
    const dialog = await screen.findByRole('dialog')
    fireEvent.click(await within(dialog).findByRole('button', { name: 'Đồng ý xác nhận' }))

    expect(await within(dialog).findByText('Lô L01 đã hết hạn.')).toBeInTheDocument()
    expect(within(dialog).getByRole('status')).toHaveTextContent('Tồn đã đổi, máy đã chọn lại lô')
    expect(confirms).toBe(1)

    fireEvent.click(within(dialog).getByRole('button', { name: 'Đồng ý xác nhận' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(confirms).toBe(2)
    const bodies = apiPost.mock.calls.filter(([url]) => String(url).endsWith('/confirm')).map(([, body]) => body)
    expect(bodies).toEqual([expect.objectContaining({ acknowledged: true }), expect.objectContaining({ acknowledged: true })])
  })

  it('shows no reminder for ordinary warnings that were not caused by re-picking lots', async () => {
    apiPost.mockImplementation((url: string) =>
      Promise.resolve(
        url.endsWith('/preview')
          ? { posted: false, errors: [], warnings: [], lines: [line] }
          : { posted: false, errors: [], warnings: [expired], lines: [line], lots_reassigned: false },
      ),
    )
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: /Xác nhận/ }))
    const dialog = await screen.findByRole('dialog')
    fireEvent.click(await within(dialog).findByRole('button', { name: 'Đồng ý xác nhận' }))
    expect(await within(dialog).findByText('Lô L01 đã hết hạn.')).toBeInTheDocument()
    expect(within(dialog).queryByRole('status')).toBeNull()
  })

  it('shows no reminder when the plain preview opens the dialog', async () => {
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: /Xác nhận/ }))
    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText('Dòng NHG4680 chưa có giá.')).toBeInTheDocument()
    expect(within(dialog).queryByRole('status')).toBeNull()
  })
})

describe('StockDocDetailPage, transfer into Lỗi / Hủy (D15)', () => {
  const defectDraft = (over: Partial<StockDoc> = {}) =>
    draftDoc({
      doc_type: 3,
      to_warehouse_id: 40,
      to_warehouse_name: 'Lỗi',
      transfer_kind: 2,
      transfer_kind_label: 'Chuyển lỗi / hủy',
      ...over,
    })

  it('labels the doc and marks the note as the required reason', async () => {
    mockDoc(defectDraft())
    renderPage()
    expect(await screen.findByText('Chuyển lỗi / hủy')).toBeInTheDocument()
    expect(screen.getByLabelText(/Ghi chú \(lý do chuyển lỗi \/ hủy\)/)).toBeInTheDocument()
  })

  it('does not save or confirm while the reason is empty, and says why', async () => {
    mockDoc(defectDraft())
    renderPage()
    const note = await screen.findByLabelText(/Ghi chú \(lý do/)
    fireEvent.change(note, { target: { value: '   ' } })
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    fireEvent.click(screen.getByRole('button', { name: /Xác nhận/ }))
    await waitFor(() => expect(toastError).toHaveBeenCalledWith('Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)'))
    expect(apiPatch).not.toHaveBeenCalled()
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('saves once the reason is written', async () => {
    mockDoc(defectDraft())
    renderPage()
    fireEvent.change(await screen.findByLabelText(/Ghi chú \(lý do/), { target: { value: 'Rách bao' } })
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect((apiPatch.mock.calls[0][1] as { note: string }).note).toBe('Rách bao')
  })

  it('keeps a plain transfer free of the reason rule', async () => {
    mockDoc(defectDraft({ transfer_kind: 0, transfer_kind_label: 'Chuyển thường', to_warehouse_name: 'Thành phẩm' }))
    renderPage()
    expect(await screen.findByLabelText('Ghi chú')).toBeInTheDocument()
    expect(screen.queryByText('Chuyển lỗi / hủy')).not.toBeInTheDocument()
  })

  //  N4-1: hàng ĐI RA từ kho con Lỗi / Hủy (sửa xong đưa về dùng) cũng là chuyển lỗi / hủy. Máy chủ chưa xếp kiểu (0) thì trang
  //  tự đoán theo loại kho con của kho đi trong danh mục.
  const mockDocWithCatalog = (doc: StockDoc, fromSubKind: number) =>
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/warehouses')
        return Promise.resolve({
          total: 2,
          items: [
            { id: 32, name: 'Lỗi', level: 2, sub_kind: fromSubKind, uses_stock_ledger: true, is_group: false, is_active: true, company_id: 1 },
            { id: 41, name: 'Thành phẩm', level: 2, sub_kind: 1, uses_stock_ledger: true, is_group: false, is_active: true, company_id: 1 },
          ],
        })
      return Promise.resolve({ total: 0, items: [] })
    })
  const outOfDefect = () =>
    draftDoc({ doc_type: 3, warehouse_id: 32, to_warehouse_id: 41, to_warehouse_name: 'Thành phẩm', transfer_kind: 0 })

  it.each([
    ['Lỗi', 3],
    ['Hủy', 5],
  ])('treats a move out of the %s sub-warehouse as a defect transfer and blocks without a reason', async (_name, subKind) => {
    mockDocWithCatalog(outOfDefect(), subKind)
    renderPage()
    expect(await screen.findByText('Chuyển lỗi / hủy')).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText(/Ghi chú \(lý do chuyển lỗi \/ hủy\)/), { target: { value: '' } })
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(toastError).toHaveBeenCalledWith('Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)'))
    expect(apiPatch).not.toHaveBeenCalled()
  })

  it('saves a move out of the Lỗi sub-warehouse once the reason is written', async () => {
    mockDocWithCatalog(outOfDefect(), 3)
    renderPage()
    fireEvent.change(await screen.findByLabelText(/Ghi chú \(lý do/), { target: { value: 'Sửa xong, đưa về dùng' } })
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
  })

  it('leaves a move between two usable sub-warehouses free of the reason rule', async () => {
    mockDocWithCatalog(outOfDefect(), 1)
    renderPage()
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/warehouses', expect.anything()))
    expect(await screen.findByLabelText('Ghi chú')).toBeInTheDocument()
    expect(screen.queryByText('Chuyển lỗi / hủy')).not.toBeInTheDocument()
  })
})

/** Phiếu hai dòng: mở dòng 2 rồi sửa, kiểm đúng dòng 2 đổi, dòng 1 giữ nguyên. */
function twoLineDoc(over: Partial<StockDoc> = {}): StockDoc {
  const first = draftDoc().lines?.[0]
  if (!first) throw new Error('draftDoc phải có một dòng')
  return draftDoc({
    lines: [
      first,
      { ...first, id: 86, line_no: 2, product_id: 6357, product_code: 'NHG4681', product_name: 'Nhãn 2', note: 'cũ' },
    ],
    ...over,
  })
}

function mockDoc(doc: StockDoc) {
  apiGet.mockImplementation((url: string) => Promise.resolve(url === '/api/stock/docs/5' ? doc : { total: 0, items: [] }))
}

//  Demo dev 21/12 (luật 11): ô Chứng từ gốc có dấu * khi loại nhập xuất bắt buộc chứng từ gốc, theo cờ của danh mục loại.
describe('StockDocDetailPage, Chứng từ gốc required by the reason flag', () => {
  function mockReason(needsSource: boolean) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(draftDoc())
      if (url === '/api/stock/reasons') {
        return Promise.resolve({ total: 1, items: [{ id: 7, code: 'NHAP_X', name: 'Nhập thử', doc_type: 1, is_active: true, needs_source: needsSource }] })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
  }

  it('stars the field when the reason needs a source document', async () => {
    mockReason(true)
    renderPage()
    expect(await screen.findByLabelText(/^Chứng từ gốc\s*\*$/)).toBeInTheDocument()
  })

  it('leaves the field unstarred when the reason does not need one', async () => {
    mockReason(false)
    renderPage()
    expect(await screen.findByLabelText('Chứng từ gốc')).toBeInTheDocument()
    expect(screen.queryByLabelText(/^Chứng từ gốc\s*\*$/)).not.toBeInTheDocument()
  })
})

//  Demo dev 21/12 (A1 chốt B): ô Khoản mục chi phí chỉ hiện ở loại có cờ `needs_cost_note`, không ở Xuất sản xuất theo đơn.
describe('StockDocDetailPage, Khoản mục chi phí by the reason flag', () => {
  function mockIssue(needsCostNote: boolean, costNote = '') {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(draftDoc({ doc_type: 2, cost_note: costNote }))
      if (url === '/api/stock/reasons') {
        return Promise.resolve({
          total: 1,
          items: [{ id: 7, code: 'XUAT_X', name: 'Xuất thử', doc_type: 2, is_active: true, needs_cost_note: needsCostNote }],
        })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
  }

  it('asks for the cost item when the reason has the flag', async () => {
    mockIssue(true)
    renderPage()
    expect(await screen.findByLabelText('Khoản mục chi phí')).toBeInTheDocument()
  })

  it('hides it for a reason without the flag (Xuất sản xuất theo đơn)', async () => {
    mockIssue(false)
    renderPage()
    expect(await screen.findByLabelText('Chứng từ gốc')).toBeInTheDocument()
    expect(screen.queryByLabelText('Khoản mục chi phí')).not.toBeInTheDocument()
  })

  it('keeps showing an old doc that already has text there', async () => {
    mockIssue(false, 'Chi phí sản xuất')
    renderPage()
    expect(await screen.findByLabelText('Khoản mục chi phí')).toHaveValue('Chi phí sản xuất')
  })
})

//  Soát dev 21/12 (A1 duyệt): phiếu đã vào sổ lấy tồn trước / tồn sau từ sổ kho, không xem trước.
describe('StockDocDetailPage, stock before / after of a posted doc', () => {
  function mockPosted(doc: StockDoc, cancelled: boolean) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/stock/docs/5/posted-stock') {
        return Promise.resolve({
          cancelled,
          lines: [{ line_id: 85, product_id: 6356, warehouse_id: 32, brand_id: 6, condition: 1, qty_before: '1234', qty_change: '-10', qty_after: '1224' }],
        })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
  }

  it('reads the ledger numbers for a posted doc and never runs the draft preview', async () => {
    mockPosted(draftDoc({ status: 2, doc_type: 2, doc_no: 'PX00005' }), false)
    renderPage()
    expect(await screen.findByText('1.234')).toBeInTheDocument()
    expect(screen.getByText('1.224')).toBeInTheDocument()
    expect(screen.queryByText(/số tại lúc xác nhận/)).not.toBeInTheDocument()
    expect(apiPost).not.toHaveBeenCalledWith('/api/stock/docs/5/preview', undefined, expect.anything())
  })

  it('notes that a cancelled doc shows the numbers at confirm time', async () => {
    mockPosted(draftDoc({ status: 3, doc_type: 2, doc_no: 'PX00005' }), true)
    renderPage()
    expect(await screen.findByText('Phiếu đã hủy: Tồn trước, Tồn sau là số tại lúc xác nhận phiếu.')).toBeInTheDocument()
  })

  //  Soát dev 21/12 (PX00009): cột Thương hiệu hiện `#1` khi mã không có trong danh mục đã nạp.
  it('shows the brand name the server sends, and a deleted brand by name, never as #id', async () => {
    const first = firstLine()
    mockPosted(
      draftDoc({
        status: 2,
        doc_type: 2,
        doc_no: 'PX00005',
        lines: [
          { ...first, brand_id: 6, brand_name: 'Thương hiệu A' },
          { ...first, id: 86, line_no: 2, brand_id: 9, brand_name: '' },
        ],
      }),
      false,
    )
    renderPage()
    expect((await screen.findAllByText('Thương hiệu A')).length).toBeGreaterThan(0)
    expect(screen.getAllByText('Thương hiệu đã xóa (mã 9)').length).toBeGreaterThan(0)
    expect(screen.queryByText(/^#\d+$/)).not.toBeInTheDocument()
  })

  it('does not ask the ledger for a draft', async () => {
    renderPage()
    await screen.findByRole('button', { name: /Lưu nháp/ })
    expect(apiGet).not.toHaveBeenCalledWith('/api/stock/docs/5/posted-stock', expect.anything())
    expect(apiGet.mock.calls.map((call) => call[0])).not.toContain('/api/stock/docs/5/posted-stock')
  })
})

describe('StockDocDetailPage copy', () => {
  it('copies a cancelled doc into a new draft and opens it, labelled as redoing the cancelled one', async () => {
    mockDoc(draftDoc({ status: 3, doc_no: 'PN00005' }))
    apiPost.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5/copy' ? draftDoc({ id: 9, code: 'PN00009', replaces_doc_id: 5 }) : {}),
    )
    renderPage()

    fireEvent.click(await screen.findByRole('button', { name: 'Lập lại từ phiếu này' }))

    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/stock/docs/5/copy'))
  })

  it('does not offer copy on a reversal doc', async () => {
    mockDoc(draftDoc({ status: 2, reverses_doc_id: 4, doc_no: 'PN00005' }))
    renderPage()

    await screen.findByText('nhật ký stock_doc 5')
    expect(screen.queryByRole('button', { name: /Sao chép|Lập lại/ })).not.toBeInTheDocument()
  })

  it('links both ways between a cancelled doc and the doc that redoes it', async () => {
    mockDoc(draftDoc({ status: 3, doc_no: 'PN00005', replaced_by_docs: [{ id: 9, doc_no: 'PN00009' }] }))
    renderPage()

    expect(await screen.findByRole('link', { name: 'Đã lập lại bằng phiếu PN00009' })).toHaveAttribute('href', '/inventory/docs/9')
  })
})

describe('StockDocDetailPage line dialog', () => {
  it('writes the dialog edits into the opened row only, and the page Lưu sends them', async () => {
    mockDoc(twoLineDoc())
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 2' }))

    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Dòng 2: Nhãn 2')).toBeInTheDocument()
    fireEvent.change(within(dialog).getByLabelText('Ghi chú dòng 2'), { target: { value: 'giao thiếu' } })
    //  Như hộp dòng ĐMH: gõ tới đâu ghi vào dòng tới đó, bảng phía sau đổi theo ngay.
    expect(screen.getAllByLabelText('Ghi chú dòng 2')[0]).toHaveValue('giao thiếu')
    fireEvent.click(within(dialog).getByRole('button', { name: 'Xong' }))

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(screen.getByLabelText('Ghi chú dòng 2')).toHaveValue('giao thiếu')
    expect(screen.getByLabelText('Ghi chú dòng 1')).toHaveValue('')
    //  Xong chỉ đóng hộp, không lưu phiếu.
    expect(apiPatch).not.toHaveBeenCalled()

    //  Lưu phiếu vẫn bằng nút của trang, và gửi đúng dòng đã sửa kèm ô giữ nguyên của nó.
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    const payload = apiPatch.mock.calls[0][1] as { lines: Record<string, unknown>[] }
    expect(payload.lines[0]).toMatchObject({ id: 85, note: '' })
    expect(payload.lines[1]).toMatchObject({ id: 86, note: 'giao thiếu', aged_from: '2026-05-05' })
  })

  it('keeps the numeric quantity edit on the right row', async () => {
    mockDoc(twoLineDoc())
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    const qty = within(dialog).getByLabelText('Số thực dòng 1')
    fireEvent.change(qty, { target: { value: '25' } })
    fireEvent.blur(qty)
    fireEvent.click(within(dialog).getByRole('button', { name: 'Xong' }))

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(screen.getByLabelText('Số thực dòng 1')).toHaveValue('25')
    expect(screen.getByLabelText('Số thực dòng 2')).toHaveValue('10')
  })

  it('deletes the opened row, not another one', async () => {
    mockDoc(twoLineDoc())
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    fireEvent.click(within(dialog).getByRole('button', { name: /Xóa dòng/ }))

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    //  Còn một dòng, chính là dòng NHG4681 cũ (ghi chú 'cũ'), giờ đứng vị trí 1.
    expect(screen.queryByLabelText('Ghi chú dòng 2')).not.toBeInTheDocument()
    expect(screen.getByLabelText('Ghi chú dòng 1')).toHaveValue('cũ')
  })

  it('opens the dialog by tapping a line card on a phone-width screen', async () => {
    vi.stubGlobal('matchMedia', (query: string) => ({
      matches: true,
      media: query,
      onchange: null,
      addEventListener: () => {},
      removeEventListener: () => {},
      addListener: () => {},
      removeListener: () => {},
      dispatchEvent: () => false,
    }))
    try {
      mockDoc(twoLineDoc())
      renderPage()
      const cards = await screen.findByRole('region', { name: 'Dòng hàng' })
      //  Khổ hẹp không bày bảng ô nhập: mỗi dòng là một thẻ bấm được.
      expect(screen.queryByLabelText('Ghi chú dòng 1')).not.toBeInTheDocument()
      fireEvent.click(within(cards).getByRole('button', { name: 'Xem chi tiết dòng 2' }))
      const dialog = await screen.findByRole('dialog')
      expect(within(dialog).getByText('Dòng 2: Nhãn 2')).toBeInTheDocument()
      expect(within(dialog).getByLabelText('Ghi chú dòng 2')).toHaveValue('cũ')
    } finally {
      vi.unstubAllGlobals()
    }
  })

  it('hangs attachments, comments and history on the doc, and line files on the opened line id', async () => {
    mockDoc(twoLineDoc({ status: 2 }))
    renderPage()

    //  Phiếu đã xác nhận vẫn gắn tệp được: tệp không đổi tồn.
    expect(await screen.findByText('tệp stock_doc 5 sửa')).toBeInTheDocument()
    expect(screen.getByText('bình luận stock_doc 5')).toBeInTheDocument()
    expect(screen.getByText('nhật ký stock_doc 5')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Xem chi tiết dòng 2' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('tệp dòng stock_doc_line 86')).toBeInTheDocument()
  })

  it('shows a confirmed doc read-only: no inputs, no Xong, no Xóa dòng', async () => {
    mockDoc(twoLineDoc({ status: 2 }))
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 2' }))
    const dialog = await screen.findByRole('dialog')

    expect(within(dialog).getByText('cũ')).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Chép mã hàng: NHG4681' })).toBeInTheDocument()
    expect(within(dialog).queryByRole('textbox')).not.toBeInTheDocument()
    expect(within(dialog).queryByRole('combobox')).not.toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Xong' })).not.toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: /Xóa dòng/ })).not.toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Đóng' })).toBeInTheDocument()
  })

  it('has no purchase extra cost box or cost switch on a draft receipt, even if the doc carries one (D17)', async () => {
    mockDoc(twoLineDoc({ extra_cost: '250000.00', extra_cost_in_stock: true }))
    renderPage()
    expect(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' })).toBeInTheDocument()
    expect(screen.queryByText(/Chi phí kèm lần nhập/)).not.toBeInTheDocument()
    expect(screen.queryByText('Cộng vào giá vốn')).not.toBeInTheDocument()
  })

  it('hides price fields when the server withholds prices (user without stock_value)', async () => {
    //  Máy chủ che giá: `can_see_value` false, mọi dòng `unit_cost` / `amount` rỗng. Hộp không được bày ô giá trống.
    mockDoc(twoLineDoc({ status: 2, can_see_value: false }))
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')

    expect(within(dialog).getByRole('region', { name: 'Số lượng' })).toBeInTheDocument()
    expect(within(dialog).queryByRole('region', { name: 'Giá và tiền' })).not.toBeInTheDocument()
    expect(within(dialog).queryByText(/Đơn giá/)).not.toBeInTheDocument()
    expect(within(dialog).queryByText(/Thành tiền/)).not.toBeInTheDocument()
  })

  it('hides every money field on a draft plain receipt from someone without stock_value.read (D18)', async () => {
    deniedPermissions.add('stock_value.read')
    try {
      const base = twoLineDoc()
      mockDoc({ ...base, lines: (base.lines ?? []).map((line) => ({ ...line, unit_cost: '5000.0000', amount: '50000.00' })) })
      renderPage()
      fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' }))
      const dialog = await screen.findByRole('dialog')
      expect(within(dialog).queryByRole('region', { name: 'Giá và tiền' })).not.toBeInTheDocument()
      expect(screen.queryByRole('columnheader', { name: /Đơn giá/ })).not.toBeInTheDocument()
      expect(screen.queryByRole('columnheader', { name: /Thành tiền/ })).not.toBeInTheDocument()
    } finally {
      deniedPermissions.clear()
    }
  })

  it('hides money when the server says the doc price is outside the viewer company scope (D18)', async () => {
    mockDoc(twoLineDoc({ can_see_value: false }))
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).queryByRole('region', { name: 'Giá và tiền' })).not.toBeInTheDocument()
  })

  it('keeps the price box on a draft receipt for someone with stock_value.read', async () => {
    mockDoc(twoLineDoc())
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByRole('region', { name: 'Giá và tiền' })).toBeInTheDocument()
  })

  it('shows price fields on a confirmed receipt when the server sends prices', async () => {
    const base = twoLineDoc({ status: 2 })
    mockDoc({ ...base, lines: (base.lines ?? []).map((line) => ({ ...line, unit_cost: '5000.0000', amount: '50000.00' })) })
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xem chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')

    expect(within(dialog).getByRole('region', { name: 'Giá và tiền' })).toBeInTheDocument()
    expect(within(dialog).getByText(/Đơn giá/)).toBeInTheDocument()
  })
})

describe('StockDocDetailPage, kiểm kê bản nhẹ', () => {
  const countLine = {
    id: 90,
    line_no: 1,
    product_id: 6356,
    product_code: 'NHG4680',
    product_name: 'Nhãn',
    unit_name: 'Cái',
    brand_id: 6,
    condition: 1,
    lot_id: null,
    to_brand_id: null,
    to_condition: null,
    qty: '0.000',
    book_qty: '100.000',
    counted_qty: null,
    is_count_line: true,
    note: '',
  }
  const adjustDoc = (over: Partial<StockDoc> = {}) => draftDoc({ doc_type: 4, code: 'PD00005', reason_id: 9, lines: [], ...over })

  beforeEach(() => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? adjustDoc() : { total: 0, items: [] }),
    )
  })

  it('fills the count lines from the server and shows book quantity with an empty count box', async () => {
    apiPost.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5/count-lines' ? adjustDoc({ lines: [countLine] }) : { posted: false, errors: [], warnings: [], lines: [] }),
    )
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: /Lấy tồn sổ của kho/ }))

    const counted = await screen.findByLabelText('Số đếm dòng 1')
    expect(apiPost).toHaveBeenCalledWith('/api/stock/docs/5/count-lines')
    expect(counted).toHaveValue('')
    expect(screen.getByText('Chưa đếm')).toBeInTheDocument()
    expect(screen.getByText('100')).toBeInTheDocument()
  })

  it('computes the difference from the typed count and sends the count, not a hand-typed difference', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? adjustDoc({ lines: [countLine] }) : { total: 0, items: [] }),
    )
    apiPatch.mockImplementation(() => Promise.resolve(adjustDoc({ lines: [{ ...countLine, counted_qty: '95', qty: '-5' }] })))
    renderPage()
    const counted = await screen.findByLabelText('Số đếm dòng 1')
    fireEvent.change(counted, { target: { value: '95' } })
    fireEvent.blur(counted)

    expect(await screen.findByText('-5')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    const payload = apiPatch.mock.calls[0][1] as { lines: Record<string, unknown>[] }
    expect(payload.lines[0]).toMatchObject({ id: 90, is_count_line: true, counted_qty: 95 })
  })

  it('hides the book quantity and the difference when counting blind', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? adjustDoc({ lines: [{ ...countLine, counted_qty: '95' }] }) : { total: 0, items: [] }),
    )
    renderPage()
    expect(await screen.findByText('-5')).toBeInTheDocument()
    expect(screen.getByText('100')).toBeInTheDocument()

    fireEvent.click(screen.getByRole('switch', { name: 'Ẩn tồn sổ' }))

    expect(screen.queryByText('-5')).not.toBeInTheDocument()
    expect(screen.queryByText('100')).not.toBeInTheDocument()
    expect(screen.getByLabelText('Số đếm dòng 1')).toHaveValue('95')
  })

  //  Demo dev 21/12 (N19): cảnh báo *tồn sổ đã đổi* phải hiện ngay khi mở phiếu, không đợi bấm Kiểm tồn.
  it('runs Kiểm tồn once on opening a draft with count lines and shows the book-changed warning', async () => {
    const warning = 'Tồn sổ dòng 1 đã đổi: lúc lưu 100, nay 90'
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? adjustDoc({ lines: [countLine] }) : { total: 0, items: [] }),
    )
    apiPost.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/docs/5/preview'
          ? { posted: false, errors: [], warnings: [{ rule: 'r31', level: 'warning', message: warning }], lines: [] }
          : {},
      ),
    )
    renderPage()
    expect(await screen.findByText(warning)).toBeInTheDocument()
    expect(apiPost.mock.calls.filter(([url]) => url === '/api/stock/docs/5/preview')).toHaveLength(1)
  })

  it('does not run Kiểm tồn by itself on a draft without count lines', async () => {
    renderPage()
    await screen.findByRole('button', { name: /Lấy tồn sổ của kho/ })
    expect(apiPost).not.toHaveBeenCalledWith('/api/stock/docs/5/preview', undefined, expect.anything())
  })

  it('offers the fill button only on adjustment drafts', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? draftDoc() : { total: 0, items: [] }),
    )
    renderPage()
    await screen.findByLabelText('Ghi chú')
    expect(screen.queryByRole('button', { name: /Lấy tồn sổ của kho/ })).not.toBeInTheDocument()
  })

  it('hides the fill button from someone who may edit the draft but may not read stock', async () => {
    deniedPermissions.add('stock.read')
    try {
      renderPage()
      await screen.findByLabelText('Ghi chú')
      expect(screen.getByRole('button', { name: /Lưu nháp/ })).toBeInTheDocument()
      expect(screen.queryByRole('button', { name: /Lấy tồn sổ của kho/ })).not.toBeInTheDocument()
    } finally {
      deniedPermissions.clear()
    }
  })

  it('writes the typed count into the save payload without leaving the box first', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? adjustDoc({ lines: [countLine] }) : { total: 0, items: [] }),
    )
    apiPatch.mockImplementation(() => Promise.resolve(adjustDoc({ lines: [{ ...countLine, counted_qty: '0', qty: '-100' }] })))
    renderPage()
    const counted = await screen.findByLabelText('Số đếm dòng 1')
    fireEvent.change(counted, { target: { value: '0' } })

    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    const payload = apiPatch.mock.calls[0][1] as { lines: Record<string, unknown>[] }
    expect(payload.lines[0]).toMatchObject({ id: 90, is_count_line: true, counted_qty: 0 })
  })
})

describe('StockDocDetailPage, receipt price updated from the PO (D19)', () => {
  const updatedReceipt = () => {
    const base = twoLineDoc({ status: 2, price_updated_at: '2026-12-13T09:30:00' })
    return {
      ...base,
      lines: (base.lines ?? []).map((line) => ({
        ...line,
        unit_cost: '4200.0000',
        amount: '42000.00',
        current_unit_cost: '4500.0000',
        current_amount: '45000.00',
      })),
    }
  }

  it('says when the price was last updated from the PO and shows the receipt price below the current one', async () => {
    mockDoc(updatedReceipt())
    renderPage()
    expect(await screen.findByText(/Giá đã cập nhật theo ĐMH ngày 13\/12\/2026/)).toBeInTheDocument()
    expect(screen.getAllByText('lúc nhập 4.200').length).toBeGreaterThan(0)
  })

  it('has no update sentence when the price was never updated', async () => {
    mockDoc(twoLineDoc({ status: 2, price_updated_at: null }))
    renderPage()
    await screen.findByText('nhật ký stock_doc 5')
    expect(screen.queryByText(/Giá đã cập nhật theo ĐMH/)).not.toBeInTheDocument()
  })

  it('shows neither the sentence nor any price to someone without stock_value.read', async () => {
    deniedPermissions.add('stock_value.read')
    try {
      mockDoc(updatedReceipt())
      renderPage()
      await screen.findByText('nhật ký stock_doc 5')
      expect(screen.queryByText(/Giá đã cập nhật theo ĐMH/)).not.toBeInTheDocument()
      expect(screen.queryByText(/lúc nhập|4\.500|chờ kế toán/)).not.toBeInTheDocument()
    } finally {
      deniedPermissions.delete('stock_value.read')
    }
  })
})

//  L6 (chạy thử phiếu kho 14/12, bao-CR-810 phần B): nút *Mở phiếu chuyển lỗi / hủy* của hộp *Chuyển giữa kho con* mở phiếu
//  chưa có Loại nhập xuất; người dùng phải bấm thêm khoảng tám thao tác. Đường dẫn mang `reason_code`, phiếu điền sẵn loại.
describe('StockDocDetailPage opened from the move-between-subs dialog (L6)', () => {
  const REASONS = [
    { id: 41, code: 'PHAT_HIEN_LOI', name: 'Phát hiện lỗi', doc_type: 3, is_active: true },
    { id: 42, code: 'XU_LY_XONG', name: 'Xử lý xong', doc_type: 3, is_active: true },
  ]
  const WAREHOUSES = [
    { id: 15, code: 'DEGOCTL', name: 'Lỗi', parent_name: 'Dego Cần Thơ', level: 2, sub_kind: 3, uses_stock_ledger: true, is_group: false, is_active: true },
    { id: 11, code: 'NLDEGO', name: 'Nguyên liệu', parent_name: 'Dego Cần Thơ', level: 2, sub_kind: 1, uses_stock_ledger: true, is_group: false, is_active: true },
  ]

  function renderNew(search: string) {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/reasons'
          ? { total: REASONS.length, items: REASONS }
          : url === '/api/warehouses'
            ? { total: WAREHOUSES.length, items: WAREHOUSES }
            : { total: 0, items: [] },
      ),
    )
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    return render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={[`/inventory/docs/new?${search}`]}>
          <Routes>
            <Route path="/inventory/docs/:id" element={<StockDocDetailPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    )
  }

  const DIALOG_LINK = new URLSearchParams({
    type: '3',
    company_id: '7',
    warehouse_id: '15',
    to_warehouse_id: '11',
    product_id: '300',
    product_code: 'NL0001',
    product_name: 'Gừng khô',
    unit_name: 'kg',
    condition: '1',
    reason_code: 'XU_LY_XONG',
  }).toString()

  it('fills the reason, both sub warehouses and the line', async () => {
    renderNew(DIALOG_LINK)
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Loại nhập xuất' })).toHaveTextContent('Xử lý xong'))
    expect(screen.getByRole('combobox', { name: 'Kho' })).toHaveTextContent('Lỗi')
    //  bao-CR-810 rút gọn kho con: ngăn Dùng được duy nhất của kho ghi bằng tên kho.
    expect(screen.getByRole('combobox', { name: 'Kho đến' })).toHaveTextContent(/^Dego Cần Thơ$/)
    expect(screen.getAllByText(/NL0001/).length).toBeGreaterThan(0)
  })

  it('leaves the reason empty for an unknown code instead of guessing', async () => {
    renderNew(DIALOG_LINK.replace('XU_LY_XONG', 'KHONG_CO'))
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Kho đến' })).toHaveTextContent(/^Dego Cần Thơ$/))
    expect(screen.getByRole('combobox', { name: 'Loại nhập xuất' })).not.toHaveTextContent('Xử lý xong')
  })
})

describe('StockDocDetailPage, phase-02 two-step transfer and review', () => {
  //  Phiếu gửi PC20140 (dữ liệu giả của phase-02 mục 3): DEGOCT › Bao bì sang AGRI, đã xác nhận, chưa nhận lần nào.
  const sendDoc = (over: Partial<StockDoc> = {}) =>
    draftDoc({
      doc_type: 3,
      code: 'PC20140',
      doc_no: 'PC20140',
      status: 2,
      transfer_kind: 3,
      warehouse_name: 'Bao bì',
      warehouse_site_name: 'DEGOCT',
      to_warehouse_id: 90,
      to_warehouse_name: 'Hàng đang đi đường',
      dest_warehouse_id: 70,
      dest_warehouse_name: 'AGRI',
      posted_at: '2026-12-15T08:40:00',
      posted_by_name: 'Thủ kho A',
      transit: {
        state: 1,
        days: 1,
        dest_site_id: 70,
        dest_site_name: 'AGRI',
        lines: [{ line_id: 85, sent_qty: '10', received_qty: '0', defect_qty: '0', lost_qty: '0', remaining_qty: '10' }],
        followups: [],
        can_receive: true,
      },
      review: { instance_id: null, state: null, can_restart: false, my_task_id: null, changed_after_approval: false },
      ...over,
    })

  it('shows the trip state, the four steps and Nhận hàng for the receiving keeper', async () => {
    mockDoc(sendDoc())
    renderPage()
    expect(await screen.findByText('Đang vận chuyển · 1 ngày')).toBeInTheDocument()
    expect(screen.getByText('2. Đã xuất khỏi DEGOCT › Bao bì')).toBeInTheDocument()
    expect(screen.getByText('4. AGRI đã nhận')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Nhận hàng' }))
    expect(await screen.findByRole('dialog', { name: 'Nhận hàng tại AGRI' })).toBeInTheDocument()
  })

  //  Demo dev 21/12 (N9): chuyến xong mà hao hụt 20 vẫn ghi *Đã nhận đủ*.
  it('says Đã nhận xong with the loss when a finished trip lost goods', async () => {
    mockDoc(
      sendDoc({
        transit: {
          state: 2, days: 2, dest_site_id: 70, dest_site_name: 'AGRI', followups: [], can_receive: false,
          lines: [{ line_id: 85, sent_qty: '100', received_qty: '80', defect_qty: '0', lost_qty: '20', remaining_qty: '0' }],
        },
      }),
    )
    renderPage()
    expect(await screen.findByText('Đã nhận xong (hao hụt 20)')).toBeInTheDocument()
    expect(screen.queryByText('Đã nhận đủ')).not.toBeInTheDocument()
  })

  it('keeps Đã nhận đủ when a finished trip lost nothing', async () => {
    mockDoc(
      sendDoc({
        transit: {
          state: 2, days: 2, dest_site_id: 70, dest_site_name: 'AGRI', followups: [], can_receive: false,
          lines: [{ line_id: 85, sent_qty: '10', received_qty: '10', defect_qty: '0', lost_qty: '0', remaining_qty: '0' }],
        },
      }),
    )
    renderPage()
    expect(await screen.findByText('Đã nhận đủ')).toBeInTheDocument()
  })

  it('opens the stock doc print page in a new tab', async () => {
    mockDoc(sendDoc())
    renderPage()
    const link = await screen.findByRole('link', { name: 'In phiếu' })
    expect(link).toHaveAttribute('href', '/print/stock-doc/5')
    expect(link).toHaveAttribute('target', '_blank')
  })

  it('hides Nhận hàng when the server says this viewer cannot receive, or lacks approve', async () => {
    const doc = sendDoc()
    mockDoc({ ...doc, transit: doc.transit ? { ...doc.transit, can_receive: false } : null })
    renderPage()
    await screen.findByText('Đang vận chuyển · 1 ngày')
    expect(screen.queryByRole('button', { name: 'Nhận hàng' })).not.toBeInTheDocument()
  })

  it('shows Duyệt / Từ chối only when the viewer has a pending task on the latest review', async () => {
    mockDoc(sendDoc())
    renderPage()
    await screen.findByText('Đang vận chuyển · 1 ngày')
    expect(screen.queryByRole('button', { name: 'Duyệt' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Từ chối' })).not.toBeInTheDocument()
    expect(screen.getByText(/Phiếu này chưa vào luồng duyệt/)).toBeInTheDocument()
  })

  it('opens the shared approval dialog on the Từ chối card, without a Trả lại card', async () => {
    const doc = sendDoc({ review: { instance_id: null, state: 1, can_restart: false, my_task_id: 9, changed_after_approval: false } })
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url.endsWith('/my-tasks')) {
        return Promise.resolve({
          total: 1,
          items: [{ id: 9, instance_id: 3, entity: 'stock_doc', entity_id: 5, entity_code: 'PC20140', entity_title: 'Phiếu chuyển' }],
        })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Từ chối' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).queryByText(/Trả lại/)).not.toBeInTheDocument()
    expect(within(dialog).getByText('Phiếu kho giữ nguyên; người lập và quản lý kho được báo.')).toBeInTheDocument()
    expect(within(dialog).getByRole('radio', { name: /Từ chối/ })).toBeChecked()
  })

  it('approves at once on Duyệt, without the dialog, and only once on a double click', async () => {
    const doc = sendDoc({ review: { instance_id: null, state: 1, can_restart: false, my_task_id: 9, changed_after_approval: false } })
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url.endsWith('/my-tasks')) {
        return Promise.resolve({
          total: 1,
          items: [{ id: 9, instance_id: 3, entity: 'stock_doc', entity_id: 5, entity_code: 'PC20140', entity_title: 'Phiếu chuyển' }],
        })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
    apiPost.mockImplementation(() => new Promise(() => {}))
    renderPage()
    const button = await screen.findByRole('button', { name: 'Duyệt' })
    fireEvent.click(button)
    fireEvent.click(button)
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/approvals/3/approve', { comment: '', subject: {} }))
    expect(apiPost.mock.calls.filter(([url]) => url === '/api/approvals/3/approve')).toHaveLength(1)
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('offers Gửi kiểm duyệt lại when the review can restart, and calls the endpoint once', async () => {
    mockDoc(sendDoc({ review: { instance_id: null, state: null, can_restart: true, my_task_id: null, changed_after_approval: false } }))
    apiPost.mockImplementation(() => Promise.resolve({ instance_id: 4, state: 1, can_restart: false, my_task_id: null, changed_after_approval: false }))
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Gửi kiểm duyệt lại' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/stock/docs/5/start-review'))
  })

  //  Agent 2 4e870c566: start-review gác bằng read, người nộp lần cuối không có approve vẫn gửi lại được khi máy chủ cho.
  it('follows the server can_restart flag alone, even without stock_doc.approve', async () => {
    mockDoc(sendDoc({ review: { instance_id: 4, state: 5, can_restart: true, my_task_id: null, changed_after_approval: false } }))
    deniedPermissions.add('stock_doc.approve')
    try {
      renderPage()
      expect(await screen.findByRole('button', { name: 'Gửi kiểm duyệt lại' })).toBeInTheDocument()
    } finally {
      deniedPermissions.delete('stock_doc.approve')
    }
  })

  it('hides Gửi kiểm duyệt lại when the server says no, even for an approver', async () => {
    mockDoc(sendDoc({ review: { instance_id: 4, state: 5, can_restart: false, my_task_id: null, changed_after_approval: false } }))
    renderPage()
    await screen.findByText('Đang vận chuyển · 1 ngày')
    expect(screen.queryByRole('button', { name: 'Gửi kiểm duyệt lại' })).not.toBeInTheDocument()
  })

  //  Agent 2 chốt 15/12: `review = null` là phiếu không thuộc diện duyệt, không ghi *chưa vào luồng*.
  it('says nothing about the flow when the server sends review = null', async () => {
    mockDoc(sendDoc({ review: null }))
    renderPage()
    await screen.findByText('Đang vận chuyển · 1 ngày')
    expect(screen.getByText('Lịch sử duyệt')).toBeInTheDocument()
    expect(screen.queryByText(/chưa vào luồng duyệt/)).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Gửi kiểm duyệt lại' })).not.toBeInTheDocument()
  })

  it('points a trip receive doc to the send doc review instead of saying it has no flow', async () => {
    mockDoc(
      sendDoc({
        transit: {
          state: 2, days: 1, dest_site_id: 70, dest_site_name: 'AGRI', send_doc_id: 40, send_doc_no: 'PC20140',
          lines: [], followups: [], can_receive: false,
        },
        review: { instance_id: null, state: null, can_restart: false, my_task_id: null, changed_after_approval: false, send_doc_id: 40 },
      }),
    )
    renderPage()
    const link = await screen.findByRole('link', { name: 'PC20140' })
    expect(link).toHaveAttribute('href', '/inventory/docs/40')
    expect(screen.queryByText(/chưa vào luồng duyệt/)).not.toBeInTheDocument()
  })

  //  Agent 2 318c8bb72 (N3): gửi kiểm duyệt lại qua phiếu nhận hay phiếu gửi như nhau.
  it('offers Gửi kiểm duyệt lại on a trip receive doc when the server allows it, posting the receive doc id', async () => {
    mockDoc(
      sendDoc({
        transit: {
          state: 2, days: 1, dest_site_id: 70, dest_site_name: 'AGRI', send_doc_id: 40, send_doc_no: 'PC20140',
          lines: [], followups: [], can_receive: false,
        },
        review: { instance_id: 4, state: 5, can_restart: true, my_task_id: null, changed_after_approval: false, send_doc_id: 40 },
      }),
    )
    apiPost.mockImplementation(() => Promise.resolve({ instance_id: 6, state: 1, can_restart: false, my_task_id: null, changed_after_approval: false, send_doc_id: 40 }))
    renderPage()
    expect(await screen.findByRole('link', { name: 'PC20140' })).toBeInTheDocument()
    expect(screen.getByText(/Phiên duyệt trước đã dừng/)).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Gửi kiểm duyệt lại' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/stock/docs/5/start-review'))
  })

  it('says the previous review stopped when a withdrawn session can restart', async () => {
    mockDoc(sendDoc({ review: { instance_id: 4, state: 5, can_restart: true, my_task_id: null, changed_after_approval: false } }))
    renderPage()
    expect(await screen.findByText(/Phiên duyệt trước đã dừng/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Gửi kiểm duyệt lại' })).toBeInTheDocument()
  })

  //  Bấm thử 15/12: màn phiếu kho không có nút rút nào, người trình phải gọi thẳng API (phase-02 mục 12.4, G13 cho rút).
  it('lets the starter withdraw an unsigned session with a reason', async () => {
    const doc = sendDoc({ review: { instance_id: 4, state: 1, can_restart: false, my_task_id: null, changed_after_approval: false } })
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/approvals/4/trail') {
        return Promise.resolve({ instance: { id: 4, status: 1, started_by_employee_id: 2 }, lines: [], tasks: [{ id: 1, status: 2 }] })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
    apiPost.mockImplementation(() => Promise.resolve({ id: 4, status: 5 }))
    useAuthStore.setState({ user: { employee_id: 2 } as AuthUser })
    try {
      renderPage()
      fireEvent.click(await screen.findByRole('button', { name: 'Rút phiên duyệt' }))
      const dialog = await screen.findByRole('dialog')
      const submit = within(dialog).getByRole('button', { name: 'Rút phiên' })
      expect(submit).toBeDisabled()
      fireEvent.change(within(dialog).getByLabelText('Lý do rút'), { target: { value: 'chọn nhầm luồng' } })
      fireEvent.click(submit)
      await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/approvals/4/withdraw', { reason: 'chọn nhầm luồng' }))
    } finally {
      useAuthStore.setState({ user: null })
    }
  })

  it('hides the withdraw button from someone who did not start the session', async () => {
    const doc = sendDoc({ review: { instance_id: 4, state: 1, can_restart: false, my_task_id: null, changed_after_approval: false } })
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/approvals/4/trail') {
        return Promise.resolve({ instance: { id: 4, status: 1, started_by_employee_id: 2 }, lines: [], tasks: [] })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
    useAuthStore.setState({ user: { employee_id: 7 } as AuthUser })
    try {
      renderPage()
      await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/approvals/4/trail'))
      await screen.findByText('Đang vận chuyển · 1 ngày')
      expect(screen.queryByRole('button', { name: 'Rút phiên duyệt' })).not.toBeInTheDocument()
    } finally {
      useAuthStore.setState({ user: null })
    }
  })

  it('needs stock_scrap.cancel to cancel a doc that put goods into the Hủy sub-warehouse', async () => {
    //  Máy chủ cũ chưa trả cờ N1: tự suy từ loại kho nhận trong danh mục kho.
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(draftDoc({ doc_type: 3, status: 2, to_warehouse_id: 41, transfer_kind: 2 }))
      if (url === '/api/warehouses') {
        return Promise.resolve({ total: 1, items: [{ id: 41, code: 'HUY', name: 'Hủy', is_active: true, level: 2, sub_kind: 5 }] })
      }
      return Promise.resolve({ total: 0, items: [] })
    })
    deniedPermissions.add('stock_scrap.cancel')
    try {
      renderPage()
      await screen.findByText('nhật ký stock_doc 5')
      await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/warehouses', expect.anything()))
      await waitFor(() => expect(screen.queryByRole('button', { name: /Hủy phiếu/ })).not.toBeInTheDocument())
    } finally {
      deniedPermissions.delete('stock_scrap.cancel')
    }
  })

  it('follows the server cancel flags (N1) over its own guess', async () => {
    mockDoc(draftDoc({ doc_type: 3, status: 2, to_warehouse_id: 41, cancel_needs_scrap: false, can_cancel: true }))
    deniedPermissions.add('stock_scrap.cancel')
    try {
      renderPage()
      expect(await screen.findByRole('button', { name: /Hủy phiếu/ })).toBeInTheDocument()
    } finally {
      deniedPermissions.delete('stock_scrap.cancel')
    }
  })

  //  V5 bản rà seri: hủy xong mà seri đã đi tiếp thì phải nói, không chỉ báo Đã hủy phiếu.
  it('repeats the warnings of the server after cancelling', async () => {
    mockDoc(draftDoc({ doc_type: 3, status: 2, can_cancel: true }))
    const message = 'SN-1 đã đi tiếp bằng PX00035, sổ seri giữ chỗ mới'
    apiPost.mockImplementation(() =>
      Promise.resolve({ posted: true, errors: [], warnings: [{ rule: 41, level: 'warning', message }], lines: [], doc: draftDoc({ status: 2 }) }),
    )
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: /Hủy phiếu/ }))
    const dialog = await screen.findByRole('dialog')
    fireEvent.change(within(dialog).getByLabelText('Lý do hủy'), { target: { value: 'Ghi nhầm' } })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Hủy phiếu' }))
    await waitFor(() => expect(toastWarning.mock.calls.map(([text]) => text)).toEqual([message]))
    expect(toastError).not.toHaveBeenCalled()
  })

  //  Demo dev 21/12 (N18): người lập không thấy nút Hủy phiếu, không biết vì sao.
  it('shows a disabled Hủy phiếu with the reason when the maker cannot cancel their own doc', async () => {
    const reason = 'Người lập không tự hủy phiếu này; nhờ người khác có quyền hủy'
    mockDoc(draftDoc({ doc_type: 3, status: 2, can_cancel: false, cancel_block: reason }))
    renderPage()
    const button = await screen.findByRole('button', { name: /Hủy phiếu/ })
    expect(button).toBeDisabled()
    expect(button).toHaveAttribute('title', reason)
    expect(screen.getByText(`${reason}.`)).toBeInTheDocument()
  })

  it('shows a disabled Xác nhận with the reason when the maker cannot confirm their own adjustment', async () => {
    const reason = 'Người lập không tự xác nhận phiếu điều chỉnh; nhờ người khác có quyền xác nhận'
    mockDoc(draftDoc({ doc_type: 4, confirm_block: reason }))
    renderPage()
    const button = await screen.findByRole('button', { name: 'Xác nhận' })
    expect(button).toBeDisabled()
    expect(button).toHaveAttribute('title', reason)
    expect(screen.getByText(`${reason}.`)).toBeInTheDocument()
  })

  it('hides cancel when the server says this viewer cannot cancel in the doc company', async () => {
    mockDoc(draftDoc({ doc_type: 3, status: 2, can_cancel: false }))
    renderPage()
    await screen.findByText('nhật ký stock_doc 5')
    expect(screen.queryByRole('button', { name: /Hủy phiếu/ })).not.toBeInTheDocument()
  })
})

describe('StockDocDetailPage, Xác nhận xuất with the actual quantity (phase-02 mục 3.2)', () => {
  const draftSend = () =>
    draftDoc({
      doc_type: 3,
      code: 'PC20141',
      transfer_kind: 3,
      warehouse_name: 'Bao bì',
      warehouse_site_name: 'DEGOCT',
      to_warehouse_id: 90,
      dest_warehouse_id: 70,
      dest_warehouse_name: 'AGRI',
    })

  beforeEach(() => {
    mockDoc(draftSend())
    apiPost.mockImplementation((url: string) =>
      Promise.resolve(
        url.endsWith('/preview')
          ? {
              posted: false,
              errors: [],
              warnings: [],
              lines: [{ line_id: 85, line_no: 1, product_id: 6356, warehouse_id: 32, brand_id: 6, condition: 1, qty_before: 8, qty_change: -10, qty_after: -2 }],
            }
          : { posted: true, errors: [], warnings: [], lines: [], doc: draftSend() },
      ),
    )
  })

  it('flags an actual quantity above the document at the line and blocks agreeing', async () => {
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xác nhận xuất' }))
    const box = await screen.findByLabelText('Thực xuất dòng 1')
    fireEvent.change(box, { target: { value: '11' } })
    expect(await screen.findByText(/Không lớn hơn số trên phiếu/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Đồng ý xác nhận' })).toBeDisabled()
  })

  it('sends the short pick with the confirmation; a block shows the number read-only with no agree button (G19)', async () => {
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xác nhận xuất' }))
    //  Tồn kho đi có 8, phiếu ghi 10: bốc 8 là hợp lệ.
    fireEvent.change(await screen.findByLabelText('Thực xuất dòng 1'), { target: { value: '8' } })
    expect(screen.getByText('Bốc thiếu 2')).toBeInTheDocument()

    apiPost.mockImplementationOnce(() =>
      Promise.reject({ response: { data: { error: { code: 'stock_doc_blocked', details: { errors: [{ rule: 21, level: 'block', message: 'Người xác nhận phải khác người lập' }] } } } } }),
    )
    fireEvent.click(screen.getByRole('button', { name: 'Đồng ý xác nhận' }))
    expect(await screen.findByText('Người xác nhận phải khác người lập')).toBeInTheDocument()
    const confirmCalls = apiPost.mock.calls.filter(([url]) => url === '/api/stock/docs/5/confirm')
    expect(confirmCalls).toHaveLength(1)
    expect(confirmCalls[0][1]).toEqual({ acknowledged: false, lines: [{ line_id: 85, qty: 8 }] })
    //  Demo dev 21/12: bị chặn thì chỉ còn nút Đóng; số đã gõ vẫn hiện (chỉ xem) để biết lần bấm đã gửi gì.
    expect(screen.queryByRole('button', { name: 'Đồng ý xác nhận' })).not.toBeInTheDocument()
    expect(screen.queryByLabelText('Thực xuất dòng 1')).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Đóng' })).toBeInTheDocument()
  })

  //  Rà 22/12 (Y1, biên bản 261221 mục 20): luật 42 *thực xuất 3 nhưng ghi 4 seri* chỉ máy chủ biết sau khi có số mới, nên
  //  lần bấm đầu gửi `acknowledged: false`; có cảnh báo thì hộp dừng lại cho đọc.
  it('lets the keeper read the serial warning of a short pick before the document is posted (Y1)', async () => {
    const line = { ...firstLine(), qty: 4, serial_nos: ['S1', 'S2', 'S3', 'S4'] }
    mockDoc(draftDoc({ doc_type: 2, code: 'PX00043', lines: [line] }))
    apiPost.mockImplementation((url: string, body: { acknowledged?: boolean; lines?: unknown[] }) => {
      const base = { posted: false, errors: [], warnings: [] as unknown[], lines: [] }
      if (url.endsWith('/preview')) return Promise.resolve(base)
      const warnings = body.lines?.length ? [{ rule: 42, level: 'warn', message: 'Dòng 1 thực xuất 3 nhưng ghi 4 seri', line_no: 1 }] : []
      return Promise.resolve(warnings.length && !body.acknowledged ? { ...base, warnings } : { ...base, posted: true, warnings, doc: draftDoc({ doc_type: 2 }) })
    })
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    fireEvent.change(await screen.findByLabelText('Thực xuất dòng 1'), { target: { value: '3' } })
    if (!screen.queryByText(/ghi 4 seri/)) fireEvent.click(screen.getByRole('button', { name: 'Đồng ý xác nhận' }))
    expect(await screen.findByText(/ghi 4 seri/)).toBeInTheDocument()
    expect(apiPost.mock.calls.filter(([url, body]) => url.endsWith('/confirm') && body.acknowledged)).toHaveLength(0)
    expect(within(screen.getByRole('dialog')).getByRole('status')).toHaveTextContent('Phiếu chưa ghi sổ')

    //  Đọc rồi sửa thêm lần nữa: cảnh báo đang bày không phải của số mới, phải hỏi lại.
    const agree = () => fireEvent.click(screen.getByRole('button', { name: 'Đồng ý xác nhận' }))
    const confirms = () => apiPost.mock.calls.filter(([url]) => url.endsWith('/confirm')).map(([, body]) => body)
    fireEvent.change(screen.getByLabelText('Thực xuất dòng 1'), { target: { value: '2' } })
    agree()
    await waitFor(() => expect(confirms()).toHaveLength(2))
    expect(confirms()[1].acknowledged).toBe(false)

    //  Bấm lại với đúng số đã đọc thì ghi sổ, vẫn gửi kèm số.
    await waitFor(() => expect(screen.getByRole('button', { name: 'Đồng ý xác nhận' })).toBeEnabled())
    agree()
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(confirms()).toHaveLength(3)
    expect(confirms()[2]).toMatchObject({ acknowledged: true, lines: confirms()[1].lines })
  })

  it('sends no lines when the keeper keeps the document quantity', async () => {
    mockDoc(draftSend())
    apiPost.mockImplementation((url: string) =>
      Promise.resolve(
        url.endsWith('/preview')
          ? { posted: false, errors: [], warnings: [], lines: [] }
          : { posted: true, errors: [], warnings: [], lines: [], doc: draftSend() },
      ),
    )
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Xác nhận xuất' }))
    fireEvent.click(await screen.findByRole('button', { name: 'Đồng ý xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/stock/docs/5/confirm', { acknowledged: true }, expect.anything()))
  })
})

/** Dòng mẫu của `draftDoc` để dựng dòng khác. */
function firstLine(): StockDocLine {
  const line = draftDoc().lines?.[0]
  if (!line) throw new Error('draftDoc phải có một dòng')
  return line
}

describe('StockDocDetailPage, price-sync adjustment made by the system (chạy thử giá kho hướng B)', () => {
  //  PD20163 của ca thử PO00385: sửa giá 1.000 → 1.200, còn 60 / 100 trong kho, 40 đã xuất. Vào tồn 12.000, vào chi phí 8.000.
  const priceSyncDoc = () =>
    draftDoc({
      doc_type: 4,
      status: 2,
      doc_no: 'PD20163',
      is_auto: true,
      can_cancel: false,
      source_code: 'PO00385',
      lines: [
        { ...firstLine(), id: 91, line_no: 1, qty: 0, amount: '12000', expense_amount: null },
        { ...firstLine(), id: 92, line_no: 2, qty: 0, amount: '0', expense_amount: '8000', note: 'Phần hàng đã xuất: vào chi phí' },
      ],
    })

  it('shows the expense part of the price change next to the stock part (G1)', async () => {
    mockDoc(priceSyncDoc())
    renderPage()
    expect(await screen.findByRole('columnheader', { name: /Vào chi phí/ })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /Vào tồn/ })).toBeInTheDocument()
    expect(screen.getByTestId('expense-summary')).toHaveTextContent(/Phần chênh 20\.000 = vào tồn 12\.000 \+ vào chi phí 8\.000/)
  })

  it('keeps the expense part signed on a price cut', async () => {
    const [stockLine, expenseLine] = priceSyncDoc().lines ?? []
    mockDoc({ ...priceSyncDoc(), lines: [{ ...stockLine, amount: '-59940' }, { ...expenseLine, expense_amount: '-39960' }] })
    renderPage()
    expect(await screen.findByTestId('expense-summary')).toHaveTextContent(/Phần chênh -99\.900 = vào tồn -59\.940 \+ vào chi phí -39\.960/)
  })

  it('hides the expense column and summary from viewers without stock value rights', async () => {
    mockDoc(priceSyncDoc())
    deniedPermissions.add('stock_value.read')
    try {
      renderPage()
      await screen.findByText('nhật ký stock_doc 5')
      expect(screen.queryByRole('columnheader', { name: /Vào chi phí/ })).not.toBeInTheDocument()
      expect(screen.queryByTestId('expense-summary')).not.toBeInTheDocument()
    } finally {
      deniedPermissions.delete('stock_value.read')
    }
  })

  it('offers neither cancel nor copy on a system-made document, and explains the empty history (G2)', async () => {
    //  Chạy thử 15/12: phiếu ngầm vẫn hiện Hủy phiếu, Sao chép; bấm Hủy chỉ ra câu chặn của máy chủ.
    mockDoc({ ...priceSyncDoc(), can_cancel: undefined })
    renderPage()
    expect(await screen.findByText(/Phiếu do máy lập khi sửa giá ĐMH PO00385/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Hủy phiếu/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Sao chép/ })).not.toBeInTheDocument()
  })

  it('shows no expense column on an ordinary document', async () => {
    mockDoc(draftDoc({ status: 2, doc_no: 'PN00005', lines: [{ ...firstLine(), amount: '10000' }] }))
    renderPage()
    await screen.findByText('nhật ký stock_doc 5')
    expect(screen.queryByRole('columnheader', { name: /Vào chi phí/ })).not.toBeInTheDocument()
    expect(screen.queryByText(/Phiếu do máy lập/)).not.toBeInTheDocument()
  })
})

describe('StockDocDetailPage, Lưu và xác nhận for defect moves inside one site (chạy lại 15/12, góc người dùng)', () => {
  //  Agama (40): Lỗi (41) về Hàng DEGO (42); AGRI (50): Hàng DEGO (51).
  const SITE_WAREHOUSES = [
    { id: 40, code: 'AGAMA', name: 'Agama', is_active: true, level: 1 },
    { id: 41, code: 'AGAMA-LOI', name: 'Lỗi', is_active: true, level: 2, parent_id: 40, parent_name: 'Agama', sub_kind: 3, uses_stock_ledger: true },
    { id: 42, code: 'AGAMA-DG', name: 'Hàng DEGO', is_active: true, level: 2, parent_id: 40, parent_name: 'Agama', sub_kind: 1, uses_stock_ledger: true },
    { id: 50, code: 'AGRI', name: 'AGRI', is_active: true, level: 1 },
    { id: 51, code: 'AGRI-DG', name: 'Hàng DEGO', is_active: true, level: 2, parent_id: 50, parent_name: 'AGRI', sub_kind: 1, uses_stock_ledger: true },
  ]
  const defectMove = (toId: number) =>
    draftDoc({ doc_type: 3, warehouse_id: 41, to_warehouse_id: toId, transfer_kind: 2, note: 'Sửa nhãn xong' })

  function mockWith(doc: StockDoc) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/warehouses') return Promise.resolve({ total: SITE_WAREHOUSES.length, items: SITE_WAREHOUSES })
      return Promise.resolve({ total: 0, items: [] })
    })
  }

  it('confirms in one click without the agree dialog when nothing needs reading', async () => {
    mockWith(defectMove(42))
    apiPost.mockImplementation(() => Promise.resolve({ posted: true, errors: [], warnings: [], lines: [], doc: defectMove(42) }))
    renderPage()
    const button = await screen.findByRole('button', { name: 'Lưu và xác nhận' })
    expect(screen.queryByRole('button', { name: 'Xác nhận' })).not.toBeInTheDocument()
    fireEvent.click(button)
    await waitFor(() =>
      expect(apiPost).toHaveBeenCalledWith('/api/stock/docs/5/confirm', { acknowledged: false }, expect.anything()),
    )
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('falls back to the agree dialog when the server answers with warnings', async () => {
    mockWith(defectMove(42))
    apiPost.mockImplementation(() =>
      Promise.resolve({ posted: false, errors: [], warnings: [{ rule: 3, level: 'warning', message: 'Dòng NHG4680 chưa có giá.' }], lines: [] }),
    )
    renderPage()
    fireEvent.click(await screen.findByRole('button', { name: 'Lưu và xác nhận' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Dòng NHG4680 chưa có giá.')).toBeInTheDocument()
  })

  //  F2 bấm thử 15/12 (PC20184): phiếu MỚI bấm Lưu và xác nhận, lưu nháp xong /confirm trả 400 mà không hộp nào hiện; trình
  //  sửa của phiếu mới bị gỡ khi đổi đường dẫn nên kết quả rơi mất. Bấm lần hai mới thấy lỗi.
  it('shows the blocked dialog on the first click for a brand-new doc', async () => {
    const saved = defectMove(42)
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(saved)
      if (url === '/api/warehouses') return Promise.resolve({ total: SITE_WAREHOUSES.length, items: SITE_WAREHOUSES })
      return Promise.resolve({ total: 0, items: [] })
    })
    apiPost.mockImplementation((url: string) =>
      url.endsWith('/confirm') ? Promise.reject(new Error('400')) : Promise.resolve(saved),
    )
    const search = new URLSearchParams({
      type: '3', company_id: '2', warehouse_id: '41', to_warehouse_id: '42', product_id: '6356', product_code: 'NHG4680', qty: '2',
    })
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={[`/inventory/docs/new?${search}`]}>
          <Routes>
            <Route path="/inventory/docs/:id" element={<StockDocDetailPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    )
    fireEvent.change(await screen.findByLabelText('Ghi chú'), { target: { value: 'Sửa nhãn xong' } })
    fireEvent.click(await screen.findByRole('button', { name: 'Lưu và xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/stock/docs/5/confirm', { acknowledged: false }, expect.anything()))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Chưa xác nhận được phiếu')).toBeInTheDocument()
    expect(within(dialog).getByText('lỗi')).toBeInTheDocument()
    expect(apiPost.mock.calls.filter(([url]) => String(url).endsWith('/confirm'))).toHaveLength(1)
  })

  //  F3 bấm thử 15/12 (PC20178, PC20185): sau khi xác nhận ô Kho đến chỉ còn *Bao bì*, mất *Kho Lab Dego ›*.
  it('keeps the site in Kho đến after the doc is confirmed', async () => {
    mockWith({ ...defectMove(42), status: 2, dest_warehouse_id: 42, dest_warehouse_name: 'Hàng DEGO', to_warehouse_site_name: 'Agama' })
    renderPage()
    expect(await screen.findByText('Agama › Hàng DEGO')).toBeInTheDocument()
  })

  it('keeps the site from the doc itself when the warehouse list lacks the sub', async () => {
    const doc = { ...defectMove(42), status: 2, dest_warehouse_id: 42, dest_warehouse_name: 'Hàng DEGO', to_warehouse_site_name: 'Agama' }
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? doc : { total: 0, items: [] }),
    )
    renderPage()
    expect(await screen.findByText('Agama › Hàng DEGO')).toBeInTheDocument()
  })

  //  Y8 rà 22/12: ngăn Dùng được thì ghi tên kho, không ghi *Agama › Hàng DEGO*.
  it('names a usable destination bin by its site when the warehouse list lacks it', async () => {
    const doc = {
      ...defectMove(42),
      status: 2,
      dest_warehouse_id: 42,
      dest_warehouse_name: 'Hàng DEGO',
      to_warehouse_site_name: 'Agama',
      to_warehouse_kind: 1,
    }
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs/5' ? doc : { total: 0, items: [] }),
    )
    renderPage()
    expect((await screen.findAllByText('Agama')).length).toBeGreaterThan(0)
    expect(screen.queryByText('Agama › Hàng DEGO')).not.toBeInTheDocument()
  })

  it('keeps the normal two-step confirm across sites or without approve', async () => {
    mockWith(defectMove(51))
    const { unmount } = renderPage()
    expect(await screen.findByRole('button', { name: 'Xác nhận' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Lưu và xác nhận' })).not.toBeInTheDocument()
    unmount()

    mockWith(defectMove(42))
    deniedPermissions.add('stock_doc.approve')
    try {
      renderPage()
      await screen.findByText('nhật ký stock_doc 5')
      expect(screen.queryByRole('button', { name: 'Lưu và xác nhận' })).not.toBeInTheDocument()
    } finally {
      deniedPermissions.delete('stock_doc.approve')
    }
  })

  //  Plan 261219 (thay N4): ô Kho là kho vật lý, ngăn đứng ở ô Lấy từ. Phiếu lưu ở ngăn Lỗi mà máy chủ chưa trả warehouse_kind
  //  thì ô Lấy từ vẫn đọc Lỗi từ danh mục kho, không lùi về Dùng được (lùi là lưu lại sẽ chuyển nhầm ngăn).
  it('shows the physical site in Kho and the saved bin in Lấy từ (plan 261219)', async () => {
    mockWith(defectMove(42))
    renderPage()
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Kho' })).toHaveTextContent(/^Agama$/))
    expect(screen.getByRole('combobox', { name: 'Lấy từ' })).toHaveTextContent('Lỗi')
  })

  //  L11: thủ kho chỉ chọn kho mình ở ô Kho giao (`/api/warehouses/mine`); ô Kho đến vẫn đủ để chuyển sang kho vật lý khác.
  function mockKeeper(myIds: number[] | null) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(defectMove(42))
      if (url === '/api/warehouses') return Promise.resolve({ total: SITE_WAREHOUSES.length, items: SITE_WAREHOUSES })
      if (url === '/api/warehouses/mine') return Promise.resolve({ my_warehouse_ids: myIds })
      return Promise.resolve({ total: 0, items: [] })
    })
  }
  //  `ready`: chữ của ô khi danh mục kho đã về (ô Kho ghi tên kho vật lý).
  async function optionTexts(label: string, ready: RegExp = /^Agama$/) {
    const box = screen.getByRole('combobox', { name: label })
    await waitFor(() => expect(box).toHaveTextContent(ready))
    const user = userEvent.setup()
    await user.click(box)
    //  SearchSelect bày lựa chọn là nút trong hộp nổi (Radix Popover, role dialog).
    const names = within(await screen.findByRole('dialog')).getAllByRole('button').map((o) => o.textContent ?? '')
    await user.keyboard('{Escape}')
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    return names
  }

  it('offers only the keeper own warehouses as source, every site as destination (L11)', async () => {
    mockKeeper([40, 41, 42])
    renderPage()
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/warehouses/mine'))
    const source = await optionTexts('Kho')
    //  Plan 261219: ô Kho chỉ có kho vật lý, không còn dòng *kho › ngăn*.
    expect(source.some((t) => /^Agama(?! ›)/.test(t))).toBe(true)
    expect(source.some((t) => t.includes('›'))).toBe(false)
    expect(source.some((t) => t.includes('AGRI'))).toBe(false)
    const destination = await optionTexts('Kho đến', /^Agama$/)
    expect(destination.some((t) => /^AGRI(?! ›)/.test(t))).toBe(true)
  })

  it('does not filter when the server says the grant is wider than own (null)', async () => {
    mockKeeper(null)
    renderPage()
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/warehouses/mine'))
    const source = await optionTexts('Kho')
    expect(source.some((t) => /^AGRI(?! ›)/.test(t))).toBe(true)
  })

  it('tells a keeper with no warehouse yet why the list is empty, keeping the saved one (L11)', async () => {
    mockKeeper([])
    renderPage()
    expect(await screen.findByText(/Bạn chưa được giao kho nào/)).toBeInTheDocument()
    //  Kho đã lưu trên phiếu vẫn hiện (withCurrent, kho vật lý chứa ngăn của phiếu) để không mất giá trị khi mở lại phiếu.
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Kho' })).toHaveTextContent(/^Agama$/))
    expect(screen.getByRole('combobox', { name: 'Kho' })).not.toHaveTextContent('Chọn kho')
  })
})

describe('StockDocDetailPage, Kho đến sends dest_warehouse_id (phần A, 15/12)', () => {
  //  Agama (40): Lỗi (41), Hàng DEGO (42); AGRI (50): Hàng DEGO (51), Hủy (52); Đang vận chuyển (90): Xe (91).
  const WAREHOUSES = [
    { id: 40, code: 'AGAMA', name: 'Agama', is_active: true, level: 1, warehouse_type: 1 },
    { id: 41, code: 'AGAMA-LOI', name: 'Lỗi', is_active: true, level: 2, parent_id: 40, parent_name: 'Agama', sub_kind: 3, uses_stock_ledger: true },
    { id: 42, code: 'AGAMA-DG', name: 'Hàng DEGO', is_active: true, level: 2, parent_id: 40, parent_name: 'Agama', sub_kind: 1, uses_stock_ledger: true },
    { id: 50, code: 'AGRI', name: 'AGRI', is_active: true, level: 1, warehouse_type: 1 },
    { id: 51, code: 'AGRI-DG', name: 'Hàng DEGO', is_active: true, level: 2, parent_id: 50, parent_name: 'AGRI', sub_kind: 1, uses_stock_ledger: true },
    { id: 52, code: 'AGRI-HUY', name: 'Hủy', is_active: true, level: 2, parent_id: 50, parent_name: 'AGRI', sub_kind: 5, uses_stock_ledger: true },
    { id: 90, code: 'DVC', name: 'Đang vận chuyển', is_active: true, level: 1, warehouse_type: 4 },
    { id: 91, code: 'DVC-XE', name: 'Xe', is_active: true, level: 2, parent_id: 90, parent_name: 'Đang vận chuyển', sub_kind: 1, uses_stock_ledger: true },
  ]
  function mockDoc(doc: StockDoc) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/warehouses') return Promise.resolve({ total: WAREHOUSES.length, items: WAREHOUSES })
      if (url === '/api/warehouses/mine') return Promise.resolve({ my_warehouse_ids: null })
      return Promise.resolve({ total: 0, items: [] })
    })
  }
  const transfer = (over: Partial<StockDoc> = {}) =>
    draftDoc({ doc_type: 3, warehouse_id: 42, warehouse_name: 'Hàng DEGO', to_warehouse_id: null, transfer_kind: 0, ...over })
  async function destinationNames() {
    const box = await screen.findByRole('combobox', { name: 'Kho đến' })
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/warehouses', expect.anything()))
    const user = userEvent.setup()
    await user.click(box)
    const dialog = await screen.findByRole('dialog')
    return { user, dialog, names: within(dialog).getAllByRole('button').map((b) => b.textContent ?? '') }
  }

  //  Plan 261219: Kho đến chỉ có kho vật lý khác; vào ngăn Lỗi / Hủy cùng kho đi bằng loại nhập xuất, không chọn ngăn ở đây.
  it('offers only the other physical sites, never its own site, the transit or any bin', async () => {
    mockDoc(transfer())
    renderPage()
    const { names } = await destinationNames()
    expect(names.some((t) => t.startsWith('AGRI'))).toBe(true)
    expect(names.some((t) => t.startsWith('Agama'))).toBe(false)
    expect(names.some((t) => t.includes('Đang vận chuyển'))).toBe(false)
    expect(names.some((t) => t.includes('›') || t.includes('Hủy') || t.includes('Lỗi'))).toBe(false)
  })

  it('sends the picked site as dest_warehouse_id and says the move goes in two steps', async () => {
    mockDoc(transfer())
    renderPage()
    const { user, dialog } = await destinationNames()
    await user.click(within(dialog).getAllByRole('button').find((b) => b.textContent?.startsWith('AGRI')) as HTMLElement)
    expect(await screen.findByText(/Đi hai bước/)).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1]).toMatchObject({ dest_warehouse_id: 50, to_warehouse_id: 50 })
  })

  //  T4 bản rà seri: gõ seri trước rồi mới chọn kho đến làm phiếu thành hai bước. Cột ẩn, lần lưu bỏ seri: phải nhắc trước.
  it('warns that saving drops the serials once the picked site turns the move into two steps', async () => {
    const base = transfer()
    mockDoc({ ...base, lines: (base.lines ?? []).map((l, i) => (i === 0 ? { ...l, serial_nos: ['SN-1', 'SN-2'] } : l)) })
    renderPage()
    const { user, dialog } = await destinationNames()
    expect(screen.queryByText(/bấm Lưu sẽ bỏ/)).toBeNull()
    await user.click(within(dialog).getAllByRole('button').find((b) => b.textContent?.startsWith('AGRI')) as HTMLElement)
    expect(await screen.findByText('Chuyển hai bước chưa ghi seri: bấm Lưu sẽ bỏ 2 seri đã ghi ở các dòng.')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1].lines[0].serial_nos).toEqual([])
  })

  //  Cả trang, không chỉ ô: hộp số seri hỏi đúng pháp nhân và kho của phiếu (hợp đồng seri mục 8.7).
  it('lists the serials in stock of the company and warehouse of the doc', async () => {
    const doc = transfer()
    mockDoc(doc)
    renderPage()
    fireEvent.click((await screen.findAllByRole('button', { name: 'Số seri dòng 1' }))[0])
    expect(await screen.findByLabelText('Chọn seri đang trong kho')).toBeInTheDocument()
    const call = apiGet.mock.calls.find(([url]) => url === '/api/stock/serials') as unknown as [string, { params: object }]
    expect(call[1].params).toMatchObject({ company_id: doc.company_id, warehouse_id: doc.warehouse_id, product_id: doc.lines?.[0].product_id, status: 1 })
  })

  //  Hợp đồng seri mục 8.6: máy chủ nói đã bỏ hay không tách được gì ở dòng có seri. Nhắc, không chặn; phiếu vẫn lưu.
  it('repeats the save warnings of the server after saving', async () => {
    mockDoc(transfer())
    apiPatch.mockImplementation(() => Promise.resolve({ ...transfer(), save_warnings: ['đã bỏ số seri của dòng 1', 'dòng 2 để không lô'] }))
    renderPage()
    const { user, dialog } = await destinationNames()
    await user.click(within(dialog).getAllByRole('button').find((b) => b.textContent?.startsWith('AGRI')) as HTMLElement)
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(toastWarning.mock.calls.map(([text]) => text)).toEqual(['đã bỏ số seri của dòng 1', 'dòng 2 để không lô']))
    expect(toastError).not.toHaveBeenCalled()
  })

  //  Phiếu gửi đã lưu: to_warehouse_id là kho con Đang vận chuyển, Kho đến đọc từ dest_warehouse_id.
  it('shows the destination of a saved send doc, not the transit sub it sits in', async () => {
    mockDoc(transfer({ to_warehouse_id: 91, to_warehouse_name: 'Xe', dest_warehouse_id: 50, dest_warehouse_name: 'AGRI', transfer_kind: 3 }))
    renderPage()
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Kho đến' })).toHaveTextContent(/^AGRI$/))
    expect(await screen.findByText(/Đi hai bước/)).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Kho sẽ tới' })).not.toBeInTheDocument()
  })

  //  Bấm thử 15/12: phiếu đã xác nhận ghi Kho giao chỉ *Bao bì*, không biết của kho vật lý nào.
  it('names the source as site › sub on a posted doc', async () => {
    mockDoc(transfer({ status: 2, warehouse_site_name: 'Agama', to_warehouse_id: 91, dest_warehouse_id: 50, dest_warehouse_name: 'AGRI', transfer_kind: 3 }))
    renderPage()
    expect(await screen.findByText('Agama › Hàng DEGO')).toBeInTheDocument()
  })

  it('reads the destination name on a posted send doc', async () => {
    mockDoc(transfer({ status: 2, to_warehouse_id: 91, to_warehouse_name: 'Xe', dest_warehouse_id: 50, dest_warehouse_name: 'AGRI', transfer_kind: 3 }))
    renderPage()
    expect((await screen.findAllByText('AGRI')).length).toBeGreaterThan(0)
    expect(screen.queryByText('Xe')).not.toBeInTheDocument()
  })

  //  Bấm thử 15/12 (PC20171): phiếu chuyển hủy nháp ghi Kho đến chỉ *Hủy*, vì kho con Hủy không có trong ô chọn.
  it('names a Hủy destination as site › sub on a scrap draft', async () => {
    mockDoc(transfer({ warehouse_id: 41, warehouse_name: 'Lỗi', to_warehouse_id: 52, to_warehouse_name: 'Hủy', to_warehouse_site_name: 'AGRI', transfer_kind: 2 }))
    renderPage()
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Kho đến' })).toHaveTextContent(/^AGRI › Hủy$/))
  })

  //  A1 soát dev 22/12: hộp Xác nhận xuất ghi *chờ Hàng DEGO nhận*. Phiếu còn nháp thì chưa có khối `transit`.
  describe('names the physical site in the Xác nhận xuất dialog, never the bare bin', () => {
    const send = (over: Partial<StockDoc>) =>
      transfer({ warehouse_site_name: 'Agama', warehouse_kind: 1, to_warehouse_id: 91, to_warehouse_name: 'Xe', transfer_kind: 3, ...over })
    async function openConfirm(doc: StockDoc) {
      mockDoc(doc)
      apiPost.mockResolvedValue({
        posted: false,
        errors: [],
        warnings: [],
        lines: [{ line_id: 85, line_no: 1, product_id: 6356, warehouse_id: 42, brand_id: 6, condition: 1, qty_before: 20, qty_change: -10, qty_after: 10 }],
      })
      renderPage()
      fireEvent.click(await screen.findByRole('button', { name: 'Xác nhận xuất' }))
      return screen.findByRole('dialog')
    }

    it.each([
      ['usable bin in the catalog', { dest_warehouse_id: 51, dest_warehouse_name: 'Hàng DEGO' }, 'chờ AGRI nhận'],
      ['other bin in the catalog', { dest_warehouse_id: 52, dest_warehouse_name: 'Hủy' }, 'chờ AGRI › Hủy nhận'],
      ['usable bin outside the catalog', { dest_warehouse_id: 77, dest_warehouse_name: 'Hàng DEGO', dest_warehouse_site_name: 'Mekong', dest_warehouse_kind: 1 }, 'chờ Mekong nhận'],
      ['defect bin outside the catalog', { dest_warehouse_id: 78, dest_warehouse_name: 'Lỗi', dest_warehouse_site_name: 'Mekong', dest_warehouse_kind: 3 }, 'chờ Mekong › Lỗi nhận'],
    ])('%s', async (_, over, text) => {
      const dialog = await openConfirm(send(over))
      expect(dialog).toHaveTextContent(text)
      expect(dialog).not.toHaveTextContent('Hàng DEGO')
    })

    //  Phiếu nhập, điều chỉnh: bảng trong hộp có cột Kho.
    it('uses the site name in the Kho column of a receipt', async () => {
      mockDoc(draftDoc({ warehouse_id: 42, warehouse_name: 'Hàng DEGO' }))
      apiPost.mockResolvedValue({
        posted: false,
        errors: [],
        warnings: [],
        lines: [{ line_id: 85, line_no: 1, product_id: 6356, warehouse_id: 42, brand_id: 6, condition: 1, qty_before: 20, qty_change: 10, qty_after: 30 }],
      })
      renderPage()
      await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/warehouses', expect.anything()))
      fireEvent.click(await screen.findByRole('button', { name: 'Xác nhận' }))
      const dialog = await screen.findByRole('dialog')
      expect(await within(dialog).findByRole('cell', { name: 'Agama' })).toBeInTheDocument()
    })
  })
})

describe('StockDocDetailPage, receipt at a physical site (bao-CR-810)', () => {
  //  Kho vật lý 30 có kho con Nguyên liệu 31 bật sổ: ô Kho nhận nó, cột Vào kho con hỏi receipt-route.
  const siteCatalog = {
    total: 2,
    items: [
      { id: 30, code: 'DCT', name: 'Đông Côn Thịnh', level: 1, warehouse_type: 1, uses_stock_ledger: false, is_group: true, is_active: true, company_id: 2 },
      { id: 31, code: 'DCT-NL', name: 'Nguyên liệu', level: 2, parent_id: 30, sub_kind: 1, uses_stock_ledger: true, is_group: false, is_active: true, company_id: 2 },
    ],
  }
  const mockSiteDraft = () =>
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(draftDoc({ warehouse_id: 30, warehouse_name: 'Đông Côn Thịnh' }))
      if (url === '/api/warehouses') return Promise.resolve(siteCatalog)
      return Promise.resolve({ total: 0, items: [] })
    })

  it('sends the doc company with the route request and shows the sub the server picked', async () => {
    mockSiteDraft()
    apiPost.mockImplementation((url: string) =>
      url === '/api/stock/receipt-route'
        ? Promise.resolve([{ index: 0, product_id: 6356, warehouse_id: 31, warehouse_code: 'DCT-NL', warehouse_name: 'Nguyên liệu', sub_kind: 1, uses_stock_ledger: true, error: '' }])
        : Promise.resolve({ posted: false, errors: [], warnings: [], lines: [] }),
    )
    renderPage()
    //  Demo dev 21/12 (N3): ngăn dùng được duy nhất ghi *Dùng được* như mọi ngăn, không ghi tên kho, không ghi tên ngăn cũ.
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/stock/receipt-route', expect.anything(), expect.anything()))
    expect((await screen.findAllByText('Dùng được')).length).toBeGreaterThan(0)
    expect(screen.queryByText('Kho Đông Côn Thịnh')).not.toBeInTheDocument()
    expect(screen.queryByText('Nguyên liệu')).not.toBeInTheDocument()
    expect(apiPost).toHaveBeenCalledWith(
      '/api/stock/receipt-route',
      { site_id: 30, company_id: 2, lines: [{ product_id: 6356, condition: 1, owner_type: 1 }] },
      expect.anything(),
    )
  })

  it('keeps the bin name in Vào ngăn on an old site that still has two usable bins', async () => {
    const legacyCatalog = {
      total: 3,
      items: [
        ...siteCatalog.items,
        { id: 32, code: 'DCT-BB', name: 'Bao bì', level: 2, parent_id: 30, sub_kind: 1, uses_stock_ledger: true, is_group: false, is_active: true, company_id: 2 },
      ],
    }
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(draftDoc({ warehouse_id: 30, warehouse_name: 'Đông Côn Thịnh' }))
      if (url === '/api/warehouses') return Promise.resolve(legacyCatalog)
      return Promise.resolve({ total: 0, items: [] })
    })
    apiPost.mockImplementation((url: string) =>
      url === '/api/stock/receipt-route'
        ? Promise.resolve([{ index: 0, product_id: 6356, warehouse_id: 31, warehouse_code: 'DCT-NL', warehouse_name: 'Nguyên liệu', sub_kind: 1, uses_stock_ledger: true, error: '' }])
        : Promise.resolve({ posted: false, errors: [], warnings: [], lines: [] }),
    )
    renderPage()
    expect((await screen.findAllByText('Nguyên liệu')).length).toBeGreaterThan(0)
  })

  it('does not ask the server without stock_doc.create and shows a dash instead of Đang xếp', async () => {
    mockSiteDraft()
    deniedPermissions.add('stock_doc.create')
    try {
      renderPage()
      expect((await screen.findAllByText('—')).length).toBeGreaterThan(0)
      expect(screen.queryByText('Đang xếp')).not.toBeInTheDocument()
      expect(screen.queryByText(/dòng đang xếp/)).not.toBeInTheDocument()
      expect(apiPost).not.toHaveBeenCalledWith('/api/stock/receipt-route', expect.anything(), expect.anything())
    } finally {
      deniedPermissions.delete('stock_doc.create')
    }
  })

  it('shows a refused route (403 site outside the keeper scope) at the line and keeps the form usable', async () => {
    mockSiteDraft()
    apiPost.mockImplementation((url: string) =>
      url === '/api/stock/receipt-route' ? Promise.reject(new Error('403')) : Promise.resolve({ posted: false, errors: [], warnings: [], lines: [] }),
    )
    renderPage()
    //  Mock `extractErrorMessage` của tệp này trả 'lỗi': câu máy chủ đi thẳng vào cột, không treo Đang xếp, không bật thông báo.
    const alerts = await screen.findAllByRole('alert')
    expect(alerts.some((node) => node.textContent === 'lỗi')).toBe(true)
    expect(screen.queryByText('Đang xếp')).not.toBeInTheDocument()
    expect(screen.getByText(/1 dòng chưa xếp được/)).toBeInTheDocument()
    expect(toastError).not.toHaveBeenCalled()
    expect(screen.getByRole('button', { name: /Lưu nháp/ })).toBeEnabled()
  })
})

describe('StockDocDetailPage, loại nhập xuất quyết định ngăn (plan 261219)', () => {
  //  Agama (40): Dùng được (42), Lỗi (41); AGRI (50): chỉ Dùng được (51).
  const WAREHOUSES = [
    { id: 40, code: 'AGAMA', name: 'Agama', is_active: true, level: 1, warehouse_type: 1 },
    { id: 41, code: 'AGAMA-LOI', name: 'Lỗi', is_active: true, level: 2, parent_id: 40, parent_name: 'Agama', sub_kind: 3, uses_stock_ledger: true },
    { id: 42, code: 'AGAMA-DG', name: 'Hàng DEGO', is_active: true, level: 2, parent_id: 40, parent_name: 'Agama', sub_kind: 1, uses_stock_ledger: true },
    { id: 50, code: 'AGRI', name: 'AGRI', is_active: true, level: 1, warehouse_type: 1 },
    { id: 51, code: 'AGRI-DG', name: 'Hàng DEGO', is_active: true, level: 2, parent_id: 50, parent_name: 'AGRI', sub_kind: 1, uses_stock_ledger: true },
  ]
  const RETURN_DEFECT = { id: 7, code: 'XUAT_XL_LOI', name: 'Xuất xử lý lỗi', doc_type: 2, is_active: true, from_sub_kind: 3, to_sub_kind: null }
  const FOUND_DEFECT = { id: 8, code: 'PHAT_HIEN_LOI', name: 'Phát hiện lỗi', doc_type: 3, is_active: true, from_sub_kind: 1, to_sub_kind: 3 }
  function mockDoc(doc: StockDoc, reasons: object[]) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/warehouses') return Promise.resolve({ total: WAREHOUSES.length, items: WAREHOUSES })
      if (url === '/api/warehouses/mine') return Promise.resolve({ my_warehouse_ids: null })
      if (url === '/api/stock/reasons') return Promise.resolve({ total: reasons.length, items: reasons })
      return Promise.resolve({ total: 0, items: [] })
    })
  }

  it('fixes Lấy từ by the reason and sends that bin, not the one picked before', async () => {
    //  Phiếu lưu ở ngăn Dùng được (42) nhưng loại nhập xuất là xuất xử lý lỗi: hàng phải ra từ ngăn Lỗi.
    mockDoc(draftDoc({ doc_type: 2, reason_id: 7, warehouse_id: 42, warehouse_name: 'Hàng DEGO' }), [RETURN_DEFECT])
    renderPage()
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Kho' })).toHaveTextContent(/^Agama$/))
    await waitFor(() => expect(screen.queryByRole('combobox', { name: 'Lấy từ' })).not.toBeInTheDocument())
    expect(screen.getByText(/Theo loại nhập xuất/)).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1]).toMatchObject({ source_sub_kind: 3 })
  })

  //  X2 bản rà seri, kiểm ở mức cả trang: phiếu còn đứng ở kho vật lý, hay đang ở ngăn khác loại nhập xuất cần, thì hộp chọn seri hỏi
  //  đúng ngăn sẽ lấy hàng, không bày seri của ngăn khác.
  it.each([
    ['the usable bin of a doc still at the site', 40, null, 42],
    ['the defect bin the reason needs', 42, 7, 41],
  ])('asks the serials of %s', async (_name, warehouseId, reasonId, asked) => {
    mockDoc(draftDoc({ doc_type: 2, reason_id: reasonId, warehouse_id: warehouseId }), [RETURN_DEFECT])
    renderPage()
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Kho' })).toHaveTextContent(/^Agama$/))
    if (reasonId) await screen.findByText(/Theo loại nhập xuất/)
    fireEvent.click((await screen.findAllByRole('button', { name: 'Số seri dòng 1' }))[0])
    expect(await screen.findByLabelText('Chọn seri đang trong kho')).toBeInTheDocument()
    const askedIds = apiGet.mock.calls
      .filter(([url]) => url === '/api/stock/serials')
      .map((call) => (call as unknown as [string, { params: { warehouse_id: number } }])[1].params.warehouse_id)
    expect(new Set(askedIds)).toEqual(new Set([asked]))
  })

  it('warns when the site has no bin of the kind the reason needs', async () => {
    mockDoc(draftDoc({ doc_type: 2, reason_id: 7, warehouse_id: 51, warehouse_name: 'Hàng DEGO' }), [RETURN_DEFECT])
    renderPage()
    expect(await screen.findByText(/Kho AGRI chưa có ngăn Lỗi/)).toBeInTheDocument()
  })

  //  Soát dev 21/12 lỗi 1-1 và gợi ý (c): đổi Kho sang kho không có ngăn đang chọn.
  it('keeps the bin label, warns without a doubled Kho, and takes the company of the picked site', async () => {
    const GENERIC = { id: 9, code: 'XUAT_TRA_NCC', name: 'Xuất trả NCC', doc_type: 2, is_active: true, from_sub_kind: null, to_sub_kind: null }
    const port = [
      { id: 60, code: 'KCANG', name: 'Kho cảng', is_active: true, level: 1, warehouse_type: 1, company_id: 9 },
      { id: 61, code: 'KCANG-DG', name: 'Hàng DEGO', is_active: true, level: 2, parent_id: 60, parent_name: 'Kho cảng', sub_kind: 1, uses_stock_ledger: true },
    ]
    const doc = draftDoc({ doc_type: 2, reason_id: 9, warehouse_id: 41, warehouse_name: 'Lỗi' })
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs/5') return Promise.resolve(doc)
      if (url === '/api/warehouses') return Promise.resolve({ total: WAREHOUSES.length + 2, items: [...WAREHOUSES, ...port] })
      if (url === '/api/warehouses/mine') return Promise.resolve({ my_warehouse_ids: null })
      if (url === '/api/stock/reasons') return Promise.resolve({ total: 1, items: [GENERIC] })
      return Promise.resolve({ total: 0, items: [] })
    })
    const user = userEvent.setup()
    renderPage()
    await waitFor(() => expect(screen.getByRole('combobox', { name: 'Lấy từ' })).toHaveTextContent('Lỗi'))
    //  Người dùng chọn hẳn Lấy từ = Lỗi rồi mới đổi Kho (cách Agent 3 bấm trên dev).
    await user.click(screen.getByRole('combobox', { name: 'Lấy từ' }))
    await user.click(await screen.findByRole('button', { name: /^Lỗi/ }))
    await user.click(screen.getByRole('combobox', { name: 'Kho' }))
    await user.click(await screen.findByRole('button', { name: /^Kho cảng/ }))
    //  Ô Lấy từ vẫn đọc Lỗi, không hiện số thô 3; câu báo không lặp chữ Kho và là cảnh báo.
    expect(screen.getByRole('combobox', { name: 'Lấy từ' })).toHaveTextContent(/^Lỗi$/)
    const warning = await screen.findByText(/chưa có ngăn Lỗi/)
    expect(warning.textContent).toMatch(/^Kho cảng chưa có ngăn Lỗi/)
    expect(warning).toHaveAttribute('role', 'alert')
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1]).toMatchObject({ company_id: 9 })
  })

  it('hides Kho đến for a move inside one site and sends no destination', async () => {
    mockDoc(draftDoc({ doc_type: 3, reason_id: 8, warehouse_id: 42, warehouse_name: 'Hàng DEGO', to_warehouse_id: 41, note: 'Rách nhãn' }), [FOUND_DEFECT])
    renderPage()
    expect(await screen.findByText('Đưa vào')).toBeInTheDocument()
    await waitFor(() => expect(screen.queryByRole('combobox', { name: 'Kho đến' })).not.toBeInTheDocument())
    fireEvent.click(screen.getByRole('button', { name: /Lưu nháp/ }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1]).toMatchObject({ source_sub_kind: 1, to_warehouse_id: null, dest_warehouse_id: null })
  })
})

//  Agent 6 soát 28/12: phiếu Nhận chuyển tới do Đơn hàng sản xuất sinh (không is_auto) máy chủ trả 400 khi sửa ô chữ.
describe('StockDocDetailPage, posted doc in a Production order chain: text fields locked', () => {
  const chainMessage = 'Phiếu do Đơn hàng sản xuất DHSX00031 sinh ra, muốn sửa thì sửa ở đơn'

  it('locks note, deliverer, driver, hides Lưu thay đổi and shows the server sentence instead of the edit hint', async () => {
    mockDoc(draftDoc({ status: 2, doc_type: 3, doc_no: 'PC00017', can_cancel: false, cancel_block: chainMessage, edit_block: chainMessage }))
    renderPage()
    expect(await screen.findByText(chainMessage)).toBeInTheDocument()
    expect(screen.queryByText(/Vẫn sửa được ghi chú/)).not.toBeInTheDocument()
    expect(screen.queryByLabelText('Ghi chú')).not.toBeInstanceOf(HTMLTextAreaElement)
    expect(screen.queryByRole('button', { name: 'Lưu thay đổi' })).not.toBeInTheDocument()
  })

  it('a hand-made posted doc (four-eyes cancel reason only) keeps the text fields editable as before', async () => {
    const reason = 'Người lập không tự hủy phiếu này; nhờ người khác có quyền hủy'
    mockDoc(draftDoc({ status: 2, doc_type: 3, doc_no: 'PC00018', can_cancel: false, cancel_block: reason, edit_block: '' }))
    renderPage()
    expect(await screen.findByText(/Vẫn sửa được ghi chú/)).toBeInTheDocument()
    expect(screen.getByLabelText('Ghi chú')).toBeInstanceOf(HTMLTextAreaElement)
  })
})

//  Máy chủ ad2602470: phiếu nhập máy sinh theo ĐMH chỉ còn sửa được Số hóa đơn, Ngày hóa đơn.
describe('StockDocDetailPage, auto receipt from a purchase order: invoice fields only', () => {
  const autoReceipt = (over: Partial<StockDoc> = {}) =>
    draftDoc({ status: 2, doc_type: 1, doc_no: 'PN00120', is_auto: true, source_type: 1, source_id: 385, source_code: 'PO00385', ...over })

  it('lets the invoice number be typed, keeps every other field locked, and sends only the two invoice fields', async () => {
    mockDoc(autoReceipt())
    apiPatch.mockImplementation(() => Promise.resolve(autoReceipt({ invoice_no: 'HD-0099' })))
    renderPage()
    const invoice = await screen.findByLabelText('Số hóa đơn')
    expect(screen.getByText(/Chỉ sửa được Số hóa đơn và Ngày hóa đơn/)).toBeInTheDocument()
    //  Ô chữ khác (ghi chú, mã đơn) chỉ đọc: không có ô gõ.
    expect(screen.queryByLabelText('Ghi chú')).not.toBeInstanceOf(HTMLTextAreaElement)
    expect(screen.queryByLabelText('Mã đơn kế toán')).not.toBeInstanceOf(HTMLInputElement)
    fireEvent.change(invoice, { target: { value: 'HD-0099' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu thay đổi' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1]).toEqual({ invoice_no: 'HD-0099', invoice_date: null })
  })

  it('keeps a reversal of the auto receipt fully locked', async () => {
    mockDoc(autoReceipt({ reverses_doc_id: 118 }))
    renderPage()
    expect(await screen.findByText(/muốn đổi thì đổi ở chứng từ gốc/)).toBeInTheDocument()
    expect(screen.queryByLabelText('Số hóa đơn')).not.toBeInstanceOf(HTMLInputElement)
    expect(screen.queryByRole('button', { name: 'Lưu thay đổi' })).not.toBeInTheDocument()
  })

  it('keeps an auto doc from another source fully locked', async () => {
    mockDoc(autoReceipt({ source_type: 5 }))
    renderPage()
    expect(await screen.findByText(/muốn đổi thì đổi ở chứng từ gốc/)).toBeInTheDocument()
    expect(screen.queryByLabelText('Số hóa đơn')).not.toBeInstanceOf(HTMLInputElement)
  })
})
