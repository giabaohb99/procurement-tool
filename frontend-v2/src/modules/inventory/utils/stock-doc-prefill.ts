import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_CONDITION_CODE, STOCK_DOC_TYPE_CODE, STOCK_OWNER_CODE } from '@/shared/constants/statuses'
import type { StockBalance, StockDocLineDraft } from '../types/stock-doc'

/**
 * Phiếu chuyển mới điền sẵn từ một dòng tồn: kho, công ty, mã, thương hiệu, tình trạng, lô, chủ hàng; thêm kho nhận và số
 * lượng khi có. Hộp *Chuyển giữa kho con* (tệp 05 D15) gọi hàm này khi kho con đến là Lỗi / Hủy. Thiếu lô hay chủ hàng thì
 * phiếu trừ vào một dòng tồn KHÁC dòng người dùng vừa chọn.
 *
 * Gửi qua tham số đường dẫn chứ không qua bộ nhớ của trang: mở tab mới, tải lại, gửi link cho người khác vẫn còn. Mã, tên,
 * đơn vị đi kèm chỉ để HIỆN ngay trên dòng; thứ gửi lên máy chủ là `product_id`.
 */
export function buildTransferPrefillUrl(
  balance: StockBalance,
  { toWarehouseId, qty, reasonCode }: { toWarehouseId?: number; qty?: number; reasonCode?: string } = {},
): string {
  const params = new URLSearchParams({
    type: String(STOCK_DOC_TYPE_CODE.TRANSFER),
    company_id: String(balance.company_id),
    warehouse_id: String(balance.warehouse_id),
    product_id: String(balance.product_id),
    product_code: balance.product_code,
    product_name: balance.product_name ?? '',
    unit_name: balance.unit_name ?? '',
    condition: String(balance.condition),
  })
  if (balance.brand_id) params.set('brand_id', String(balance.brand_id))
  if (balance.lot_id) {
    params.set('lot_id', String(balance.lot_id))
    params.set('lot_no', balance.lot_no ?? '')
  }
  if (balance.owner_type && balance.owner_type !== STOCK_OWNER_CODE.OWN) params.set('owner_type', String(balance.owner_type))
  if (balance.owner_id) params.set('owner_id', String(balance.owner_id))
  if (toWarehouseId) params.set('to_warehouse_id', String(toWarehouseId))
  if (qty && qty > 0) params.set('qty', String(qty))
  if (reasonCode) params.set('reason_code', reasonCode)
  return `${appRoutes.inventory.stockDocNew()}?${params.toString()}`
}

/**
 * Đường lập phiếu mới loại `docType`, điền sẵn kho và công ty (nút *Lập phiếu* ở tab Phiếu kho của màn chi tiết kho). Kho
 * chưa khai công ty thì chỉ điền kho; `toWarehouseId` điền sẵn kho nhận của phiếu chuyển. Cùng tham số với
 * `buildTransferPrefillUrl` nên `readDocPrefill` đọc được.
 */
export function buildDocForWarehouseUrl(
  docType: number,
  warehouse: { id: number; company_id?: number | null },
  toWarehouseId?: number,
  reasonCode?: string,
): string {
  const params = new URLSearchParams({ type: String(docType), warehouse_id: String(warehouse.id) })
  if (warehouse.company_id) params.set('company_id', String(warehouse.company_id))
  if (toWarehouseId) params.set('to_warehouse_id', String(toWarehouseId))
  if (reasonCode) params.set('reason_code', reasonCode)
  return `${appRoutes.inventory.stockDocNew()}?${params.toString()}`
}

export interface StockDocPrefill {
  company_id: number | null
  warehouse_id: number | null
  /** Kho nhận của phiếu chuyển (nút *Chuyển kho con* vào Lỗi / Hủy, D15). */
  to_warehouse_id: number | null
  /** MÃ loại nhập xuất điền sẵn (L6, ví dụ `XU_LY_XONG`); rỗng là không điền. Trang phiếu đổi mã ra id khi danh mục loại tải xong. */
  reason_code: string
  line: Partial<StockDocLineDraft> | null
}

function readId(params: URLSearchParams, key: string): number | null {
  const raw = params.get(key) ?? ''
  return /^\d+$/.test(raw) && Number(raw) > 0 ? Number(raw) : null
}

/** Số lượng điền sẵn: số dương, tối đa ba số lẻ; sai thì bỏ. */
function readQty(params: URLSearchParams): number | null {
  const raw = params.get('qty') ?? ''
  if (!/^\d+(\.\d{1,3})?$/.test(raw)) return null
  const qty = Number(raw)
  return qty > 0 ? qty : null
}

/** Đọc lại phần điền sẵn. Tham số hỏng (sửa tay đường dẫn) thì bỏ qua ô đó, không chặn lập phiếu. */
export function readDocPrefill(params: URLSearchParams): StockDocPrefill {
  const productId = readId(params, 'product_id')
  const condition = readId(params, 'condition')
  const validCondition = Object.values(STOCK_CONDITION_CODE).some((code) => code === condition)
  const ownerType = readId(params, 'owner_type')
  const validOwner = Object.values(STOCK_OWNER_CODE).some((code) => code === ownerType)
  const lotId = readId(params, 'lot_id')
  return {
    company_id: readId(params, 'company_id'),
    warehouse_id: readId(params, 'warehouse_id'),
    to_warehouse_id: readId(params, 'to_warehouse_id'),
    reason_code: /^[A-Z0-9_]{1,40}$/.test(params.get('reason_code') ?? '') ? (params.get('reason_code') as string) : '',
    line: productId
      ? {
          product_id: productId,
          product_code: params.get('product_code') ?? '',
          product_name: params.get('product_name') ?? '',
          unit_name: params.get('unit_name') ?? '',
          brand_id: readId(params, 'brand_id'),
          condition: validCondition && condition ? condition : STOCK_CONDITION_CODE.NORMAL,
          lot_id: lotId,
          lot_no: lotId ? (params.get('lot_no') ?? '') : '',
          owner_type: validOwner && ownerType ? ownerType : STOCK_OWNER_CODE.OWN,
          owner_id: readId(params, 'owner_id') ?? 0,
          ...(readQty(params) !== null ? { qty: readQty(params) as number } : {}),
        }
      : null,
  }
}
