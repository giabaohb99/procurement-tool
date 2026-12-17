import { WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { SUB_KIND, SUB_KIND_STYLE, type SubKind } from '../config/sub-warehouse-kind-style'
import type { SiteSubPayload, SubCreatePayload, SubUpdatePayload, SubWarehouse } from '../types/warehouse-site'

/**
 * Ngăn riêng trong hộp thoại Thêm / sửa kho (màn 4, bao-CR-810 rút gọn kho con, bản phác 16/12 khung 3). Sửa trong bộ nhớ,
 * bấm *Lưu* mới gửi: so bản nháp với bản gốc ra danh sách việc thêm / sửa.
 *
 * Hàng dùng được của mọi Loại mã nằm chung ở kho (máy chủ tự giữ đúng một ngăn Dùng được), nên hộp chỉ còn ba công tắc Lỗi, Chờ
 * hủy, Giữ hộ và ô tên. Mã ngăn máy chủ gợi ý; mã kế toán chỉ khai ở kho vật lý; không còn thứ tự cột, không còn *Nhận phân
 * loại hàng*. Bản nháp vẫn giữ mọi kho con của kho (cả Dùng được, Chờ kiểm cũ) để so với bản gốc, nhưng hộp chỉ cho sửa ngăn riêng.
 */

/** Một kho con đang sửa. `id` rỗng là ngăn mới bật, chưa lưu. `key` để React giữ dòng. */
export interface SubWarehouseDraft {
  key: string
  id: number | null
  code: string
  name: string
  sub_kind: number
  is_active: boolean
  /** Còn hàng: ngăn còn hàng không tắt được (máy chủ cũng chặn). */
  has_stock: boolean
  /** Số mã đang có tồn (`SubOut.item_count`); vắng khi máy chủ cũ chưa trả. */
  item_count?: number
  has_docs: boolean
  /** Ngăn mới đã tắt lại trước khi lưu: không gửi gì. */
  removed: boolean
}

/**
 * Ngăn riêng máy bật sẵn theo loại địa điểm (bản phác 16/12 khung 3): Nhà máy Lỗi, Chờ hủy; Nơi gia công cả ba; Thương mại Lỗi
 * (tên *Hàng khách trả lỗi*), Chờ hủy. Ngăn Dùng được máy chủ tự tạo, không nằm trong mẫu.
 */
export const SUB_TEMPLATES: { siteType: number; subs: { name: string; kind: SubKind }[] }[] = [
  {
    siteType: WAREHOUSE_TYPE_CODE.COMPANY,
    subs: [
      { name: SUB_KIND_STYLE[SUB_KIND.DEFECT].label, kind: SUB_KIND.DEFECT },
      { name: SUB_KIND_STYLE[SUB_KIND.SCRAP].label, kind: SUB_KIND.SCRAP },
    ],
  },
  {
    siteType: WAREHOUSE_TYPE_CODE.PROCESSOR,
    subs: [
      { name: SUB_KIND_STYLE[SUB_KIND.DEFECT].label, kind: SUB_KIND.DEFECT },
      { name: SUB_KIND_STYLE[SUB_KIND.SCRAP].label, kind: SUB_KIND.SCRAP },
      { name: SUB_KIND_STYLE[SUB_KIND.HELD].label, kind: SUB_KIND.HELD },
    ],
  },
  {
    siteType: WAREHOUSE_TYPE_CODE.TRADING,
    subs: [
      { name: 'Hàng khách trả lỗi', kind: SUB_KIND.DEFECT },
      { name: SUB_KIND_STYLE[SUB_KIND.SCRAP].label, kind: SUB_KIND.SCRAP },
    ],
  },
]

let draftSeq = 0

/** Bản nháp từ kho con đã lưu. */
export function toSubDraft(sub: SubWarehouse): SubWarehouseDraft {
  return {
    key: `sub-${sub.id}`,
    id: sub.id,
    code: sub.code,
    name: sub.name,
    sub_kind: sub.sub_kind,
    is_active: sub.is_active,
    has_stock: sub.has_stock,
    item_count: sub.item_count,
    has_docs: sub.has_docs,
    removed: false,
  }
}

/** Ngăn mới bật ở công tắc: tên mặc định là nhãn loại (*Lỗi*, *Chờ hủy*, *Giữ hộ*), mã để trống cho máy chủ gợi ý. */
export function createSubDraft(kind: SubKind, name: string = SUB_KIND_STYLE[kind].label): SubWarehouseDraft {
  draftSeq += 1
  return {
    key: `new-${draftSeq}`,
    id: null,
    code: '',
    name,
    sub_kind: kind,
    is_active: true,
    has_stock: false,
    has_docs: false,
    removed: false,
  }
}

/** Ngăn riêng của hộp *Thêm kho* điền sẵn theo mẫu của loại địa điểm; đổi loại thì điền lại. */
export function buildTemplateDrafts(siteType: number): SubWarehouseDraft[] {
  const template = SUB_TEMPLATES.find((item) => item.siteType === siteType)
  return (template?.subs ?? []).map((sub) => createSubDraft(sub.kind, sub.name))
}

/** Ngăn đang bật: chưa tắt lại (ngăn mới) và đang dùng (ngăn đã lưu). */
export function isDraftOn(draft: SubWarehouseDraft): boolean {
  return !draft.removed && draft.is_active
}

/**
 * Bật / tắt ngăn riêng một loại. Bật: ngăn cũ đã tắt thì bật lại (giữ mã, giữ hàng cũ), ngăn mới vừa tắt thì lấy lại, chưa có thì
 * thêm ngăn mới. Tắt: ngăn mới thì bỏ, ngăn đã lưu thì ngừng dùng (không xóa: đã có phiếu là không xóa được). Ngăn còn hàng không
 * tắt; hộp làm mờ công tắc nhưng hàm vẫn tự gác.
 */
export function toggleBucketDraft(
  drafts: SubWarehouseDraft[],
  kind: SubKind,
  on: boolean,
  /** Kho cũ có hai ngăn cùng loại thì mỗi ngăn một công tắc: chỉ đổi đúng ngăn này. */
  targetKey?: string,
): SubWarehouseDraft[] {
  if (targetKey && drafts.some((draft) => draft.key === targetKey)) {
    return drafts.map((draft) => {
      if (draft.key !== targetKey) return draft
      if (on) return { ...draft, removed: false, is_active: true }
      if (hasStock(draft)) return draft
      return draft.id === null ? { ...draft, removed: true } : { ...draft, is_active: false }
    })
  }
  const members = drafts.filter((draft) => draft.sub_kind === kind)
  if (on) {
    if (members.some(isDraftOn)) return drafts
    const back = members.find((draft) => draft.id !== null) ?? members[0]
    if (back) return drafts.map((draft) => (draft.key === back.key ? { ...draft, removed: false, is_active: true } : draft))
    return [...drafts, createSubDraft(kind)]
  }
  return drafts.map((draft) => {
    if (draft.sub_kind !== kind || hasStock(draft)) return draft
    return draft.id === null ? { ...draft, removed: true } : { ...draft, is_active: false }
  })
}

/** Ngăn còn hàng: đọc số mã nếu máy chủ trả, không thì cờ `has_stock`. */
export function hasStock(draft: Pick<SubWarehouseDraft, 'has_stock' | 'item_count'>): boolean {
  return typeof draft.item_count === 'number' ? draft.item_count > 0 : draft.has_stock
}

/** Lý do công tắc tắt bị mờ: *Còn 6 mã ở ngăn Lỗi, chuyển hết ra trước khi tắt* (bản phác 16/12 khung 3). */
export function describeLockedBucket(draft: SubWarehouseDraft): string {
  const name = draft.name.trim() || SUB_KIND_STYLE[draft.sub_kind as SubKind]?.label || draft.code
  const count = typeof draft.item_count === 'number' ? `${draft.item_count} mã` : 'hàng'
  return `Còn ${count} ở ngăn ${name}, chuyển hết ra trước khi tắt`
}

/** `subs` của `POST /api/stock/sites` (`SiteSubIn`): ngăn đang bật, thứ tự theo mẫu. Máy chủ tự thêm ngăn Dùng được. */
export function toSiteSubPayloads(drafts: SubWarehouseDraft[]): SiteSubPayload[] {
  return drafts.filter(isDraftOn).map((draft, index) => ({
    code: '',
    name: draft.name.trim(),
    sub_kind: draft.sub_kind,
    sort_order: index + 1,
    item_group_ids: [],
  }))
}

/** Một việc của ngăn riêng; `key` là khóa bản nháp sinh ra việc đó, để ghi kết quả về đúng chỗ khi lưu dừng giữa chừng. */
export type SubSaveOperation =
  | { type: 'create'; key: string; payload: SubCreatePayload }
  | { type: 'update'; key: string; id: number; payload: SubUpdatePayload }
  | { type: 'delete'; key: string; id: number }

/**
 * So bản nháp với bản gốc ra việc phải gửi: ngăn mới bật thì tạo (đứng sau mọi cột cũ), ngăn đã lưu thì chỉ gửi tên và cờ đang
 * dùng khi đổi. Không gửi mã, loại, thứ tự, mã kế toán: hộp không còn ô cho các thứ đó, gửi lại chỉ sinh lượt sửa thừa.
 */
export function diffSubWarehouses(original: SubWarehouse[], drafts: SubWarehouseDraft[]): SubSaveOperation[] {
  const byId = new Map(original.map((sub) => [sub.id, sub]))
  let nextOrder = original.reduce((max, sub) => Math.max(max, sub.sort_order), 0)
  const operations: SubSaveOperation[] = []
  for (const draft of drafts) {
    if (draft.id === null) {
      if (draft.removed) continue
      nextOrder += 1
      operations.push({
        type: 'create',
        key: draft.key,
        payload: {
          code: '',
          name: draft.name.trim(),
          sub_kind: draft.sub_kind,
          sort_order: nextOrder,
          misa_code: '',
          alias: '',
          item_group_ids: [],
        },
      })
      continue
    }
    const before = byId.get(draft.id)
    if (!before) continue
    const changes: SubUpdatePayload = {}
    const name = draft.name.trim()
    if (name !== before.name) changes.name = name
    if (draft.is_active !== before.is_active) changes.is_active = draft.is_active
    if (Object.keys(changes).length > 0) operations.push({ type: 'update', key: draft.key, id: draft.id, payload: changes })
  }
  return operations
}

/** Câu lỗi của ngăn riêng trước khi gửi; rỗng là hợp lệ. Ngăn đang bật phải có tên. */
export function validateSubDrafts(drafts: SubWarehouseDraft[]): string[] {
  return drafts
    .filter((draft) => isDraftOn(draft) && !draft.name.trim())
    .map((draft) => `Ngăn ${SUB_KIND_STYLE[draft.sub_kind as SubKind]?.label ?? draft.code}: chưa có tên.`)
}
