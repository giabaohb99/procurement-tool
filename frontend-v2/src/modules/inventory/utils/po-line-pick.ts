import { STOCK_DOC_TYPE_CODE, STOCK_SOURCE_TYPE_CODE } from '@/shared/constants/statuses'
import type { UnitOption } from '../api/stock-catalog-api'
import type { PoLine, PoLineDelivery } from '../types/po-line'
import type { StockDocHeaderDraft, StockDocLineDraft } from '../types/stock-doc'
import { emptyLine, isPoLinkedLine } from './stock-doc-form'

/**
 * Luật thuần của ô chọn *Theo ĐMH* trên phiếu kho (tài liệu Kho 03 mục 5.4, 8.5). Khớp `stock/rules.py::_check_po_linked`:
 * một phiếu chỉ theo MỘT đơn (`source_id`), dòng phải là lần giao của đơn đó; đơn vị ĐMH khác đơn vị tồn thì dòng nhập theo
 * đơn vị giao dịch (= đơn vị ĐMH) kèm hệ số, để máy chủ đổi được về đơn vị ĐMH khi cộng số nhận và điền giá.
 */

/** Hai loại nhập xuất có liên kết ĐMH: *Nhập mua* và *Xuất trả nhà cung cấp* (`default_po_sync_mode` ở `doc_service.py`). */
export const PO_LINKED_REASON_CODES: readonly string[] = ['NHAP_MUA', 'XUAT_TRA']

/** Giá trị chọn *Lần nhận mới* (máy tạo lần giao ngoài kế hoạch). */
export const NEW_PO_DELIVERY = 'new'

/** Loại nhập xuất này có ô chọn *Theo ĐMH* không. */
export function allowsPoPick(reasonCode: string): boolean {
  return PO_LINKED_REASON_CODES.includes(reasonCode)
}

/** Phiếu trả nhà cung cấp (phiếu xuất): chọn lần giao đã nhận, không có *Lần nhận mới*. */
export function isSupplierReturn(docType: number): boolean {
  return docType === STOCK_DOC_TYPE_CODE.ISSUE
}

/**
 * Đơn mà phiếu đang theo: phiếu đã có dòng trỏ lần giao thì chỉ được chọn tiếp dòng của đúng đơn đó (máy chủ chặn lúc xác
 * nhận). Chưa có dòng nào trỏ lần giao thì `0` — chọn đơn nào cũng được, đơn mới thay đơn cũ.
 */
export function lockedPoId(header: Pick<StockDocHeaderDraft, 'source_type' | 'source_id'>, lines: StockDocLineDraft[]): number {
  if (header.source_type !== STOCK_SOURCE_TYPE_CODE.PURCHASE_ORDER || !header.source_id) return 0
  return lines.some(isPoLinkedLine) ? header.source_id : 0
}

/** Lần giao chọn được: phiếu trả chỉ lần giao đã nhận; phiếu nhập mọi lần giao. */
export function pickableDeliveries(line: PoLine, docType: number): PoLineDelivery[] {
  return isSupplierReturn(docType) ? line.deliveries.filter((d) => (d.received_qty || 0) > 0) : line.deliveries
}

/** Số mặc định theo đơn vị ĐMH: phiếu nhập là phần còn thiếu, phiếu trả là số đã nhận. Lần nhận mới: 0 (người lập gõ). */
export function defaultPickQty(delivery: PoLineDelivery | null, docType: number): number {
  if (!delivery) return 0
  if (isSupplierReturn(docType)) return Math.max(delivery.received_qty || 0, 0)
  return remainingPickQty(delivery)
}

/** Còn chờ nhận của lần giao theo đơn vị dòng, do máy chủ tính (SL gửi theo Kiện không trừ được cho số nhận theo Cái). */
export function remainingPickQty(delivery: PoLineDelivery): number {
  return Math.max(delivery.remaining_qty ?? (delivery.ship_qty || 0) - (delivery.received_qty || 0), 0)
}

function sameUnit(a: string | null | undefined, b: string | null | undefined): boolean {
  return (a ?? '').trim().toLowerCase() === (b ?? '').trim().toLowerCase()
}

export interface PickUnitPlan {
  poUnit: string
  stockUnit: string
  /** Đơn vị ĐMH khác đơn vị tồn mà máy không tự đổi được: phải hỏi hệ số. */
  needsFactor: boolean
  /** Hệ số chung máy tự đổi (Kg với Gram), không hỏi; không áp dụng thì `null`. */
  autoFactor: number | null
  /** Đơn vị giao dịch trong danh mục ứng với đơn vị ĐMH; không tra được thì `null` (chặn thêm dòng). */
  entryUnit: UnitOption | null
}

/**
 * Đơn vị ĐMH so với đơn vị tồn của mã (đơn vị tồn = cột chữ `unit` của mã, như `resolve_stock_unit`). Mã chưa có đơn vị tồn
 * thì không hỏi — máy chủ lấy đơn vị ĐMH. `autoFactor`: hệ số chung máy chủ trả trong `unit_plan`.
 */
export function resolvePickUnit(
  poUnit: string,
  stockUnit: string,
  units: readonly UnitOption[],
  autoFactor?: number | null,
): PickUnitPlan {
  const po = poUnit.trim()
  const stock = stockUnit.trim()
  const differs = stock !== '' && po !== '' && !sameUnit(po, stock)
  const auto = differs && autoFactor && autoFactor > 0 ? autoFactor : null
  return {
    poUnit: po,
    stockUnit: stock,
    needsFactor: differs && auto === null,
    autoFactor: auto,
    entryUnit: differs ? (units.find((u) => sameUnit(u.name, po)) ?? null) : null,
  }
}

export interface PickValues {
  qty: number
  factor: number
}

/** Lỗi chặn trước khi thêm dòng. */
export function validatePick(line: PoLine, plan: PickUnitPlan, values: PickValues, warehouseId: number | null, isNew: boolean): string[] {
  const errors: string[] = []
  if (!line.product_id) errors.push(`Mã ${line.product_code} không còn trong danh mục mã hàng; không thêm được vào phiếu`)
  if (!(values.qty > 0)) errors.push('Số lượng phải lớn hơn 0')
  if (isNew && !warehouseId) errors.push('Chọn kho của phiếu trước khi thêm lần nhận mới')
  if (plan.needsFactor && !plan.entryUnit) {
    errors.push(`Đơn vị ĐMH ${plan.poUnit} chưa có trong danh mục đơn vị; thêm đơn vị đó trước rồi chọn lại`)
  }
  if (plan.needsFactor && !(values.factor > 0)) {
    errors.push(`Nhập hệ số: 1 ${plan.poUnit} bằng bao nhiêu ${plan.stockUnit}`)
  }
  return errors
}

/**
 * Dòng phiếu trỏ lần giao. Không mang giá (máy điền giá ĐMH lúc xác nhận). Đơn vị khác nhau thì nhập theo đơn vị giao dịch:
 * `entry_qty` theo đơn vị ĐMH, `qty` = `entry_qty × hệ số` (máy chủ tính lại y vậy).
 */
export function buildPickedLine(
  line: PoLine,
  delivery: PoLineDelivery,
  plan: PickUnitPlan,
  values: PickValues,
  brandId: number | null = null,
): StockDocLineDraft {
  const base: Partial<StockDocLineDraft> = {
    product_id: line.product_id,
    product_code: line.product_code,
    product_name: line.product_name,
    unit_name: plan.stockUnit || plan.poUnit,
    brand_id: brandId,
    preserved: { source_line_id: delivery.id },
  }
  const factor = plan.autoFactor ?? values.factor
  const stockQty = Math.round(values.qty * factor * 1000) / 1000
  if ((plan.needsFactor || plan.autoFactor) && plan.entryUnit) {
    return emptyLine({
      ...base,
      qty: stockQty,
      entry_unit_id: plan.entryUnit.id,
      entry_unit_name: plan.entryUnit.name,
      entry_qty: values.qty,
      entry_factor: factor,
    })
  }
  return emptyLine({ ...base, qty: plan.autoFactor ? stockQty : values.qty })
}

/**
 * Đầu phiếu theo đơn: chứng từ gốc là ĐMH; đổi sang đơn khác thì số chứng từ gốc đổi theo, cùng đơn thì giữ chữ người lập.
 * Phiếu có ô nhà cung cấp (`withPartner`) thì điền NCC của đơn khi đổi đơn hoặc ô đang trống; cùng đơn mà người lập đã chọn
 * NCC khác thì giữ.
 */
export function buildPoHeaderPatch(
  header: StockDocHeaderDraft,
  line: PoLine,
  withPartner = false,
): Partial<StockDocHeaderDraft> {
  const sameOrder = header.source_type === STOCK_SOURCE_TYPE_CODE.PURCHASE_ORDER && header.source_id === line.po_id
  const patch: Partial<StockDocHeaderDraft> = {
    source_type: STOCK_SOURCE_TYPE_CODE.PURCHASE_ORDER,
    source_id: line.po_id,
    source_code: sameOrder && header.source_code ? header.source_code : line.po_code.slice(0, 50),
  }
  if (withPartner && line.supplier_id && (!sameOrder || !header.partner_id)) {
    patch.partner_id = line.supplier_id
  }
  return patch
}

/** Hệ số gợi ý của máy chủ (lần quy đổi trước của cùng mã, cùng đơn vị); không có thì 0 (người lập gõ). */
export function suggestedFactor(plan: PoLineDelivery['unit_plan']): number {
  const value = plan?.needs_factor ? plan.suggested_factor : null
  return value && value > 0 ? value : 0
}
