import type { OrderDetailLine, ProductionOrderDetail } from '../types/production-order'
import type { OrderLineDraft } from '../utils/order-line-draft'
import { SPECIAL_FIELDS, type SpecialKey } from './special-items'
import type { Additions } from './store'

/**
 * Sản phẩm lên đơn trực tiếp không có yêu cầu để lấy ngày cần, thương hiệu, NVL khách mang qua, vật tư khác nên người lập đơn ghi ngay
 * trên đơn (chủ dự án 31/12). Máy chủ chưa có chỗ lưu nên tạm giữ ở trình duyệt, ghép vào đơn lúc đọc.
 */
export type DirectLine = { need: string } & Record<SpecialKey, string>
type DirectStore = Pick<Additions, 'direct' | 'orderBrand'>

export function mergeDirectLine<T extends OrderDetailLine>(line: T, store: DirectStore, brand = ''): T {
  if (line.request_line_id != null) return line
  const own = store.direct[line.id]
  return own || brand ? { ...line, brand_name: brand || line.brand_name, need_date: own?.need || line.need_date, customer_material_note: own?.customer_material_note ?? '', other_material_note: own?.other_material_note ?? '' } : line
}
export const mergeDirect = (order: ProductionOrderDetail, store: DirectStore): ProductionOrderDetail => ({ ...order, lines: order.lines.map((line) => mergeDirectLine(line, store, store.orderBrand[order.id])) })

/** Ghi lại phần riêng của các dòng lên trực tiếp sau khi đơn lưu xong; `saved` cùng thứ tự với `lines`. */
export function saveDirect(draft: Additions, orderId: number, brand: string, lines: OrderLineDraft[], saved: { id: number; product_id: number }[]) {
  if (brand) draft.orderBrand[orderId] = brand
  else delete draft.orderBrand[orderId]
  lines.forEach((line, index) => {
    const target = saved[index]
    if (line.request_line_id != null || !target || target.product_id !== line.product_id) return
    draft.direct[target.id] = { need: line.need_date ?? '', ...(Object.fromEntries(SPECIAL_FIELDS.map(({ key }) => [key, line[key]])) as Record<SpecialKey, string>) }
  })
}
