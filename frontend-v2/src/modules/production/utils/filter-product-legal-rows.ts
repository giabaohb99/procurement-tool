import { sortRowsBy, type SortDir, type SortValue } from '@/shared/utils/compare-sort-values'
import { stripDiacritics } from '@/shared/utils/vn-text'
import { ALL, countOptions, NONE } from './filter-supplier-codes'
import type { ProductLegalRow } from './product-legal-rows'
import { getDocTypeLabel, sortDocumentsByUrgency } from './product-legal-summary'

export interface ProductLegalFilterValues {
  state: string
  docType: string
  company: string
}

export const NO_LEGAL_FILTER: ProductLegalFilterValues = { state: ALL, docType: ALL, company: ALL }

/** Lọc theo đúng chữ đang hiện ở cột *Tình trạng*, gồm cả *Chưa có hồ sơ*, *Không dùng cho mã này*. */
const getStateLabel = (row: ProductLegalRow) => row.stateNote || row.stateLabel || 'Chưa có kết quả kiểm'
/** Giấy của pháp lý không dùng được cho mã không bày trên bảng nên cũng không tham gia tìm, lọc. */
const getShownDocuments = (row: ProductLegalRow) => (row.exclusion ? [] : row.documents)
const getDocTypes = (row: ProductLegalRow) => [...new Set(getShownDocuments(row).map((d) => String(d.doc_type)))]

/** Lọc tại trình duyệt vì bảng đã nạp đủ pháp lý của mã. Ô tìm khớp tên, mã, bên được dùng tên, loại và số giấy; bỏ dấu, không phân biệt hoa thường. */
export function filterProductLegalRows(rows: ProductLegalRow[], keyword: string, values = NO_LEGAL_FILTER): ProductLegalRow[] {
  const words = stripDiacritics(keyword).split(/\s+/).filter(Boolean)
  return rows.filter((row) => {
    const papers = getShownDocuments(row).flatMap((d) => [getDocTypeLabel(d.doc_type), d.doc_no])
    const text = stripDiacritics([row.name, row.code, row.company, row.exclusion, ...papers].filter(Boolean).join(' '))
    return (
      words.every((word) => text.includes(word)) &&
      (values.state === ALL || values.state === getStateLabel(row)) &&
      (values.docType === ALL || getDocTypes(row).includes(values.docType)) &&
      (values.company === ALL || values.company === (row.company || NONE))
    )
  })
}

/** Đứng sau mọi mức hạn của giấy: pháp lý chưa có kết quả kiểm hoặc không dùng được cho mã. */
const NOTE_RANK = 100

/** Xếp theo đúng thứ đang hiện: *Giấy tờ* theo ngày hết hạn của giấy đang bày ở ô, *Tình trạng* từ còn hạn tới hết hạn. */
const SORT_VALUES: Record<string, (row: ProductLegalRow) => SortValue> = {
  name: (r) => r.name,
  company: (r) => r.company,
  papers: (r) => sortDocumentsByUrgency(getShownDocuments(r))[0]?.valid_to,
  state: (r) => (r.stateNote ? NOTE_RANK : r.state),
}

/** Không chọn cột nào thì giữ thứ tự gốc (pháp lý máy dựa vào đứng đầu). */
export function sortProductLegalRows(rows: ProductLegalRow[], sortBy: string, sortDir: SortDir): ProductLegalRow[] {
  const readValue = SORT_VALUES[sortBy]
  return readValue ? sortRowsBy(rows, readValue, sortDir) : rows
}

/** Ô chọn chỉ bày giá trị có thật trên mã này, kèm số pháp lý. */
export const buildLegalFilterOptions = (rows: ProductLegalRow[]) => ({
  state: countOptions(rows, getStateLabel, getStateLabel),
  docType: countOptions(rows.flatMap(getDocTypes), (type) => type, (type) => getDocTypeLabel(Number(type))),
  company: countOptions(rows, (r) => r.company || NONE, (r) => r.company || 'Chưa ghi'),
})
