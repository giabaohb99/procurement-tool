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
 * Trường số gộp của dòng bảng tồn theo loại ngăn (`SiteMatrixRow`): máy chủ đã cộng mọi kho con cùng loại. Loại lạ (ngăn của kho
 * hệ thống, loại 0) không có trường gộp, đọc thẳng `by_sub`.
 */
export type BucketQtyField = 'usable_qty' | 'pending_qc_qty' | 'defect_qty' | 'scrap_qty' | 'held_qty'

const BUCKET_FIELD: Readonly<Record<number, BucketQtyField>> = {
  [SUB_KIND.USABLE]: 'usable_qty',
  [SUB_KIND.PENDING_QC]: 'pending_qc_qty',
  [SUB_KIND.DEFECT]: 'defect_qty',
  [SUB_KIND.SCRAP]: 'scrap_qty',
  [SUB_KIND.HELD]: 'held_qty',
}

/** Thứ tự cột theo loại ngăn: Dùng được, (Chờ kiểm cũ), Lỗi, Chờ hủy, Giữ hộ; ngăn loại lạ đứng sau cùng theo thứ tự cột. */
const BUCKET_ORDER: readonly number[] = [SUB_KIND.USABLE, SUB_KIND.PENDING_QC, SUB_KIND.DEFECT, SUB_KIND.SCRAP, SUB_KIND.HELD]

/** Một nhóm cột của bảng tồn kho vật lý: các kho con cùng một loại ngăn (bao-CR-810 rút gọn kho con, bản phác 16/12 khung 1). */
export interface SubBucket {
  /** Khóa ổn định: `kind-<loại>` cho loại biết, `sub-<id>` cho ngăn loại lạ. */
  key: string
  /** Loại ngăn; loại lạ (kho hệ thống) là `sub_kind` gốc của kho con đó. */
  kind: number
  /** Kho con trong nhóm, theo thứ tự cột. */
  subs: SubWarehouse[]
  /** Trường số gộp sẵn của máy chủ; `null` với ngăn loại lạ (đọc `by_sub`). */
  field: BucketQtyField | null
  /** Có tính vào tồn tại kho (đọc `counted` máy chủ trả của kho con đầu nhóm). */
  counted: boolean
}

/**
 * Gom kho con thành nhóm cột theo loại ngăn. Hàng dùng được mọi Loại mã nằm chung một cột *Tồn*: kho cũ còn nhiều kho con Dùng
 * được (Nguyên liệu, Bao bì...) cũng gộp vào một cột, máy chủ đã cộng sẵn ở `usable_qty`.
 *
 * `columnIds` là danh sách id cột máy chủ trả ở `subs` của bảng tồn: ngăn đã tắt mà còn hàng vẫn có cột, ngăn đã tắt và trống thì
 * không. Chưa có (đang tải) hoặc rỗng thì lấy các kho con đang dùng.
 */
export function groupSubBuckets(subs: SubWarehouse[], columnIds?: readonly number[] | null): SubBucket[] {
  const ordered = [...subs].sort((a, b) => a.sort_order - b.sort_order || a.id - b.id)
  //  Danh sách cột rỗng (máy chủ cũ, bảng chưa có dòng) thì cũng lùi về các ngăn đang dùng, không để bảng mất hết cột ngăn.
  const shown = columnIds?.length ? ordered.filter((sub) => columnIds.includes(sub.id)) : ordered.filter((sub) => sub.is_active)
  const buckets: SubBucket[] = []
  for (const kind of BUCKET_ORDER) {
    const members = shown.filter((sub) => sub.sub_kind === kind)
    if (members.length === 0) continue
    buckets.push({ key: `kind-${kind}`, kind, subs: members, field: BUCKET_FIELD[kind] ?? null, counted: members[0].counted })
  }
  for (const sub of shown) {
    if (BUCKET_ORDER.includes(sub.sub_kind)) continue
    buckets.push({ key: `sub-${sub.id}`, kind: sub.sub_kind, subs: [sub], field: null, counted: sub.counted })
  }
  return buckets
}

/** Số mã đang có hàng của một nhóm: cộng `item_count` các kho con (kho cũ nhiều kho con cùng loại có thể đếm một mã hai lần). */
export function countBucketItems(bucket: SubBucket): number {
  return bucket.subs.reduce((sum, sub) => sum + (sub.item_count ?? (sub.has_stock ? 1 : 0)), 0)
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
  //  Plan 261219: loại nhập xuất quyết định ngăn đến, nên vào Chờ hủy phải là *Chuyển chờ hủy*; *Phát hiện lỗi* đưa vào Lỗi.
  if (toKind === SUB_KIND.SCRAP) return 'CHUYEN_HUY'
  if (isDefectOrScrap(toKind)) return 'PHAT_HIEN_LOI'
  if (isDefectOrScrap(fromKind)) return 'XU_LY_XONG'
  return ''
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

/** Khóa ô *Số lô* của KB02 (M1 hợp đồng quản theo lô đợt 1). KB02 có hai ô kiểu `text` (tìm và số lô) nên tìm theo khóa. */
const LOT_NO_KEY = 'lot_no'

/**
 * Đường Sổ giao dịch lọc sẵn mọi phiếu của một lô (G2 hợp đồng quản theo lô đợt 1): mã của lô, số lô, *Từ ngày* là ngày phiếu sớm
 * nhất của lô (KB02 mặc định từ đầu tháng, gõ số lô tay dễ thấy trống). Mã và ngày lấy tên tham số theo loại ô như
 * `buildSubLedgerUrl`; số lô theo khóa. Không có ngày, hoặc bộ ô lọc chưa có ô số lô (máy chủ cũ), thì trả `null` để ẩn nút.
 */
export function buildLotLedgerUrl(
  ledgerFilters: readonly StockReportFilterSpec[] | undefined,
  lot: { id: number; product_id: number; lot_no: string; first_doc_date?: string | null },
): string | null {
  if (!lot.first_doc_date || !lot.lot_no) return null
  const specs = ledgerFilters ?? []
  if (!specs.some((spec) => spec.key === LOT_NO_KEY)) return null
  const byType: Partial<Record<StockReportFilterType, string>> = {
    product: String(lot.product_id),
    date_from: lot.first_doc_date,
  }
  const params = new URLSearchParams()
  for (const spec of specs) {
    const value = spec.key === LOT_NO_KEY ? lot.lot_no : byType[spec.type]
    if (value !== undefined && !params.has(spec.key)) params.set(spec.key, value)
  }
  //  Ô Số lô khớp một phần (L-05 ra cả L-0512); `lot_id` ẩn mới khớp đúng lô này. Số lô vẫn gửi để ô lọc hiện cho người đọc.
  params.set('lot_id', String(lot.id))
  return `${appRoutes.inventory.ledger}?${params.toString()}`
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
  return `${fmt(num, 0)} đ`
}
