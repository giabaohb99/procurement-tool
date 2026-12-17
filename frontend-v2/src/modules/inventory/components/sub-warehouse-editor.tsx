import type { KeyboardEvent } from 'react'

import { Input } from '@/shared/ui/input'
import { Switch } from '@/shared/ui/switch'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { SITE_BUCKET_KINDS, SUB_KIND, SUB_KIND_STYLE, type SubKind } from '../config/sub-warehouse-kind-style'
import {
  describeLockedBucket,
  hasStock,
  isDraftOn,
  toggleBucketDraft,
  type SubWarehouseDraft,
} from '../utils/sub-warehouse-draft'
import { SubKindBadge } from './sub-kind-badge'

interface SubWarehouseEditorProps {
  drafts: SubWarehouseDraft[]
  onChange: (drafts: SubWarehouseDraft[]) => void
  /** Bật được ngăn chưa có (kho đã có cần `warehouse.create`, máy chủ gác); bật lại ngăn đã tắt thì không cần. */
  canCreate?: boolean
}

/** Mô tả một dòng của từng ngăn riêng (bản phác 16/12 khung 3). */
const BUCKET_DESCRIPTION: Partial<Record<number, string>> = {
  [SUB_KIND.DEFECT]: 'Hàng hỏng, sai quy cách, chờ xử lý',
  [SUB_KIND.SCRAP]: 'Hàng chờ tiêu hủy, không tính vào tồn',
  [SUB_KIND.HELD]: 'Hàng của nơi khác gửi, không tính vào tồn',
  [SUB_KIND.PENDING_QC]: 'Ngăn cũ, không tạo mới nữa; hết hàng thì tắt',
}

/** Enter trong ô tên không được lưu cả hộp thoại (bẫy biểu mẫu thứ hai). */
function blockEnter(event: KeyboardEvent<HTMLInputElement>) {
  if (event.key === 'Enter') event.preventDefault()
}

function describeState(draft: SubWarehouseDraft | undefined): string {
  if (!draft || !isDraftOn(draft)) return 'Tắt'
  if (draft.id === null) return 'Lưu để tạo'
  if (typeof draft.item_count === 'number') return draft.item_count > 0 ? `Đang có ${formatQuantity(draft.item_count)} mã` : 'Trống'
  return draft.has_stock ? 'Có hàng' : 'Trống'
}

interface BucketRow {
  kind: SubKind
  draft: SubWarehouseDraft | undefined
}

/**
 * Các dòng công tắc: mỗi loại ngăn riêng một dòng. Kho cũ có hai ngăn cùng loại thì mỗi ngăn một dòng; ngăn Chờ kiểm cũ chỉ hiện
 * khi kho còn ngăn đó (để tắt sau khi hết hàng). Ngăn Dùng được không hiện: máy chủ luôn giữ một ngăn, không ai bật tắt.
 */
function buildRows(drafts: SubWarehouseDraft[]): BucketRow[] {
  const rows: BucketRow[] = []
  const legacyPending = drafts.filter((draft) => draft.sub_kind === SUB_KIND.PENDING_QC && draft.id !== null)
  for (const draft of legacyPending) rows.push({ kind: SUB_KIND.PENDING_QC, draft })
  for (const kind of SITE_BUCKET_KINDS) {
    const members = drafts.filter((draft) => draft.sub_kind === kind)
    const saved = members.filter((draft) => draft.id !== null)
    const fresh = members.find((draft) => draft.id === null && !draft.removed)
    if (saved.length === 0) {
      rows.push({ kind, draft: fresh ?? members[0] })
      continue
    }
    for (const draft of saved) rows.push({ kind, draft })
    if (fresh) rows.push({ kind, draft: fresh })
  }
  return rows
}

/**
 * Ngăn riêng của kho trong hộp Thêm / sửa kho (bao-CR-810 rút gọn kho con, bản phác 16/12 khung 3): ba công tắc cố định Lỗi, Chờ
 * hủy, Giữ hộ, mỗi ngăn chỉ đổi được tên. Ngăn còn hàng không tắt được (công tắc mờ, rê chuột ra lý do). Thay cho bảng kho con
 * nhiều dòng cũ (thứ tự, mã, loại, *Nhận phân loại hàng*, mã kế toán riêng).
 */
export function SubWarehouseEditor({ drafts, onChange, canCreate = true }: SubWarehouseEditorProps) {
  const rows = buildRows(drafts)
  const rename = (key: string, name: string) =>
    onChange(drafts.map((draft) => (draft.key === key ? { ...draft, name } : draft)))

  return (
    <div className="divide-y rounded-md border">
      {rows.map(({ kind, draft }, index) => {
        const on = Boolean(draft && isDraftOn(draft))
        const locked = on && draft !== undefined && hasStock(draft)
        //  Bật một ngăn chưa từng có là tạo kho con mới: cần quyền tạo. Bật lại ngăn cũ đã tắt chỉ là sửa.
        const blockedOn = !on && !draft && !canCreate
        const lockReason = locked && draft ? describeLockedBucket(draft) : blockedOn ? 'Cần quyền thêm kho để bật ngăn mới' : undefined
        const label = SUB_KIND_STYLE[kind].label
        return (
          <div
            key={draft?.key ?? `kind-${kind}-${index}`}
            className="grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-3 gap-y-2 px-3 py-2.5 sm:grid-cols-[auto_minmax(0,14rem)_minmax(0,1fr)_auto]"
          >
            {/* Công tắc mờ không nhận rê chuột nên `title` đặt ở khung bọc. */}
            <span title={lockReason}>
              <Switch
                checked={on}
                disabled={locked || blockedOn}
                aria-label={on ? `Tắt ngăn ${label}` : `Bật ngăn ${label}`}
                onCheckedChange={(next) => onChange(toggleBucketDraft(drafts, kind, next, draft?.key))}
              />
            </span>
            <div className="min-w-0">
              <SubKindBadge kind={kind} />
              <div className="mt-0.5 text-xs text-muted-foreground">{BUCKET_DESCRIPTION[kind]}</div>
            </div>
            <div className="col-span-2 sm:col-span-1">
              <Input
                value={on && draft ? draft.name : ''}
                placeholder={on ? label : 'Bật để đặt tên'}
                disabled={!on}
                aria-label={`Tên ngăn ${label}`}
                className="h-8"
                onKeyDown={blockEnter}
                onChange={(event) => draft && rename(draft.key, event.target.value)}
              />
              <div className="mt-0.5 text-[11px] text-muted-foreground">
                {on ? 'Tên hiện trên màn (đổi được)' : 'Ngăn đang tắt'}
              </div>
            </div>
            <div className={cn('col-span-2 text-xs text-muted-foreground sm:col-span-1 sm:text-right', locked && 'text-foreground')}>
              {describeState(draft)}
            </div>
          </div>
        )
      })}
    </div>
  )
}
