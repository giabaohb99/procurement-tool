import { OUTSOURCE_ORDER_KIND_CODE, PRIORITY_CODE } from '@/shared/constants/statuses'
import { formatQuantity } from '@/shared/utils/format-money'
import type { OutsourceOrder } from '../types/outsource-order'
import type { ProductionOrder, ProductionOrderLine } from '../types/production-order'

export type OutsourceOrderFormSource =
  /** Lập từ một dòng đơn sản xuất đã xác nhận. */
  | { mode: 'line'; order: ProductionOrder; line: ProductionOrderLine }
  /** Lập lệnh Khác (mẫu, R&D, sản xuất bù) — tự chọn thành phẩm + công ty, bắt buộc ghi lý do. */
  | { mode: 'other' }
  /** Sửa lệnh chưa gửi NCC. */
  | { mode: 'edit'; current: OutsourceOrder }

export type OutsourceFormState = {
  productCode: string
  productName: string
  companyId: string
  supplierId: string
  warehouse: string
  qty: number
  sample: number
  dueDate: string
  formula: string
  color: string
  kind: string
  priority: string
  note: string
}

/**
 * Giá trị điền sẵn của biểu mẫu lệnh gia công. Lập từ dòng đơn: SL = phần còn chưa lập lệnh, NCC = NCC QLSX đã chọn khi xác
 * nhận, hạn = hạn sẵn kho của đơn; mẫu Lab của dòng chỉ đi vào lệnh ĐẦU TIÊN (dòng đã có lệnh thì mẫu đã nằm trong lệnh trước).
 */
export function initialOutsourceFormState(source: OutsourceOrderFormSource): OutsourceFormState {
  if (source.mode === 'edit') {
    const c = source.current
    return {
      productCode: c.product_code,
      productName: c.product_name,
      companyId: c.company_id ? String(c.company_id) : '',
      supplierId: c.supplier_id ? String(c.supplier_id) : '',
      warehouse: c.supplier_warehouse_code,
      qty: c.qty,
      sample: c.qty_sample,
      dueDate: c.due_date ?? '',
      formula: c.formula,
      color: c.color,
      kind: String(c.kind),
      priority: String(c.priority),
      note: c.note,
    }
  }
  const base: OutsourceFormState = {
    productCode: '',
    productName: '',
    companyId: '',
    supplierId: '',
    warehouse: '',
    qty: 0,
    sample: 0,
    dueDate: '',
    formula: '',
    color: '',
    kind: String(OUTSOURCE_ORDER_KIND_CODE.NORMAL),
    priority: String(PRIORITY_CODE.MEDIUM),
    note: '',
  }
  if (source.mode === 'other') return base
  const { order, line } = source
  const remaining = Math.max(line.remaining_to_plan || 0, 0)
  return {
    ...base,
    productCode: line.product_code,
    productName: line.product_name,
    companyId: order.company_id ? String(order.company_id) : '',
    supplierId: order.supplier_id ? String(order.supplier_id) : '',
    qty: remaining,
    sample: line.qty_planned > 0 ? 0 : Math.min(line.qty_sample || 0, remaining),
    dueDate: order.production_due ?? '',
  }
}

/** Câu chặn trước khi gửi (máy chủ kiểm lại y vậy); rỗng = gửi được. */
export function validateOutsourceForm(source: OutsourceOrderFormSource, s: OutsourceFormState): string {
  if (source.mode === 'other') {
    if (!s.productCode) return 'Chọn thành phẩm'
    if (!s.companyId) return 'Chọn công ty sở hữu'
    if (!s.note.trim()) return 'Lệnh Khác (mẫu, R&D, sản xuất bù) phải ghi lý do ở Ghi chú'
  }
  if (source.mode !== 'edit' && !s.supplierId) return 'Chọn NCC gia công'
  if (!(s.qty > 0)) return 'Nhập SL lệnh lớn hơn 0'
  if (source.mode === 'line' && s.qty > source.line.remaining_to_plan) {
    return `Dòng chỉ còn ${formatQuantity(Math.max(source.line.remaining_to_plan, 0))} ${source.line.unit} chưa lập lệnh`.trim()
  }
  if (s.sample > s.qty) return 'SL mẫu không được lớn hơn SL lệnh'
  return ''
}
