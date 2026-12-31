import type { DeptField, DeptGroup, DeptInfo, DeptRow, DeptRowInput } from '../types/production-order'

/** Bản đang gõ của một dòng; `qty_sample` chỉ có ở khối Sự cố (điều 61, L17). */
export interface DeptRowDraft extends DeptRowInput {
  qty_sample?: number
}

export function toDeptDrafts(info: DeptInfo): DeptRowDraft[] {
  return info.rows.map((row) => ({
    order_line_id: row.order_line_id,
    state: row.state,
    ready_date_internal: row.ready_date_internal,
    ready_date_tax: row.ready_date_tax,
    values: { ...row.values },
    ...(row.qty_sample !== undefined && { qty_sample: Number(row.qty_sample) || 0 }),
  }))
}

const READY_ITEMS = [
  { key: 'ready_date_internal', label: 'Nội bộ' },
  { key: 'ready_date_tax', label: 'Thuế' },
] as const

/** Nhóm ô theo máy chủ (plan điều 66). Máy chủ cũ chưa trả nhóm thì gom hai nhóm: ngày đủ và mọi ô còn lại. */
export function deptGroups(info: DeptInfo): DeptGroup[] {
  if (info.groups?.length) return info.groups
  return [
    ...(info.has_ready_dates ? [{ code: 'READY_DATES', name: 'Ngày đủ', layout: 'ready_dates' as const, items: [...READY_ITEMS] }] : []),
    { code: '', name: 'Thông tin', layout: 'fields' },
  ]
}

export function fieldsOfGroup(info: DeptInfo, group: DeptGroup): DeptField[] {
  return info.groups?.length ? info.fields.filter((field) => field.group_code === group.code) : info.fields
}

/**
 * Khối dùng bộ kết quả chung (*Duyệt*, *Hủy*, *Chưa đủ TT duyệt*) hay bộ tình trạng tồn của Nguyên liệu. Nhìn theo lựa
 * chọn máy chủ trả, không theo mã bộ phận.
 */
export function usesCommonResult(info: DeptInfo): boolean {
  return info.state_options.some((option) => option.label === 'Duyệt')
}

const blank = (value: string | null | undefined) => value == null || value.trim() === ''

/** Mọi ô của một dòng thành cặp nhãn, giá trị, theo thứ tự hiện; dùng cho chế độ xem và để đếm ô còn trống. */
export function deptCells(info: DeptInfo, row: Pick<DeptRow, 'ready_date_internal' | 'ready_date_tax' | 'values'>) {
  return deptGroups(info).flatMap((group) => {
    if (group.layout === 'ready_dates') {
      return (group.items ?? [...READY_ITEMS]).map((item) => ({
        key: item.key as string,
        label: `${group.name} (${item.label.toLowerCase()})`,
        value: row[item.key],
        isDate: true,
        options: null as DeptField['options'],
      }))
    }
    return fieldsOfGroup(info, group).map((field) => ({
      key: field.field_key,
      label: field.label,
      value: row.values[field.field_key] ?? null,
      isDate: field.data_type === 2,
      options: field.options,
    }))
  })
}

/**
 * Ô chưa ghi, để hỏi trước khi duyệt (plan điều 40). Kết quả của bộ chung không đếm vì để trống thì máy ghi *Duyệt*
 * (điều 69); tình trạng tồn của Nguyên liệu thì phải tự chọn nên có đếm.
 */
export function countEmptyCells(info: DeptInfo, rows: DeptRowInput[]): number {
  const countState = !usesCommonResult(info)
  return rows.reduce(
    (total, row) => total + (countState && row.state === 0 ? 1 : 0) + deptCells(info, row).filter((cell) => blank(cell.value)).length,
    0,
  )
}

/** Dòng trống để ghi chung cho nhiều sản phẩm. */
export const emptyDraft = (): DeptRowDraft => ({ order_line_id: 0, state: 0, ready_date_internal: null, ready_date_tax: null, values: {} })

/** Điền phần ghi chung vào các dòng đã chọn: ô nào ghi chung để trống thì giữ nguyên ô của từng dòng. */
export function fillRows(rows: DeptRowDraft[], common: DeptRowDraft, picked: ReadonlySet<number>): DeptRowDraft[] {
  const values = Object.fromEntries(Object.entries(common.values).filter(([, value]) => !blank(value)))
  return rows.map((row) =>
    !picked.has(row.order_line_id)
      ? row
      : {
          ...row,
          state: common.state || row.state,
          ready_date_internal: common.ready_date_internal || row.ready_date_internal,
          ready_date_tax: common.ready_date_tax || row.ready_date_tax,
          values: { ...row.values, ...values },
        },
  )
}

/**
 * Nhãn kết quả ở chế độ xem (plan điều 69): bộ phận chưa duyệt đơn mà đã ghi thì là *Ghi trước: Duyệt*, không để người đọc
 * tưởng đơn đã được duyệt.
 */
export function resultLabel(info: DeptInfo, state: number): { text: string; done: boolean } {
  const label = info.state_options.find((option) => option.value === state && state !== 0)?.label
  if (!label) return info.locked && usesCommonResult(info) ? { text: 'Duyệt', done: true } : { text: 'Chưa ghi', done: false }
  return info.locked ? { text: label, done: true } : { text: `Ghi trước: ${label}`, done: false }
}
