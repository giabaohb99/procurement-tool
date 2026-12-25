import {
  DELIVERY_SOURCE_CODE,
  STOCK_CONDITION_CODE,
  STOCK_DOC_STATUS_CODE,
  SUB_WAREHOUSE_KIND,
  SUB_WAREHOUSE_KIND_CODE,
  labelOf,
} from '@/shared/constants/statuses'
import type {
  ReceiptInput,
  ReceivingDelivery,
  ReceivingItem,
  ReceivingWarehouse,
} from '../types/receiving'
import type { ReceiptRouteLine } from '../types/stock-doc'
import { QC_RESULT_MAX } from '../config/receiving-options'

/**
 * Luật thuần của hộp *Ghi lần nhận* (tài liệu Kho 03 mục 5.2, 8.5). Tách khỏi component để bài kiểm chạy thẳng, và để màn
 * không tự nghĩ ra luật lệch với máy chủ (`goods_receipt/receiving_service.record_receipt`).
 */

/** Giá trị ô *Lần giao* khi chọn lần nhận ngoài kế hoạch. */
export const NEW_DELIVERY = 'new'

export interface ReceiptFormValues {
  /** Id lần giao dạng chuỗi, hoặc `NEW_DELIVERY`. */
  deliveryKey: string
  warehouseCode: string
  qty: number
  /** Hệ số 1 đơn vị ĐMH = ? đơn vị tồn; 0 là chưa nhập. */
  factor: number
  receiptDate: string
  qcResult: string
  /**
   * Tình trạng hàng nhận (`STOCK_CONDITION_CODE`), thay nút *Nhận vào kho lỗi* (plan 261216 mục 7 điểm 5). Chỉ có nghĩa và chỉ
   * gửi khi kho nhận là kho vật lý.
   */
  condition: number
}

/** Lần giao được chọn ở ô *Lần giao*; `null` là lần nhận ngoài kế hoạch. */
export function findDelivery(item: ReceivingItem, deliveryKey: string): ReceivingDelivery | null {
  if (deliveryKey === NEW_DELIVERY) return null
  return item.deliveries.find((d) => String(d.id) === deliveryKey) ?? null
}

/** Còn thiếu của một lần giao theo đơn vị dòng (không âm). Máy chủ tính: lần giao gửi 3 Kiện không trừ được cho số nhận theo Cái. */
export function remainingOf(delivery: ReceivingDelivery): number {
  return Math.max(delivery.remaining_qty ?? (delivery.ship_qty || 0) - (delivery.received_qty || 0), 0)
}

/**
 * Lần giao mặc định: lần giao KẾ HOẠCH đầu tiên còn thiếu mà người này ghi được. Không còn thì lần nhận ngoài kế hoạch —
 * hàng về thêm ngoài kế hoạch là ca có thật (chủ dự án chốt mục 13.1 điểm 2).
 */
export function pickDefaultDeliveryKey(item: ReceivingItem): string {
  const planned = item.deliveries.filter(
    (d) => d.created_source === DELIVERY_SOURCE_CODE.PURCHASING && d.can_write && remainingOf(d) > 0,
  )
  return planned.length ? String(planned[0].id) : NEW_DELIVERY
}

/** Số lượng mặc định: còn thiếu của lần giao; lần nhận ngoài kế hoạch thì còn lại của dòng. */
export function defaultQtyOf(item: ReceivingItem, delivery: ReceivingDelivery | null): number {
  if (delivery) return remainingOf(delivery)
  return Math.max(item.qty_remaining || 0, 0)
}

/**
 * Kho nhận mặc định (L11, chạy lại 15/12): kho của LẦN NHẬN GẦN NHẤT của chính dòng ĐMH này (lần trước nhận vào *Kho Lab › Chờ
 * kiểm* thì lần sau cũng vậy); dòng chưa nhận lần nào thì kho hiệu lực của lần giao (kho lần giao, trống thì kho dòng), rồi kho
 * thường đầu tiên trong kho mình. Chỉ lấy kho người này chọn được. Không bao giờ mặc định vào kho LỖI: hàng lỗi là việc người
 * nhận tự quyết.
 *
 * Plan 261216: ô chọn nay là kho VẬT LÝ, còn lần nhận, lần giao vẫn ghi mã KHO CON. Mã kho con khớp một kho con của kho vật lý
 * thì chọn kho vật lý đó, tình trạng Dùng được (bao-CR-810 rút gọn kho con: Chờ kiểm đã bỏ khỏi ô tình trạng).
 *
 * Demo dev 21/12: ĐMH ghi kho không phải kho vật lý (vd *Kho nhà máy Dego Organic*) thì trước đây máy tự chọn kho đầu danh sách
 * (sai kho mà người nhận không để ý). Nay: dòng chưa nhận lần nào thì lấy kho của lần nhận gần nhất của CẢ ĐƠN (`poLastCode`,
 * lần trước người nhận đã chọn kho thật cho dòng khác); vẫn không có thì để TRỐNG, trả `unmatchedName` để hộp nhắc chọn kho nhận
 * thật. Chỉ khi ĐMH không ghi kho nào mới lùi về kho thường đầu tiên như cũ.
 */
export function defaultReceiptTarget(
  item: ReceivingItem,
  delivery: ReceivingDelivery | null,
  warehouses: ReceivingWarehouse[],
  poLastCode: string | null = null,
): { warehouseCode: string; condition: number; unmatchedName?: string } {
  const normal = STOCK_CONDITION_CODE.NORMAL
  const match = (code: string | null | undefined) => {
    const key = (code ?? '').trim()
    if (!key) return undefined
    for (const w of warehouses) {
      if (w.code === key && !w.is_defect) return { warehouseCode: w.code, condition: normal }
      const sub = (w.subs ?? []).find((s) => s.code === key)
      //  bao-CR-810 rút gọn kho con: lần nhận trước vào ngăn Chờ kiểm cũ thì lần này mặc định Dùng được (Chờ kiểm đã bỏ khỏi ô).
      if (sub && !sub.is_defect && sub.sub_kind !== SUB_WAREHOUSE_KIND_CODE.DEFECT) return { warehouseCode: w.code, condition: normal }
    }
    return undefined
  }
  const found =
    match(lastReceiptWarehouseCode(item)) ??
    match(delivery?.effective_warehouse_code) ??
    match(item.warehouse_code) ??
    match(poLastCode)
  if (found) return found
  const poCode = (delivery?.effective_warehouse_code || item.warehouse_code || '').trim()
  if (poCode) {
    const name = (delivery?.effective_warehouse_code === poCode && delivery.effective_warehouse_name) || poCode
    return { warehouseCode: '', condition: normal, unmatchedName: name }
  }
  return { warehouseCode: warehouses.find((w) => !w.is_defect)?.code ?? warehouses[0]?.code ?? '', condition: normal }
}

/**
 * Kho của lần nhận gần nhất của CẢ ĐƠN (mọi dòng, bỏ phiếu đã hủy): dòng chưa nhận lần nào mà ĐMH ghi kho không chọn được thì
 * điền kho người nhận vừa chọn cho dòng khác của cùng đơn.
 */
export function lastPoReceiptWarehouseCode(items: readonly ReceivingItem[]): string | null {
  const receipts = items
    .flatMap((item) => item.deliveries)
    .flatMap((d) => d.receipts)
    .filter((r) => r.status !== STOCK_DOC_STATUS_CODE.CANCELLED && r.warehouse_code)
  if (!receipts.length) return null
  const latest = receipts.reduce((a, b) => (b.doc_date > a.doc_date || (b.doc_date === a.doc_date && b.doc_id > a.doc_id) ? b : a))
  return latest.warehouse_code
}

/** Mã kho nhận mặc định (`defaultReceiptTarget` bỏ phần tình trạng). */
export function defaultWarehouseCode(
  item: ReceivingItem,
  delivery: ReceivingDelivery | null,
  warehouses: ReceivingWarehouse[],
): string {
  return defaultReceiptTarget(item, delivery, warehouses).warehouseCode
}

/** Loại kho con một tình trạng nhập phải vào: khớp `receipt_route_kind` của máy chủ (hàng của mình; Thu hồi như Chờ kiểm). */
export function subKindForCondition(condition: number): number {
  if (condition === STOCK_CONDITION_CODE.DEFECT) return SUB_WAREHOUSE_KIND_CODE.DEFECT
  if (condition === STOCK_CONDITION_CODE.PENDING_QC || condition === STOCK_CONDITION_CODE.RECOVERED) {
    return SUB_WAREHOUSE_KIND_CODE.PENDING_QC
  }
  return SUB_WAREHOUSE_KIND_CODE.USABLE
}

/** Kho con máy sẽ đưa lần nhận vào, đoán từ `subs` của kho vật lý đang chọn. */
export interface ReceiptTarget {
  /** Kho con chắc chắn; `null` khi kho nhận không phải kho vật lý, thiếu kho con, hoặc có nhiều kho con Dùng được. */
  sub: ReceivingWarehouse | null
  /** Nhiều kho con Dùng được: máy chọn theo phân loại của mã khi ghi (các kho con đó, để ghi tên). */
  choices: ReceivingWarehouse[]
  /** Kho vật lý thiếu kho con cần cho tình trạng đã chọn: máy chủ sẽ trả 400 với cùng ý. */
  error: string | null
  /** Kho đọc cờ sổ kho (hệ số, câu *chưa dùng sổ kho*): kho con khi biết chắc, không thì kho đang chọn. */
  ledgerWarehouse: ReceivingWarehouse | undefined
}

/**
 * Kho con của lần nhận ĐOÁN từ `subs` (plan 261216 mục 2.2, 7 điểm 4): Lỗi → kho con Lỗi đầu tiên, Chờ kiểm → kho con Chờ kiểm
 * đầu tiên (như `sub_of_kind` của máy chủ); Dùng được → kho con Dùng được duy nhất, có nhiều thì máy chọn theo phân loại của mã
 * lúc ghi. Đây là đường lùi khi chưa có kết quả `receipt-route` (mã ngoài danh mục, lỗi, thiếu quyền): xem `applyReceiptRoute`.
 * Cờ sổ kho, hệ số đọc theo kho con này, không theo kho vật lý.
 */
export function resolveReceiptTarget(warehouse: ReceivingWarehouse | undefined, condition: number): ReceiptTarget {
  if (!warehouse?.is_site) return { sub: null, choices: [], error: null, ledgerWarehouse: warehouse }
  const kind = subKindForCondition(condition)
  const choices = (warehouse.subs ?? []).filter((sub) => (sub.sub_kind ?? 0) === kind)
  if (!choices.length) {
    const label = labelOf(SUB_WAREHOUSE_KIND, String(kind))
    return {
      sub: null,
      choices: [],
      error: `${warehouse.name} chưa có ngăn ${label} nhận được hàng mua; thêm ở màn Danh mục kho hoặc chọn tình trạng hàng khác`,
      ledgerWarehouse: warehouse,
    }
  }
  if (kind !== SUB_WAREHOUSE_KIND_CODE.USABLE || choices.length === 1) {
    return { sub: choices[0], choices, error: null, ledgerWarehouse: choices[0] }
  }
  const sameFlag = choices.every((sub) => sub.uses_stock_ledger === choices[0].uses_stock_ledger)
  return { sub: null, choices, error: null, ledgerWarehouse: sameFlag ? choices[0] : warehouse }
}

/** Kho con của lần nhận sau khi đối với kết quả `receipt-route`. */
export interface RoutedReceiptTarget extends ReceiptTarget {
  /** Câu lỗi của `receipt-route` (403, kho vật lý thiếu kho con...): hiện chữ đỏ, KHÔNG chặn nút ghi. */
  notice: string | null
}

/**
 * Kho con của lần nhận ở kho vật lý (bao-CR-810): máy chủ trả kho con đúng theo phân loại của mã thì dùng nó, cờ sổ kho (hệ số,
 * câu *chưa dùng sổ kho*) theo `uses_stock_ledger` máy chủ trả. Chưa có kết quả, kết quả báo lỗi hay cả lượt hỏng (`failure`):
 * lùi về `target` đoán từ `subs`, câu lỗi đi vào `notice`. Kho cũ chưa xếp ba cấp: giữ nguyên `target`.
 */
export function applyReceiptRoute(
  target: ReceiptTarget,
  warehouse: ReceivingWarehouse | undefined,
  route: ReceiptRouteLine | null | undefined,
  failure: string | null = null,
): RoutedReceiptTarget {
  if (!warehouse?.is_site) return { ...target, notice: null }
  const routeError = failure ?? (route && (route.error || route.warehouse_id === null) ? route.error || 'Máy không xếp được ngăn' : null)
  if (routeError !== null || !route || route.warehouse_id === null) {
    //  Đường lùi đã có câu chặn cùng ý (thiếu kho con) thì không nhắc lại lần nữa.
    return { ...target, notice: routeError && routeError !== target.error ? routeError : null }
  }
  const known = warehouse.subs?.find((s) => s.id === route.warehouse_id)
  const routed: ReceivingWarehouse = {
    ...(known ?? {
      id: route.warehouse_id,
      code: route.warehouse_code,
      name: route.warehouse_name,
      is_defect: route.sub_kind === SUB_WAREHOUSE_KIND_CODE.DEFECT,
      parent_id: warehouse.id,
      parent_name: warehouse.name,
      sub_kind: route.sub_kind ?? 0,
    }),
    uses_stock_ledger: route.uses_stock_ledger,
  }
  return { sub: routed, choices: [routed], error: null, ledgerWarehouse: routed, notice: null }
}

/** Kho của lần nhận còn hiệu lực gần nhất (ngày, rồi số phiếu) trên mọi lần giao của dòng; phiếu đã hủy không tính. */
export function lastReceiptWarehouseCode(item: ReceivingItem): string | null {
  const receipts = item.deliveries
    .flatMap((d) => d.receipts)
    .filter((r) => r.status !== STOCK_DOC_STATUS_CODE.CANCELLED && r.warehouse_code)
  if (!receipts.length) return null
  const latest = receipts.reduce((a, b) => (b.doc_date > a.doc_date || (b.doc_date === a.doc_date && b.doc_id > a.doc_id) ? b : a))
  return latest.warehouse_code
}

/** Kho lỗi cùng kho tổng với kho đang chọn (nút gợi ý của mục 5.2). Không có kho tổng hay không có kho lỗi: `null`. */
export function findDefectSibling(code: string, warehouses: ReceivingWarehouse[]): ReceivingWarehouse | null {
  const current = warehouses.find((w) => w.code === code)
  //  Kho vật lý (plan 261216): hàng lỗi chọn bằng ô *Tình trạng*, không có nút kho lỗi.
  if (!current || current.is_site || current.is_defect || !current.parent_id) return null
  return warehouses.find((w) => w.is_defect && w.parent_id === current.parent_id && w.code !== code) ?? null
}

export interface UnitNeed {
  /** Đơn vị của dòng đơn (số nhận luôn theo đơn vị này). */
  poUnit: string
  stockUnit: string
  needsFactor: boolean
  /** Hệ số lần trước của mã với đúng đơn vị này (máy chủ tra); chưa có thì `null`. */
  suggestedFactor: number | null
  /** Máy tự đổi theo hệ số chung (Kg với Gram), không hỏi; chỉ để ghi câu *Sổ kho ghi…*. */
  autoFactor: number | null
}

/**
 * Có phải hỏi hệ số không (mục 8.5). Máy chủ đã so đơn vị của dòng đơn với đơn vị tồn trong `unit_plan`. Màn chỉ thêm một điều kiện máy chủ cũng áp lúc ghi: kho nhận
 * phải ĐÃ BẬT SỔ; kho chưa bật sổ cộng thẳng vào lần giao nên không cần hệ số.
 */
export function resolveUnitNeed(
  item: ReceivingItem,
  delivery: ReceivingDelivery | null,
  warehouse: ReceivingWarehouse | undefined,
): UnitNeed {
  const plan = delivery?.unit_plan ?? item.unit_plan
  const poUnit = (plan?.po_unit || delivery?.po_unit || item.unit || '').trim()
  const stockUnit = (plan?.stock_unit ?? '').trim()
  const needsFactor = Boolean(warehouse?.uses_stock_ledger) && Boolean(plan?.needs_factor)
  const autoFactor = warehouse?.uses_stock_ledger ? (plan?.auto_factor ?? null) : null
  return { poUnit, stockUnit, needsFactor, suggestedFactor: plan?.suggested_factor ?? null, autoFactor }
}

/** Kho hiệu lực của lần giao tra trong các danh sách kho đã nạp (danh sách đầu thắng). Không thấy: `undefined`. */
export function findWarehouse(
  code: string | null | undefined,
  ...lists: (ReceivingWarehouse[] | undefined)[]
): ReceivingWarehouse | undefined {
  const key = (code ?? '').trim()
  if (!key) return undefined
  for (const list of lists) {
    //  Plan 261216: `my_warehouses` trả kho vật lý kèm `subs`; lần giao ghi mã kho con nên tra cả kho con lồng bên trong.
    for (const w of list ?? []) {
      if (w.code === key) return w
      const sub = w.subs?.find((s) => s.code === key)
      if (sub) return sub
    }
  }
  return undefined
}

/**
 * Sửa tay số nhận, ngày nhận của lần giao được không (mục 7.4): chỉ khi kho hiệu lực CHƯA BẬT SỔ — kho đã bật sổ thì số nhận
 * đi theo phiếu kho, muốn sửa phải hủy lần nhận rồi ghi lại (máy chủ trả 400). Lần giao không có kho nào thì máy chủ cũng cho
 * sửa. Có mã kho mà màn không tra ra kho: không mở ô, để khỏi gửi một yêu cầu chắc chắn bị chặn.
 */
export function canEditReceivedQty(delivery: ReceivingDelivery, warehouse: ReceivingWarehouse | undefined): boolean {
  if (!delivery.can_write) return false
  if (!(delivery.effective_warehouse_code ?? '').trim()) return true
  return warehouse !== undefined && !warehouse.uses_stock_ledger
}

/** Hôm nay theo giờ máy, dạng `yyyy-mm-dd` (giờ test cố định Asia/Ho_Chi_Minh). */
export function todayIso(now: Date = new Date()): string {
  const offsetMs = now.getTimezoneOffset() * 60_000
  return new Date(now.getTime() - offsetMs).toISOString().slice(0, 10)
}

/** Lỗi chặn trước khi gửi — cùng luật với `_check_receipt_input` của máy chủ, để người dùng thấy ngay trong hộp. */
export function validateReceipt(
  values: ReceiptFormValues,
  unit: UnitNeed,
  warehouses: ReceivingWarehouse[],
  today: string,
  /** Kho vật lý thiếu kho con cho tình trạng đã chọn (`resolveReceiptTarget`). */
  targetError: string | null = null,
  /** Đang nhập theo quy cách: số lượng, quy cách do `packErrors` kiểm, ở đây bỏ qua. */
  packMode = false,
): string[] {
  const errors: string[] = []
  if (!warehouses.some((w) => w.code === values.warehouseCode)) errors.push('Chọn kho nhận trong các kho bạn được giao')
  else if (targetError) errors.push(targetError)
  if (!packMode && !(values.qty > 0)) errors.push('Số lượng nhận phải lớn hơn 0')
  if (!values.receiptDate) errors.push('Chọn ngày nhận')
  else if (values.receiptDate > today) errors.push('Ngày nhận không được ở tương lai')
  if (!packMode && unit.needsFactor && !(values.factor > 0)) {
    errors.push(`Nhập hệ số: 1 ${unit.poUnit || 'đơn vị ĐMH'} bằng bao nhiêu ${unit.stockUnit}`)
  }
  const qcError = qcResultError(values.qcResult)
  if (qcError) errors.push(qcError)
  return errors
}

/** Số ký tự của kết quả kiểm theo cách máy chủ đếm (Python đếm theo điểm mã, không theo đơn vị UTF-16 như `length`). */
export function qcResultLength(text: string): number {
  return [...text.trim().normalize('NFC')].length
}

/**
 * L10 (chạy lại 15/12): ô *Hoặc ghi ngắn* trước cắt im lặng ở trần (thủ kho gõ câu dài, ô giữ nửa câu). Nay không cắt: quá trần
 * thì báo tại ô và chặn gửi, để người gõ tự rút gọn.
 */
export function qcResultError(text: string): string | null {
  const length = qcResultLength(text)
  return length > QC_RESULT_MAX ? `Kiểm lúc giao tối đa ${QC_RESULT_MAX} ký tự (đang ${length}); ghi ngắn lại` : null
}

/** Cảnh báo không chặn (mục 5.2): tổng nhận vượt SL đặt, dòng chưa đặt hàng. */
export function receiptWarnings(item: ReceivingItem, qty: number): string[] {
  const warnings: string[] = []
  if (item.is_not_ordered) warnings.push('Dòng của đơn chưa tới bước Đã đặt hàng; vẫn ghi được.')
  const total = (item.qty_received || 0) + (qty > 0 ? qty : 0)
  if (item.qty_order > 0 && total > item.qty_order) {
    warnings.push(`Tổng nhận ${total.toLocaleString('vi-VN')} vượt SL đặt ${item.qty_order.toLocaleString('vi-VN')}; vẫn ghi được.`)
  }
  return warnings
}

/**
 * Dữ liệu gửi máy chủ. Hệ số chỉ gửi khi phải hỏi; kết quả kiểm trống thì không gửi để giữ kết quả đang lưu. Tình trạng chỉ gửi
 * khi kho nhận là kho vật lý (`site`): với mã kho cũ, máy chủ coi tình trạng khác Dùng được là xếp lại trong kho vật lý cha.
 */
export function buildReceiptPayload(
  item: ReceivingItem,
  values: ReceiptFormValues,
  unit: UnitNeed,
  site = false,
): ReceiptInput {
  const qc = values.qcResult.trim().normalize('NFC')
  return {
    delivery_id: values.deliveryKey === NEW_DELIVERY ? null : Number(values.deliveryKey),
    po_item_id: item.id,
    warehouse_code: values.warehouseCode,
    ...(site ? { condition: values.condition } : {}),
    qty: values.qty,
    receipt_date: values.receiptDate,
    ...(qc ? { qc_result: qc } : {}),
    ...(unit.needsFactor ? { entry_factor: values.factor } : {}),
  }
}

/**
 * Nhãn tiến độ của dòng ở màn Nhận hàng (demo dev 21/12, N4): đã nhận đủ số đặt thì ghi *Đã nhận đủ*, không giữ nhãn tiến độ
 * của Thu mua (*Đã đặt hàng*) vì Thu mua chưa kịp chuyển bước; còn lại giữ nhãn máy chủ trả.
 */
export function receivingProgressLabel(item: Pick<ReceivingItem, 'qty_order' | 'qty_received' | 'progress_label'>): string {
  if (item.qty_order > 0 && item.qty_received >= item.qty_order) return 'Đã nhận đủ'
  return item.progress_label ?? ''
}
