import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import {
  CHECK_STATUS_CODE,
  PRODUCTION_CONFIRM_STATUS_CODE as PC,
  PRODUCTION_DISPATCH_STATUS_CODE as PD,
  PRODUCTION_STATUS_CODE as PS,
} from '@/shared/constants/statuses'
import { TooltipProvider } from '@/shared/ui/tooltip'
import type { ProductionOrder, ProductionOrderCheck, ProductionOrderLine } from '../types/production-order'
import { ProductionOrderDetailPage } from './production-order-detail-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiPut = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPut: (...args: unknown[]) => apiPut(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => '',
}))
//  Trao đổi + Lịch sử gọi API riêng của chúng — không thuộc thứ đang kiểm ở đây.
vi.mock('../components/record-side-panel', () => ({ RecordSidePanel: () => null }))

const baseLine: ProductionOrderLine = {
  id: 11,
  line_no: 1,
  sales_order_line_id: 21,
  product_code: 'TP01',
  product_name: 'Thuốc thành phẩm 01',
  unit: 'Chai',
  qty_ordered: 100,
  qty_sample: 2,
  qty_reserved: 0,
  reserve_warehouse_code: '',
  reserve_released: false,
  qty_needed: 102,
  qty_planned: 0,
  qty_produced: 0,
  qty_stocked: 0,
  sample_note: '',
  remaining_to_plan: 102,
}

const baseOrder: ProductionOrder = {
  id: 5,
  code: 'ITP07122601',
  sales_order_id: 9,
  sales_order_code: 'DH0001',
  customer_id: 1,
  customer_name: 'Đại lý Minh An',
  company_id: 1,
  company_name: 'DEGO',
  department_id: 3,
  production_due: '2026-12-30',
  received_at: '2026-12-07T08:00:00',
  confirm_status: PC.UNCONFIRMED,
  confirm_status_label: 'Chưa xác nhận',
  production_status: PS.NOT_STARTED,
  production_status_label: 'Chưa sản xuất',
  all_orders_created: false,
  supplier_id: 0,
  supplier_name: '',
  suggested_supplier_id: 0,
  suggested_supplier_name: '',
  confirmed_by: 0,
  confirmed_by_name: '',
  confirmed_at: null,
  reject_reason: '',
  cancel_reason: '',
  note: '',
  processing_flag: '',
  checks_passed: 6,
  checks_total: 7,
  ready: false,
  total_needed: 102,
  total_produced: 0,
  total_stocked: 0,
  product_summary: 'TP01 × 100',
  can_see_price: false,
  dispatch_status: PD.ASSIGNED,
  dispatch_status_label: 'Đã duyệt, đã giao điều phối',
  manager_approved_by: 3,
  manager_approved_by_name: 'TBP Sản xuất',
  manager_approved_at: '2026-12-08T10:00:00',
  manager_note: '',
  approved_on_behalf: false,
  return_reason: '',
  returned_by: 0,
  returned_by_name: '',
  returned_at: null,
  resubmit_note: '',
  coordinator_names: ['Nguyễn Điều Phối'],
  eligible_to_send: false,
  lines: [baseLine],
  checks: [],
}

const pendingApproval: ProductionOrder = {
  ...baseOrder,
  dispatch_status: PD.PENDING_APPROVAL,
  dispatch_status_label: 'Chờ TBP sản xuất duyệt',
  manager_approved_by: 0,
  manager_approved_by_name: '',
  manager_approved_at: null,
  coordinator_names: [],
}

function renderPage(order: ProductionOrder, perms: Record<string, Record<string, boolean>>, search = '') {
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/production-orders/5') return Promise.resolve(order)
    if (url === '/api/production-orders/coordinator-options') {
      return Promise.resolve([{ id: 7, code: 'NV007', name: 'Nguyễn Điều Phối' }])
    }
    if (url === '/api/outsource-orders') return Promise.resolve({ total: 0, items: [] })
    return Promise.resolve({ total: 0, items: [] })
  })
  useAuthStore.setState({ user: { id: 1, permissions: perms } as unknown as AuthUser })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <TooltipProvider>
        <MemoryRouter initialEntries={[`/production/orders/5${search}`]}>
          <Routes>
            <Route path="/production/orders/:id" element={<ProductionOrderDetailPage />} />
          </Routes>
        </MemoryRouter>
      </TooltipProvider>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  apiPost.mockResolvedValue(baseOrder)
  apiPut.mockReset()
  apiPut.mockResolvedValue({})
})
afterEach(() => useAuthStore.setState({ user: null }))

const QLSX = {
  production_order: { read: true, write: true, approve: true, cancel: true },
  production_dispatch: { read: true, approve: true },
}
const ADMIN_SX = { production_order: { read: true, write: true }, production_dispatch: { read: true, write: true } }
const SALES = { production_order: { read: true }, sales_order: { read: true, write: true } }

describe('ProductionOrderDetailPage', () => {
  it('khóa nút Xác nhận sản xuất khi còn nhóm kiểm chưa Duyệt (6/7)', async () => {
    renderPage(baseOrder, QLSX)
    const button = await screen.findByRole('button', { name: /Xác nhận sản xuất/ })
    expect(button).toBeDisabled()
  })

  it('đủ 7/7 nhóm Duyệt thì nút Xác nhận sản xuất bấm được', async () => {
    renderPage({ ...baseOrder, checks_passed: 7, ready: true }, QLSX)
    const button = await screen.findByRole('button', { name: /Xác nhận sản xuất/ })
    expect(button).toBeEnabled()
  })

  it('máy chủ báo ready = false thì vẫn khóa dù số đếm ghi 7/7 — tin cờ của máy chủ, không tự đếm', async () => {
    //  Hai nguồn lệch nhau (vd nhóm kiểm bị thêm mà số tổng chưa đổi) thì nút phải đứng về phía chặn.
    renderPage({ ...baseOrder, checks_passed: 7, checks_total: 7, ready: false }, QLSX)
    expect(await screen.findByRole('button', { name: /Xác nhận sản xuất/ })).toBeDisabled()
  })

  it('người không có quyền approve không thấy nút Xác nhận sản xuất lẫn Từ chối', async () => {
    renderPage({ ...baseOrder, ready: true }, { production_order: { read: true, write: true } })
    await screen.findByText('Thông tin đơn')
    expect(screen.queryByRole('button', { name: /Xác nhận sản xuất/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Từ chối/ })).not.toBeInTheDocument()
  })

  it('đơn đã xác nhận thì không còn nút Xác nhận sản xuất', async () => {
    renderPage({ ...baseOrder, ready: true, confirm_status: PC.CONFIRMED, confirm_status_label: 'Đã xác nhận' }, QLSX)
    await screen.findByText('Thông tin đơn')
    expect(screen.queryByRole('button', { name: /Xác nhận sản xuất/ })).not.toBeInTheDocument()
  })

  it('ẩn hẳn cột Đơn giá và ô Giá trị đơn khi máy chủ báo không được thấy giá', async () => {
    renderPage({ ...baseOrder, can_see_price: false, lines: [{ ...baseLine, unit_price: 125000 }] }, QLSX)
    await screen.findByText('TP01')
    expect(screen.queryByText('Đơn giá')).not.toBeInTheDocument()
    expect(screen.queryByText('Giá trị đơn')).not.toBeInTheDocument()
  })

  it('người có production_price.read thấy cột Đơn giá và Giá trị đơn', async () => {
    renderPage(
      { ...baseOrder, can_see_price: true, sales_amount: 12_500_000, lines: [{ ...baseLine, unit_price: 125000 }] },
      QLSX,
    )
    await screen.findByText('TP01')
    expect(screen.getByText('Đơn giá')).toBeInTheDocument()
    expect(screen.getByText('Giá trị đơn')).toBeInTheDocument()
  })

  it('đơn bị từ chối không còn nút Hủy đơn', async () => {
    renderPage(
      { ...baseOrder, confirm_status: PC.REJECTED, confirm_status_label: 'Từ chối', reject_reason: 'Thiếu giấy phép' },
      QLSX,
    )
    await screen.findByText('Thiếu giấy phép')
    expect(screen.queryByRole('button', { name: /Hủy đơn/ })).not.toBeInTheDocument()
  })

  it('chưa phân bổ điều phối thì khóa Xác nhận sản xuất dù đủ 7/7 nhóm', async () => {
    renderPage({ ...pendingApproval, checks_passed: 7, ready: true }, QLSX)
    expect(await screen.findByRole('button', { name: /Xác nhận sản xuất/ })).toBeDisabled()
  })

  it('đơn chưa phân bổ không còn nút Từ chối ở đầu trang — từ chối đi qua Hủy bỏ của thanh duyệt', async () => {
    renderPage(pendingApproval, QLSX)
    await screen.findByText('Thông tin phê duyệt')
    expect(screen.queryByRole('button', { name: /^Từ chối$/ })).not.toBeInTheDocument()
  })
})

describe('Thanh duyệt điều phối', () => {
  it('chờ duyệt: Trưởng bộ phận sản xuất thấy Duyệt · Yêu cầu chỉnh sửa · Hủy bỏ', async () => {
    renderPage(pendingApproval, QLSX)
    expect(await screen.findByText('Chờ Trưởng bộ phận sản xuất duyệt và giao chuyên viên điều phối.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /^Duyệt$/ })).toBeEnabled()
    expect(screen.getByRole('button', { name: /Yêu cầu chỉnh sửa/ })).toBeEnabled()
    expect(screen.getByRole('button', { name: /^Hủy bỏ$/ })).toBeEnabled()
  })

  it('chờ duyệt: Duyệt mở popup giao chuyên viên, điền sẵn người gợi ý và gửi đường approve mới', async () => {
    const order: ProductionOrder = {
      ...pendingApproval,
      lines: [{ ...baseLine, suggested_coordinator_id: 7, coordinator_employee_id: 0 }],
    }
    renderPage(order, QLSX)
    fireEvent.click(await screen.findByRole('button', { name: /^Duyệt$/ }))
    const dialog = await screen.findByRole('dialog', { name: 'Duyệt và giao chuyên viên điều phối' })
    expect(await within(dialog).findByText('Nguyễn Điều Phối')).toBeInTheDocument()
    const submit = within(dialog).getByRole('button', { name: 'Duyệt và giao' })
    expect(submit).toBeEnabled()
    fireEvent.click(submit)
    expect(apiPost).toHaveBeenCalledWith('/api/production-orders/5/dispatch/approve', {
      note: '',
      assignments: [{ line_id: 11, coordinator_employee_id: 7 }],
    })
  })

  it('chờ duyệt: điền sẵn người máy chủ đã tự gán theo bảng phân công, ưu tiên hơn người gợi ý', async () => {
    const order: ProductionOrder = {
      ...pendingApproval,
      lines: [{ ...baseLine, coordinator_employee_id: 7, coordinator_name: 'Nguyễn Điều Phối', suggested_coordinator_id: 8 }],
    }
    renderPage(order, QLSX)
    fireEvent.click(await screen.findByRole('button', { name: /^Duyệt$/ }))
    const dialog = await screen.findByRole('dialog', { name: 'Duyệt và giao chuyên viên điều phối' })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Duyệt và giao' }))
    expect(apiPost).toHaveBeenCalledWith('/api/production-orders/5/dispatch/approve', {
      note: '',
      assignments: [{ line_id: 11, coordinator_employee_id: 7 }],
    })
  })

  it('Admin sản xuất (chỉ write) thấy nút và popup ghi rõ Duyệt thay TBP sản xuất', async () => {
    const order: ProductionOrder = {
      ...pendingApproval,
      lines: [{ ...baseLine, suggested_coordinator_id: 7 }],
    }
    renderPage(order, ADMIN_SX)
    fireEvent.click(await screen.findByRole('button', { name: /^Duyệt thay TBP sản xuất$/ }))
    const dialog = await screen.findByRole('dialog', { name: 'Duyệt thay TBP sản xuất và giao chuyên viên điều phối' })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Duyệt thay TBP sản xuất' }))
    expect(apiPost).toHaveBeenCalledWith('/api/production-orders/5/dispatch/approve', expect.objectContaining({ note: '' }))
    //  Đường hai bước cũ đã bỏ — gọi nhầm là 404 trên máy chủ.
    expect(apiPost).not.toHaveBeenCalledWith(expect.stringMatching(/admin-approve|manager-approve/), expect.anything())
  })

  it('chờ duyệt: còn dòng chưa có người (không tự gán, không gợi ý) thì khóa nút Duyệt và giao', async () => {
    renderPage({ ...pendingApproval, lines: [baseLine] }, QLSX)
    fireEvent.click(await screen.findByRole('button', { name: /^Duyệt$/ }))
    const dialog = await screen.findByRole('dialog', { name: 'Duyệt và giao chuyên viên điều phối' })
    expect(within(dialog).getByRole('button', { name: 'Duyệt và giao' })).toBeDisabled()
    expect(within(dialog).getByRole('alert')).toHaveTextContent('TP01')
  })

  it('Yêu cầu chỉnh sửa: nút xác nhận khóa tới khi gõ lý do, rồi trả đơn về Kinh doanh', async () => {
    renderPage(pendingApproval, ADMIN_SX)
    fireEvent.click(await screen.findByRole('button', { name: /Yêu cầu chỉnh sửa/ }))
    const dialog = await screen.findByRole('dialog')
    const submit = within(dialog).getByRole('button', { name: 'Yêu cầu chỉnh sửa' })
    expect(submit).toBeDisabled()
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: '   ' } })
    expect(submit).toBeDisabled()
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: 'Thiếu file công thức' } })
    fireEvent.click(submit)
    expect(apiPost).toHaveBeenCalledWith('/api/production-orders/5/dispatch/return', { reason: 'Thiếu file công thức' })
  })

  it('Kinh doanh không có nút duyệt khi đơn đang chờ TBP sản xuất', async () => {
    renderPage(pendingApproval, SALES)
    await screen.findByText('Thông tin phê duyệt')
    expect(screen.queryByRole('button', { name: /^Duyệt/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Yêu cầu chỉnh sửa/ })).not.toBeInTheDocument()
  })

  it('đơn trả về Kinh doanh: người có sales_order.write thấy Gửi lại và đọc được lý do bị trả', async () => {
    const order: ProductionOrder = {
      ...pendingApproval,
      dispatch_status: PD.RETURNED,
      dispatch_status_label: 'Trả Kinh doanh chỉnh sửa',
      return_reason: 'Thiếu file công thức',
      returned_by_name: 'TBP Sản xuất',
      returned_at: '2026-12-09T08:00:00',
    }
    renderPage(order, SALES)
    fireEvent.click(await screen.findByRole('button', { name: /Gửi lại/ }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText(/Thiếu file công thức/)).toBeInTheDocument()
    //  Ghi chú tùy chọn: gửi được ngay khi ô trống.
    fireEvent.click(within(dialog).getByRole('button', { name: 'Gửi lại' }))
    expect(apiPost).toHaveBeenCalledWith('/api/production-orders/5/dispatch/resubmit', { note: '' })
  })

  it('đã duyệt: hiện người duyệt, ghi rõ Admin SX duyệt thay khi máy chủ báo', async () => {
    renderPage({ ...baseOrder, approved_on_behalf: true, manager_approved_by_name: 'Admin SX' }, QLSX)
    expect(await screen.findByText('(Admin SX duyệt thay)')).toBeInTheDocument()
    expect(screen.queryByText('Admin sản xuất duyệt')).not.toBeInTheDocument()
  })

  it('đã duyệt: TBP sản xuất và Admin SX đều có nút Đổi chuyên viên điều phối', async () => {
    renderPage(baseOrder, QLSX)
    expect(await screen.findByRole('button', { name: /Đổi chuyên viên điều phối/ })).toBeInTheDocument()
  })

  it('đơn đã hủy thì không còn nút nào trên thanh duyệt dù đủ quyền', async () => {
    renderPage({ ...pendingApproval, confirm_status: PC.CANCELLED, confirm_status_label: 'Đã hủy' }, {
      ...QLSX,
      production_dispatch: { read: true, write: true, approve: true },
    })
    await screen.findByText('Thông tin phê duyệt')
    expect(screen.queryByRole('button', { name: /^Duyệt/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Hủy bỏ$/ })).not.toBeInTheDocument()
  })
})

describe('Sổ điều phối và Kiểm duyệt các bên', () => {
  const check: ProductionOrderCheck = {
    id: 1,
    check_group: 1,
    check_group_label: 'Pháp lý',
    status: CHECK_STATUS_CODE.PENDING,
    status_label: 'Chưa kiểm',
    note: '',
    data: {},
    checked_by_name: '',
    checked_at: null,
    suggestion: null,
    process: 'QT5 Pháp lý sản xuất',
    party: 'Pháp lý sản xuất',
    can_edit: true,
  }

  it('đã phân bổ và có quyền ghi: bút chì đầu dòng mở popup Điều phối dòng ở chế độ sửa', async () => {
    renderPage(baseOrder, QLSX, '?tab=dispatch')
    fireEvent.click(await screen.findByRole('button', { name: 'Điều phối dòng TP01' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByText('Kế hoạch sản xuất')).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Lưu' })).toBeDisabled()
  })

  it('lưu các lần ở popup Điều phối dòng gửi lại ĐỦ id và các cột popup không bày (kho, vận chuyển, hóa đơn, cam kết)', async () => {
    //  11/12/2026: máy chủ ghi theo id — gửi lần thiếu id / thiếu cột là xóa lần cũ kèm phiếu giao và mất kho, hóa đơn.
    const savedBatch = {
      id: 31,
      batch_no: 1,
      ready_date: '2026-12-10',
      ready_qty: 50,
      received_date: null,
      received_qty: 0,
      note: 'Giao buổi sáng',
      committed_date: '2026-12-12',
      std_days: 5,
      warehouse_code: 'KTP',
      carrier_code: 'VC01',
      carrier_name: 'Vận chuyển A',
      ship_qty: 5,
      ship_unit: 'Thùng',
      shipping_unit_price: 100_000,
      shipping_amount: 500_000,
      other_cost: 20_000,
      invoice_no: 'HD01',
      invoice_date: '2026-12-11',
    }
    renderPage({ ...baseOrder, lines: [{ ...baseLine, batches: [savedBatch] }] }, QLSX, '?tab=dispatch')
    fireEvent.click(await screen.findByRole('button', { name: 'Điều phối dòng TP01' }))
    const dialog = await screen.findByRole('dialog')
    fireEvent.change(within(dialog).getByRole('textbox', { name: 'SL đã nhận lần 1' }), { target: { value: '20' } })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    await vi.waitFor(() => expect(apiPut).toHaveBeenCalled())
    const [url, body] = apiPut.mock.calls[0] as [string, { batches: Record<string, unknown>[] }]
    expect(url).toBe('/api/sales-orders/9/lines/21/batches')
    expect(body.batches).toHaveLength(1)
    expect(body.batches[0]).toMatchObject({
      id: 31,
      received_qty: 20,
      ready_qty: 50,
      warehouse_code: 'KTP',
      carrier_code: 'VC01',
      carrier_name: 'Vận chuyển A',
      invoice_no: 'HD01',
      invoice_date: '2026-12-11',
      committed_date: '2026-12-12',
      std_days: 5,
      shipping_amount: 500_000,
      other_cost: 20_000,
      note: 'Giao buổi sáng',
    })
  })

  it('chưa phân bổ thì sổ chỉ cho xem, popup không có nút Lưu', async () => {
    renderPage(pendingApproval, QLSX, '?tab=dispatch')
    fireEvent.click(await screen.findByRole('button', { name: 'Xem điều phối dòng TP01' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).queryByRole('button', { name: 'Lưu' })).not.toBeInTheDocument()
  })

  it('chưa duyệt điều phối: bảng kiểm báo mở sau khi TBP sản xuất duyệt, không có nút Duyệt nhóm', async () => {
    //  Người không giữ quyền duyệt điều phối — để nút Duyệt của thanh duyệt (luồng một vòng) không lẫn vào phép đếm.
    renderPage({ ...pendingApproval, checks: [check] }, { production_order: QLSX.production_order }, '?tab=checks')
    expect(await screen.findByText('Mở sau khi TBP sản xuất duyệt và giao điều phối')).toBeInTheDocument()
    expect(screen.getByText('QT5 Pháp lý sản xuất')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Duyệt$/ })).not.toBeInTheDocument()
  })

  it('đã phân bổ: chỉ dòng máy chủ báo can_edit mới có nút Duyệt', async () => {
    const other: ProductionOrderCheck = {
      ...check,
      id: 2,
      check_group: 2,
      check_group_label: 'XLSC',
      process: 'QT6 Xử lý sự cố',
      party: 'Xử lý sự cố',
      can_edit: false,
    }
    renderPage({ ...baseOrder, checks: [check, other] }, QLSX, '?tab=checks')
    await screen.findByText('QT5 Pháp lý sản xuất')
    expect(screen.getAllByRole('button', { name: /^Duyệt$/ })).toHaveLength(1)
  })
})
