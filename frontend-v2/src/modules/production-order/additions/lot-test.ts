import { isProducedKind } from '../config/production-receipt-kinds'
import type { ProductionReceipt, ReceiptInput, ReceiptKind, ReceiptSaveInput } from '../types/production-receipt'

/** Phần của phiếu mà việc test cần; phiếu ở trang đơn và ở gói dòng đều có. */
export interface LotReceipt { id: number; kind: number; lot_no: string; is_cancelled: boolean; order_line_id?: number; lab_sent_date?: string | null; lab_result?: number | null }

/**
 * Test theo LÔ (chủ dự án 31/12): cả lô một yêu cầu, kết quả ghi xuống mọi phiếu làm ra lô đó. Phiếu chuyển kho, trả hàng không giữ
 * kết quả riêng, chỉ hiện theo lô. Lô chưa ghi số thì không biết phiếu nào cùng lô nên chưa test được.
 */
export function lotPeers<T extends LotReceipt>(items: T[], lot: string, lineId?: number): T[] {
  return lot.trim() ? items.filter((row) => !row.is_cancelled && isProducedKind(row.kind as ReceiptKind) && row.lot_no === lot && (lineId === undefined || row.order_line_id === undefined || row.order_line_id === lineId)) : []
}

/** Phiếu đứng tên yêu cầu test của lô: phiếu đã có yêu cầu, không thì phiếu gửi mẫu sớm nhất; chưa test thì không có. */
export function lotTestReceipt<T extends LotReceipt>(peers: T[], hasTest: (id: number) => boolean): T | undefined {
  const byId = [...peers].sort((a, b) => a.id - b.id)
  return byId.find((row) => hasTest(row.id)) ?? byId.find((row) => row.lab_sent_date || row.lab_result)
}

/** Các ô Lab chép sang phiếu mới của một lô đã gửi test. */
export function inheritLab(peers: ProductionReceipt[]): Partial<ReceiptInput> {
  const source = lotTestReceipt(peers, () => false)
  return source ? { lab_request_code: source.lab_request_code, lab_sent_date: source.lab_sent_date, lab_reply_date: source.lab_reply_date, lab_result: source.lab_result, lab_resolved: source.lab_resolved } : {}
}

const LAB_KEYS = ['lab_request_code', 'lab_sent_date', 'lab_reply_date', 'lab_result', 'lab_resolved'] as const
export type LabFields = Pick<ReceiptInput, (typeof LAB_KEYS)[number]>
export const NO_LAB: LabFields = { lab_request_code: '', lab_sent_date: null, lab_reply_date: null, lab_result: 0, lab_resolved: false }
const pickLab = (row: Partial<ReceiptInput>): Partial<LabFields> => Object.fromEntries(LAB_KEYS.filter((key) => row[key] !== undefined).map((key) => [key, row[key]]))
const isBlankLab = (lab: Partial<LabFields>) => LAB_KEYS.every((key) => !lab[key])
const isMade = (row: { kind: number }) => isProducedKind(row.kind as ReceiptKind)

/**
 * Chưa có phòng Lab tham gia thì kết quả nhập thẳng ở phiếu hay ở bảng kiểu Excel (chủ dự án 31/12). Trước khi lưu, hàm này trải
 * ô Lab vừa nhập ra mọi phiếu của lô và đặt ngày gửi mẫu nếu còn trống, nhờ vậy lô có ngay một yêu cầu test ở màn Yêu cầu test
 * mẫu. Phiếu nhập thêm hay chuyển sang lô đã test thì nhận kết quả của lô đó. Không có gì để trải thì trả nguyên gói.
 */
export function spreadLab(input: ReceiptSaveInput, receipts: ProductionReceipt[], today: string): ReceiptSaveInput {
  const live = receipts.filter((row) => isMade(row) && !row.is_cancelled && !input.cancel.includes(row.id))
  const editOf = (id: number) => input.update.find((row) => row.id === id)
  const lotOf = (row: ProductionReceipt) => (editOf(row.id)?.lot_no ?? row.lot_no).trim()
  const creates = input.create.filter(isMade)
  const lots = new Set([...live.map(lotOf), ...creates.map((row) => row.lot_no.trim())].filter(Boolean))
  const labs = new Map<string, LabFields>()
  for (const lot of lots) {
    const members = live.filter((row) => lotOf(row) === lot)
    //  Kết quả đang có là của những phiếu vốn thuộc lô; lô vừa được đổi tên thì lấy theo phiếu mang tên mới.
    const native = members.filter((row) => row.lot_no.trim() === lot)
    const renamed = members.filter((row) => !live.some((other) => other.id !== row.id && other.lot_no === row.lot_no && lotOf(other) !== lot))
    const typed = [...members.map((row) => pickLab(editOf(row.id) ?? {})), ...creates.filter((row) => row.lot_no.trim() === lot).map(pickLab).filter((lab) => !isBlankLab(lab))]
    const lab: LabFields = Object.assign({ ...NO_LAB }, inheritLab(native.length ? native : renamed), ...typed)
    if (!lab.lab_sent_date && !isBlankLab(lab)) lab.lab_sent_date = lab.lab_reply_date ?? today
    labs.set(lot, lab)
  }
  const touched = new Set([...live.filter((row) => { const edit = editOf(row.id); return edit && (edit.lot_no !== undefined || Object.keys(pickLab(edit)).length > 0) }).map(lotOf), ...creates.map((row) => row.lot_no.trim())])
  const extra = live.flatMap((row) => {
    const lab = labs.get(lotOf(row))
    if (!lab || !touched.has(lotOf(row))) return []
    const patch = Object.fromEntries(LAB_KEYS.filter((key) => (lab[key] || null) !== (row[key] || null)).map((key) => [key, lab[key]]))
    return Object.keys(patch).length ? [{ id: row.id, patch }] : []
  })
  const create = input.create.map((row) => (isMade(row) && labs.has(row.lot_no.trim()) ? { ...row, ...labs.get(row.lot_no.trim()) } : row))
  const sameCreate = create.every((row, index) => LAB_KEYS.every((key) => row[key] === input.create[index][key]))
  if (!extra.length && sameCreate) return input
  //  Dòng thêm nằm cuối: lỗi máy chủ trả theo thứ tự nên các dòng người dùng sửa phải giữ nguyên chỗ.
  return {
    ...input,
    create,
    update: [...input.update.map((row) => ({ ...row, ...extra.find((item) => item.id === row.id)?.patch })), ...extra.filter((item) => !editOf(item.id)).map((item) => ({ id: item.id, ...item.patch }))],
  }
}

/** Phiếu đứng tên yêu cầu test chuyển sang lô khác mà lô cũ còn phiếu: yêu cầu ở lại với lô cũ. Trả các cặp từ phiếu, sang phiếu. */
export function heirsOfMovedTests(input: ReceiptSaveInput, receipts: ProductionReceipt[]): [number, number][] {
  return input.update.flatMap((edit) => {
    const row = receipts.find((item) => item.id === edit.id)
    if (!row || edit.lot_no === undefined || edit.lot_no.trim() === row.lot_no) return []
    const heir = lotPeers(receipts, row.lot_no).find((item) => item.id !== row.id && input.update.find((other) => other.id === item.id)?.lot_no === undefined)
    return heir ? [[row.id, heir.id] as [number, number]] : []
  })
}
