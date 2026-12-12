import { PO_SYNC_MODE_CODE, STOCK_DOC_STATUS_CODE } from '@/shared/constants/statuses'
import type {
  PurchaseOrderDelivery,
  PurchaseOrderDeliveryBase,
  PurchaseOrderDeliveryStockSync,
  PurchaseOrderItem,
} from '../types/purchase-order-detail'

/**
 * bao-CR-810 (tài liệu Kho 03 mục 7.2, 7.3): giữ số gốc của lần giao để lưu form ĐMH không đè lần nhận kho vừa ghi.
 *
 * Thủ kho có thể ghi lần nhận vào ĐMH trong lúc người thu mua đang mở form. Trước đây form gửi lại nguyên số nhận đã tải
 * từ trước nên máy chủ chép đè số kho vừa ghi, còn lần giao kho thêm (không có trong form) thì bị xóa ngầm. Nay mỗi lần
 * giao có id gửi kèm `base` = ba ô nhận hàng lúc vào form; lần giao người dùng xóa thì gửi id trong `delete_delivery_ids`.
 */

/** Ảnh chụp ba ô nhận hàng của một lần giao. */
export function snapshotDeliveryBase(delivery: PurchaseOrderDelivery): PurchaseOrderDeliveryBase {
  return {
    received_qty: delivery.received_qty ?? null,
    //  Ô trống gửi chuỗi rỗng, KHÔNG null: `_merge_with_base` gặp null coi như không có số gốc và bỏ bảo vệ, lưu đơn
    //  xóa im lặng ngày nhận / kết quả kiểm kho vừa ghi (lượt rà bao-CR-810).
    received_date: delivery.received_date ?? '',
    qc_result: delivery.qc_result ?? '',
  }
}

/**
 * Nhận danh sách lần giao mới từ bảng lần giao, trả phần cần vá vào dòng:
 * - lần giao có id lần đầu bị sửa thì đóng băng `base` = số trước khi sửa (đã có `base` thì giữ nguyên, sửa nhiều lần
 *   vẫn so với lúc tải form);
 * - id có ở danh sách cũ mà vắng ở danh sách mới thì cộng vào `delete_delivery_ids` (người dùng bấm xóa).
 */
export function applyDeliveriesChange(
  item: Pick<PurchaseOrderItem, 'deliveries' | 'delete_delivery_ids'>,
  next: PurchaseOrderDelivery[],
): Pick<PurchaseOrderItem, 'deliveries' | 'delete_delivery_ids'> {
  const previous = item.deliveries ?? []
  const previousById = new Map<number, PurchaseOrderDelivery>()
  for (const delivery of previous) {
    if (delivery.id && delivery.id > 0) previousById.set(delivery.id, delivery)
  }
  const deliveries = next.map((delivery) => {
    if (!delivery.id || delivery.id <= 0 || delivery.base) return delivery
    const before = previousById.get(delivery.id)
    if (!before || before === delivery) return delivery
    return { ...delivery, base: before.base ?? snapshotDeliveryBase(before) }
  })
  const keptIds = new Set(deliveries.map((delivery) => delivery.id ?? 0))
  const removed = [...previousById.keys()].filter((id) => !keptIds.has(id))
  const deleteIds = [...new Set([...(item.delete_delivery_ids ?? []), ...removed])]
  return {
    deliveries,
    delete_delivery_ids: deleteIds.length ? deleteIds : undefined,
  }
}

/** Lần giao gửi lên máy chủ: bỏ trường chỉ ở giao diện, lần giao có id luôn mang `base`. */
export function toDeliveryPayload(delivery: PurchaseOrderDelivery): PurchaseOrderDelivery {
  const { base, ...rest } = delivery
  if (!rest.id || rest.id <= 0) return rest
  // Lần giao chưa đụng tới thì base = chính số của nó: máy chủ thấy "không sửa" và giữ số đang lưu.
  return { ...rest, base: base ?? snapshotDeliveryBase(delivery) }
}

/**
 * Tài liệu Kho 03 mục 5.3: kho của lần giao khác kho của mọi phiếu nhập đã xác nhận thì đổi kho ở ĐMH không chuyển hàng.
 * Trả câu cảnh báo, hoặc chuỗi rỗng khi không cần (chưa có hàng trong sổ, hoặc kho trùng một phiếu đã xác nhận).
 */
export function describeWarehouseMismatch(
  warehouseCode: string | undefined,
  sync: PurchaseOrderDeliveryStockSync | undefined,
): string {
  if (!sync || !(sync.stock_qty > 0) || !warehouseCode) return ''
  const ledgerCodes = sync.receipts
    .filter((receipt) => receipt.status === STOCK_DOC_STATUS_CODE.POSTED && receipt.warehouse_code)
    .map((receipt) => receipt.warehouse_code)
  if (ledgerCodes.length === 0 || ledgerCodes.includes(warehouseCode)) return ''
  return 'Hàng đã vào sổ kho, đổi kho ở đây không chuyển hàng; kho lập phiếu chuyển.'
}

const BLOCKING_SYNC_MODES: readonly number[] = [PO_SYNC_MODE_CODE.STOCK_SCREEN, PO_SYNC_MODE_CODE.RECEIVING]

/**
 * Câu chặn xóa lần giao: còn phiếu kho theo ĐMH (kiểu đồng bộ 1, 2) đã xác nhận thì máy chủ từ chối 400
 * (`find_delivery_blocker`, tài liệu Kho 03 mục 7.2). Trả câu để thay nút xóa, hoặc chuỗi rỗng khi xóa được.
 */
export function describeDeleteBlocker(sync: PurchaseOrderDeliveryStockSync | undefined): string {
  const receipt = sync?.receipts.find(
    (row) =>
      row.status === STOCK_DOC_STATUS_CODE.POSTED && BLOCKING_SYNC_MODES.includes(row.po_sync_mode ?? 0),
  )
  return receipt ? `Đã có phiếu nhập kho ${receipt.doc_no}, hủy phiếu trước rồi mới xóa được lần giao` : ''
}

/**
 * Lỗi của lượt gọi API (axios — có phản hồi hay rớt mạng): bộ chặn của `httpClient` đã bật toast cho lệnh ghi. Lỗi khác
 * (dựng dữ liệu gửi lên hỏng) thì chưa ai báo.
 */
export function isRequestError(error: unknown): boolean {
  return (error as { isAxiosError?: unknown } | null)?.isAxiosError === true
}

const SAVED_PREFIX = 'Đã cập nhật'

/** Phần cảnh báo sau "Đã cập nhật. " trong câu báo lưu ĐMH; không có thì chuỗi rỗng. */
export function extractReceiptWarning(message: string): string {
  const text = message.trim()
  if (!text.startsWith(SAVED_PREFIX)) return ''
  return text.slice(SAVED_PREFIX.length).replace(/^[.\s]+/, '').trim()
}

/**
 * Lần giao đã lưu có số nhận (theo số lúc tải form, `base` nếu đã sửa) thì không đổi được đơn vị giao — máy chủ trả 400
 * (`_block_unit_change_after_receipt`). Lần giao chưa lưu thì luôn đổi được.
 */
export function isShipUnitLocked(delivery: PurchaseOrderDelivery): boolean {
  if (!delivery.id || delivery.id <= 0) return false
  return (delivery.base?.received_qty ?? delivery.received_qty ?? 0) > 0
}
