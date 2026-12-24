import type { UnitApplyItem } from '../types/unit-suggestion'

/**
 * Trạng thái chọn của màn *Mã chưa có đơn vị* (plan 261224 gợi ý đơn vị mục 3.5), giữ qua các trang.
 *
 * - `selected`: mã đã tick. Có thể nằm ở trang khác (bấm *Chọn nhanh* lấy theo bộ lọc, mọi trang).
 * - `chosen`: đơn vị đang ghi ở ô *Đơn vị chọn* của mã. Chưa có thì ô hiện đơn vị gợi ý của dòng.
 * - `manual`: mã người dùng tự chọn tay. *Điền cho các dòng đã tick* và *Chọn nhanh* không đè các mã này.
 *
 * Hàm nào cũng trả bản sao mới, không sửa tại chỗ (state React).
 */
export interface UnitPickState {
  selected: Set<number>
  chosen: Map<number, number | null>
  manual: Set<number>
}

export const EMPTY_PICK: UnitPickState = { selected: new Set(), chosen: new Map(), manual: new Set() }

/** Đơn vị đang hiện ở ô *Đơn vị chọn*: chọn rồi thì lấy cái đã chọn, chưa thì lấy gợi ý. */
export function shownUnit(state: UnitPickState, productId: number, suggested: number | null): number | null {
  return state.chosen.has(productId) ? (state.chosen.get(productId) ?? null) : suggested
}

/** Tick / bỏ tick một dòng. Tick thì giữ đơn vị đang hiện của dòng, để nút Ghi biết dù sang trang khác. */
export function toggleRow(state: UnitPickState, productId: number, suggested: number | null): UnitPickState {
  const selected = new Set(state.selected)
  const chosen = new Map(state.chosen)
  if (selected.has(productId)) selected.delete(productId)
  else {
    selected.add(productId)
    if (!chosen.has(productId)) chosen.set(productId, suggested)
  }
  return { ...state, selected, chosen }
}

/** Tick / bỏ tick cả trang: trang đã tick hết thì bỏ hết, chưa thì tick phần còn thiếu. */
export function toggleRows(
  state: UnitPickState,
  rows: { product_id: number; suggested_unit_id: number | null }[],
): UnitPickState {
  const allOn = rows.length > 0 && rows.every((row) => state.selected.has(row.product_id))
  const selected = new Set(state.selected)
  const chosen = new Map(state.chosen)
  for (const row of rows) {
    if (allOn) selected.delete(row.product_id)
    else if (!selected.has(row.product_id)) {
      selected.add(row.product_id)
      if (!chosen.has(row.product_id)) chosen.set(row.product_id, row.suggested_unit_id)
    }
  }
  return { ...state, selected, chosen }
}

/** Người dùng tự chọn đơn vị cho một mã: ghi nhận là chọn tay và tick luôn dòng đó. */
export function pickManual(state: UnitPickState, productId: number, unitId: number | null): UnitPickState {
  const selected = new Set(state.selected)
  const chosen = new Map(state.chosen)
  const manual = new Set(state.manual)
  chosen.set(productId, unitId)
  if (unitId === null) manual.delete(productId)
  else {
    manual.add(productId)
    selected.add(productId)
  }
  return { selected, chosen, manual }
}

/** *Điền cho các dòng đã tick*: chỉ điền ô trên màn, không đè mã đã chọn tay. Trả kèm số mã đã điền. */
export function fillSelected(state: UnitPickState, unitId: number): { state: UnitPickState; filled: number } {
  const chosen = new Map(state.chosen)
  let filled = 0
  for (const id of state.selected) {
    if (state.manual.has(id)) continue
    chosen.set(id, unitId)
    filled += 1
  }
  return { state: { ...state, chosen }, filled }
}

/** *Chọn nhanh*: tick các mã máy chủ trả về, ô chọn lấy đơn vị gợi ý, trừ mã đã chọn tay. */
export function addQuickPick(state: UnitPickState, items: UnitApplyItem[]): UnitPickState {
  const selected = new Set(state.selected)
  const chosen = new Map(state.chosen)
  for (const item of items) {
    selected.add(item.product_id)
    if (!state.manual.has(item.product_id)) chosen.set(item.product_id, item.unit_id)
  }
  return { ...state, selected, chosen }
}

/** Danh sách gửi Ghi, và số mã đã tick mà ô chọn còn trống (khi đó không gửi). */
export function collectApply(state: UnitPickState): { items: UnitApplyItem[]; missing: number } {
  const items: UnitApplyItem[] = []
  let missing = 0
  for (const id of state.selected) {
    const unitId = state.chosen.get(id) ?? null
    if (unitId === null) missing += 1
    else items.push({ product_id: id, unit_id: unitId })
  }
  return { items, missing }
}
