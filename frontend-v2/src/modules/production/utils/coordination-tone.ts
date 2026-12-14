import {
  CHECK_STATUS_CODE,
  OUTPUT_TOLERANCE_CODE,
  OUTSOURCE_ORDER_STATUS_CODE as OS,
  PRODUCTION_CONFIRM_STATUS_CODE as PC,
  PRODUCTION_DISPATCH_STATUS_CODE as PD,
  PRODUCTION_LINE_STAGE_CODE as LS,
  PRODUCTION_STATUS_CODE as PS,
  QC_CONCLUSION_CODE,
  QC_STATUS_CODE,
  RECEIPT_INVOICE_STATUS_CODE as RI,
} from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'

/**
 * Mã trạng thái của chuỗi điều phối sản xuất → tông màu dùng chung (`shared/ui/status-tone.ts`). Gom một chỗ để danh sách,
 * trang chi tiết và bảng kế hoạch tô cùng một màu cho cùng một mốc. Mốc liền kề trong vòng đời phải khác tông.
 */
export function confirmStatusTone(status: number): StatusTone {
  if (status === PC.CONFIRMED) return 'done'
  if (status === PC.REJECTED || status === PC.CANCELLED) return 'danger'
  return 'pending'
}

export function productionStatusTone(status: number): StatusTone {
  if (status === PS.IN_PROGRESS) return 'active'
  if (status === PS.PAUSED) return 'returned'
  if (status === PS.DONE) return 'closed'
  return 'neutral'
}

export function outsourceStatusTone(status: number): StatusTone {
  switch (status) {
    case OS.NOT_SENT:
      return 'neutral'
    case OS.NO_SCHEDULE:
      return 'pending'
    case OS.IN_PRODUCTION:
      return 'active'
    case OS.READY:
      return 'partial'
    case OS.DONE:
      return 'closed'
    case OS.PAUSED:
      return 'returned'
    case OS.CANCELLED:
      return 'danger'
    default:
      return 'neutral'
  }
}

export function checkStatusTone(status: number): StatusTone {
  if (status === CHECK_STATUS_CODE.PASSED) return 'done'
  if (status === CHECK_STATUS_CODE.FAILED) return 'danger'
  return 'neutral'
}

export function qcStatusTone(status: number): StatusTone {
  if (status === QC_STATUS_CODE.DONE) return 'done'
  if (status === QC_STATUS_CODE.IN_PROGRESS) return 'active'
  return 'neutral'
}

export function qcConclusionTone(conclusion: number): StatusTone {
  if (conclusion === QC_CONCLUSION_CODE.PASS) return 'done'
  if (conclusion === QC_CONCLUSION_CODE.FAIL) return 'danger'
  return 'neutral'
}

/** Thiếu là đỏ (chưa đủ hàng), dư là cam (nhận dư phải có KD đồng ý), đủ là xanh. 0 = chưa có hàng nên chưa so. */
export function toleranceTone(state: number): StatusTone {
  if (state === OUTPUT_TOLERANCE_CODE.SHORT) return 'danger'
  if (state === OUTPUT_TOLERANCE_CODE.OVER) return 'returned'
  if (state === OUTPUT_TOLERANCE_CODE.OK) return 'done'
  return 'neutral'
}

/** Duyệt điều phối: trả về sửa cam · chờ TBP sản xuất duyệt hổ phách · đã duyệt, đã giao tím (đã giao người làm tiếp). */
export function dispatchStatusTone(status: number): StatusTone {
  if (status === PD.RETURNED) return 'returned'
  if (status === PD.PENDING_APPROVAL) return 'pending'
  if (status === PD.ASSIGNED) return 'handoff'
  return 'neutral'
}

/** Trạng thái đơn của một dòng sổ điều phối — tám mốc, mốc liền kề khác tông. */
export function lineStageTone(stage: number | undefined): StatusTone {
  switch (stage) {
    case LS.PROCESSING:
      return 'active'
    case LS.WAITING_PLAN:
      return 'pending'
    case LS.SENT_TO_SUPPLIER:
      return 'progress'
    case LS.WIP:
      return 'partial'
    case LS.READY_AT_SUPPLIER:
      return 'done'
    case LS.WAITING_INVOICE:
      return 'returned'
    case LS.DONE:
      return 'closed'
    case LS.CANCELLED:
      return 'danger'
    default:
      return 'neutral'
  }
}

/** Trạng thái hóa đơn nhận hàng: chưa có xám · đủ điều kiện nhận xanh dương · chờ hóa đơn hổ phách · đã có xanh lá. */
export function invoiceStatusTone(status: number | undefined): StatusTone {
  if (status === RI.READY_TO_RECEIVE) return 'progress'
  if (status === RI.WAITING_INVOICE) return 'pending'
  if (status === RI.INVOICED) return 'done'
  return 'neutral'
}
