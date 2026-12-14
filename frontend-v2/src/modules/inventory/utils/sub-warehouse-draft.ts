import { WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { isPlainCode, PLAIN_CODE_MESSAGE } from '@/shared/crud'
import { SUB_KIND, type SubKind } from '../config/sub-warehouse-kind-style'
import type { SiteSubPayload, SubCreatePayload, SubUpdatePayload, SubWarehouse } from '../types/warehouse-site'

/**
 * Bảng kho con trong hộp thoại Thêm / sửa kho (màn 4, bao-CR-810). Sửa trong bộ nhớ, bấm *Lưu* mới gửi: so bản nháp với bản
 * gốc ra danh sách việc thêm / sửa / xóa.
 */

/** Một dòng kho con đang sửa. `id` rỗng là kho con mới thêm, chưa lưu. `key` để React giữ dòng khi đổi thứ tự. */
export interface SubWarehouseDraft {
  key: string
  id: number | null
  code: string
  name: string
  sub_kind: number
  is_active: boolean
  misa_code: string
  alias: string
  /** Còn hàng: chỉ để hiện, không quyết gì ở giao diện (máy chủ chặn xóa theo `has_docs`). */
  has_stock: boolean
  /** Số mã đang có tồn (`SubOut.item_count`); vắng khi máy chủ cũ chưa trả. */
  item_count?: number
  has_docs: boolean
  /** *Tính vào kho tổng* máy chủ trả (`SubOut.counted`); `null` khi dòng mới hoặc vừa đổi loại thì giao diện suy theo loại. */
  counted: boolean | null
  /** Phân loại hàng kho con nhận (nhiều với nhiều, plan 0.4 M1). */
  item_group_ids: number[]
  /** Đánh dấu xóa (chỉ kho con chưa có phiếu); gửi DELETE khi lưu. */
  removed: boolean
}

/**
 * Mẫu kho con máy tạo sẵn theo loại địa điểm (plan 0.3 mục 2.4). Máy chủ mới là nơi tạo thật; bảng này chỉ để hộp thoại
 * bày trước cho người dùng biết sẽ có những kho con nào.
 */
export const SUB_TEMPLATES: { siteType: number; subs: { name: string; kind: SubKind }[] }[] = [
  {
    siteType: WAREHOUSE_TYPE_CODE.COMPANY,
    subs: [
      { name: 'Nguyên liệu', kind: SUB_KIND.USABLE },
      { name: 'Bao bì', kind: SUB_KIND.USABLE },
      { name: 'Bán thành phẩm', kind: SUB_KIND.USABLE },
      { name: 'Thành phẩm', kind: SUB_KIND.USABLE },
      { name: 'Chờ kiểm', kind: SUB_KIND.PENDING_QC },
      { name: 'Lỗi', kind: SUB_KIND.DEFECT },
      { name: 'Hủy', kind: SUB_KIND.SCRAP },
    ],
  },
  {
    siteType: WAREHOUSE_TYPE_CODE.PROCESSOR,
    subs: [
      { name: 'Hàng DEGO', kind: SUB_KIND.USABLE },
      { name: 'Lỗi', kind: SUB_KIND.DEFECT },
      { name: 'Hủy', kind: SUB_KIND.SCRAP },
      { name: 'Giữ hộ', kind: SUB_KIND.HELD },
    ],
  },
  {
    siteType: WAREHOUSE_TYPE_CODE.TRADING,
    subs: [
      { name: 'Thành phẩm', kind: SUB_KIND.USABLE },
      { name: 'Hàng khách trả lỗi', kind: SUB_KIND.DEFECT },
      { name: 'Hủy', kind: SUB_KIND.SCRAP },
    ],
  },
]

/** Hậu tố mã gợi ý theo loại (plan 2.4): Q chờ kiểm, L lỗi, H hủy, G giữ hộ. Dùng được không có hậu tố cố định. */
const CODE_SUFFIX: Partial<Record<number, string>> = {
  [SUB_KIND.PENDING_QC]: 'Q',
  [SUB_KIND.DEFECT]: 'L',
  [SUB_KIND.SCRAP]: 'H',
  [SUB_KIND.HELD]: 'G',
}

/**
 * Mã gợi ý cho kho con mới: mã kho vật lý + hậu tố theo loại; trùng mã đã có thì thêm số 2, 3... Kho Dùng được thì không
 * đoán được tên ngăn nên trả chuỗi rỗng, người dùng tự gõ.
 */
export function suggestSubCode(siteCode: string, kind: number, takenCodes: string[]): string {
  const suffix = CODE_SUFFIX[kind]
  const base = siteCode.trim().toUpperCase()
  if (!suffix || !base) return ''
  const taken = new Set(takenCodes.map((code) => code.trim().toUpperCase()))
  const first = `${base}${suffix}`
  if (!taken.has(first)) return first
  for (let n = 2; n < 100; n += 1) {
    const next = `${first}${n}`
    if (!taken.has(next)) return next
  }
  return ''
}

let draftSeq = 0

/** Dòng nháp từ kho con đã lưu. */
export function toSubDraft(sub: SubWarehouse): SubWarehouseDraft {
  return {
    key: `sub-${sub.id}`,
    id: sub.id,
    code: sub.code,
    name: sub.name,
    sub_kind: sub.sub_kind,
    is_active: sub.is_active,
    misa_code: sub.misa_code,
    alias: sub.alias,
    has_stock: sub.has_stock,
    item_count: sub.item_count,
    has_docs: sub.has_docs,
    counted: sub.counted,
    item_group_ids: [...sub.item_group_ids],
    removed: false,
  }
}

/** Dòng nháp trống cho nút *Thêm kho con*. */
export function createSubDraft(kind: number = SUB_KIND.USABLE): SubWarehouseDraft {
  draftSeq += 1
  return {
    key: `new-${draftSeq}`,
    id: null,
    code: '',
    name: '',
    sub_kind: kind,
    is_active: true,
    misa_code: '',
    alias: '',
    has_stock: false,
    has_docs: false,
    counted: null,
    item_group_ids: [],
    removed: false,
  }
}

/**
 * Bảng kho con của hộp *Thêm kho* điền sẵn theo mẫu của loại địa điểm (tệp 05 mục 4.4): đổi loại thì điền lại. Mã để trống,
 * máy chủ gợi ý lúc tạo.
 */
export function buildTemplateDrafts(siteType: number): SubWarehouseDraft[] {
  const template = SUB_TEMPLATES.find((item) => item.siteType === siteType)
  return (template?.subs ?? []).map((sub) => ({ ...createSubDraft(sub.kind), name: sub.name }))
}

/**
 * `subs` của `POST /api/stock/sites` (`SiteSubIn`): thứ tự theo bảng, bỏ dòng đã xóa. `SiteSubIn` không có mã kế toán, mã liên
 * kết, cờ đang dùng: kho con mới tạo luôn đang dùng, hai mã kia sửa sau khi tạo.
 */
export function toSiteSubPayloads(drafts: SubWarehouseDraft[]): SiteSubPayload[] {
  return drafts
    .filter((draft) => !draft.removed)
    .map((draft, index) => {
      const { code, name, sub_kind, sort_order, item_group_ids } = toPayload(draft, index + 1)
      return { code, name, sub_kind, sort_order, item_group_ids }
    })
}

/** Đổi chỗ dòng `index` với dòng kề trên (`-1`) hoặc kề dưới (`+1`); ra ngoài biên thì giữ nguyên. */
export function moveDraft<T>(rows: T[], index: number, step: -1 | 1): T[] {
  const target = index + step
  if (index < 0 || index >= rows.length || target < 0 || target >= rows.length) return rows
  const next = [...rows]
  const moved = next[index]
  next[index] = next[target]
  next[target] = moved
  return next
}

/** Một việc của bảng kho con; `key` là khóa dòng nháp sinh ra việc đó, để ghi kết quả về đúng dòng khi lưu dừng giữa chừng. */
export type SubSaveOperation =
  | { type: 'create'; key: string; payload: SubCreatePayload }
  | { type: 'update'; key: string; id: number; payload: SubUpdatePayload }
  | { type: 'delete'; key: string; id: number }

function toPayload(draft: SubWarehouseDraft, sortOrder: number): SubCreatePayload {
  return {
    //  Mã mới viết hoa cho đồng bộ; mã cũ giữ nguyên (mã có gạch của dữ liệu cũ không bị đổi lén).
    code: draft.id === null ? draft.code.trim().toUpperCase() : draft.code.trim(),
    name: draft.name.trim(),
    sub_kind: draft.sub_kind,
    sort_order: sortOrder,
    misa_code: draft.misa_code.trim(),
    alias: draft.alias
      .split(',')
      .map((code) => code.trim())
      .filter(Boolean)
      .join(','),
    item_group_ids: [...new Set(draft.item_group_ids)].sort((a, b) => a - b),
  }
}

function sameIds(a: number[], b: number[]): boolean {
  return a.length === b.length && a.every((id, index) => id === b[index])
}

/**
 * So bản nháp với bản gốc ra việc phải gửi. Thứ tự cột là vị trí trong bảng nháp (bỏ dòng đã xóa), đánh từ 1.
 *
 * Luật giữ ở đây vì máy chủ cũng chặn nhưng báo lỗi sau khi đã gửi nửa chừng:
 * - kho con đã có phiếu không gửi đổi `code`, `sub_kind` (khóa sau khi có phiếu, plan 0.3 mục 2.3) và không xóa;
 * - dòng mới đã đánh xóa thì bỏ qua, không gửi gì.
 * Xóa đi trước để mã vừa nhả ra dùng lại được cho dòng mới.
 */
export function diffSubWarehouses(original: SubWarehouse[], drafts: SubWarehouseDraft[]): SubSaveOperation[] {
  const byId = new Map(original.map((sub) => [sub.id, sub]))
  const deletes: SubSaveOperation[] = []
  const others: SubSaveOperation[] = []
  let order = 0
  for (const draft of drafts) {
    if (draft.removed) {
      if (draft.id !== null && !draft.has_docs) deletes.push({ type: 'delete', key: draft.key, id: draft.id })
      continue
    }
    order += 1
    const payload = toPayload(draft, order)
    if (draft.id === null) {
      others.push({ type: 'create', key: draft.key, payload })
      continue
    }
    const before = byId.get(draft.id)
    if (!before) continue
    const changes: SubUpdatePayload = {}
    if (payload.name !== before.name) changes.name = payload.name
    if (payload.sort_order !== before.sort_order) changes.sort_order = payload.sort_order
    if (draft.is_active !== before.is_active) changes.is_active = draft.is_active
    if (payload.misa_code !== before.misa_code) changes.misa_code = payload.misa_code
    if (payload.alias !== before.alias) changes.alias = payload.alias
    //  Gửi `item_group_ids` là THAY cả bộ (SubUpdate): chỉ gửi khi bộ thật sự đổi.
    const beforeGroups = [...before.item_group_ids].sort((a, b) => a - b)
    if (!sameIds(payload.item_group_ids, beforeGroups)) changes.item_group_ids = payload.item_group_ids
    if (!before.has_docs) {
      if (payload.code !== before.code) changes.code = payload.code
      if (payload.sub_kind !== before.sub_kind) changes.sub_kind = payload.sub_kind
    }
    if (Object.keys(changes).length > 0) others.push({ type: 'update', key: draft.key, id: draft.id, payload: changes })
  }
  return [...deletes, ...others]
}

/** Câu lỗi của bảng kho con trước khi gửi; rỗng là hợp lệ. Mã theo luật chữ không dấu và số viết liền. */
export function validateSubDrafts(drafts: SubWarehouseDraft[]): string[] {
  const errors: string[] = []
  const seen = new Set<string>()
  drafts
    .filter((draft) => !draft.removed)
    .forEach((draft, index) => {
      const row = `Dòng ${index + 1}`
      const code = draft.code.trim().toUpperCase()
      if (!draft.name.trim()) errors.push(`${row}: chưa có tên cột.`)
      //  Kho con mới để trống mã thì máy chủ gợi ý (SubCreate nhận mã trống); kho con đã lưu thì phải còn mã.
      if (!code) {
        if (draft.id !== null) errors.push(`${row}: chưa có mã kho con.`)
        return
      }
      //  Luật mã chỉ áp cho kho con mới (mã cũ có gạch vẫn giữ), như ô mã của danh mục lập tay.
      if (draft.id === null && !isPlainCode(code)) errors.push(`${row}: ${PLAIN_CODE_MESSAGE}.`)
      else if (seen.has(code)) errors.push(`${row}: mã ${code} bị trùng.`)
      seen.add(code)
    })
  return errors
}
