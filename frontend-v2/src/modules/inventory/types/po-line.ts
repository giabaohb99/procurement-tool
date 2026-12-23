import type { ReceivingUnitPlan } from './receiving'

/**
 * Ô chọn *Theo ĐMH* trên màn phiếu kho (bao-CR-810, tài liệu Kho 03 mục 5.4). Tên trường khớp
 * `backend/app/modules/stock/po_lines_controller.py`. Máy chủ không trả giá: các kiểu ở đây cố ý không khai ô tiền nào.
 */

/** Một lần giao của dòng ĐMH. `po_unit` LUÔN là đơn vị của dòng; `ship_unit` (Kiện, Chuyến…) chỉ để đối chiếu với SL gửi. */
export interface PoLineDelivery {
  id: number
  delivery_no: number
  warehouse_code?: string | null
  effective_warehouse_code: string
  po_unit: string
  /** Đơn vị dòng đơn so với đơn vị tồn, kèm hệ số gợi ý — cùng cách tính với màn thủ kho. */
  unit_plan?: ReceivingUnitPlan
  ship_qty: number
  ship_unit?: string
  /** Số còn chờ nhận theo đơn vị dòng; máy chủ cũ chưa trả thì tính SL gửi trừ SL nhận. */
  remaining_qty?: number
  received_qty: number
  promised_date?: string | null
  received_date?: string | null
  /** `DELIVERY_SOURCE`: 1 kế hoạch, 2 ngoài kế hoạch. */
  created_source: number
  created_source_label: string
}

/** Một dòng ĐMH cùng công ty với phiếu, kèm các lần giao. */
export interface PoLine {
  po_id: number
  po_code: string
  misa_code?: string | null
  po_status?: string
  /** Id nhà cung cấp của đơn theo `supplier_code`; trống khi mã không còn trong danh mục. */
  supplier_id?: number | null
  supplier_code?: string | null
  supplier_name?: string | null
  order_date?: string | null
  po_item_id: number
  /** Id mã hàng theo `product_code`; trống khi mã không còn trong danh mục (không thêm được vào phiếu). */
  product_id: number | null
  product_code: string
  product_name: string
  unit: string
  /** `unit_plan` theo đơn vị dòng — dùng cho *Lần nhận mới*. */
  unit_plan?: ReceivingUnitPlan
  warehouse_code?: string | null
  qty_order: number
  progress_status?: string
  deliveries: PoLineDelivery[]
}

export interface PoLinePage {
  total: number
  items: PoLine[]
}
