import { useRef, useState } from 'react'
import { Plus, Save, Trash2 } from 'lucide-react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Skeleton } from '@/shared/ui/skeleton'
import { Switch } from '@/shared/ui/switch'
import { useAttributeOptions, useSaveAttributeOptions } from '../hooks/use-item-master'
import type { AttributeOption } from '../types/item-master'

interface AttributeOptionsEditorProps {
  attributeId: number
}

/**
 * Tab "Giá trị chọn" của một thuộc tính kiểu chọn (màu, chất liệu, hình dạng...). Người khai chọn từ đây thay vì gõ tự do,
 * nên sổ không còn lệch *Có* / *có* / *x*. Giá trị đã có mã hàng dùng mà bị bỏ thì máy chủ chỉ chuyển sang ngưng dùng.
 */
export function AttributeOptionsEditor({ attributeId }: AttributeOptionsEditorProps) {
  const { data, isLoading } = useAttributeOptions(attributeId)
  if (isLoading || !data) return <Skeleton className="h-40 w-full" />
  return <OptionsBody key={JSON.stringify(data.items)} attributeId={attributeId} initial={data.items} />
}

function OptionsBody({ attributeId, initial }: { attributeId: number; initial: AttributeOption[] }) {
  const { can } = usePermission()
  const editable = can('item_group', 'write')
  const [rows, setRows] = useState<AttributeOption[]>(initial)
  const save = useSaveAttributeOptions(attributeId)
  const savingRef = useRef(false)
  const dirty = JSON.stringify(rows) !== JSON.stringify(initial)
  const blank = rows.some((r) => !r.value.trim())

  const patch = (index: number, change: Partial<AttributeOption>) =>
    setRows((prev) => prev.map((r, i) => (i === index ? { ...r, ...change } : r)))
  const submit = () => {
    if (savingRef.current || blank) return
    savingRef.current = true
    const payload = rows.map((r, i) => ({ ...r, value: r.value.trim(), sort_order: (i + 1) * 10 }))
    save.mutate(payload, { onSettled: () => (savingRef.current = false) })
  }

  return (
    <div className="space-y-3">
      <div className="overflow-x-auto rounded-md border">
        <div className="grid min-w-[560px] grid-cols-[3rem_1fr_8rem_7rem_3rem] items-center gap-2 border-b bg-muted/40 px-3 py-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          <span>#</span>
          <span>Giá trị</span>
          <span>Mã viết tắt</span>
          <span>Đang dùng</span>
          <span />
        </div>
        {rows.length === 0 && (
          <p className="px-3 py-6 text-center text-sm text-muted-foreground">Chưa có giá trị chọn nào.</p>
        )}
        {rows.map((r, i) => (
          <div
            key={r.id || `new-${i}`}
            className="grid min-w-[560px] grid-cols-[3rem_1fr_8rem_7rem_3rem] items-center gap-2 border-b px-3 py-1.5 last:border-b-0"
          >
            <span className="text-sm text-muted-foreground">{i + 1}</span>
            {editable ? (
              <Input
                aria-label={`Giá trị ${i + 1}`}
                value={r.value}
                maxLength={100}
                onChange={(e) => patch(i, { value: e.target.value })}
              />
            ) : (
              <span className="text-sm">{r.value}</span>
            )}
            {editable ? (
              <Input
                aria-label={`Mã viết tắt ${i + 1}`}
                value={r.short_code}
                maxLength={10}
                onChange={(e) => patch(i, { short_code: e.target.value })}
              />
            ) : (
              <span className="text-sm">{r.short_code || '—'}</span>
            )}
            <Switch
              aria-label={`Đang dùng: ${r.value}`}
              checked={r.is_active}
              disabled={!editable}
              onCheckedChange={(v) => patch(i, { is_active: v })}
            />
            {editable ? (
              <Button
                type="button"
                size="icon-xs"
                variant="ghost"
                aria-label={`Bỏ ${r.value}`}
                onClick={() => setRows((prev) => prev.filter((_, j) => j !== i))}
              >
                <Trash2 className="text-destructive" />
              </Button>
            ) : (
              <span />
            )}
          </div>
        ))}
      </div>
      {editable && (
        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            variant="outline"
            onClick={() =>
              setRows((prev) => [...prev, { id: 0, value: '', short_code: '', sort_order: 0, is_active: true }])
            }
          >
            <Plus />
            Thêm giá trị
          </Button>
          <Button type="button" onClick={submit} disabled={!dirty || blank || save.isPending}>
            <Save />
            Lưu giá trị chọn
          </Button>
          {blank && <span className="text-xs text-destructive">Có dòng giá trị đang trống</span>}
        </div>
      )}
    </div>
  )
}
