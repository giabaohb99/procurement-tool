import { MOCK_DEPTS, MOCK_ME, MOCK_TODAY, mockProduct } from '../mock/mock-catalog'
import { getMockDb } from '../mock/mock-db'
import type { MockOrder } from '../mock/mock-types'
import { MockApiError, mockDelay, mockNotFound, qty } from '../mock/mock-util'
import type { DeptReadyDates } from './production-order-api'
import type { DeptActionResult, DeptField, DeptInfo, DeptRowInput } from '../types/production-order'

/**
 * Dữ liệu mẫu của khung ghi bộ phận (hợp đồng API mục 6.9). Ô của từng bộ phận chép đúng `SYSTEM_FIELDS` của
 * `backend/app/modules/production/dept_seed.py`, trạng thái khối chép `DEPT_*_STATE_LABELS` của `production_codes.py`;
 * màn dựng khung theo định nghĩa trả về nên đổi ô ở máy chủ không phải sửa màn. Khóa bộ phận của kho mẫu (pl, nl...)
 * khác mã thật (PHAP_LY, NVL...) nhưng chỉ dùng trong chế độ mẫu.
 */

const TEXT = 1 as const
const DATE = 2 as const

const COMMON_STATES = [
  { value: 2, label: 'Duyệt' },
  { value: 3, label: 'Hủy' },
  { value: 4, label: 'Chưa đủ TT duyệt' },
]
const MATERIAL_STATES = [
  { value: 1, label: 'Đủ tồn' },
  { value: 2, label: 'Chuyển kho' },
  { value: 3, label: 'Mua' },
  { value: 4, label: 'Tồn NCC' },
  { value: 5, label: 'Chờ phối BTP' },
]
/** Trạng thái coi là đạt của khối: chưa đạt thì duyệt vẫn được nhưng có cảnh báo. */
const OK_COMMON = new Set([2])
const OK_MATERIAL = new Set([1, 2, 4])

type FieldDef = [key: string, label: string, type: 1 | 2]
const COMPOSITION: FieldDef[] = [
  ['comp_internal_own', 'Cấu thành nội bộ: bên mình', TEXT],
  ['comp_internal_customer', 'Cấu thành nội bộ: khách hàng', TEXT],
  ['comp_internal_processor', 'Cấu thành nội bộ: nơi gia công', TEXT],
  ['comp_tax_own', 'Cấu thành thuế: bên mình', TEXT],
  ['comp_tax_processor', 'Cấu thành thuế: nơi gia công', TEXT],
]
const BOM: FieldDef[] = [
  ['bom_code_internal', 'Mã bảng định mức (nội bộ)', TEXT],
  ['bom_code_tax', 'Mã bảng định mức (thuế)', TEXT],
]
const NOTE: FieldDef[] = [['note', 'Ghi chú', TEXT]]

const FIELDS: Record<string, FieldDef[]> = {
  pl: [
    ['print_mfg_date', 'Ngày sản xuất yêu cầu in trên bao bì', DATE],
    ['label_maker', 'Đơn vị sản xuất trên nhãn', TEXT],
    ['processor_seller', 'Đơn vị nơi gia công bán hàng', TEXT],
    ['composition_company', 'Công ty cấu thành', TEXT],
    ['invoice_company', 'Công ty nhận hóa đơn từ nơi gia công', TEXT],
    ['invoice_line', 'Dòng hóa đơn', TEXT],
    ['accepted_risk', 'Rủi ro phải chấp nhận', TEXT],
    ...NOTE,
  ],
  nl: [
    ...BOM,
    ['semi_mfg_date', 'Ngày sản xuất bán thành phẩm', DATE],
    ['formula', 'Công thức', TEXT],
    ['semi_color', 'Màu bán thành phẩm', TEXT],
    ...COMPOSITION,
    ...NOTE,
  ],
  vt: [...BOM, ...COMPOSITION, ...NOTE],
  gv: NOTE,
  sc: [['related_incident', 'Sự cố có liên quan', TEXT], ...NOTE],
  dl: [
    ['price_policy_code', 'Mã số chính sách giá', TEXT],
    ['processor_invoice', 'Hóa đơn lấy từ nơi gia công', TEXT],
    ...NOTE,
  ],
  ql: NOTE,
}

const READY_DATE_DEPTS = new Set(['nl', 'vt'])

function findOrder(id: number): MockOrder {
  const order = getMockDb().orders.find((item) => item.id === id)
  if (!order) throw mockNotFound('đơn hàng sản xuất')
  return order
}

function deptOf(code: string) {
  const dept = MOCK_DEPTS.find((item) => item.key === code)
  if (!dept) throw mockNotFound('bộ phận')
  return dept
}

function statesOf(code: string) {
  return code === 'nl' ? MATERIAL_STATES : COMMON_STATES
}

/** Người xem mẫu duyệt được mọi bộ phận; sửa được khi nhánh chưa duyệt xong và đơn chưa đóng. */
function branchOf(order: MockOrder, code: string) {
  return order.branches.find((branch) => branch.dept === code)
}

export async function mockGetDept(orderId: number, code: string): Promise<DeptInfo> {
  await mockDelay()
  const order = findOrder(orderId)
  const dept = deptOf(code)
  const branch = branchOf(order, code)
  const states = statesOf(code)
  const locked = branch?.state === 3
  const fields: DeptField[] = FIELDS[code].map(([key, label, type]) => ({ field_key: key, label, data_type: type, options: null }))
  return {
    dept_code: code,
    dept_name: dept.name,
    stage: dept.stage,
    fields,
    state_options: states,
    has_ready_dates: READY_DATE_DEPTS.has(code),
    can_edit_dates: locked && READY_DATE_DEPTS.has(code) && !order.closed,
    locked,
    can_edit: !locked && !order.closed && order.approval_state !== 5,
    approved_by_name: locked ? (branch?.by_name ?? '') : '',
    approved_at: locked ? (branch?.at ?? null) : null,
    rows: order.lines.map((line) => {
      const block = line.depts[code] ?? { state: '', fields: {} }
      const product = mockProduct(line.product_id)
      const { ready_date_internal, ready_date_tax, gc, ...rest } = block.fields
      return {
        order_line_id: line.id,
        product_code: product.code,
        product_name: product.name,
        qty_ordered: qty(line.qty_ordered),
        unit_name: product.unit_name,
        state: states.find((option) => option.label === block.state)?.value ?? 0,
        ready_date_internal: ready_date_internal || null,
        ready_date_tax: ready_date_tax || null,
        //  Kho mẫu cũ ghi ghi chú ở khóa `gc`.
        values: { ...rest, ...(gc && !rest.note ? { note: gc } : {}) },
        ...(code === 'sc' ? { qty_sample: qty(line.qty_sample) } : {}),
      }
    }),
  }
}

function writeRows(order: MockOrder, code: string, rows: DeptRowInput[]) {
  const states = statesOf(code)
  const known = new Set(FIELDS[code].map(([key]) => key))
  for (const row of rows) {
    const line = order.lines.find((item) => item.id === row.order_line_id)
    if (!line) continue
    const values = Object.fromEntries(
      Object.entries(row.values).filter(([key, value]) => known.has(key) && value != null && value !== ''),
    ) as Record<string, string>
    if (row.ready_date_internal) values.ready_date_internal = row.ready_date_internal
    if (row.ready_date_tax) values.ready_date_tax = row.ready_date_tax
    line.depts[code] = { state: states.find((option) => option.value === row.state)?.label ?? '', fields: values }
  }
}

function assertEditable(order: MockOrder, code: string) {
  if (branchOf(order, code)?.state === 3) throw new MockApiError('Phần của bộ phận đã duyệt nên khóa', 409)
  if (order.closed) throw new MockApiError('Đơn đã đóng', 409)
}

export async function mockSaveDept(orderId: number, code: string, rows: DeptRowInput[]): Promise<DeptActionResult> {
  await mockDelay()
  const order = findOrder(orderId)
  deptOf(code)
  assertEditable(order, code)
  writeRows(order, code, rows)
  order.log.push({ at: `${MOCK_TODAY}T10:00:00`, by_name: MOCK_ME, text: `Ghi thông tin ${deptOf(code).name}` })
  return { warnings: [] }
}

/** Lưu rồi duyệt nhánh: Pháp lý xong thì mở sáu nhánh chặng 2; đủ bảy nhánh thì đơn đủ duyệt. */
export async function mockApproveDept(
  orderId: number,
  code: string,
  rows: DeptRowInput[],
  comment: string,
): Promise<DeptActionResult> {
  await mockDelay()
  const order = findOrder(orderId)
  const dept = deptOf(code)
  const branch = branchOf(order, code)
  if (order.approval_state !== 2 || branch?.state !== 2) throw new MockApiError('Chưa tới lượt bộ phận này duyệt', 409)
  //  Bộ kết quả chung: dòng chưa chọn thì máy ghi Duyệt (plan điều 69).
  if (code !== 'nl') for (const row of rows) if (row.state === 0) row.state = 2
  writeRows(order, code, rows)
  const ok = code === 'nl' ? OK_MATERIAL : OK_COMMON
  const pending = rows.filter((row) => !ok.has(row.state))
  Object.assign(branch, { state: 3, by_name: MOCK_ME, at: MOCK_TODAY, note: comment.trim() })
  if (dept.stage === 1) {
    for (const other of order.branches) if (other.state === 1) other.state = 2
  }
  if (order.branches.every((item) => item.state === 3)) order.approval_state = 3
  order.log.push({ at: `${MOCK_TODAY}T10:00:00`, by_name: MOCK_ME, text: `${dept.name} duyệt` })
  return {
    warnings: pending.length
      ? [{ code: 'dept_rows_not_ok', message: `${dept.name}: còn ${pending.length} dòng chưa ở trạng thái đạt, đã duyệt` }]
      : [],
  }
}

export async function mockDecideDept(orderId: number, code: string, kind: 'return' | 'reject', reason: string): Promise<DeptActionResult> {
  await mockDelay()
  const order = findOrder(orderId)
  const dept = deptOf(code)
  const branch = branchOf(order, code)
  if (!reason.trim()) throw new MockApiError('Cần ghi lý do', 400, [{ field: 'reason', message: 'Cần ghi lý do' }])
  if (order.approval_state !== 2 || branch?.state !== 2) throw new MockApiError('Chưa tới lượt bộ phận này', 409)
  Object.assign(branch, { state: kind === 'return' ? 4 : 5, by_name: MOCK_ME, at: MOCK_TODAY, note: reason.trim() })
  order.approval_state = kind === 'return' ? 4 : 5
  order.log.push({
    at: `${MOCK_TODAY}T10:00:00`,
    by_name: MOCK_ME,
    text: `${dept.name} ${kind === 'return' ? 'trả lại' : 'từ chối'}: ${reason.trim()}`,
  })
  return { warnings: [] }
}

export async function mockPatchReadyDates(orderId: number, code: string, rows: DeptReadyDates[]): Promise<void> {
  await mockDelay()
  const order = findOrder(orderId)
  for (const { order_line_id, ...dates } of rows) {
    const block = order.lines.find((line) => line.id === order_line_id)?.depts[code]
    if (!block) continue
    for (const [key, value] of Object.entries(dates)) block.fields[key] = value ?? ''
  }
}
