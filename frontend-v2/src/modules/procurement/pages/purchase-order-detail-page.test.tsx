import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { forwardRef } from 'react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { toast } from 'sonner'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { PurchaseOrderPayload } from '../api/purchase-order-api'
import type { PurchaseOrderDetail, PurchaseOrderItem } from '../types/purchase-order-detail'
import { createEmptyPurchaseOrder, type PurchaseOrderDraftFromRequest } from '../utils/purchase-order-draft'
import { PurchaseOrderDetailPage } from './purchase-order-detail-page'

/**
 * bao-CR-758 — chuỗi tạo ĐMH từ YCMH rồi lưu trên màn chi tiết v2. Máy chủ giả giữ đơn
 * trong bộ nhớ: POST/PATCH ghi đúng thứ gửi lên, GET trả lại bản đã ghi — y như máy chủ thật,
 * để bài kiểm thấy được chỗ màn hình gửi lên giá trị khác với thứ đang hiện.
 */

const server = vi.hoisted(() => ({
  order: null as PurchaseOrderDetail | null,
  payloads: [] as { method: 'create' | 'update'; payload: PurchaseOrderPayload }[],
  /** Quyền bị rút trong bài kiểm, dạng `entity.action` — mặc định có đủ mọi quyền. */
  denied: [] as string[],
  /** Tham số mỗi lần màn gọi `useSuppliers` (duoc-CR-809: ô chọn NCC phải ẩn nhà máy riêng). */
  supplierParams: [] as Record<string, unknown>[],
  /** bao-CR-810: lần PATCH kế tiếp ném lỗi này (giả 409 của máy chủ), rồi tự xóa. */
  nextUpdateError: null as unknown,
}))

function applyPayload(base: PurchaseOrderDetail, payload: PurchaseOrderPayload): PurchaseOrderDetail {
  return {
    ...base,
    ...payload,
    items: payload.items.map((item, index) => ({
      ...item,
      id: item.id ?? 900 + index,
      deliveries: [],
      qty_received: 0,
      qty_remaining: item.qty_order,
      progress_status: 'not_ordered',
    })) as PurchaseOrderItem[],
    import_costs: [],
  } as PurchaseOrderDetail
}

vi.mock('../api/purchase-order-api', () => ({
  purchaseOrderApi: {
    getById: vi.fn(async () => structuredClone(server.order)),
    create: vi.fn(async (payload: PurchaseOrderPayload) => {
      server.payloads.push({ method: 'create', payload })
      server.order = applyPayload(
        { ...createEmptyPurchaseOrder(), id: 1178, code: 'PO01178', status: 'draft' },
        payload,
      )
      return structuredClone(server.order)
    }),
    update: vi.fn(async (_id: number, payload: PurchaseOrderPayload) => {
      server.payloads.push({ method: 'update', payload })
      if (server.nextUpdateError) {
        const error = server.nextUpdateError
        server.nextUpdateError = null
        throw error
      }
      server.order = applyPayload(server.order as PurchaseOrderDetail, payload)
      return { order: structuredClone(server.order), message: 'Đã cập nhật' }
    }),
  },
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => !server.denied.includes(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))
vi.mock('@/core/telemetry/use-form-telemetry', () => ({
  useFormTelemetry: () => ({ markSubmitted: vi.fn() }),
}))
vi.mock('@/core/telemetry/track-ui-action', () => ({ trackUiAction: vi.fn() }))
vi.mock('@/modules/finance/hooks/use-payment-requests', () => ({
  usePrepayHanging: () => ({ data: undefined }),
}))
vi.mock('@/modules/hr/hooks/use-companies', () => ({
  useCompanies: () => ({ data: { total: 0, items: [] } }),
}))
vi.mock('@/modules/hr/hooks/use-employees', () => ({
  useEmployees: () => ({ data: { total: 0, items: [] } }),
}))
vi.mock('@/modules/production/hooks/use-suppliers', () => ({
  useSuppliers: (params: Record<string, unknown>) => ({
    ...(server.supplierParams.push(params) && {}),
    data: {
      total: 2,
      items: [
        { code: 'NCC01', name: 'NCC 01', supplier_type: 'goods', vat: 0.08, inspection_days: 0 },
        { code: 'NCC02', name: 'NCC 02', supplier_type: 'goods', vat: 0.1, inspection_days: 5 },
      ],
    },
  }),
}))
vi.mock('../hooks/use-purchase-documents', () => ({
  usePurchaseRequests: () => ({ data: { total: 0, items: [] } }),
}))
vi.mock('../hooks/use-approver-candidates', () => ({
  useApproverCandidates: () => ({
    data: { items: [{ employee_id: 77, code: 'NSU077', name: 'Trưởng phòng A', position: '' }] },
  }),
}))
vi.mock('../hooks/use-survey-request-report', () => ({
  useSurveyRequestReport: () => ({ data: undefined }),
}))
vi.mock('../hooks/use-purchase-request-support', () => ({
  usePurchaseRequestUnits: () => ({ data: { items: [] } }),
  usePurchaseRequestItemGroups: () => ({ data: { items: [] } }),
  usePurchaseRequestWarehouses: () => ({
    data: { items: [{ id: 1, code: 'Dego Cần Thơ', name: 'CÔNG TY TNHH DEGO HOLDING' }] },
  }),
  usePurchaseRequestProducts: () => ({ data: { items: [] } }),
  useProductPurchaseHistory: () => ({ data: { total: 0, items: [] }, isLoading: false }),
  useUploadDeliveryFiles: () => ({ mutateAsync: vi.fn(async () => ({})), isPending: false }),
}))

//  Thẻ con tự gọi mạng, không phải đối tượng của bài này.
vi.mock('../components/survey-report/survey-report-card', () => ({
  SurveyReportCard: forwardRef(() => null),
}))
vi.mock('../components/purchase-order-import-costs-card', () => ({
  PurchaseOrderImportCostsCard: () => null,
}))
vi.mock('../components/purchase-order-payment-requests-card', () => ({
  PurchaseOrderPaymentRequestsCard: () => null,
}))
vi.mock('../components/purchase-order-payment-dialog', () => ({
  PurchaseOrderPaymentDialog: () => null,
}))
vi.mock('../components/document-attachments-card', () => ({ DocumentAttachmentsCard: () => null }))
vi.mock('../components/document-comments', () => ({ DocumentComments: () => null }))
vi.mock('@/shared/audit', () => ({ AuditTimeline: () => null }))
vi.mock('@/modules/dossier/components/required-dossiers-card', () => ({
  RequiredDossiersCard: () => null,
}))

function line(overrides: Partial<PurchaseOrderItem>): PurchaseOrderItem {
  return {
    product_code: 'VT01',
    product_name: 'Vật tư 01',
    invoice_name: '',
    item_group: 'Bao bì',
    spec: '',
    fg_code: '',
    fg_name: '',
    invoice_no: '',
    invoice_date: '',
    document_delivery_date: '',
    supplier_ready: true,
    required_date: '2026-11-20',
    expected_date: '2026-11-20',
    unit: 'Cái',
    qty_request: 10,
    qty_order: 10,
    price: 4250,
    vat: 8,
    warehouse_code: 'Dego Cần Thơ',
    note: '',
    currency: '',
    exchange_rate: 0,
    weight_kg: 0,
    dimension: '',
    deliveries: [],
    ...overrides,
  }
}

const DRAFT_FROM_REQUEST: PurchaseOrderDraftFromRequest = {
  pr_code: 'PYC12112604',
  company_id: 1,
  department: 'Phòng Thu mua',
  nspt: '',
  supplier_code: 'NCC01',
  supplier_name: 'NCC 01',
  vat_rate: 0.08,
  is_urgent: false,
  note: '',
  items: [
    line({ product_code: 'VT01', product_name: 'Vật tư 01', price: 4250 }),
    line({ product_code: 'VT02', product_name: 'Vật tư 02', price: 1350 }),
  ],
}

function renderPage(initialEntry: string | { pathname: string; state: unknown }) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  })
  //  Hai đường như `routes.tsx` thật: tạo mới và chi tiết là HAI route nạp lười cùng một trang.
  const lazyPage = async () => ({ Component: PurchaseOrderDetailPage })
  const router = createMemoryRouter(
    [
      { path: '/procurement/purchase-orders/new', lazy: lazyPage },
      { path: '/procurement/purchase-orders/:id', lazy: lazyPage },
    ],
    { initialEntries: [initialEntry] },
  )
  const view = render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { ...view, queryClient }
}

/**
 * Ô ĐƠN GIÁ (trước thuế) của từng dòng, theo tên đọc của ô. duoc-CR-776 thêm ô *Đơn giá sau VAT*
 * sửa được trên cùng hàng, nên cách cũ (lấy ô số thứ hai của mỗi cặp SL / giá) trỏ nhầm ô.
 */
function priceInputs(): HTMLInputElement[] {
  const table = screen.getByRole('table')
  return within(table).getAllByRole('textbox', { name: /^Đơn giá dòng \d+$/ }) as HTMLInputElement[]
}

function lastPayload() {
  return server.payloads[server.payloads.length - 1]
}

beforeEach(() => {
  server.order = null
  server.payloads = []
  server.denied = []
  server.supplierParams = []
  server.nextUpdateError = null
  localStorage.clear()
})

//  Trang thật dựng đủ bảng dòng + thẻ thông tin: chạy chung cả thư mục thì mỗi bài mất vài giây.
describe('PurchaseOrderDetailPage — tạo từ YCMH rồi lưu (bao-CR-758)', { timeout: 30_000 }, () => {
  it('tạo đơn từ YCMH, mở đơn vừa tạo, bấm Lưu: đơn giá giữ nguyên', async () => {
    const user = userEvent.setup()
    renderPage({
      pathname: '/procurement/purchase-orders/new',
      state: { fromPurchaseRequest: DRAFT_FROM_REQUEST },
    })

    await user.click(await screen.findByRole('button', { name: /^Tạo$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(1))
    expect(lastPayload().payload.items.map((item) => item.price)).toEqual([4250, 1350])

    //  Màn chuyển sang đơn đã lưu — chờ bảng dòng hiện lại.
    await screen.findAllByText('PO01178')
    await user.click(await screen.findByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(2))
    expect(lastPayload().method).toBe('update')
    expect(lastPayload().payload.items.map((item) => item.price)).toEqual([4250, 1350])
  })

  it('gõ đơn giá mới rồi Lưu: lần lưu mang giá mới, lần lưu kế tiếp vẫn giữ, không cần tải lại trang', async () => {
    const user = userEvent.setup()
    server.order = applyPayload(
      {
        ...createEmptyPurchaseOrder(),
        id: 1178,
        code: 'PO01178',
        status: 'draft',
        company_id: 1,
        supplier_code: 'NCC01',
      },
      { items: DRAFT_FROM_REQUEST.items } as unknown as PurchaseOrderPayload,
    )
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    const [first] = priceInputs()
    await user.clear(first)
    await user.type(first, '5000')
    await user.click(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(1))
    expect(lastPayload().payload.items.map((item) => item.price)).toEqual([5000, 1350])

    //  Lưu thêm lần nữa sau khi máy chủ trả bản mới: không được rơi về giá cũ hay về 0.
    await waitFor(() => expect(priceInputs()[0].value).toBe('5.000'))
    const second = priceInputs()[1]
    await user.clear(second)
    await user.type(second, '1400')
    await user.click(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(2))
    expect(lastPayload().payload.items.map((item) => item.price)).toEqual([5000, 1400])
  })
  it('bấm vào ô giá, tab qua cả hàng rồi bấm đúp Lưu, Lưu trong hộp chi tiết dòng: giá không bị đè', async () => {
    const user = userEvent.setup()
    server.order = applyPayload(
      {
        ...createEmptyPurchaseOrder(),
        id: 1178,
        code: 'PO01178',
        status: 'draft',
        company_id: 1,
        supplier_code: 'NCC01',
        pr_code: 'PYC12112604',
      },
      { items: DRAFT_FROM_REQUEST.items } as unknown as PurchaseOrderPayload,
    )
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')
    const inputs = priceInputs()
    await user.click(inputs[0])
    for (let k = 0; k < 12; k += 1) await user.tab()
    await user.click(inputs[1])
    await user.dblClick(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads.length).toBeGreaterThan(0))
    await new Promise((resolve) => setTimeout(resolve, 200))
    for (const p of server.payloads) expect(p.payload.items.map((item) => item.price)).toEqual([4250, 1350])
    //  Mở hộp chi tiết dòng rồi bấm Lưu đơn ngay trong hộp.
    await user.click(screen.getAllByTitle(/Chi tiết & giao hàng/)[0])
    await user.click(await screen.findByRole('button', { name: 'Lưu đơn' }))
    await new Promise((resolve) => setTimeout(resolve, 200))
    for (const p of server.payloads) expect(p.payload.items.map((item) => item.price)).toEqual([4250, 1350])
  })
  it('chọn trưởng phòng duyệt và đổi NCC trên đơn vừa tạo rồi Lưu: giá giữ nguyên', async () => {
    const user = userEvent.setup()
    renderPage({
      pathname: '/procurement/purchase-orders/new',
      state: { fromPurchaseRequest: DRAFT_FROM_REQUEST },
    })
    await user.click(await screen.findByRole('button', { name: /^Tạo$/ }))
    await screen.findAllByText('PO01178')
    const approver = document.getElementById('po-approver') as HTMLInputElement
    await user.click(approver)
    await user.click(await screen.findByRole('button', { name: /Trưởng phòng A/ }))
    const supplier = document.getElementById('po-supplier') as HTMLInputElement
    await user.click(supplier)
    await user.click(await screen.findByRole('button', { name: /NCC02/ }))
    await user.click(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(2))
    expect(lastPayload().payload.approver_employee_id).toBe(77)
    expect(lastPayload().payload.items.map((item) => item.price)).toEqual([4250, 1350])
  })
  it('mở chi tiết từng dòng gõ Tên trên hóa đơn rồi Lưu: giá giữ nguyên', async () => {
    const user = userEvent.setup()
    renderPage({
      pathname: '/procurement/purchase-orders/new',
      state: { fromPurchaseRequest: DRAFT_FROM_REQUEST },
    })
    await user.click(await screen.findByRole('button', { name: /^Tạo$/ }))
    await screen.findAllByText('PO01178')
    for (let row = 0; row < 2; row += 1) {
      await user.click(screen.getAllByTitle(/Chi tiết & giao hàng/)[row])
      const dialog = await screen.findByRole('dialog')
      const invoice = within(dialog).getAllByRole('textbox')[1]
      await user.type(invoice, 'Tên HĐ')
      await user.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    }
    await user.click(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(2))
    expect(lastPayload().payload.items.map((item) => item.price)).toEqual([4250, 1350])
  })
  it('đang gõ giá mà dữ liệu đơn nạp lại ngầm (thao tác khác làm mới) thì giá vừa gõ không mất', async () => {
    const user = userEvent.setup()
    server.order = applyPayload(
      {
        ...createEmptyPurchaseOrder(),
        id: 1178,
        code: 'PO01178',
        status: 'draft',
        company_id: 1,
        supplier_code: 'NCC01',
      },
      { items: DRAFT_FROM_REQUEST.items } as unknown as PurchaseOrderPayload,
    )
    const { queryClient } = renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    const [first] = priceInputs()
    await user.clear(first)
    await user.type(first, '5000')
    await user.tab()

    //  Ai đó đổi tình trạng hồ sơ / đính tệp -> máy chủ trả bản mới, trang nạp lại ngầm.
    server.order = { ...(server.order as PurchaseOrderDetail), document_status: 'complete' }
    await queryClient.invalidateQueries({ queryKey: ['procurement'] })
    await new Promise((resolve) => setTimeout(resolve, 50))

    expect(priceInputs()[0].value).toBe('5.000')
    await user.click(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(1))
    expect(lastPayload().payload.items.map((item) => item.price)).toEqual([5000, 1350])
  })
})

/**
 * bao-CR-794 — nút Sửa giá sau duyệt. Khác Hủy duyệt: đơn ĐÃ NHẬN HÀNG vẫn phải có nút (đó là
 * mục đích của lệnh), còn đơn chưa duyệt / đã Hoàn thành hay người thiếu quyền duyệt thì không.
 */
describe('PurchaseOrderDetailPage — ô chọn nhà cung cấp (duoc-CR-809)', { timeout: 30_000 }, () => {
  it('xin danh sách nhà cung cấp kèm is_internal=false để ẩn nhà máy riêng', async () => {
    server.order = applyPayload(
      { ...createEmptyPurchaseOrder(), id: 1178, code: 'PO01178', status: 'draft', company_id: 1, supplier_code: 'NCC01' },
      { items: DRAFT_FROM_REQUEST.items } as unknown as PurchaseOrderPayload,
    )
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')
    expect(server.supplierParams.length).toBeGreaterThan(0)
    expect(server.supplierParams.every((params) => params.is_internal === false)).toBe(true)
  })
})

describe('PurchaseOrderDetailPage — nút Sửa giá sau duyệt (bao-CR-794)', { timeout: 30_000 }, () => {
  function seedOrder(status: string, items: Partial<PurchaseOrderItem>[]) {
    server.order = {
      ...createEmptyPurchaseOrder(),
      id: 1178,
      code: 'PO01178',
      status,
      company_id: 1,
      supplier_code: 'NCC01',
      items: items.map((item, index) => line({ id: 900 + index, progress_status: 'received', ...item })),
    }
  }

  const RECEIVED_LINES: Partial<PurchaseOrderItem>[] = [
    { product_code: 'VT01', price: 4250, qty_received: 10 },
    { product_code: 'VT02', price: 1350, qty_received: 0, progress_status: 'ordered' },
  ]

  it('shows Sửa giá on a received order for an approver, while Hủy duyệt is gone, and opens the dialog', async () => {
    const user = userEvent.setup()
    seedOrder('received', RECEIVED_LINES)
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    //  Đơn đã nhận hàng: không hủy duyệt được nữa, nhưng sửa giá thì được.
    expect(screen.queryByRole('button', { name: 'Hủy duyệt' })).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Sửa giá' }))

    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByRole('heading', { name: /Sửa giá sau duyệt/ })).toBeInTheDocument()
    expect(within(dialog).getByRole('textbox', { name: 'Đơn giá mới dòng 1' })).toHaveValue('4.250')
    expect(within(dialog).getByRole('button', { name: 'Lưu giá mới' })).toBeDisabled()
    await user.click(within(dialog).getByRole('button', { name: 'Hủy' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  })

  it('shows Sửa giá next to Hủy duyệt on an approved order with nothing received yet', async () => {
    seedOrder('approved', [{ product_code: 'VT01', qty_received: 0, progress_status: 'ordered' }])
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')
    expect(screen.getByRole('button', { name: 'Hủy duyệt' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Sửa giá' })).toBeInTheDocument()
  })

  it('hides Sửa giá from a user without the approve permission', async () => {
    server.denied = ['purchase_order.approve']
    seedOrder('received', RECEIVED_LINES)
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')
    //  Nút Lưu vẫn có (quyền ghi) — chứng tỏ dải nút đã dựng xong chứ không phải chưa vẽ.
    expect(screen.getByRole('button', { name: /^Lưu$/ })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Sửa giá' })).toBeNull()
  })

  it.each(['draft', 'submitted', 'completed', 'cancelled'])(
    'hides Sửa giá on a %s order',
    async (status) => {
      seedOrder(status, RECEIVED_LINES)
      renderPage('/procurement/purchase-orders/1178')
      await screen.findAllByText('PO01178')
      expect(screen.queryByRole('button', { name: 'Sửa giá' })).toBeNull()
    },
  )

  it('hides Sửa giá when every line is already completed or cancelled', async () => {
    seedOrder('received', [
      { product_code: 'VT01', qty_received: 10, progress_status: 'completed' },
      { product_code: 'VT02', qty_received: 0, progress_status: 'cancelled' },
    ])
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')
    expect(screen.queryByRole('button', { name: 'Sửa giá' })).toBeNull()
  })
})

/**
 * duoc-CR-803 — YCMH nguồn trả về để sửa Công ty nhận hóa đơn thì đơn TẠM KHÓA: backend trả 400
 * cho mọi đường ghi, nên màn chỉ còn xem + in và phải nói rõ vì sao.
 */
describe('PurchaseOrderDetailPage — tạm khóa vì YCMH bị trả về (duoc-CR-803)', { timeout: 30_000 }, () => {
  function seedOrder(status: string, lockedByPrReturn: boolean) {
    server.order = {
      ...createEmptyPurchaseOrder(),
      id: 1178,
      code: 'PO01178',
      misa_code: 'MISA-CU',
      pr_code: 'PYC09112601',
      status,
      company_id: 1,
      supplier_code: 'NCC01',
      locked_by_pr_return: lockedByPrReturn,
      items: [line({ id: 900, qty_received: 0, progress_status: 'ordered' })],
    }
  }

  const NOTICE =
    'Đơn đang tạm khóa: yêu cầu mua hàng PYC09112601 được trả về để sửa công ty nhận hóa đơn, chờ duyệt lại.'
  const MISA_HINT = 'Vẫn nhập lại được Mã đơn MISA nếu đã lập lại đơn trên MISA dưới công ty mới.'

  it('an approved order shows the notice, keeps In and Lưu for the MISA code, drops every other write button', async () => {
    seedOrder('approved', true)
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    expect(screen.getByRole('status')).toHaveTextContent(`${NOTICE} ${MISA_HINT}`)
    expect(screen.getByRole('button', { name: 'In' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeInTheDocument()
    expect(screen.getByDisplayValue('MISA-CU')).toBeInTheDocument()
    for (const name of ['Hủy duyệt', 'Sửa giá', 'Sửa giá trong bảng', 'Hủy', 'Tạo yêu cầu thanh toán']) {
      expect(screen.queryByRole('button', { name })).toBeNull()
    }
  })

  it('saves a re-entered MISA code straight away, without the line checks of a normal save', async () => {
    const user = userEvent.setup()
    //  Dòng thiếu kho: lưu thường bị chặn ở màn, nhưng đơn khóa chỉ lưu Mã đơn MISA.
    seedOrder('approved', true)
    server.order = {
      ...(server.order as PurchaseOrderDetail),
      items: [line({ id: 900, warehouse_code: '', qty_received: 0, progress_status: 'ordered' })],
    }
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    const misa = screen.getByDisplayValue('MISA-CU')
    await user.clear(misa)
    await user.type(misa, 'MISA-MOI')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))

    await waitFor(() => expect(server.payloads).toHaveLength(1))
    expect(lastPayload().payload.misa_code).toBe('MISA-MOI')
    expect(screen.queryByRole('alertdialog')).toBeNull()
  })

  it('a user without write permission gets neither Lưu nor the MISA hint', async () => {
    server.denied = ['purchase_order.write']
    seedOrder('approved', true)
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    expect(screen.getByRole('status')).toHaveTextContent(NOTICE)
    expect(screen.getByRole('status')).not.toHaveTextContent(MISA_HINT)
    expect(screen.queryByRole('button', { name: 'Lưu' })).toBeNull()
    expect(screen.queryByDisplayValue('MISA-CU')).toBeNull()
  })

  it('the same approved order without the lock still offers those buttons', async () => {
    seedOrder('approved', false)
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    expect(screen.queryByText(NOTICE)).toBeNull()
    for (const name of ['Lưu', 'Hủy duyệt', 'Sửa giá', 'Hủy', 'Tạo yêu cầu thanh toán']) {
      expect(screen.getAllByRole('button', { name }).length).toBeGreaterThan(0)
    }
  })

  it('a draft order cannot be sent, deleted or given new lines; only the MISA box stays open', async () => {
    seedOrder('draft', true)
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    for (const name of ['Gửi duyệt', 'Xóa đơn', 'Thêm dòng']) {
      expect(screen.queryByRole('button', { name })).toBeNull()
    }
    expect(screen.getByDisplayValue('MISA-CU')).toBeInTheDocument()
    //  Ô đơn giá trong bảng thành chữ chỉ xem, không còn ô gõ.
    expect(within(screen.getByRole('table')).queryAllByRole('textbox', { name: /^Đơn giá dòng/ })).toHaveLength(0)
  })

  it('a submitted order cannot be approved, returned or rejected', async () => {
    seedOrder('submitted', true)
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    for (const name of ['Duyệt', 'Trả về', 'Từ chối']) {
      expect(screen.queryByRole('button', { name })).toBeNull()
    }
  })
})

describe('PurchaseOrderDetailPage — lưu bị máy chủ từ chối (bao-CR-810)', { timeout: 30_000 }, () => {
  function seedOrder() {
    server.order = applyPayload(
      { ...createEmptyPurchaseOrder(), id: 1178, code: 'PO01178', status: 'draft', company_id: 1, supplier_code: 'NCC01' },
      { items: DRAFT_FROM_REQUEST.items } as unknown as PurchaseOrderPayload,
    )
  }

  it('a 409 keeps the draft as typed and leaves the message to the shared request toast', async () => {
    const user = userEvent.setup()
    const errorToast = vi.spyOn(toast, 'error')
    seedOrder()
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    const prices = priceInputs()
    await user.clear(prices[0])
    await user.type(prices[0], '9999')
    server.nextUpdateError = {
      isAxiosError: true,
      response: { status: 409, data: { success: false, error: { message: 'Đơn đang được ghi ở nơi khác, thử lưu lại' } } },
    }
    await user.click(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(server.payloads).toHaveLength(1))
    expect(priceInputs()[0].value).toMatch(/9\.?999/)
    //  `httpClient` đã toast câu máy chủ (ở đây API bị giả nên không có); trang không báo lần hai.
    expect(errorToast).not.toHaveBeenCalled()
    errorToast.mockRestore()
  })

  it('an error that never reached the server is reported by the page itself', async () => {
    const user = userEvent.setup()
    const errorToast = vi.spyOn(toast, 'error')
    seedOrder()
    renderPage('/procurement/purchase-orders/1178')
    await screen.findAllByText('PO01178')

    server.nextUpdateError = new TypeError('Không dựng được dữ liệu gửi lên')
    await user.click(screen.getByRole('button', { name: /^Lưu$/ }))
    await waitFor(() => expect(errorToast).toHaveBeenCalledTimes(1))
    errorToast.mockRestore()
  })
})
