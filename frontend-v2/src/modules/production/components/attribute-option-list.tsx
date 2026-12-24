import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Input } from '@/shared/ui/input'
import { stripDiacritics } from '@/shared/utils/vn-text'
import { useAttributeMutations } from '../hooks/use-attributes'
import type { AttributeDetail, AttributeOption } from '../types/attribute'
import { AttributeNameDialog } from './attribute-name-dialog'
import { AttributeOptionMergeDialog } from './attribute-option-merge-dialog'
import { AttributeOptionChip } from './attribute-option-chip'

type OpenDialog = { kind: 'rename' | 'merge'; option: AttributeOption }

interface AttributeOptionListProps {
  attribute: AttributeDetail
  /** Mở danh sách mã đang dùng một lựa chọn. */
  onOpenOption: (optionId: number) => void
}

/**
 * Danh sách lựa chọn của thuộc tính kiểu *chọn một* (duoc-CR-886). Một ô vừa để tìm vừa để thêm: gõ chữ chưa có thì nút *Thêm* sáng, nên
 * người dùng luôn thấy lựa chọn gần giống trước khi tạo thêm một bản trùng. Thêm cần `product.write`, còn lại cần `product.approve`.
 */
export function AttributeOptionList({ attribute, onOpenOption }: AttributeOptionListProps) {
  const { can } = usePermission()
  const canManage = can('product', 'approve')
  const canAdd = can('product', 'write') && attribute.is_active
  const once = useSingleFlight()
  const { addOption, updateOption, removeOption } = useAttributeMutations()
  const [text, setText] = useState('')
  const [dialog, setDialog] = useState<OpenDialog | null>(null)

  const needle = stripDiacritics(text.trim())
  //  Dùng nhiều đứng trước; mấy cách ghi lẻ tẻ cần gộp dồn xuống dưới, muốn gom chúng lại thì gõ tìm.
  const shown = useMemo(
    () => attribute.options
      .filter((o) => stripDiacritics(o.label).includes(needle))
      .sort((a, b) => (b.product_count ?? 0) - (a.product_count ?? 0) || a.label.localeCompare(b.label, 'vi', { numeric: true }) || a.id - b.id),
    [attribute.options, needle],
  )
  const exists = attribute.options.some((o) => stripDiacritics(o.label.trim()) === needle)
  const canSubmit = canAdd && needle !== '' && !exists

  const run = (task: () => Promise<unknown>) =>
    once(async () => {
      try {
        await task()
      } catch {
        //  Câu lỗi của máy chủ đã hiện ở thông báo chung.
      }
    })
  const add = () =>
    run(async () => {
      if (!canSubmit) return
      await addOption.mutateAsync({ id: attribute.id, label: text.trim() })
      setText('')
    })
  const remove = (option: AttributeOption) =>
    run(async () => {
      if (await confirm({ title: 'Xóa lựa chọn', message: `Xóa "${option.label}"?`, confirmLabel: 'Xóa' })) {
        await removeOption.mutateAsync({ id: attribute.id, optionId: option.id })
      }
    })

  return (
    <Card className="gap-4 p-4 max-md:gap-3 max-md:p-3">
      <form
        className="flex gap-2 md:max-w-lg"
        onSubmit={(e) => {
          e.preventDefault()
          void add()
        }}
      >
        <Input maxLength={100} value={text} onChange={(e) => setText(e.target.value)} aria-label="Tìm hoặc thêm lựa chọn"
          placeholder={canAdd ? 'Gõ lựa chọn rồi nhấn Enter để thêm' : 'Tìm lựa chọn…'} />
        {canAdd && <Button type="submit" variant="outline" disabled={!canSubmit || addOption.isPending}><Plus />Thêm</Button>}
      </form>
      {canAdd && needle !== '' && <p className="-mt-2 text-xs text-muted-foreground">{exists ? 'Đã có lựa chọn này.' : shown.length > 0 ? 'Có lựa chọn gần giống bên dưới, xem trước khi thêm.' : 'Chưa có, nhấn Enter để thêm.'}</p>}
      {shown.length > 0 ? (
        <ul className="flex flex-wrap gap-2">
          {shown.map((option) => (
            <li key={option.id} className="max-w-full">
              <AttributeOptionChip
                option={option}
                onOpen={() => onOpenOption(option.id)}
                canManage={canManage}
                onRename={() => setDialog({ kind: 'rename', option })}
                onMerge={() => setDialog({ kind: 'merge', option })}
                onToggle={() => void run(() => updateOption.mutateAsync({ id: attribute.id, optionId: option.id, patch: { is_active: !option.is_active } }))}
                onRemove={() => void remove(option)}
              />
            </li>
          ))}
        </ul>
      ) : (
        <p className="py-4 text-sm text-muted-foreground">
          {needle ? `Chưa có lựa chọn nào giống "${text.trim()}".` : 'Chưa có lựa chọn nào.'}
        </p>
      )}
      {dialog?.kind === 'rename' && (
        <AttributeNameDialog title="Đổi tên lựa chọn" description="Mọi mã đang dùng lựa chọn này hiện theo tên mới." label="Tên lựa chọn" current={dialog.option.label}
          onSave={(label) => updateOption.mutateAsync({ id: attribute.id, optionId: dialog.option.id, patch: { label } })}
          onClose={() => setDialog(null)} />
      )}
      {dialog?.kind === 'merge' && <AttributeOptionMergeDialog attribute={attribute} source={dialog.option} onClose={() => setDialog(null)} />}
    </Card>
  )
}
