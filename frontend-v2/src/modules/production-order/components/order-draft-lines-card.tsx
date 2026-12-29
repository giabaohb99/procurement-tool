import { Boxes, Plus } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { FormCard } from '@/shared/ui/form-card'
import type { OrderDraftController } from '../hooks/use-order-draft'
import { OrderFormLinesTable } from './order-form-lines-table'

/** Thẻ *Sản phẩm* gõ được, dùng chung cho trang tạo và trang chi tiết của đơn nháp (plan điều 60). */
export function OrderDraftLinesCard({
  draft,
  onOpenLine,
}: {
  draft: OrderDraftController
  /** Mở popup dòng; trang tạo chưa có dòng nào được lưu nên không truyền. */
  onOpenLine?: (lineId: number) => void
}) {
  /** Dòng đã lưu thì hỏi trước khi bỏ; dòng mới thêm chưa lưu thì bỏ luôn (A1 chốt L28). */
  const removeLine = async (index: number) => {
    const line = draft.values.lines[index]
    if (line.id !== null) {
      const ok = await confirm({
        title: `Bỏ dòng ${index + 1}${line.product_code && `: ${line.product_code}`}?`,
        message: 'Dòng này đã lưu trên đơn. Bấm Lưu ở đầu trang thì dòng mới bị bỏ hẳn.',
        confirmLabel: 'Bỏ dòng',
        cancelLabel: 'Giữ lại',
      })
      if (!ok) return
    }
    draft.removeLine(line.key)
  }

  return (
    <FormCard title="Sản phẩm" icon={Boxes}>
      <OrderFormLinesTable
        lines={draft.values.lines}
        free={draft.free}
        hintContext={draft.hintContext}
        errors={draft.lineErrors}
        onChangeLine={draft.changeLine}
        onRemoveLine={(index) => void removeLine(index)}
        onDuplicateLine={draft.duplicateLine}
        onOpenLine={onOpenLine}
        actions={
          draft.free ? (
            <Button type="button" variant="outline" size="sm" onClick={draft.addLine}>
              <Plus className="size-4" />
              Thêm SP
            </Button>
          ) : undefined
        }
      />
    </FormCard>
  )
}
