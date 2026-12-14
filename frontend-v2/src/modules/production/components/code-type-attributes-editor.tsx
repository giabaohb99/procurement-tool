import { useMemo, useRef, useState } from 'react'
import { ArrowDown, ArrowUp, Save, Trash2 } from 'lucide-react'

import { usePermission } from '@/core/authorization/use-permission'
import { ATTRIBUTE_DATA_TYPE, labelOf } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import {
  useAttributeCatalog,
  useCodeTypeAttributes,
  useSaveCodeTypeAttributes,
} from '../hooks/use-item-master'
import type { TypeAttribute, TypeAttributeInput } from '../types/item-master'

type Row = TypeAttributeInput & { name: string; code: string; data_type: number }

function toRows(items: TypeAttribute[]): Row[] {
  return items.map((it) => ({
    attribute_id: it.attribute_id,
    name: it.name,
    code: it.code,
    data_type: it.data_type,
    is_required: it.is_required,
    is_identity: it.is_identity,
    sort_order: it.sort_order,
    section: it.section ?? '',
  }))
}

interface CodeTypeAttributesEditorProps {
  typeId: number
}

/**
 * Tab "Bộ thuộc tính" của một loại mã: ô nào hiện trên form mã hàng, theo thứ tự nào, ô nào bắt buộc, ô nào là
 * **thuộc tính định danh** (máy chủ dùng để chặn khai trùng mã). Bỏ một thuộc tính khỏi loại không xóa giá trị đã lưu.
 */
export function CodeTypeAttributesEditor({ typeId }: CodeTypeAttributesEditorProps) {
  const { data, isLoading } = useCodeTypeAttributes(typeId)
  if (isLoading || !data) return <Skeleton className="h-40 w-full" />
  //  `key` dựng lại trình sửa mỗi khi dữ liệu máy chủ đổi (sau khi lưu) — không đồng bộ state bằng effect.
  return (
    <EditorBody key={JSON.stringify(data.items)} typeId={typeId} initial={toRows(data.items)} />
  )
}

function EditorBody({ typeId, initial }: { typeId: number; initial: Row[] }) {
  const { can } = usePermission()
  const editable = can('item_group', 'write')
  const [rows, setRows] = useState<Row[]>(initial)
  const catalog = useAttributeCatalog()
  const save = useSaveCodeTypeAttributes(typeId)
  //  Chặn bấm đúp: `isPending` chỉ đúng ở lượt render sau.
  const savingRef = useRef(false)

  const dirty = JSON.stringify(rows) !== JSON.stringify(initial)
  const options = useMemo(() => {
    const used = new Set(rows.map((r) => r.attribute_id))
    return (catalog.data?.items ?? [])
      .filter((a) => !used.has(a.id))
      .map((a) => ({
        value: String(a.id),
        label: `${a.name} (${labelOf(ATTRIBUTE_DATA_TYPE, String(a.data_type))}${a.unit_label ? `, ${a.unit_label}` : ''})`,
      }))
  }, [catalog.data, rows])
  //  Gợi ý tên nhóm đã gõ ở các dòng khác, để cùng một nhóm không bị gõ thành hai cách.
  const sectionNames = useMemo(
    () => [...new Set(rows.map((r) => (r.section ?? '').trim()).filter(Boolean))],
    [rows],
  )

  const patch = (index: number, change: Partial<Row>) =>
    setRows((prev) => prev.map((r, i) => (i === index ? { ...r, ...change } : r)))
  const move = (index: number, step: -1 | 1) =>
    setRows((prev) => {
      const next = [...prev]
      const target = index + step
      if (target < 0 || target >= next.length) return prev
      ;[next[index], next[target]] = [next[target], next[index]]
      return next
    })
  const add = (value: string) => {
    const attr = catalog.data?.items.find((a) => String(a.id) === value)
    if (!attr) return
    setRows((prev) => [
      ...prev,
      {
        attribute_id: attr.id,
        name: attr.name,
        code: attr.code,
        data_type: attr.data_type,
        is_required: false,
        is_identity: false,
        sort_order: 0,
        section: prev.at(-1)?.section ?? '',
      },
    ])
  }
  const submit = () => {
    if (savingRef.current) return
    savingRef.current = true
    const items = rows.map((r, i) => ({
      attribute_id: r.attribute_id,
      is_required: r.is_required,
      is_identity: r.is_identity,
      sort_order: (i + 1) * 10,
      section: (r.section ?? '').trim(),
    }))
    save.mutate(items, { onSettled: () => (savingRef.current = false) })
  }

  return (
    <div className="space-y-3">
      <p className="text-sm text-muted-foreground">
        Thứ tự ở đây là thứ tự ô trên form mã hàng. <b>Định danh</b> = khi mọi ô định danh của hai
        mã cùng loại trùng nhau, hệ chặn không cho lưu mã thứ hai (khai trùng). <b>Nhóm hiển thị</b>{' '}
        chia khối Thuộc tính trên trang sản phẩm thành từng nhóm (vd Thương hiệu và pháp lý); để
        trống thì không chia.
      </p>
      <datalist id={`code-type-sections-${typeId}`}>
        {sectionNames.map((s) => (
          <option key={s} value={s} />
        ))}
      </datalist>
      <div className="overflow-x-auto rounded-md border">
        <div className="grid min-w-[840px] grid-cols-[3rem_1fr_9rem_12rem_6rem_6rem_7rem] items-center gap-2 border-b bg-muted/40 px-3 py-2 text-xs font-semibold tracking-wider text-muted-foreground uppercase">
          <span>#</span>
          <span>Thuộc tính</span>
          <span>Kiểu</span>
          <span>Nhóm hiển thị</span>
          <span className="text-center">Bắt buộc</span>
          <span className="text-center">Định danh</span>
          <span />
        </div>
        {rows.length === 0 && (
          <p className="px-3 py-6 text-center text-sm text-muted-foreground">
            Loại mã này chưa có thuộc tính nào.
          </p>
        )}
        {rows.map((r, i) => (
          <div
            key={r.attribute_id}
            className="grid min-w-[840px] grid-cols-[3rem_1fr_9rem_12rem_6rem_6rem_7rem] items-center gap-2 border-b px-3 py-1.5 text-sm last:border-b-0"
          >
            <span className="text-muted-foreground">{i + 1}</span>
            <span className="font-medium">
              {r.name} <span className="text-xs text-muted-foreground">{r.code}</span>
            </span>
            <span>{labelOf(ATTRIBUTE_DATA_TYPE, String(r.data_type))}</span>
            {editable ? (
              <Input
                aria-label={`Nhóm hiển thị: ${r.name}`}
                className="h-8"
                maxLength={50}
                list={`code-type-sections-${typeId}`}
                placeholder="Không chia nhóm"
                value={r.section ?? ''}
                onChange={(e) => patch(i, { section: e.target.value })}
              />
            ) : (
              <span className="truncate text-muted-foreground">{r.section || '—'}</span>
            )}
            <span className="flex justify-center">
              <Checkbox
                aria-label={`Bắt buộc: ${r.name}`}
                checked={r.is_required}
                disabled={!editable}
                onCheckedChange={(v) => patch(i, { is_required: v === true })}
              />
            </span>
            <span className="flex justify-center">
              <Checkbox
                aria-label={`Định danh: ${r.name}`}
                checked={r.is_identity}
                disabled={!editable}
                onCheckedChange={(v) => patch(i, { is_identity: v === true })}
              />
            </span>
            {editable ? (
              <span className="flex justify-end gap-1">
                <Button
                  type="button"
                  size="icon-xs"
                  variant="ghost"
                  aria-label="Lên"
                  onClick={() => move(i, -1)}
                >
                  <ArrowUp />
                </Button>
                <Button
                  type="button"
                  size="icon-xs"
                  variant="ghost"
                  aria-label="Xuống"
                  onClick={() => move(i, 1)}
                >
                  <ArrowDown />
                </Button>
                <Button
                  type="button"
                  size="icon-xs"
                  variant="ghost"
                  aria-label={`Bỏ ${r.name}`}
                  onClick={() => setRows((prev) => prev.filter((_, j) => j !== i))}
                >
                  <Trash2 className="text-destructive" />
                </Button>
              </span>
            ) : (
              <span />
            )}
          </div>
        ))}
      </div>
      {editable && (
        <div className="flex flex-wrap items-center gap-2">
          <div className="w-80">
            <SearchSelect
              value=""
              options={options}
              placeholder="Thêm thuộc tính…"
              searchPlaceholder="Gõ tên thuộc tính…"
              ariaLabel="Thêm thuộc tính vào loại mã"
              onChange={add}
            />
          </div>
          <Button type="button" onClick={submit} disabled={!dirty || save.isPending}>
            <Save />
            Lưu bộ thuộc tính
          </Button>
          {dirty && <span className="text-xs text-muted-foreground">Có thay đổi chưa lưu</span>}
        </div>
      )}
    </div>
  )
}
