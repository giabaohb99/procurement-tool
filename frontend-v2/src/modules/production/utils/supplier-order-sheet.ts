import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { OutsourceOrder } from '../types/outsource-order'

/**
 * Nội dung tờ *Đơn đặt hàng sản xuất* gửi NCC — CHỈ những trường NCC cần để làm hàng. Gom về một hàm thuần để bài kiểm chốt
 * được luật "không in cột nội bộ": tờ in chỉ đọc từ đối tượng này, không đọc thẳng lệnh, nên giá, ghi chú nội bộ, diễn giải
 * tiến độ, lý do hủy, mã đơn sản xuất / khách hàng không có đường nào lọt ra giấy.
 */
export type SupplierOrderSheet = {
  code: string
  companyName: string
  supplierName: string
  orderDate: string
  productCode: string
  productName: string
  legalName: string
  formula: string
  color: string
  unit: string
  cartonSpec: string
  cartons: string
  totalQty: string
  dueDate: string
  materials: { code: string; name: string; role: string; unit: string; qty: string; source: string }[]
}

export function buildSupplierOrderSheet(order: OutsourceOrder, legalName: string): SupplierOrderSheet {
  const unit = order.unit || ''
  return {
    code: order.code,
    companyName: order.company_name || '',
    supplierName: order.supplier_name || '',
    //  Ngày đơn = ngày gửi NCC; chưa gửi (in thử trước khi gửi) thì ngày lập lệnh.
    orderDate: formatDate(order.sent_at || order.created_at || null),
    productCode: order.product_code,
    productName: order.product_name,
    legalName: legalName || '',
    formula: order.formula || '',
    color: order.color || '',
    unit,
    cartonSpec: order.carton_qty > 0 ? `${formatQuantity(order.carton_qty)} ${unit}/thùng`.replace(' /', '/') : '',
    cartons: order.qty_carton != null ? formatQuantity(order.qty_carton) : '',
    totalQty: `${formatQuantity(order.qty)} ${unit}${order.qty_sample > 0 ? ` (gồm ${formatQuantity(order.qty_sample)} mẫu)` : ''}`.trim(),
    dueDate: formatDate(order.due_date),
    materials: (order.materials ?? []).map((m) => ({
      code: m.material_code,
      name: m.material_name,
      role: m.role,
      unit: m.unit,
      qty: formatQuantity(m.qty_required),
      source: m.supply_source_label,
    })),
  }
}
