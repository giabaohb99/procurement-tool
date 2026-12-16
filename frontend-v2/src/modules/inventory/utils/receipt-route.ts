import {
  STOCK_CONDITION,
  STOCK_CONDITION_CODE,
  SUB_WAREHOUSE_KIND_CODE,
  WAREHOUSE_LEVEL_CODE,
  WAREHOUSE_TYPE_CODE,
  type StatusOption,
} from '@/shared/constants/statuses'
import type { ReceiptRouteLine, ReceiptRouteLineInput, StockDocLineDraft } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'

/**
 * Nhập kho tự xếp vào kho con (bao-CR-810, plan `doc/erp/kho/plans/261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md` mục 2):
 * người nhập chỉ chọn KHO VẬT LÝ và ghi tình trạng từng dòng; máy chủ (`route_receipt_line`) xếp dòng vào kho con. Giao diện
 * không tự đoán kho con của phiếu nhập: cột *Vào kho con* đọc thẳng `POST /api/stock/receipt-route`.
 */

/**
 * Tình trạng chọn được khi nhập (bản phác 16/12): Dùng được (mặc định), Chờ kiểm, Lỗi. Không có Thu hồi (máy chủ xếp như Chờ
 * kiểm) và không có Hủy: vào kho Hủy phải đi bằng phiếu hủy (*Chuyển chờ hủy*, luật 39).
 */
const RECEIPT_CONDITION_ORDER: readonly number[] = [
  STOCK_CONDITION_CODE.NORMAL,
  STOCK_CONDITION_CODE.PENDING_QC,
  STOCK_CONDITION_CODE.DEFECT,
]

/** Mục của ô *Tình trạng* khi nhập, nhãn lấy từ bộ mã sinh sẵn `STOCK_CONDITION`, theo thứ tự của bản phác. */
export const RECEIPT_CONDITION_OPTIONS: readonly StatusOption[] = RECEIPT_CONDITION_ORDER.map((code) =>
  STOCK_CONDITION.find((option) => option.value === String(code)),
).filter((option): option is StatusOption => option !== undefined)

/**
 * Mục của ô tình trạng một dòng nhập: ba mục của bản phác, cộng giá trị đang lưu nếu nằm ngoài (dòng cũ ghi Thu hồi) để ô
 * không hiện trống.
 */
export function receiptConditionOptions(current: number): readonly StatusOption[] {
  if (RECEIPT_CONDITION_OPTIONS.some((option) => option.value === String(current))) return RECEIPT_CONDITION_OPTIONS
  const extra = STOCK_CONDITION.find((option) => option.value === String(current))
  return extra ? [...RECEIPT_CONDITION_OPTIONS, extra] : RECEIPT_CONDITION_OPTIONS
}

type SiteCandidate = Pick<Warehouse, 'id' | 'level' | 'warehouse_type'>

/** Kho vật lý nhận được phiếu nhập tự xếp: cấp 1, không phải Đang vận chuyển (khớp `is_physical_site` của máy chủ). */
export function isReceiptSite(warehouse: SiteCandidate | null | undefined): boolean {
  return (
    !!warehouse &&
    warehouse.level === WAREHOUSE_LEVEL_CODE.SITE &&
    warehouse.warehouse_type !== WAREHOUSE_TYPE_CODE.TRANSIT
  )
}

type ReceiptWarehouseCandidate = Pick<
  Warehouse,
  'id' | 'level' | 'warehouse_type' | 'parent_id' | 'sub_kind' | 'is_group' | 'is_active' | 'uses_stock_ledger'
>

/**
 * Ô *Kho* của phiếu nhập (plan 261216 mục 2.1, mục 7 điểm 4): kho vật lý đang dùng có ít nhất một kho con bật sổ nhận được
 * hàng (không phải Hủy), cộng kho cũ chưa xếp ba cấp (bật sổ, không phải kho tổng, không có kho vật lý cha) như trước. KHÔNG có
 * kho con: kho vật lý mang cờ cũ `is_group` / `uses_stock_ledger = 0` nên lọc theo hai cờ đó như ô kho cũ là mất hết.
 */
export function pickReceiptWarehouses<T extends ReceiptWarehouseCandidate>(warehouses: readonly T[]): T[] {
  const byId = new Map<number, T>(warehouses.map((w) => [w.id, w]))
  const siteOf = (w: T) => (w.parent_id ? byId.get(w.parent_id) : undefined)
  const receivingSubOf = new Set<number>()
  for (const w of warehouses) {
    const parent = siteOf(w)
    if (
      w.level === WAREHOUSE_LEVEL_CODE.SUB &&
      parent &&
      isReceiptSite(parent) &&
      w.is_active &&
      w.uses_stock_ledger &&
      !w.is_group &&
      w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.SCRAP
    ) {
      receivingSubOf.add(parent.id)
    }
  }
  return warehouses.filter((w) => {
    if (isReceiptSite(w)) return w.is_active && receivingSubOf.has(w.id)
    if (w.level === WAREHOUSE_LEVEL_CODE.SITE || w.level === WAREHOUSE_LEVEL_CODE.TOTAL) return false
    const parent = siteOf(w)
    //  Kho con của một kho vật lý: người dùng chọn kho vật lý, máy xếp kho con.
    if (parent && parent.level === WAREHOUSE_LEVEL_CODE.SITE) return false
    return Boolean(w.uses_stock_ledger) && !w.is_group && w.is_active
  })
}

/**
 * Bộ dòng gửi `receipt-route`: chỉ dòng đã chọn mã, theo thứ tự trên phiếu. `keys` giữ khóa dòng cùng vị trí để đọc kết quả
 * (máy chủ trả theo thứ tự gửi lên, `index` từ 0).
 */
export function buildReceiptRouteRequest(lines: readonly StockDocLineDraft[]): {
  keys: string[]
  lines: ReceiptRouteLineInput[]
} {
  const picked = lines.filter((line): line is StockDocLineDraft & { product_id: number } => line.product_id !== null && line.product_id > 0)
  return {
    keys: picked.map((line) => line.key),
    lines: picked.map((line) => ({
      product_id: line.product_id,
      condition: line.condition || STOCK_CONDITION_CODE.NORMAL,
      owner_type: line.owner_type || 1,
    })),
  }
}

/**
 * Cả lượt `receipt-route` hỏng (403 kho ngoài phạm vi, mất mạng...): mọi dòng đã chọn mã mang chung câu lỗi đó, để cột
 * *Vào kho con* báo đỏ tại dòng thay vì treo *Đang xếp* mãi. Câu rỗng thì dùng câu chung.
 */
export function failReceiptRoutes(keys: readonly string[], message: string): Map<string, ReceiptRouteLine> {
  const error = message.trim() || 'Máy chưa xếp được kho con, thử lại sau'
  const map = new Map<string, ReceiptRouteLine>()
  keys.forEach((key, index) => {
    map.set(key, {
      index,
      product_id: 0,
      warehouse_id: null,
      warehouse_code: '',
      warehouse_name: '',
      sub_kind: null,
      uses_stock_ledger: false,
      error,
    })
  })
  return map
}

/** Kết quả `receipt-route` theo khóa dòng. Dòng máy chủ không trả (danh sách ngắn hơn) thì vắng. */
export function mapReceiptRoutes(keys: readonly string[], result: readonly ReceiptRouteLine[] | undefined): Map<string, ReceiptRouteLine> {
  const map = new Map<string, ReceiptRouteLine>()
  for (const row of result ?? []) {
    const key = keys[row.index]
    if (key !== undefined) map.set(key, row)
  }
  return map
}

/** Một nhóm của dòng gom *Máy sẽ xếp*: một kho con và số dòng vào đó. */
export interface ReceiptRouteGroup {
  warehouseId: number
  name: string
  subKind: number | null
  count: number
}

/**
 * Dòng gom trên bảng dòng (bản phác 16/12: *Nguyên liệu · 2 dòng, Bao bì · 2 dòng, Lỗi · 1 dòng*): theo thứ tự kho con xuất
 * hiện lần đầu trên phiếu. `errors` đếm dòng máy không xếp được (thiếu kho con), `pending` dòng đã chọn mã mà chưa có kết quả.
 */
export function summarizeReceiptRoutes(
  lines: readonly StockDocLineDraft[],
  routes: ReadonlyMap<string, ReceiptRouteLine>,
): { groups: ReceiptRouteGroup[]; errors: number; pending: number } {
  const groups = new Map<number, ReceiptRouteGroup>()
  let errors = 0
  let pending = 0
  for (const line of lines) {
    if (!line.product_id) continue
    const route = routes.get(line.key)
    if (!route) {
      pending += 1
      continue
    }
    if (route.error || route.warehouse_id === null) {
      errors += 1
      continue
    }
    const group = groups.get(route.warehouse_id)
    if (group) group.count += 1
    else groups.set(route.warehouse_id, { warehouseId: route.warehouse_id, name: route.warehouse_name, subKind: route.sub_kind, count: 1 })
  }
  return { groups: [...groups.values()], errors, pending }
}
