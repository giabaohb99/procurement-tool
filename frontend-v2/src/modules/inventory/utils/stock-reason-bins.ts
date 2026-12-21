import { labelOf, STOCK_DOC_TYPE_CODE, SUB_WAREHOUSE_KIND } from '@/shared/constants/statuses'
import type { StockReason } from '../types/stock-doc'

/**
 * Ngăn đi / ngăn đến của loại nhập xuất (bao-CR-810 plan 261219 mục 5 và 11): chữ hiển thị khi ô trống và luật ô nào sửa được,
 * cùng luật với `PATCH /api/stock/reasons/{id}`.
 */
type ReasonShape = Pick<StockReason, 'doc_type' | 'from_sub_kind' | 'to_sub_kind'>

/** Loại phiếu nhập không có ngăn đi: hàng vào từ ngoài. */
export function canHaveFromBin(docType: number): boolean {
  return docType !== STOCK_DOC_TYPE_CODE.RECEIPT
}

/** Chỉ loại phiếu chuyển mới có ngăn đến (cùng kho vật lý). */
export function canHaveToBin(docType: number): boolean {
  return docType === STOCK_DOC_TYPE_CODE.TRANSFER
}

export function fromBinLabel(reason: ReasonShape): string {
  if (reason.from_sub_kind) return labelOf(SUB_WAREHOUSE_KIND, String(reason.from_sub_kind))
  return canHaveFromBin(reason.doc_type) ? 'Người lập chọn' : 'Vào từ ngoài'
}

export function toBinLabel(reason: ReasonShape): string {
  if (reason.to_sub_kind) return labelOf(SUB_WAREHOUSE_KIND, String(reason.to_sub_kind))
  if (reason.doc_type === STOCK_DOC_TYPE_CODE.TRANSFER) return 'Kho đến người lập chọn'
  if (reason.doc_type === STOCK_DOC_TYPE_CODE.RECEIPT) return 'Theo tình trạng hàng của dòng'
  return 'Ra khỏi kho'
}

/** Lỗi chặn trước khi gửi; rỗng là gửi được. */
export function reasonBinErrors(docType: number, from: number | null, to: number | null): string[] {
  const errors: string[] = []
  if (from && !canHaveFromBin(docType)) errors.push('Loại phiếu nhập không có ngăn đi')
  if (to && !canHaveToBin(docType)) errors.push('Chỉ loại phiếu chuyển mới có ngăn đến')
  if (from && from === to) errors.push('Ngăn đi và ngăn đến không được trùng nhau')
  return errors
}

/** Ngăn chọn được trong ô (bỏ mã 0 *Không phải kho con*). */
export const BIN_OPTIONS = SUB_WAREHOUSE_KIND.filter((option) => option.value !== '0')

function binName(kind: number): string {
  return labelOf(SUB_WAREHOUSE_KIND, String(kind))
}

/**
 * Câu ví dụ tự sinh theo ngăn đang chọn ở hộp chi tiết (A1 giao 21/12 điểm 2): người dùng đọc là biết phiếu dùng loại này
 * trừ / cộng ở ngăn nào. Ngăn đi trống thì máy lấy ngăn người lập chọn, chưa chọn là Dùng được (`doc_service` bước xếp ngăn).
 */
export function reasonExample(docType: number, from: number | null, to: number | null): string {
  const head = 'Ví dụ: lập phiếu 10 chai ở kho Agama thì'
  const source = from ? `ngăn ${binName(from)}` : 'ngăn người lập chọn (chưa chọn là Dùng được)'
  if (docType === STOCK_DOC_TYPE_CODE.RECEIPT) return `${head} cộng 10 vào kho, vào ngăn theo tình trạng hàng của từng dòng.`
  if (docType === STOCK_DOC_TYPE_CODE.TRANSFER) {
    const target = to ? `ngăn ${binName(to)} cùng kho` : 'kho đến người lập chọn'
    return `${head} trừ 10 ở ${source}, cộng 10 vào ${target}.`
  }
  if (docType === STOCK_DOC_TYPE_CODE.ADJUSTMENT) return `${head} tăng hoặc giảm 10 ở ${source}.`
  return `${head} trừ 10 ở ${source}, 10 chai ra khỏi kho.`
}

export const REASON_NAME_MAX = 100
export const REASON_DESCRIPTION_MAX = 255

/** Lỗi tên / mô tả chặn trước khi gửi (cùng luật `PATCH /api/stock/reasons/{id}`; tên trùng do máy chủ báo). */
export function reasonTextErrors(name: string, description: string): string[] {
  const errors: string[] = []
  const trimmed = name.trim()
  if (!trimmed) errors.push('Tên không được để trống')
  else if (trimmed.length > REASON_NAME_MAX) errors.push(`Tên tối đa ${REASON_NAME_MAX} ký tự`)
  if (description.trim().length > REASON_DESCRIPTION_MAX) errors.push(`Mô tả tối đa ${REASON_DESCRIPTION_MAX} ký tự`)
  return errors
}
