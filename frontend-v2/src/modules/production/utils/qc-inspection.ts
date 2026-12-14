import { QC_CONCLUSION_CODE, QC_KIND_CODE } from '@/shared/constants/statuses'
import type { QcCriterion, QcInspection, QcInspectionInput } from '../types/qc-request'

/** Tiêu chí kiểm mẫu Lab điền sẵn (model `qc_inspection`: ngoại dạng, màu, trọng lượng, thể tích, hàm lượng). */
export const DEFAULT_LAB_CRITERIA: readonly string[] = ['Ngoại dạng', 'Màu', 'Trọng lượng', 'Thể tích', 'Hàm lượng']

/** Trần số tiêu chí của một phiếu — khớp `max_length=50` ở schema máy chủ. */
export const MAX_CRITERIA = 50

const today = () => new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Ho_Chi_Minh' })

/** Giá trị điền sẵn của phiếu kiểm: sửa phiếu nháp thì lấy phiếu đó; phiếu mới KCS kiểm cả số yêu cầu, Lab điền 5 tiêu chí. */
export function initialInspectionInput(kind: number, qtyRequested: number, current?: QcInspection | null): QcInspectionInput {
  if (current) {
    return {
      inspected_at: current.inspected_at,
      qty_received: current.qty_received,
      qty_passed: current.qty_passed,
      qty_failed: current.qty_failed,
      accessories_ok: current.accessories_ok,
      appearance_ok: current.appearance_ok,
      documents_match: current.documents_match,
      lot_no: current.lot_no,
      mfg_date: current.mfg_date,
      expiry_date: current.expiry_date,
      sample_qty: current.sample_qty,
      sample_failed: current.sample_failed,
      criteria: current.criteria?.length ? current.criteria.map((c) => ({ ...c })) : [],
      accept_stock: null,
      defect_reason: current.defect_reason,
      note: current.note,
      complete: false,
    }
  }
  const lab = kind === QC_KIND_CODE.LAB
  return {
    inspected_at: today(),
    qty_received: lab ? 0 : qtyRequested,
    qty_passed: lab ? 0 : qtyRequested,
    qty_failed: 0,
    accessories_ok: true,
    appearance_ok: true,
    documents_match: true,
    lot_no: '',
    mfg_date: null,
    expiry_date: null,
    sample_qty: lab ? qtyRequested : 0,
    sample_failed: 0,
    criteria: lab ? DEFAULT_LAB_CRITERIA.map((name) => ({ name, passed: true, note: '' })) : [],
    accept_stock: null,
    defect_reason: '',
    note: '',
    complete: false,
  }
}

/** Câu chặn của phiếu kiểm (máy chủ kiểm lại y vậy); rỗng = gửi được. */
export function validateInspection(kind: number, input: QcInspectionInput): string {
  if (!input.inspected_at) return 'Chọn ngày kiểm'
  if (kind === QC_KIND_CODE.KCS) {
    if (input.qty_passed + input.qty_failed > input.qty_received) return 'SL đạt + SL không đạt vượt SL thực nhận'
    return ''
  }
  if (input.sample_failed > input.sample_qty) return 'Số mẫu lỗi vượt số mẫu kiểm'
  if (input.criteria.length > MAX_CRITERIA) return `Tối đa ${MAX_CRITERIA} tiêu chí`
  if (input.criteria.some((c) => !c.name.trim())) return 'Tiêu chí nào cũng phải có tên (xóa dòng trống)'
  return ''
}

/**
 * Kết luận dự kiến khi CHỐT phiếu — y luật `_conclude` của máy chủ, để người kiểm thấy trước khi bấm. KCS: đạt khi phụ kiện,
 * ngoại dạng, chứng từ đều đạt và không có SL lỗi. Lab: đạt khi không có mẫu lỗi và mọi tiêu chí đạt.
 */
export function previewConclusion(kind: number, input: Pick<QcInspectionInput, 'accessories_ok' | 'appearance_ok' | 'documents_match' | 'qty_failed' | 'sample_failed'> & { criteria: QcCriterion[] }): number {
  const ok =
    kind === QC_KIND_CODE.KCS
      ? input.accessories_ok && input.appearance_ok && input.documents_match && input.qty_failed === 0
      : input.sample_failed === 0 && input.criteria.every((c) => c.passed)
  return ok ? QC_CONCLUSION_CODE.PASS : QC_CONCLUSION_CODE.FAIL
}
