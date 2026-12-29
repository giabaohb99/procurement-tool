import { Boxes, Plus } from 'lucide-react'

import { Button } from '@/shared/ui/button'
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
  return (
    <FormCard title="Sản phẩm" icon={Boxes}>
      <OrderFormLinesTable
        lines={draft.values.lines}
        free={draft.free}
        hintContext={draft.hintContext}
        errors={draft.lineErrors}
        onChangeLine={draft.changeLine}
        onRemoveLine={draft.removeLine}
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
