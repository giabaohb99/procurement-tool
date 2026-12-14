import type { ProductionOrderLine, ProductionOrderLinePatch } from '../types/production-order'

/**
 * Bản nháp các cột sổ điều phối của MỘT dòng trong popup *Điều phối dòng*. Ngày giữ chuỗi `yyyy-mm-dd` ('' = trống), mã trạng thái
 * giữ số (0 = chưa chọn), để so với bản gốc bằng `===` mà không vướng `null` / `undefined`.
 */
export type LineCoordinationForm = {
  actual_supplier_id: number
  stage: number
  materials_ready_date: string
  qty_materials_ready: number
  supplier_ready_date: string
  plan_note: string
  invoice_status: number
  qty_sent_to_supplier: number
  receive_plan_date: string
  receive_vehicle: string
  lot_no: string
  lot_date: string
  stock_out_no: string
  btp_source: number
  coordinator_note: string
}

const DATE_KEYS = ['materials_ready_date', 'supplier_ready_date', 'receive_plan_date', 'lot_date'] as const
const TEXT_KEYS = ['plan_note', 'receive_vehicle', 'lot_no', 'stock_out_no', 'coordinator_note'] as const
const NUMBER_KEYS = [
  'actual_supplier_id',
  'stage',
  'qty_materials_ready',
  'invoice_status',
  'qty_sent_to_supplier',
  'btp_source',
] as const

/** Máy chủ có thể trả ngày kèm giờ — chỉ lấy phần ngày cho ô chọn ngày. */
function toDateValue(value: string | null | undefined): string {
  return value ? value.slice(0, 10) : ''
}

export function toLineCoordinationForm(line: ProductionOrderLine): LineCoordinationForm {
  return {
    actual_supplier_id: line.actual_supplier_id ?? 0,
    stage: line.stage ?? 0,
    materials_ready_date: toDateValue(line.materials_ready_date),
    qty_materials_ready: Number(line.qty_materials_ready) || 0,
    supplier_ready_date: toDateValue(line.supplier_ready_date),
    plan_note: line.plan_note ?? '',
    invoice_status: line.invoice_status ?? 0,
    qty_sent_to_supplier: Number(line.qty_sent_to_supplier) || 0,
    receive_plan_date: toDateValue(line.receive_plan_date),
    receive_vehicle: line.receive_vehicle ?? '',
    lot_no: line.lot_no ?? '',
    lot_date: toDateValue(line.lot_date),
    stock_out_no: line.stock_out_no ?? '',
    btp_source: line.btp_source ?? 0,
    coordinator_note: line.coordinator_note ?? '',
  }
}

/**
 * Chỉ gửi phần ĐÃ ĐỔI để không ghi đè số người khác vừa sửa ở cột khác. Ngày xóa trắng gửi `null` (máy chủ hiểu là xóa); chữ cắt
 * khoảng trắng hai đầu (chỉ đổi khoảng trắng thì không tính là đổi). Mã trạng thái về 0 (bỏ chọn) thì không gửi — máy chủ không
 * nhận mã 0.
 */
export function diffLineCoordinationForm(initial: LineCoordinationForm, current: LineCoordinationForm): ProductionOrderLinePatch {
  const patch: ProductionOrderLinePatch = {}
  for (const key of DATE_KEYS) {
    if (current[key] !== initial[key]) patch[key] = current[key] || null
  }
  for (const key of TEXT_KEYS) {
    const value = current[key].trim()
    if (value !== initial[key].trim()) patch[key] = value
  }
  for (const key of NUMBER_KEYS) {
    if (current[key] === initial[key]) continue
    if ((key === 'stage' || key === 'invoice_status' || key === 'btp_source') && !(current[key] > 0)) continue
    patch[key] = current[key]
  }
  return patch
}

/** Lỗi của các ô trước khi lưu — chuỗi rỗng là hợp lệ. Trần chữ khớp schema máy chủ. */
export function validateLineCoordinationForm(form: LineCoordinationForm): string {
  if (form.qty_materials_ready < 0) return 'SL đủ NVL không được âm'
  if (form.qty_sent_to_supplier < 0) return 'SL gửi đơn NCC không được âm'
  if (form.plan_note.length > 1000) return 'Diễn giải biến động KHSX tối đa 1000 ký tự'
  if (form.coordinator_note.length > 1000) return 'Ghi chú điều phối tối đa 1000 ký tự'
  if (form.receive_vehicle.length > 255) return 'Xe + tài xế tối đa 255 ký tự'
  if (form.lot_no.length > 100) return 'Số lô tối đa 100 ký tự'
  if (form.stock_out_no.length > 100) return 'Phiếu xuất kho tối đa 100 ký tự'
  return ''
}
