import { ArrowDown, ArrowUp, ChevronDown, ChevronRight, Lock, Plus, Trash2, Undo2 } from 'lucide-react'
import { Fragment, useState, type KeyboardEvent } from 'react'

import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { SUB_KIND_ORDER, SUB_KIND_STYLE, subKindStyle } from '../config/sub-warehouse-kind-style'
import { describeSubStock } from '../utils/site-stock'
import { createSubDraft, moveDraft, suggestSubCode, type SubWarehouseDraft } from '../utils/sub-warehouse-draft'
import { SubKindBadge } from './sub-kind-badge'

interface SubWarehouseEditorProps {
  siteCode: string
  /** Mã kế toán, mã liên kết của kho vật lý: hiện mờ trong ô kho con còn trống (trống thì dùng của kho vật lý). */
  siteMisaCode: string
  siteAlias: string
  drafts: SubWarehouseDraft[]
  onChange: (drafts: SubWarehouseDraft[]) => void
  /** Danh mục phân loại hàng cho ô *Nhận phân loại hàng* (tên bày dạng thẻ, không bày id). */
  itemGroups: { id: number; name: string; code?: string }[]
  /**
   * Bảng của hộp *Thêm kho*: chưa có tồn, chưa có phiếu; không có dòng mở rộng mã kế toán / mã liên kết vì thân tạo kho
   * (`SiteSubIn`) không nhận hai mã đó, sửa sau khi tạo.
   */
  isNew?: boolean
  /** Có nút *Thêm kho con* (kho đã có cần `warehouse.create`, rà phần B N1). */
  canCreate?: boolean
  /** Có nút xóa ở dòng ĐÃ LƯU (cần `warehouse.delete`); dòng mới chưa lưu luôn bỏ được. */
  canDelete?: boolean
}

function formatCounted(counted: boolean | undefined): string {
  if (counted === undefined) return ''
  return counted ? 'Có' : 'Không'
}

/** Enter trong ô của bảng con không được lưu cả hộp thoại (bẫy biểu mẫu thứ hai). */
function blockEnter(event: KeyboardEvent<HTMLInputElement>) {
  if (event.key === 'Enter') event.preventDefault()
}

/**
 * Bảng kho con trong hộp thoại Thêm / sửa kho (màn 4). Mỗi dòng: thứ tự, tên cột, mã, loại, phân loại hàng nhận, *tính vào kho
 * tổng* (chữ xám, máy suy từ loại, không sửa), số mã đang có hàng, ngừng dùng / xóa. Mã kế toán, mã liên kết của kho con nằm ở
 * dòng mở rộng (tệp 05 D8); dòng nào đã có hai mã đó thì mở sẵn. Mã để trống ở dòng mới thì máy chủ gợi ý.
 *
 * Kho con đã có phiếu: mã và LOẠI khóa (plan 0.3 mục 2.3), không xóa, chỉ ngừng dùng. Kho con chưa có phiếu thì xóa được.
 */
export function SubWarehouseEditor({
  siteCode,
  siteMisaCode,
  siteAlias,
  drafts,
  onChange,
  itemGroups,
  isNew = false,
  canCreate = true,
  canDelete = true,
}: SubWarehouseEditorProps) {
  const [expanded, setExpanded] = useState<Set<string>>(
    () => new Set(drafts.filter((draft) => draft.misa_code || draft.alias).map((draft) => draft.key)),
  )
  const toggleExpanded = (key: string) =>
    setExpanded((current) => {
      const next = new Set(current)
      if (next.has(key)) next.delete(key)
      else next.add(key)
      return next
    })
  const columnCount = isNew ? 7 : 8
  const groupOptions = itemGroups.map((group) => ({ id: group.id, label: group.name, hint: group.code }))
  const visible = drafts.filter((draft) => !draft.removed)
  const update = (key: string, patch: Partial<SubWarehouseDraft>) =>
    onChange(drafts.map((draft) => (draft.key === key ? { ...draft, ...patch } : draft)))

  const move = (key: string, step: -1 | 1) => {
    //  Đổi chỗ trên danh sách dòng còn hiện rồi ghép lại dòng đã đánh xóa ở cuối (dòng xóa không có thứ tự).
    const index = visible.findIndex((draft) => draft.key === key)
    onChange([...moveDraft(visible, index, step), ...drafts.filter((draft) => draft.removed)])
  }

  const changeKind = (draft: SubWarehouseDraft, kind: number) => {
    const taken = drafts.filter((d) => d.key !== draft.key).map((d) => d.code)
    //  Mã còn trống (hoặc vẫn là mã máy gợi ý lần trước) thì gợi ý mã mới theo loại vừa chọn.
    const previous = suggestSubCode(siteCode, draft.sub_kind, taken)
    const code = !draft.code || draft.code === previous ? suggestSubCode(siteCode, kind, taken) : draft.code
    //  Đổi loại thì cờ *tính vào kho tổng* của máy chủ không còn đúng: bỏ, suy lại theo loại mới.
    update(draft.key, { sub_kind: kind, code, counted: null })
  }

  return (
    <div className="space-y-2">
      <div className="overflow-x-auto rounded-md border">
        <table className="w-full min-w-[980px] text-sm">
          <thead className="bg-row-head text-left text-xs text-row-head-foreground">
            <tr>
              <th className="px-2 py-2 font-semibold">Thứ tự</th>
              <th className="px-2 py-2 font-semibold">Tên cột</th>
              <th className="px-2 py-2 font-semibold">Mã kho con</th>
              <th className="px-2 py-2 font-semibold">Loại</th>
              <th className="px-2 py-2 font-semibold" title="Hàng thuộc các phân loại này về theo ĐMH thì máy nhận vào kho con này">
                Nhận phân loại hàng
              </th>
              <th className="px-2 py-2 font-semibold">Tính vào kho tổng</th>
              {!isNew && <th className="px-2 py-2 font-semibold">Đang có hàng</th>}
              <th className="px-2 py-2 font-semibold" />
            </tr>
          </thead>
          <tbody>
            {visible.map((draft, index) => {
              const style = subKindStyle(draft.sub_kind)
              const locked = draft.has_docs
              const open = !isNew && expanded.has(draft.key)
              return (
                <Fragment key={draft.key}>
                  <tr className={cn('border-t', !draft.is_active && 'text-muted-foreground')}>
                    <td className="px-2 py-1.5 whitespace-nowrap">
                      <span className="mr-1 tabular-nums">{index + 1}</span>
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon"
                        className="size-7"
                        aria-label={`Đưa ${draft.name || 'kho con'} lên`}
                        disabled={index === 0}
                        onClick={() => move(draft.key, -1)}
                      >
                        <ArrowUp className="size-4" />
                      </Button>
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon"
                        className="size-7"
                        aria-label={`Đưa ${draft.name || 'kho con'} xuống`}
                        disabled={index === visible.length - 1}
                        onClick={() => move(draft.key, 1)}
                      >
                        <ArrowDown className="size-4" />
                      </Button>
                    </td>
                    <td className="px-2 py-1.5">
                      <Input
                        aria-label={`Tên cột dòng ${index + 1}`}
                        className="h-8 min-w-36"
                        value={draft.name}
                        onKeyDown={blockEnter}
                        onChange={(event) => update(draft.key, { name: event.target.value })}
                      />
                    </td>
                    <td className="px-2 py-1.5">
                      {locked ? (
                        <span className="inline-flex items-center gap-1 font-mono text-xs" title="Đã có phiếu, mã khóa">
                          <Lock className="size-3.5 text-muted-foreground" />
                          {draft.code}
                        </span>
                      ) : (
                        <Input
                          aria-label={`Mã kho con dòng ${index + 1}`}
                          className="h-8 w-32 font-mono text-xs"
                          placeholder="Máy gợi ý"
                          value={draft.code}
                          onKeyDown={blockEnter}
                          onChange={(event) => update(draft.key, { code: event.target.value })}
                        />
                      )}
                    </td>
                    <td className="px-2 py-1.5">
                      {locked ? (
                        <span className="inline-flex items-center gap-1" title="Đã có phiếu, loại kho con khóa. Muốn đổi thì tạo kho con mới và chuyển hàng bằng phiếu.">
                          <SubKindBadge kind={draft.sub_kind} />
                          <Lock className="size-3.5 text-muted-foreground" aria-label="Loại đã khóa vì kho con đã có phiếu" />
                        </span>
                      ) : (
                        <Select value={String(draft.sub_kind)} onValueChange={(value) => changeKind(draft, Number(value))}>
                          <SelectTrigger className="h-8 w-32" aria-label={`Loại kho con dòng ${index + 1}`}>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {SUB_KIND_ORDER.map((kind) => (
                              <SelectItem key={kind} value={String(kind)}>
                                {SUB_KIND_STYLE[kind].label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      )}
                    </td>
                    <td className="min-w-52 px-2 py-1.5">
                      <MultiPicker
                        value={draft.item_group_ids}
                        onChange={(ids) => update(draft.key, { item_group_ids: ids })}
                        options={groupOptions}
                        placeholder="Chọn phân loại hàng…"
                        searchPlaceholder="Tìm phân loại…"
                        emptyMessage="Không có phân loại nào."
                        chipsInTrigger
                        hideSelectAll
                      />
                    </td>
                    <td className="px-2 py-1.5 text-muted-foreground">{formatCounted(draft.counted ?? style?.countsInTotal)}</td>
                    {!isNew && (
                      <td className="px-2 py-1.5 whitespace-nowrap text-muted-foreground">
                        {draft.id === null ? '' : describeSubStock(draft, formatQuantity)}
                      </td>
                    )}
                    <td className="px-2 py-1.5 whitespace-nowrap">
                      {!isNew && (
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          className="mr-1 size-8"
                          aria-label={`Mã kế toán, mã liên kết dòng ${index + 1}`}
                          aria-expanded={open}
                          title="Mã kho kế toán, mã liên kết của kho con"
                          onClick={() => toggleExpanded(draft.key)}
                        >
                          {open ? <ChevronDown className="size-4" /> : <ChevronRight className="size-4" />}
                        </Button>
                      )}
                      {/* Dòng mới chưa lưu thì xóa hẳn, không có *Ngừng dùng* (máy chủ tạo kho con luôn ở trạng thái đang dùng). */}
                      {draft.id !== null && (
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => update(draft.key, { is_active: !draft.is_active })}
                        >
                          {draft.is_active ? 'Ngừng dùng' : 'Dùng lại'}
                        </Button>
                      )}
                      {!locked && (draft.id === null || canDelete) && (
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          className="ml-1 size-8 text-destructive"
                          aria-label={`Xóa kho con dòng ${index + 1}`}
                          onClick={() =>
                            draft.id === null
                              ? onChange(drafts.filter((d) => d.key !== draft.key))
                              : update(draft.key, { removed: true })
                          }
                        >
                          <Trash2 className="size-4" />
                        </Button>
                      )}
                    </td>
                  </tr>
                  {open && (
                    <tr className="bg-muted/40">
                      <td colSpan={columnCount} className="px-2 py-2">
                        <div className="flex flex-wrap items-end gap-3">
                          <label className="space-y-1 text-xs">
                            <span className="block text-muted-foreground">Mã kho kế toán</span>
                            <Input
                              aria-label={`Mã kho kế toán dòng ${index + 1}`}
                              className="h-8 w-40 text-xs"
                              value={draft.misa_code}
                              placeholder={siteMisaCode}
                              onKeyDown={blockEnter}
                              onChange={(event) => update(draft.key, { misa_code: event.target.value })}
                            />
                          </label>
                          <label className="space-y-1 text-xs">
                            <span className="block text-muted-foreground">Mã liên kết</span>
                            <Input
                              aria-label={`Mã liên kết dòng ${index + 1}`}
                              className="h-8 w-64 text-xs"
                              value={draft.alias}
                              placeholder={siteAlias}
                              onKeyDown={blockEnter}
                              onChange={(event) => update(draft.key, { alias: event.target.value })}
                            />
                          </label>
                          <span className="pb-2 text-xs text-muted-foreground">Trống thì dùng của kho vật lý.</span>
                        </div>
                      </td>
                    </tr>
                  )}
                </Fragment>
              )
            })}
          </tbody>
        </table>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {canCreate && (
          <Button type="button" variant="outline" size="sm" onClick={() => onChange([...drafts, createSubDraft()])}>
            <Plus className="size-4" />
            Thêm kho con
          </Button>
        )}
        {drafts.some((draft) => draft.removed) && (
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={() => onChange(drafts.map((draft) => ({ ...draft, removed: false })))}
          >
            <Undo2 className="size-4" />
            Lấy lại kho con vừa xóa
          </Button>
        )}
        <span className="text-xs text-muted-foreground">
          {isNew
            ? 'Mã để trống thì máy gợi ý (mã kho + Q chờ kiểm, L lỗi, H hủy, G giữ hộ). Mã kho kế toán, mã liên kết của kho con sửa sau khi tạo.'
            : 'Kho con chưa có phiếu thì có nút Xóa; có phiếu rồi chỉ ngừng dùng.'}
        </span>
      </div>
      <p className="text-xs text-muted-foreground">
        Loại kho con: <b>Dùng được</b> (tính vào kho tổng, dùng được) · <b>Chờ kiểm</b> (tính vào kho tổng, chưa dùng được) ·{' '}
        <b>Lỗi</b> (tính vào kho tổng, không dùng được) · <b>Giữ hộ</b> (hàng của người khác: chỉ theo dõi số lượng, không tính,
        không có giá trị) · <b>Hủy</b> (không tính vào kho tổng). <b>Nhận phân loại hàng</b>: hàng thuộc phân loại nào về theo ĐMH thì
        máy nhận vào kho con đó (một phân loại có ở nhiều kho con thì lấy kho con đứng trước; không khớp kho con nào thì thủ kho chọn lúc
        nhận).
      </p>
    </div>
  )
}
