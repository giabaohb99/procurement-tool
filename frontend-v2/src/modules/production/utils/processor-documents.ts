import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_DOC_TYPE_CODE, SUPPLIER_LICENSE_TYPE } from '@/shared/constants/statuses'
import type { DueItem, DueResult, LegalExpiringItem } from '../types/processor'
import type { Supplier } from '../types/supplier'

/** Tham số URL giữ giấy đang mở, để màn hạn và chuông mở thẳng khung chi tiết (`?tab=licenses&license=<id>`). */
export const LICENSE_PARAM = 'license'

/** Loại giấy *Hợp đồng với nơi gia công* của hồ sơ pháp lý sản phẩm: hạn hợp đồng đã ở bảng chính (quyết 18). */
export const LEGAL_DOC_TYPE_PROCESSOR_CONTRACT = LEGAL_DOC_TYPE_CODE.PROCESSOR_CONTRACT

/** Đường mở một giấy pháp lý sản phẩm: hồ sơ của tên, cuộn tới đúng hồ sơ và tô giấy đó (cùng đích với tab *Giấy sắp hết hạn*). */
export function legalRowTarget(row: LegalExpiringItem): string {
  return `${appRoutes.production.legalNameDetail(row.legal_name_id)}?doc=${row.id}#record-${row.legal_record_id}`
}

/**
 * Dòng phụ dưới số giấy: loại giấy (chỉ khi tên giấy chưa nói ra loại, máy chủ ghép sẵn loại vào tên giấy phép) và công ty ký.
 * Trước đây là hai cột riêng, một cột lặp chữ và một cột phần lớn để trống (duoc-CR-871).
 */
export function describeDueDocument(row: DueItem): string {
  const type = row.doc_label.toLowerCase().includes(row.type_label.toLowerCase()) ? '' : row.type_label
  return [type, row.company_name && `ký với ${row.company_name}`].filter(Boolean).join(' · ')
}

/** Ghi số giấy sau từng lựa chọn của ô *Tình trạng*: *Đã hết hạn (2)*; mục *all* (Cần chú ý) là tổng bốn số. Mục máy chủ không đếm thì để nguyên. */
export function withStateCounts(options: { value: string; label: string }[], counts?: DueResult['counts']) {
  if (!counts) return options
  const byState: Record<string, number> = { ...counts, all: sumAttention(counts) ?? 0 }
  return options.map((o) => (o.value in byState ? { ...o, label: `${o.label} (${byState[o.value]})` } : o))
}

/** Tổng giấy cần chú ý (hết hạn, sắp hết, đang gia hạn, thiếu ngày). */
export function sumAttention(counts?: DueResult['counts']): number | undefined {
  return counts && counts.expired + counts.soon + counts.renewing + counts.missing_date
}

/** Bốn tình trạng cần chú ý mà đường giấy pháp lý lọc được. */
export const LEGAL_DUE_STATES = ['expired', 'soon', 'renewing', 'missing_date'] as const

/**
 * Tham số chung khi hỏi giấy pháp lý cho màn hạn: bỏ giấy *Hợp đồng với nơi gia công* (quyết 18), kèm số đếm. Không chọn tình trạng thì
 * xin đủ bốn, vì máy chủ mặc định bỏ giấy thiếu ngày còn danh sách bên kia thì có tính.
 */
export function buildLegalDueParams(withinDays: number | undefined, processorId: number | undefined, state?: string) {
  return {
    within_days: withinDays,
    processor_id: processorId,
    state: state ? [state] : [...LEGAL_DUE_STATES],
    exclude_doc_type: LEGAL_DOC_TYPE_PROCESSOR_CONTRACT,
    with_counts: true,
  }
}

/** Tab có hiện ở chi tiết nhà cung cấp không: nơi gia công hoặc đã có giấy, và người xem đọc được giấy phép. */
export function showLicensesTab(
  supplier: Supplier,
  can: (entity: 'supplier_license', action: 'read') => boolean,
): boolean {
  return can('supplier_license', 'read') && (Boolean(supplier.is_processor) || (supplier.license_count ?? 0) > 0)
}

/** Ô *Loại*: gom *loại hồ sơ* (hợp đồng / giấy phép) và *loại giấy* thành một ô. */
const LICENSE_KIND_OPTIONS = [
  { value: 'license', label: 'Giấy phép: tất cả' },
  ...SUPPLIER_LICENSE_TYPE.map((t) => ({ value: `license:${t.value}`, label: `Giấy phép: ${t.label}` })),
]

/**
 * Lựa chọn của ô *Loại* theo phần người xem đọc được (rà cụm 2 N6): thiếu `supplier_license.read` thì không có lựa chọn giấy phép
 * (chọn vào chỉ ra bảng trống), thiếu `contract.read` thì không có lựa chọn hợp đồng.
 */
export function kindOptions(canContract: boolean, canLicense: boolean) {
  return [
    { value: 'all', label: 'Tất cả loại' },
    ...(canContract ? [{ value: 'contract', label: 'Hợp đồng gia công' }] : []),
    ...(canLicense ? LICENSE_KIND_OPTIONS : []),
  ]
}
