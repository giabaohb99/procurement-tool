import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useRef } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { toast } = vi.hoisted(() => ({ toast: { error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() } }))
vi.mock('sonner', () => ({ toast }))
//  Bài kiểm chạy trên kho mẫu, không theo công tắc chung.
const source = vi.hoisted(() => ({ orderMock: true }))
vi.mock('../api/data-source', () => ({ isMock: (area: string) => area !== 'order' || source.orderMock }))
const permission = vi.hoisted(() => ({ write: true }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => permission.write }) }))

import { queryKeys } from '@/shared/constants/query-keys'
import { Dialog, DialogContent, DialogTitle } from '@/shared/ui/dialog'
import { productionReceiptApi } from '../api/production-receipt-api'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import type { ProductionOrderDetail } from '../types/production-order'
import { MemoryRouter } from 'react-router-dom'
import { ReceiptSection } from '../additions/receipt-section'
import { ProductionReceiptEditor, type ProductionReceiptEditorHandle, type QtyChange } from './production-receipt-editor'

const ORDER_ID = 31
const LINE_ID = 3101
const NO_SAMPLE: QtyChange = { from: 0, to: 0 }
const SAME: QtyChange = { from: 5000, to: 5000 }
const onClose = vi.fn()
const storedReceipts = () => getMockDb().orders.find((order) => order.id === ORDER_ID)!.receipts

/** Popup như Agent 2 sẽ ghép: mọi đường đóng đều qua `requestClose`. */
function Popup({
  canEdit = true,
  qtyOrdered = SAME,
  qtySample = NO_SAMPLE,
}: {
  canEdit?: boolean
  qtyOrdered?: QtyChange
  qtySample?: QtyChange
}) {
  const editorRef = useRef<ProductionReceiptEditorHandle>(null)
  return (
    <Dialog open onOpenChange={() => editorRef.current?.requestClose()}>
      <DialogContent aria-describedby={undefined}>
        <DialogTitle>Dòng 1</DialogTitle>
        <ProductionReceiptEditor
          ref={editorRef}
          orderId={ORDER_ID}
          lineId={LINE_ID}
          lineLabel="dòng 1 của DHSX00031"
          packSize={100}
          canEdit={canEdit}
          qtyOrdered={qtyOrdered}
          qtySample={qtySample}
          onClose={onClose}
        />
        <button type="button" onClick={() => editorRef.current?.requestClose()}>
          Lưu
        </button>
      </DialogContent>
    </Dialog>
  )
}

/** `order` là gói đơn trang chi tiết đã tải sẵn, phần bảng nhập kho cần đọc. */
function open(ui = <Popup />, order?: { approval_state: number; sent_date: string | null }) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  if (order) client.setQueryData(queryKeys.productionOrder.detail(ORDER_ID), order)
  render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>)
  return userEvent.setup()
}

const panel = () => screen.findByRole('alertdialog')
const total = (label: string) => within(screen.getByLabelText('Tổng các lần nhập')).getByText(label).nextSibling!.textContent

beforeEach(() => {
  resetMockDb()
  permission.write = true
  localStorage.clear()
  vi.restoreAllMocks()
  vi.clearAllMocks()
  source.orderMock = true
})

describe('bảng Nhập kho nhiều lần', () => {
  it('không đổi gì thì Esc đóng luôn, không hỏi', async () => {
    const user = open()
    await screen.findByText('Nhập kho nhiều lần (2 lần)')
    await user.keyboard('{Escape}')
    expect(onClose).toHaveBeenCalledOnce()
  })

  it('thêm, sửa, bỏ rồi lưu: hỏi đúng số phiếu, bấm đúp chỉ lưu một lượt, đang gõ chưa ghi gì', async () => {
    const save = vi.spyOn(productionReceiptApi, 'save')
    const user = open()
    await user.click(await screen.findByRole('button', { name: 'Nhập thành phẩm' }))
    await waitFor(() => expect(screen.getByLabelText('Số lượng lần 3')).toHaveFocus())
    await user.keyboard('1204')
    expect(screen.getByText('12 lẻ 4')).toBeInTheDocument()
    expect(total('Đã sản xuất')).toBe('4.204')
    await user.clear(screen.getByLabelText('Số lượng lần 1'))
    await user.type(screen.getByLabelText('Số lượng lần 1'), '3500')
    await user.click(screen.getByRole('button', { name: 'Hủy lần 2' }))
    expect(storedReceipts()).toHaveLength(2)
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    const text = (await panel()).textContent
    expect(text).toContain('tạo 1 phiếu kho')
    expect(text).toContain('cập nhật 1 phiếu kho')
    expect(text).toContain('hủy 1 phiếu kho')
    await user.dblClick(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(onClose).toHaveBeenCalledOnce())
    expect(save).toHaveBeenCalledOnce()
    expect(toast.success).toHaveBeenCalledWith('Đã lưu: tạo 1 phiếu kho, sửa 1 lần nhập, hủy 1 phiếu kho.')
    expect(storedReceipts().map((row) => [row.qty, row.is_cancelled])).toEqual([[3500, false], [3000, true], [1204, false]])
  })

  it('đang gõ dở ô ngày mà bấm Esc: ngày vẫn được ghi nhận nên phải hỏi; Esc lần nữa là nhập tiếp', async () => {
    const user = open()
    const date = await screen.findByLabelText('Ngày lần 1')
    await user.clear(date)
    await user.type(date, '19/12/2026')
    //  Bấm chuột vào ô là sổ lịch: Esc thứ nhất đóng lịch, Esc thứ hai mới là đóng popup.
    await user.keyboard('{Escape}')
    expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument()
    await user.keyboard('{Escape}')
    expect((await panel()).textContent).toContain('cập nhật 1 phiếu kho')
    await user.keyboard('{Escape}')
    await waitFor(() => expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument())
    expect(screen.getByLabelText('Ngày lần 1')).toHaveValue('19/12/2026')
    expect(onClose).not.toHaveBeenCalled()
  })

  it('ngày gõ sai hoặc sau hôm nay thì không lưu, báo ở ô', async () => {
    const save = vi.spyOn(productionReceiptApi, 'save')
    const user = open()
    const date = await screen.findByLabelText('Ngày lần 1')
    await user.clear(date)
    await user.type(date, '31/02/2026')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect((await panel()).textContent).toContain('Còn ô ngày ghi sai')
    expect(screen.queryByRole('button', { name: 'Xác nhận' })).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Nhập tiếp' }))
    await user.clear(date)
    await user.type(date, '01/01/2099')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText('Không được sau hôm nay')).toBeInTheDocument()
    expect(save).not.toHaveBeenCalled()
  })

  it('chỉ đổi số đặt: hỏi Lưu thay đổi của dòng, không nhắc phiếu kho, gọi đường sửa số', async () => {
    const saveQty = vi.spyOn(productionReceiptApi, 'saveQty')
    const user = open(<Popup qtyOrdered={{ from: 5000, to: 5200 }} />)
    await screen.findByText('Nhập kho nhiều lần (2 lần)')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    const box = await panel()
    expect(box).toHaveTextContent('Lưu thay đổi của dòng?')
    expect(box).toHaveTextContent('Số đặt: 5.000 thành 5.200')
    expect(box).not.toHaveTextContent('phiếu kho')
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(onClose).toHaveBeenCalledOnce())
    expect(saveQty).toHaveBeenCalledWith(ORDER_ID, LINE_ID, { qty_ordered: '5200' })
  })

  it('đang gõ Trả hàng làm số nhận về ròng âm: số vẫn hiện, tô đỏ, kèm câu nhắc như máy chủ', async () => {
    const user = open()
    await user.click(await screen.findByRole('button', { name: 'Trả hàng' }))
    await waitFor(() => expect(screen.getByLabelText('Số lượng lần 3')).toHaveFocus())
    const before = Number(total('Đã nhận về')!.replace(/\./g, ''))
    await user.keyboard(String(before + 50))
    expect(total('Đã nhận về')).toBe('-50')
    const value = within(screen.getByLabelText('Tổng các lần nhập')).getByText('Đã nhận về').nextSibling as HTMLElement
    expect(value).toHaveClass('text-destructive')
    expect(screen.getByRole('alert')).toHaveTextContent('nhỏ hơn số đã trả lại nơi gia công')
  })

  it('chỉ có dòng trống thì hỏi đóng mà không lưu; chọn không lưu là đóng, kho mẫu còn nguyên', async () => {
    const user = open()
    await user.click(await screen.findByRole('button', { name: 'Trả hàng' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await panel()).toHaveTextContent('1 dòng mới chưa có số lượng sẽ bị bỏ qua')
    expect(screen.queryByRole('button', { name: 'Xác nhận' })).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Đóng, không lưu' }))
    expect(onClose).toHaveBeenCalledOnce()
    expect(storedReceipts()).toHaveLength(2)
  })

  it('lần nhập ghi sổ lỗi: hộp ở lại, thấy lý do, sửa ngày rồi lưu lại thì đóng', async () => {
    const user = open()
    const date = await screen.findByLabelText('Ngày lần 1')
    await user.clear(date)
    await user.type(date, '20/11/2026')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText('Tháng 11 của kho đã chốt')).toBeInTheDocument()
    expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument()
    expect(onClose).not.toHaveBeenCalled()
    await user.type(screen.getByLabelText('Ghi chú lần 2'), 'đang gõ')
    await user.click(screen.getByRole('button', { name: 'Làm lại' }))
    await waitFor(() => expect(toast.warning).toHaveBeenCalledWith('Vẫn chưa vào được sổ kho: Tháng 11 của kho đã chốt'))
    expect(screen.getByLabelText('Ghi chú lần 2')).toHaveValue('đang gõ')
  })

  it('lỗi máy chủ tô đúng ô, chữ đã gõ còn nguyên', async () => {
    vi.spyOn(productionReceiptApi, 'save').mockRejectedValue({
      response: { status: 400, data: { error: { details: { errors: [{ field: 'create[0].lot_no', message: 'Mã lô đã khóa' }] } } } },
    })
    const user = open()
    await user.click(await screen.findByRole('button', { name: 'Nhập mẫu' }))
    await user.type(screen.getByLabelText('Số lượng lần 3'), '20')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText('Mã lô đã khóa')).toBeInTheDocument()
    expect(screen.getByLabelText('Số lượng lần 3')).toHaveValue('20')
  })

  it('máy chủ lỗi giữa chừng: tải lại bảng và nhắc có thể đã lưu, kẻo bấm lại thành phiếu đôi', async () => {
    const ofLine = vi.spyOn(productionReceiptApi, 'ofLine')
    vi.spyOn(productionReceiptApi, 'save').mockRejectedValue({ response: { status: 500 } })
    const user = open()
    await user.click(await screen.findByRole('button', { name: 'Nhập dư' }))
    await user.type(screen.getByLabelText('Số lượng lần 3'), '5')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText(/có thể đã được lưu/)).toBeInTheDocument()
    await waitFor(() => expect(ofLine).toHaveBeenCalledTimes(2))
    expect(screen.getByLabelText('Số lượng lần 3')).toHaveValue('5')
    expect(onClose).not.toHaveBeenCalled()
  })

  it.each([
    [{ approval_state: 2, sent_date: null }, 'Đơn chưa đủ duyệt. Vẫn ghi được lần nhập.'],
    [{ approval_state: 3, sent_date: null }, 'Đơn chưa có ngày gửi đơn. Vẫn ghi được lần nhập.'],
    [{ approval_state: 3, sent_date: '2026-12-20' }, null],
  ])('nhắc theo tình trạng đơn, không chặn ghi (plan điều 46): %o', async (order, notice) => {
    open(<Popup />, order)
    expect(await screen.findByRole('button', { name: 'Nhập thành phẩm' })).toBeEnabled()
    if (notice) expect(screen.getByText(notice)).toBeInTheDocument()
    else expect(screen.queryByText(/Vẫn ghi được lần nhập/)).not.toBeInTheDocument()
  })

  it('người chỉ xem thì không nhắc tình trạng đơn', async () => {
    open(<Popup canEdit={false} />, { approval_state: 1, sent_date: null })
    await screen.findByText('Bạn chỉ xem được các lần nhập kho của dòng này.')
    expect(screen.queryByText(/chưa đủ duyệt/)).not.toBeInTheDocument()
  })

  it('khoản phải trả đã có thanh toán mà số đổi thì nhắc; câu đã nằm trên bảng thì không báo lại', async () => {
    vi.spyOn(productionReceiptApi, 'save').mockResolvedValue({
      receipts: [],
      status_changed: null,
      summary: { created: 0, updated: 1, cancelled: 0, failed: 0 },
      warnings: [
        { code: 'order_not_approved', message: 'Đơn chưa đủ duyệt mà đã ghi lần nhập' },
        { code: 'payable_has_payment', message: 'Khoản phải trả đã có thanh toán' },
      ],
    })
    const user = open()
    await user.type(await screen.findByLabelText('Ghi chú lần 1'), 'x')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(onClose).toHaveBeenCalledOnce())
    expect(toast.warning.mock.calls).toEqual([['Khoản phải trả đã có thanh toán']])
  })

  /** Gõ bốn lần nhập mới rồi xác nhận: quá 3 lần nên máy chủ chỉ lưu, màn ghi sổ lần lượt. */
  async function saveFour(user: ReturnType<typeof userEvent.setup>) {
    await screen.findByText('Nhập kho nhiều lần (2 lần)')
    for (const position of [3, 4, 5, 6]) {
      await user.click(screen.getByRole('button', { name: 'Nhập thành phẩm' }))
      await user.type(screen.getByLabelText(`Số lượng lần ${position}`), '10')
    }
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
  }

  it('lưu trên 3 lần: hiện Đang ghi sổ, khóa bảng, ghi lần lượt từng lần rồi mới đóng (plan điều 53)', async () => {
    const real = productionReceiptApi.retry
    let release = () => {}
    const retry = vi.spyOn(productionReceiptApi, 'retry').mockImplementation(async (...args) => {
      if (retry.mock.calls.length === 2) await new Promise<void>((resolve) => (release = resolve))
      return real(...args)
    })
    const user = open()
    await saveFour(user)
    expect(await screen.findByText(/Đang ghi sổ 2\/4/)).toBeInTheDocument()
    expect(screen.getByText('Đang ghi sổ')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Nhập thành phẩm' })).not.toBeInTheDocument()
    expect(retry).toHaveBeenCalledTimes(2)
    release()
    await waitFor(() => expect(onClose).toHaveBeenCalledOnce())
    expect(retry).toHaveBeenCalledTimes(4)
    expect(storedReceipts().slice(2).every((row) => row.code !== '')).toBe(true)
  })

  it('máy chủ mất giữa chừng: dừng, hộp ở lại, bấm Ghi sổ tiếp thì ghi nốt phần còn chờ', async () => {
    const real = productionReceiptApi.retry
    const retry = vi.spyOn(productionReceiptApi, 'retry').mockImplementation((...args) =>
      retry.mock.calls.length === 2 ? Promise.reject(new Error('mất mạng')) : real(...args),
    )
    const user = open()
    await saveFour(user)
    expect(await screen.findByText(/Còn 3 lần nhập chờ ghi sổ/)).toBeInTheDocument()
    expect(onClose).not.toHaveBeenCalled()
    await user.click(screen.getByRole('button', { name: 'Ghi sổ tiếp' }))
    await waitFor(() => expect(screen.queryByText(/chờ ghi sổ/)).not.toBeInTheDocument())
    expect(retry).toHaveBeenCalledTimes(5)
    expect(screen.getAllByText('Đã vào sổ')).toHaveLength(6)
  })

  it('đơn đã đóng mà còn lần chờ ghi sổ: bảng khóa nhưng người sửa được đơn vẫn bấm Ghi sổ tiếp', async () => {
    const line = await productionReceiptApi.ofLine(ORDER_ID, LINE_ID)
    const waiting = { ...line.receipts[0], state: 1 as const }
    vi.spyOn(productionReceiptApi, 'ofLine').mockResolvedValue({ ...line, can_edit_receipts: false, receipts: [waiting, line.receipts[1]] })
    const retry = vi.spyOn(productionReceiptApi, 'retry').mockResolvedValue({ ...waiting, state: 2 as const })
    const user = open(<Popup canEdit={false} />)
    await user.click(await screen.findByRole('button', { name: 'Ghi sổ tiếp' }))
    await waitFor(() => expect(retry).toHaveBeenCalledWith(ORDER_ID, waiting.id))
    expect(screen.queryByRole('button', { name: 'Nhập thành phẩm' })).not.toBeInTheDocument()
  })

  it('máy chủ trả can_retry_receipts false (ngoài phạm vi đơn): có quyền sửa đơn vẫn không có nút Ghi sổ tiếp, Làm lại', async () => {
    const line = await productionReceiptApi.ofLine(ORDER_ID, LINE_ID)
    vi.spyOn(productionReceiptApi, 'ofLine').mockResolvedValue({
      ...line,
      can_edit_receipts: false,
      can_retry_receipts: false,
      receipts: [{ ...line.receipts[0], state: 1 as const }],
    })
    open(<Popup canEdit={false} />)
    await screen.findByText('Bạn chỉ xem được các lần nhập kho của dòng này.')
    expect(screen.queryByRole('button', { name: /Ghi sổ tiếp|Làm lại/ })).not.toBeInTheDocument()
  })

  it('máy chủ trả can_retry_receipts true: người không có quyền sửa đơn ở giao diện vẫn thấy Ghi sổ tiếp', async () => {
    permission.write = false
    const line = await productionReceiptApi.ofLine(ORDER_ID, LINE_ID)
    vi.spyOn(productionReceiptApi, 'ofLine').mockResolvedValue({
      ...line,
      can_edit_receipts: false,
      can_retry_receipts: true,
      receipts: [{ ...line.receipts[0], state: 1 as const }],
    })
    open(<Popup canEdit={false} />)
    expect(await screen.findByRole('button', { name: 'Ghi sổ tiếp' })).toBeInTheDocument()
  })

  it('người chỉ xem đơn thì không có nút Ghi sổ tiếp, Làm lại', async () => {
    permission.write = false
    const line = await productionReceiptApi.ofLine(ORDER_ID, LINE_ID)
    vi.spyOn(productionReceiptApi, 'ofLine').mockResolvedValue({ ...line, can_edit_receipts: false, receipts: [{ ...line.receipts[0], state: 1 as const }] })
    open(<Popup canEdit={false} />)
    await screen.findByText('Bạn chỉ xem được các lần nhập kho của dòng này.')
    expect(screen.queryByRole('button', { name: /Ghi sổ tiếp|Làm lại/ })).not.toBeInTheDocument()
  })

  it('một lần ghi sổ lỗi thì các lần sau vẫn ghi, hộp ở lại chỉ đúng dòng lỗi', async () => {
    const real = productionReceiptApi.retry
    const retry = vi.spyOn(productionReceiptApi, 'retry').mockImplementation(async (...args) => {
      const result = await real(...args)
      return retry.mock.calls.length === 1 ? { ...result, state: 4 as const, sync_error: 'Không đủ tồn' } : result
    })
    const user = open()
    await saveFour(user)
    await waitFor(() => expect(toast.warning).toHaveBeenCalledWith('1 lần nhập chưa vào được sổ kho. Xem cột Sổ kho rồi bấm Làm lại.'))
    expect(retry).toHaveBeenCalledTimes(4)
    expect(onClose).not.toHaveBeenCalled()
  })

  it('nơi gia công chưa có kho bật sổ: nhắc trước, máy chủ từ chối thì báo ở ô kho', async () => {
    const line = await productionReceiptApi.ofLine(ORDER_ID, LINE_ID)
    vi.spyOn(productionReceiptApi, 'ofLine').mockResolvedValue({ ...line, warehouses: { ...line.warehouses, processor: null } })
    vi.spyOn(productionReceiptApi, 'save').mockRejectedValue({
      response: { status: 400, data: { error: { details: { errors: [{ field: 'create[0].to_warehouse_id', message: 'Chưa có kho nơi gia công' }] } } } },
    })
    const user = open()
    expect(await screen.findByText(/Nơi gia công chưa có kho bật sổ/)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Nhập dư' }))
    await user.type(screen.getByLabelText('Số lượng lần 3'), '5')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText('Chưa có kho nơi gia công')).toBeInTheDocument()
  })

  it('bỏ lần nhập mà máy chủ không hủy được phiếu: hiện lý do, Thôi bỏ thì gửi restore', async () => {
    const line = await productionReceiptApi.ofLine(ORDER_ID, LINE_ID)
    const stuck = { ...line.receipts[0], is_cancelled: true, state: 4 as const, sync_error: 'Hàng của phiếu đã chuyển' }
    vi.spyOn(productionReceiptApi, 'ofLine').mockResolvedValue({ ...line, receipts: [stuck, line.receipts[1]] })
    const save = vi
      .spyOn(productionReceiptApi, 'save')
      .mockResolvedValue({ receipts: [], status_changed: null, summary: { created: 0, updated: 0, cancelled: 0, failed: 0 } })
    const user = open()
    expect(await screen.findByText('Hàng của phiếu đã chuyển')).toBeInTheDocument()
    expect(total('Đã sản xuất')).toBe('3.000')
    await user.click(screen.getByRole('button', { name: 'Thôi bỏ lần 1' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await panel()).toHaveTextContent('1 lần nhập thôi bỏ')
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(onClose).toHaveBeenCalledOnce())
    expect(save.mock.calls[0][2]).toMatchObject({ create: [], update: [], cancel: [], restore: [stuck.id] })
  })

  it('người chỉ xem: không ô gõ, không nút thêm, đóng không hỏi', async () => {
    const user = open(<Popup canEdit={false} />)
    await screen.findByText('Bạn chỉ xem được các lần nhập kho của dòng này.')
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Nhập thành phẩm' })).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(onClose).toHaveBeenCalledOnce()
  })

  it('bộ phận Sự cố chỉ sửa số mẫu: đi đường sửa dòng, không gửi lượt lưu lần nhập (plan điều 45)', async () => {
    const save = vi.spyOn(productionReceiptApi, 'save')
    const saveQty = vi.spyOn(productionReceiptApi, 'saveQty')
    const user = open(<Popup canEdit={false} qtySample={{ from: 0, to: 20 }} />)
    await screen.findByText('Bạn chỉ xem được các lần nhập kho của dòng này.')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(onClose).toHaveBeenCalledOnce())
    expect(saveQty).toHaveBeenCalledWith(ORDER_ID, LINE_ID, { qty_sample: '20' })
    expect(save).not.toHaveBeenCalled()
  })

  it('đơn đã nối máy chủ mà nhập kho chưa: báo chưa nối, không đọc kho mẫu, vẫn lưu được số đặt', async () => {
    source.orderMock = false
    const ofLine = vi.spyOn(productionReceiptApi, 'ofLine')
    const saveQty = vi.spyOn(productionReceiptApi, 'saveQty').mockResolvedValue({ status_changed: null })
    const user = open(<Popup qtyOrdered={{ from: 5000, to: 5100 }} />)
    expect(screen.getByText('Phần nhập kho chưa nối máy chủ.')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await user.click(await screen.findByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(onClose).toHaveBeenCalledOnce())
    expect(saveQty).toHaveBeenCalledOnce()
    expect(ofLine).not.toHaveBeenCalled()
  })
})

describe('thẻ Nhập kho của đơn', () => {
  it('mở lô thì thấy mọi phiếu, phiếu đã hủy bị gạch; bấm một phiếu là mở ra để sửa', async () => {
    storedReceipts()[1].is_cancelled = true
    const user = open(
      <MemoryRouter>
        <ReceiptSection order={{ id: ORDER_ID, lines: [{ id: LINE_ID, product_code: 'SP', product_name: 'Hàng', unit_name: 'Chai', qty_remaining: 0, qty_produced: 0, qty_sent: 0, qty_returned: 0 }], actions: {} } as unknown as ProductionOrderDetail} />
      </MemoryRouter>,
    )
    await user.click(await screen.findByRole('button', { name: /^Mở lô L2612-01/ }))
    expect((await screen.findByText('PC00045')).closest('tr')).toHaveClass('line-through')
    expect((await screen.findByText('PN00120')).closest('tr')).not.toHaveClass('line-through')
    await user.click(await screen.findByText('PN00120'))
    expect(await screen.findByRole('button', { name: 'Hủy phiếu này' })).toBeInTheDocument()
  })
})
