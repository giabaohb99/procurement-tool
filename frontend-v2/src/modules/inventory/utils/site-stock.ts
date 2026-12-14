import { appRoutes } from '@/shared/constants/app-routes'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import type { StockReportFilterSpec, StockReportFilterType } from '../types/stock-report'
import type { SubWarehouse } from '../types/warehouse-site'

/**
 * Luật bày số của màn Chi tiết kho vật lý (màn 2, bao-CR-810). Luật tính số (tồn tại kho, thiếu so với mức, có tính hay không)
 * thuộc máy chủ; ở đây chỉ xếp cột và đặt chữ cho ô *Tình trạng*.
 */

/** Kho con đang dùng, theo đúng thứ tự cột người dùng đặt. */
export function sortSubColumns(subs: SubWarehouse[]): SubWarehouse[] {
  return subs
    .filter((sub) => sub.is_active)
    .sort((a, b) => a.sort_order - b.sort_order || a.id - b.id)
}

/**
 * Chia cột kho con thành hai nhóm: nhóm *có tính* đứng trước cột *Tồn tại kho*, nhóm *không tính* (Hủy, Giữ hộ) đứng sau,
 * xám — như bản phác 8. Có tính hay không đọc ở `counted` máy chủ trả (máy suy từ loại), không tự đặt luật.
 */
export function splitSubColumns(subs: SubWarehouse[]): { counted: SubWarehouse[]; notCounted: SubWarehouse[] } {
  const ordered = sortSubColumns(subs)
  return {
    counted: ordered.filter((sub) => sub.counted),
    notCounted: ordered.filter((sub) => !sub.counted),
  }
}

export type StockStatusTone = 'short' | 'ok' | 'pending' | 'none'

export interface StockStatus {
  tone: StockStatusTone
  text: string
}

interface StockStatusInput {
  min_qty: number | null
  /** *Thiếu so với mức* máy chủ tính sẵn (mức − (dùng được + đang tới)); `null` khi chưa đặt mức hoặc không thiếu. */
  short_qty: number | null
  usable_qty: number
  on_hand_qty: number
}

/**
 * Chữ ô *Tình trạng*. Số thiếu lấy đúng `short_qty` của máy chủ, giao diện KHÔNG tính lại (một công thức, một chỗ):
 * - có mức và `short_qty` > 0: *Thiếu N*;
 * - có mức, không thiếu: *Đủ*;
 * - chưa đặt mức: *Chờ kiểm, chưa dùng được* nếu có hàng mà phần dùng được bằng 0, còn lại *Chưa đặt mức*.
 */
export function describeStockStatus(row: StockStatusInput, formatQty: (value: number) => string): StockStatus {
  if (row.min_qty === null || row.min_qty === undefined) {
    const onlyUnusable = Number(row.usable_qty) === 0 && Number(row.on_hand_qty) > 0
    return onlyUnusable ? { tone: 'pending', text: 'Chờ kiểm, chưa dùng được' } : { tone: 'none', text: 'Chưa đặt mức' }
  }
  const shortage = Number(row.short_qty ?? 0)
  if (shortage > 0) return { tone: 'short', text: `Thiếu ${formatQty(shortage)}` }
  return { tone: 'ok', text: 'Đủ' }
}

/**
 * Chữ của ô *Số mã* một kho con (thẻ kho con, bảng kho con trong hộp sửa): có `item_count` thì bày số mã như bản phác
 * (*12 mã*, *Trống*); máy chủ cũ chưa trả trường đó thì quay về *Có hàng* / *Trống* theo `has_stock`.
 */
export function describeSubStock(
  sub: { has_stock: boolean; item_count?: number | null },
  formatQty: (value: number) => string,
): string {
  if (typeof sub.item_count === 'number') return sub.item_count > 0 ? `${formatQty(sub.item_count)} mã` : 'Trống'
  return sub.has_stock ? 'Có hàng' : 'Trống'
}

/** Ô *Tình trạng* của dòng ở kho con Lỗi, Hủy (tệp 05 mục 4.2): hàng ở đó đang chờ người xử lý. Kho con khác: không có chữ. */
export function describeSubLineState(kind: number): string {
  if (kind === SUB_KIND.DEFECT) return 'Chờ xử lý'
  if (kind === SUB_KIND.SCRAP) return 'Chờ tiêu hủy'
  return ''
}

/** Kho con Dùng được đầu tiên theo thứ tự cột: nút *Lập phiếu* chọn sẵn kho con này (plan 0.3 G8). */
export function getFirstUsableSub(subs: SubWarehouse[]): SubWarehouse | undefined {
  return sortSubColumns(subs).find((sub) => sub.sub_kind === SUB_KIND.USABLE)
}

/**
 * Kho con đi mặc định của hộp *Chuyển giữa kho con* khi chưa chọn kho con nào (N4): kho con Dùng được đầu tiên ĐANG CÓ HÀNG
 * (`item_count > 0`); không có thì kho con Dùng được đầu tiên; vẫn không có thì kho con đầu tiên còn dùng và đã bật sổ.
 */
export function getMoveFromSub(subs: SubWarehouse[]): SubWarehouse | undefined {
  const movable = sortSubColumns(subs).filter((sub) => sub.uses_stock_ledger)
  const usable = movable.filter((sub) => sub.sub_kind === SUB_KIND.USABLE)
  return usable.find((sub) => (sub.item_count ?? 0) > 0) ?? usable[0] ?? movable[0]
}

/** Nút ở dải tiêu đề kho con: Chờ kiểm có *Kiểm xong*, Lỗi và Hủy có *Lập phiếu chuyển ra*. */
export function getSubAction(kind: number): 'qc-done' | 'move-out' | null {
  if (kind === SUB_KIND.PENDING_QC) return 'qc-done'
  if (kind === SUB_KIND.DEFECT || kind === SUB_KIND.SCRAP) return 'move-out'
  return null
}

function isDefectOrScrap(kind: number | null | undefined): boolean {
  return kind === SUB_KIND.DEFECT || kind === SUB_KIND.SCRAP
}

/**
 * Chuyển giữa hai kho con có đầu nào là Lỗi hoặc Hủy (tệp 05 D15, N4-1, luật 32): đi từ Lỗi / Hủy (hàng lỗi sửa xong đưa về
 * Dùng được) hay đến Lỗi / Hủy đều không ghi nhận nội bộ được, phải lập phiếu chuyển có ghi lý do, qua bước xác nhận; máy xếp
 * phiếu vào kiểu chuyển lỗi / hủy. Ghi nhận nội bộ chỉ khi CẢ HAI đầu là kho con thường.
 */
export function needsDefectTransfer(fromKind: number | null | undefined, toKind: number | null | undefined): boolean {
  return isDefectOrScrap(fromKind) || isDefectOrScrap(toKind)
}

/**
 * Mã *Loại nhập xuất* điền sẵn cho phiếu chuyển lỗi / hủy mở từ hộp *Chuyển giữa kho con* (L6 của lượt chạy thử 14/12): hàng VÀO
 * Lỗi / Hủy là *Phát hiện lỗi*, hàng RA khỏi Lỗi / Hủy về kho con thường là *Xử lý xong*. Không phải phiếu chuyển lỗi / hủy thì
 * rỗng. Gửi MÃ chứ không gửi id vì id loại khác nhau giữa các máy (mã hệ thống ở `stock/reason_seed.py` không đổi).
 */
export function pickDefectReasonCode(fromKind: number | null | undefined, toKind: number | null | undefined): string {
  if (isDefectOrScrap(toKind)) return 'PHAT_HIEN_LOI'
  if (isDefectOrScrap(fromKind)) return 'XU_LY_XONG'
  return ''
}

/** Tên kho con kèm tên kho vật lý, *Kho Lab Dego / Chờ kiểm* (L7: nhiều kho có kho con cùng tên Hủy, Lỗi, Chờ kiểm). */
export function formatSubLabel(siteName: string, subName: string): string {
  return siteName ? `${siteName} / ${subName}` : subName
}

/**
 * Đường Sổ giao dịch lọc sẵn một kho con (và một mã nếu có). Tên tham số lấy theo LOẠI ô trong bộ ô lọc KB02 máy chủ trả về
 * (cùng cách `buildLedgerDrillUrl`), không đoán tên. Chưa có bộ ô lọc thì về Sổ giao dịch trống bộ lọc.
 */
export function buildSubLedgerUrl(
  ledgerFilters: readonly StockReportFilterSpec[] | undefined,
  subId: number,
  productId?: number,
): string {
  const byType: Partial<Record<StockReportFilterType, string>> = {
    warehouse: String(subId),
    ...(productId ? { product: String(productId) } : {}),
  }
  const params = new URLSearchParams()
  for (const spec of ledgerFilters ?? []) {
    const value = byType[spec.type]
    if (value !== undefined && !params.has(spec.key)) params.set(spec.key, value)
  }
  const query = params.toString()
  return query ? `${appRoutes.inventory.ledger}?${query}` : appRoutes.inventory.ledger
}

const BILLION = 1_000_000_000
const MILLION = 1_000_000

/** Tiền gọn cho ô số: *1,86 tỷ*, *25,2 triệu*; dưới một triệu thì đủ số. `null` (thiếu quyền) ra chuỗi rỗng. */
export function formatCompactMoney(value: number | null | undefined): string {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) return ''
  const num = Number(value)
  const abs = Math.abs(num)
  const fmt = (n: number, digits: number) =>
    n.toLocaleString('vi-VN', { maximumFractionDigits: digits, minimumFractionDigits: 0 })
  if (abs >= BILLION) return `${fmt(num / BILLION, 2)} tỷ`
  if (abs >= MILLION) return `${fmt(num / MILLION, 1)} triệu`
  return fmt(num, 0)
}
