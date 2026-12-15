import { STOCK_DOC_STATUS_CODE, TRANSIT_SHORTAGE_ACTION_CODE } from '@/shared/constants/statuses'
import { formatQuantity } from '@/shared/utils/format-money'
import type { StockDocLine, TransitFollowup, TransitLine, TransitReceivePayload } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'
import { toNumber } from './stock-doc-form'

/**
 * Hộp *Nhận hàng* của phiếu gửi (bao-CR-810 phase-02 mục 3.3, 8). Mỗi dòng hai ô *Nhận dùng được*, *Nhận lỗi*, để trống lúc
 * mở; phần còn thiếu (còn phải nhận − dùng được − lỗi) lớn hơn 0 thì bắt chọn *Vẫn còn đang đi* hay *Hao hụt*.
 */

export interface ReceiveRow {
  lineId: number
  lineNo: number
  productCode: string
  productName: string
  unitName: string
  sent: number
  /** Đã nhận ở các lần trước (dùng được + lỗi + hao hụt). */
  done: number
  remaining: number
}

export interface ReceiveRowInput {
  usable: number | null
  defect: number | null
  shortageAction: number | null
}

export const EMPTY_RECEIVE_INPUT: ReceiveRowInput = { usable: null, defect: null, shortageAction: null }

/** Dòng gửi của khối `transit` ghép tên hàng từ dòng phiếu. Dòng đã nhận đủ vẫn bày (chỉ đọc) để thủ kho thấy cả chuyến. */
export function buildReceiveRows(transitLines: readonly TransitLine[], docLines: readonly StockDocLine[]): ReceiveRow[] {
  const byId = new Map(docLines.map((line) => [line.id, line]))
  return transitLines.map((t, index) => {
    const line = byId.get(t.line_id)
    const sent = toNumber(t.sent_qty) ?? 0
    const remaining = Math.max(toNumber(t.remaining_qty) ?? 0, 0)
    return {
      lineId: t.line_id,
      lineNo: line?.line_no ?? index + 1,
      productCode: line?.product_code ?? '',
      productName: line?.product_name ?? '',
      unitName: line?.unit_name ?? '',
      sent,
      done: sent - remaining,
      remaining,
    }
  })
}

/** Phần còn thiếu của một dòng sau lần nhận này; âm là nhận vượt. */
export function shortageOf(row: ReceiveRow, input: ReceiveRowInput): number {
  return row.remaining - (input.usable ?? 0) - (input.defect ?? 0)
}

/**
 * Dòng chưa đụng (không gõ số, không chọn cách xử lý): lần này không nhận dòng đó, hàng vẫn đang đi, không gửi lên. Bắt
 * chọn cách xử lý cho mọi dòng chưa đụng thì phiếu gửi nhiều dòng mà mới về vài dòng sẽ phải bấm *Vẫn còn đang đi* từng dòng.
 */
export function isUntouched(input: ReceiveRowInput): boolean {
  return input.usable === null && input.defect === null && input.shortageAction === null
}

/** Lỗi chặn của một dòng, `null` khi được. Cùng luật máy chủ (luật 23: không vượt số còn phải nhận). */
export function receiveRowError(row: ReceiveRow, input: ReceiveRowInput): string | null {
  if (row.remaining <= 0 || isUntouched(input)) return null
  const shortage = shortageOf(row, input)
  if (shortage < 0) return `Nhận vượt số còn phải nhận (${formatQuantity(row.remaining)})`
  if (shortage > 0 && input.shortageAction === null) return 'Chọn cách xử lý phần còn thiếu'
  return null
}

/** Cả hộp: có dòng lỗi, hoặc chưa gõ số nào (gửi đi chỉ để ghi *vẫn còn đang đi* mọi dòng là bấm nhầm). */
export function receiveFormError(rows: readonly ReceiveRow[], inputs: ReadonlyMap<number, ReceiveRowInput>): string | null {
  const open = rows.filter((row) => row.remaining > 0)
  if (!open.length) return 'Chuyến đã nhận đủ, không còn gì để nhận'
  if (open.some((row) => receiveRowError(row, inputs.get(row.lineId) ?? EMPTY_RECEIVE_INPUT))) return 'Sửa các dòng báo đỏ'
  const anyMoved = open.some((row) => {
    const input = inputs.get(row.lineId) ?? EMPTY_RECEIVE_INPUT
    return (input.usable ?? 0) > 0 || (input.defect ?? 0) > 0 || input.shortageAction === TRANSIT_SHORTAGE_ACTION_CODE.LOSS
  })
  return anyMoved ? null : 'Chưa nhập số nhận dòng nào'
}

/** *Đủ như phiếu*: điền *Nhận dùng được* bằng số còn phải nhận ở mọi dòng, xóa ô lỗi và cách xử lý. */
export function fillAllUsable(rows: readonly ReceiveRow[]): Map<number, ReceiveRowInput> {
  return new Map(rows.filter((row) => row.remaining > 0).map((row) => [row.lineId, { usable: row.remaining, defect: null, shortageAction: null }]))
}

/** Thân gửi `POST /docs/{id}/receive`: chỉ dòng còn phải nhận và đã đụng tới; cách xử lý chỉ gửi khi còn thiếu. */
export function buildReceivePayload(
  rows: readonly ReceiveRow[],
  inputs: ReadonlyMap<number, ReceiveRowInput>,
  header: { docDate: string; toSubId: number; note: string },
): TransitReceivePayload {
  return {
    doc_date: header.docDate || undefined,
    to_sub_id: header.toSubId,
    note: header.note.trim(),
    lines: rows
      .filter((row) => row.remaining > 0 && !isUntouched(inputs.get(row.lineId) ?? EMPTY_RECEIVE_INPUT))
      .map((row) => {
        const input = inputs.get(row.lineId) ?? EMPTY_RECEIVE_INPUT
        return {
          line_id: row.lineId,
          usable_qty: input.usable ?? 0,
          defect_qty: input.defect ?? 0,
          shortage_action: shortageOf(row, input) > 0 ? input.shortageAction : null,
        }
      }),
  }
}

/**
 * Tóm tắt *Máy sẽ lập* dưới bảng: tổng dùng được, lỗi, hao hụt, còn đi, chưa chọn cách (theo số đang gõ). Dòng chưa đụng là lần
 * này chưa nhận nên tính vào còn đi; dòng đã gõ số mà còn thiếu chưa chọn cách thì vào `undecided`, không đoán là còn đi
 * (bấm thử 15/12: hộp ghi *Còn 30 vẫn đang đi* trong lúc còn báo đỏ bắt chọn).
 */
export function summarizeReceive(rows: readonly ReceiveRow[], inputs: ReadonlyMap<number, ReceiveRowInput>) {
  let usable = 0
  let defect = 0
  let loss = 0
  let inTransit = 0
  let undecided = 0
  for (const row of rows) {
    if (row.remaining <= 0) continue
    const input = inputs.get(row.lineId) ?? EMPTY_RECEIVE_INPUT
    usable += input.usable ?? 0
    defect += input.defect ?? 0
    const shortage = Math.max(shortageOf(row, input), 0)
    if (input.shortageAction === TRANSIT_SHORTAGE_ACTION_CODE.LOSS) loss += shortage
    else if (input.shortageAction === TRANSIT_SHORTAGE_ACTION_CODE.IN_TRANSIT || isUntouched(input)) inTransit += shortage
    else undecided += shortage
  }
  return { usable, defect, loss, inTransit, undecided }
}

/**
 * Kho con phần dùng được của lần nhận gần nhất (phiếu nhận đã xác nhận, mới nhất trước). So theo `to_warehouse_id`; máy chủ cũ
 * chưa trả id thì dò theo tên trong các kho con của kho đến, tên trùng nhau thì không đoán. Phiếu vào kho con Lỗi không nằm
 * trong `usableSubs` nên bị bỏ qua, xét tiếp lần trước đó.
 */
export function lastUsableSubId(
  followups: readonly Pick<TransitFollowup, 'id' | 'to_warehouse_id' | 'to_warehouse_name' | 'posted_at' | 'status'>[],
  usableSubs: readonly Pick<Warehouse, 'id' | 'name'>[],
): number | null {
  const posted = followups
    .filter((item) => item.status === STOCK_DOC_STATUS_CODE.POSTED)
    .sort((a, b) => (b.posted_at ?? '').localeCompare(a.posted_at ?? '') || b.id - a.id)
  for (const item of posted) {
    if (item.to_warehouse_id) {
      if (usableSubs.some((w) => w.id === item.to_warehouse_id)) return item.to_warehouse_id
      continue
    }
    const matches = usableSubs.filter((w) => w.name === item.to_warehouse_name)
    if (matches.length === 1) return matches[0].id
  }
  return null
}
