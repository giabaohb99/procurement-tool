import { STOCK_OWNER_CODE } from '@/shared/constants/statuses'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import type { ScrapDraftPayload } from '../types/stock-doc'
import type { LookupSubRow } from '../types/stock-matrix'
import type { SubStockRow, SubWarehouse, WarehouseSite } from '../types/warehouse-site'
import { sortSubColumns } from './site-stock'
import { getSubStockRowId } from './sub-stock-row'

/**
 * Luật chọn dòng của *Chuyển hủy* nhiều dòng (phase-02 mục 11.2, bao-CR-810): một lần chọn là đúng MỘT phiếu chuyển dạng hủy,
 * nên chỉ chọn dòng của một kho con và một công ty. Màn 2 (bảng tồn một kho con) dùng; màn 8 cách xem *mỗi mã mỗi kho con*
 * dùng lại khi máy chủ trả đủ khóa dòng tồn ở đó.
 */

/** Rê chuột vào ô chọn mờ vì khác kho con / công ty với dòng đã chọn. */
export const SCRAP_MISMATCH_HINT = 'Chỉ chọn dòng của cùng một kho con và một công ty'

/** Một dòng đã tick: khóa dòng (như `getSubStockRowId`), kho con và công ty của nó. */
export interface ScrapPick {
  key: string
  subId: number
  companyId: number
  row: SubStockRow
}

/**
 * Kho con này có cho chuyển hủy không (không thì bảng không có cột chọn). Kho hệ thống (Đang vận chuyển, Kho cảng): hàng đang
 * đi xử lý bằng *Nhận hàng*. Kho con Hủy: đã là đích. Kho con Giữ hộ: hàng của người khác (luật 31).
 */
export function canScrapFromSub(site: Pick<WarehouseSite, 'is_system' | 'kind'>, sub: Pick<SubWarehouse, 'sub_kind'>): boolean {
  if (site.is_system || site.kind !== 'site') return false
  return sub.sub_kind !== SUB_KIND.SCRAP && sub.sub_kind !== SUB_KIND.HELD
}

/** Lý do một dòng không chọn được (title của ô chọn mờ); `null` là chọn được. */
export function getScrapRowBlock(row: Pick<SubStockRow, 'owner_type' | 'qty' | 'company_id'>): string | null {
  if (row.owner_type !== STOCK_OWNER_CODE.OWN) return 'Hàng giữ hộ không chuyển vào Chờ hủy của mình'
  if (!(Number(row.qty) > 0)) return 'Tồn bằng 0'
  if (!row.company_id) return 'Dòng tồn chưa gắn công ty'
  return null
}

/** Đã chọn dòng của kho con khác hoặc công ty khác thì dòng này mờ. */
export function isScrapMismatch(picks: readonly ScrapPick[], subId: number, companyId: number | null): boolean {
  const first = picks[0]
  if (!first) return false
  return first.subId !== subId || first.companyId !== companyId
}

/** Các kho con Hủy đang dùng của kho vật lý, theo thứ tự cột: cái đứng trước là mặc định của hộp. */
export function findScrapSubs(site: Pick<WarehouseSite, 'subs'>): SubWarehouse[] {
  return sortSubColumns(site.subs).filter((sub) => sub.sub_kind === SUB_KIND.SCRAP && sub.is_active)
}

/** Câu trên nút *Chuyển hủy* mờ khi kho vật lý chưa có kho con Hủy (mục 11.2, không đoán đích). */
export function describeMissingScrapSub(siteName: string): string {
  return `${siteName} chưa bật ngăn Chờ hủy; bật ở màn Danh mục kho`
}

/** Tên công ty của dòng: dòng hàng của mình mang `owner_name` là tên công ty; vắng thì lấy của kho vật lý nếu trùng id. */
export function describeRowCompany(row: SubStockRow, site: Pick<WarehouseSite, 'company_id' | 'company_name'>): string {
  if (row.owner_type === STOCK_OWNER_CODE.OWN && row.owner_name) return row.owner_name
  if (row.company_id && row.company_id === site.company_id && site.company_name) return site.company_name
  return row.company_id ? `Công ty ${row.company_id}` : ''
}

/** Thêm hoặc bỏ một dòng; dòng bị chặn hoặc lệch kho con / công ty thì giữ nguyên danh sách. */
export function toggleScrapPick(picks: readonly ScrapPick[], row: SubStockRow, subId: number): ScrapPick[] {
  const key = getSubStockRowId(row)
  if (picks.some((pick) => pick.key === key)) return picks.filter((pick) => pick.key !== key)
  if (getScrapRowBlock(row) || isScrapMismatch(picks, subId, row.company_id)) return [...picks]
  return [...picks, { key, subId, companyId: row.company_id ?? 0, row }]
}

/**
 * Ô chọn đầu cột: chọn mọi dòng chọn được của trang (cùng công ty với dòng đã chọn, chưa chọn gì thì theo dòng chọn được đầu
 * tiên); đã chọn hết rồi thì bỏ hết.
 */
export function toggleScrapPage(picks: readonly ScrapPick[], rows: readonly SubStockRow[], subId: number): ScrapPick[] {
  if (picks[0] && picks[0].subId !== subId) return [...picks]
  const eligible = rows.filter((row) => !getScrapRowBlock(row))
  const companyId = picks[0]?.companyId ?? eligible[0]?.company_id ?? null
  const pageRows = eligible.filter((row) => row.company_id === companyId)
  const keys = new Set(picks.map((pick) => pick.key))
  const missing = pageRows.filter((row) => !keys.has(getSubStockRowId(row)))
  if (missing.length === 0) {
    const pageKeys = new Set(pageRows.map(getSubStockRowId))
    return picks.filter((pick) => !pageKeys.has(pick.key))
  }
  return missing.reduce<ScrapPick[]>((acc, row) => toggleScrapPick(acc, row, subId), [...picks])
}

/**
 * Màn 8 cách xem kho con với `by_stock_line=1`: đổi dòng tra cứu thành dòng tồn của kho con để dùng chung luật chọn và hộp lập
 * phiếu với màn 2. Thiếu khóa dòng tồn (máy chủ cũ, dòng kho hệ thống) thì `null`.
 */
export function toScrapStockRow(row: LookupSubRow): SubStockRow | null {
  if (!row.product_id || row.condition == null || row.owner_type == null) return null
  return {
    product_id: row.product_id,
    product_code: row.product_code,
    product_name: row.product_name ?? '',
    brand_id: row.brand_id ?? null,
    brand_name: row.brand_name ?? '',
    unit_name: row.unit_name ?? '',
    group_name: row.group_name ?? '',
    condition: row.condition,
    company_id: row.company_id ?? null,
    lot_id: row.lot_id ?? null,
    lot_code: row.lot_code ?? '',
    owner_type: row.owner_type,
    owner_id: row.owner_id ?? 0,
    ...(row.owner_name ? { owner_name: row.owner_name } : {}),
    qty: Number(row.qty ?? 0),
    avg_cost: row.avg_cost == null ? null : Number(row.avg_cost),
    value: row.value == null ? null : Number(row.value),
    last_in_date: row.last_in_date ?? null,
    last_out_date: null,
  }
}

/** Lý do một dòng của màn 8 không chọn được để chuyển hủy; `null` là chọn được. */
export function getLookupScrapBlock(row: LookupSubRow): string | null {
  if (row.site_kind && row.site_kind !== 'site') return 'Hàng ở kho hệ thống xử lý bằng Nhận hàng'
  if (row.sub_kind === SUB_KIND.SCRAP) return 'Đã ở ngăn Chờ hủy'
  if (row.sub_kind === SUB_KIND.HELD) return 'Hàng giữ hộ không chuyển vào Chờ hủy của mình'
  const stockRow = toScrapStockRow(row)
  if (!row.sub_id || !stockRow) return 'Dòng chưa tách theo dòng tồn'
  return getScrapRowBlock(stockRow)
}

/** Thêm hoặc bỏ một dòng của màn 8; dòng bị chặn thì giữ nguyên danh sách. */
export function toggleLookupScrapPick(picks: readonly ScrapPick[], row: LookupSubRow): ScrapPick[] {
  const stockRow = toScrapStockRow(row)
  if (!stockRow || !row.sub_id) return [...picks]
  const key = getSubStockRowId(stockRow)
  const picked = picks.some((pick) => pick.key === key && pick.subId === row.sub_id)
  //  Khóa dòng tồn không mang kho con: dòng cùng khóa ở kho con khác không được gỡ nhầm dòng đã chọn.
  if (!picked && (getLookupScrapBlock(row) || isScrapMismatch(picks, row.sub_id, stockRow.company_id))) return [...picks]
  return toggleScrapPick(picks, stockRow, row.sub_id)
}

/**
 * Ô chọn đầu cột của màn 8: một trang có dòng của nhiều kho con, nên chỉ lấy dòng chọn được cùng kho con với dòng đã chọn (chưa
 * chọn gì thì theo dòng chọn được đầu tiên), rồi theo luật của màn 2.
 */
export function toggleLookupScrapPage(picks: readonly ScrapPick[], rows: readonly LookupSubRow[]): ScrapPick[] {
  const eligible = rows.filter((row) => !getLookupScrapBlock(row))
  const subId = picks[0]?.subId ?? eligible[0]?.sub_id
  if (!subId) return [...picks]
  const stockRows = eligible
    .filter((row) => row.sub_id === subId)
    .map(toScrapStockRow)
    .filter((row): row is SubStockRow => row !== null)
  return toggleScrapPage(picks, stockRows, subId)
}

/** Kho vật lý và kho con của các dòng đã chọn ở màn 8 (hộp lập phiếu cần kho vật lý để tìm kho con Hủy). */
export function findPickSite(
  sites: readonly WarehouseSite[],
  subId: number | undefined,
): { site: WarehouseSite; sub: SubWarehouse } | null {
  if (!subId) return null
  for (const site of sites) {
    const sub = site.subs.find((item) => item.id === subId)
    if (sub) return { site, sub }
  }
  return null
}

/** Một dòng của hộp *Lập phiếu chuyển hủy*: dòng tồn và số người dùng đang gõ. */
export interface ScrapLineDraft {
  key: string
  row: SubStockRow
  qty: number
}

/** Câu lỗi tại dòng: số phải lớn hơn 0 và không lớn hơn tồn (mục 11.2); `''` là hợp lệ. */
export function describeScrapQtyError(line: ScrapLineDraft, formatQty: (value: number) => string): string {
  if (!(line.qty > 0)) return 'Nhập số lớn hơn 0.'
  if (line.qty > Number(line.row.qty)) return `Vượt tồn hiện tại (${formatQty(Number(line.row.qty))}).`
  return ''
}

/**
 * Giá trị phần đem đi hủy của một dòng: giá bình quân × số; thiếu giá bình quân thì chia giá trị dòng theo tỷ lệ. `null` khi
 * máy chủ không trả tiền (thiếu quyền) hoặc dòng không mang giá.
 */
export function computeScrapLineValue(line: ScrapLineDraft): number | null {
  const { row, qty } = line
  if (row.avg_cost !== null && row.avg_cost !== undefined) return Math.round(Number(row.avg_cost) * qty)
  if (row.value === null || row.value === undefined || !(Number(row.qty) > 0)) return null
  return Math.round((Number(row.value) * qty) / Number(row.qty))
}

/** Tổng dưới bảng: số lượng, đơn vị (một đơn vị chung thì ghi, lẫn đơn vị thì rỗng), giá trị (`null` khi không dòng nào có giá). */
export function sumScrapLines(lines: readonly ScrapLineDraft[]): { qty: number; unit: string; value: number | null } {
  const units = new Set(lines.map((line) => line.row.unit_name ?? ''))
  let value: number | null = null
  let qty = 0
  for (const line of lines) {
    qty += line.qty > 0 ? line.qty : 0
    const lineValue = line.qty > 0 ? computeScrapLineValue(line) : null
    if (lineValue !== null) value = (value ?? 0) + lineValue
  }
  return { qty, unit: units.size === 1 ? [...units][0] : '', value }
}

/** Vào của `POST /api/stock/docs/scrap-draft`: khóa dòng tồn đúng như bảng tồn kho con trả (mục 11.3). */
export function buildScrapPayload(input: {
  companyId: number
  fromSubId: number
  toSubId: number
  docDate: string
  note: string
  lines: readonly ScrapLineDraft[]
}): ScrapDraftPayload {
  return {
    company_id: input.companyId,
    from_sub_id: input.fromSubId,
    to_sub_id: input.toSubId,
    ...(input.docDate ? { doc_date: input.docDate } : {}),
    note: input.note.trim(),
    lines: input.lines.map(({ row, qty }) => ({
      product_id: row.product_id,
      brand_id: row.brand_id,
      condition: row.condition,
      lot_id: row.lot_id,
      owner_type: row.owner_type,
      owner_id: row.owner_id,
      qty,
    })),
  }
}
