import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import type { AttributeRow } from '../config/attribute-columns'
import { useAttributeMutations } from '../hooks/use-attributes'
import { getSampleText, getSampleOptions, isChoiceAttribute } from '../utils/attribute-display'
import { AttributeOptionQuickAdd } from './attribute-option-quick-add'

const CHIP = 'rounded-md border bg-background px-2 py-0.5 text-[13px]'

/** Ô *Lựa chọn* của danh sách: vài thẻ hay dùng, số còn lại, và nút + thêm ngay không cần mở trang (duoc-CR-886). */
export function AttributeSampleCell({ attribute }: { attribute: AttributeRow }) {
  const { can } = usePermission()
  const { addOption } = useAttributeMutations()
  if (!isChoiceAttribute(attribute)) return <span className="text-muted-foreground">{getSampleText(attribute)}</span>

  const { names, rest } = getSampleOptions(attribute)
  const add = async (label: string) => {
    try {
      await addOption.mutateAsync({ id: attribute.id, label })
      toast.success(`Đã thêm "${label}" vào ${attribute.name}`)
      return true
    } catch {
      return false
    }
  }
  return (
    <span className="flex flex-wrap items-center gap-1.5">
      {names.map((name) => <span key={name} className={CHIP}>{name}</span>)}
      {rest > 0 && <span className="px-1 text-[13px] text-muted-foreground">+{rest}</span>}
      {attribute.is_active && can('product', 'write') && <AttributeOptionQuickAdd attribute={attribute} onAdd={add} />}
    </span>
  )
}
