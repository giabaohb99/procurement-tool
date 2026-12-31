import { Boxes, ListPlus, Plus } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { FormCard } from '@/shared/ui/form-card'
import type { OrderDraftController } from '../hooks/use-order-draft'
import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'
import { OrderDraftLineDialog } from './order-draft-line-dialog'
import { OrderFormLinesTable, type LinePriceAccess } from './order-form-lines-table'
import { WaitingLinePicker } from './waiting-line-picker'

/**
 * Thẻ *Sản phẩm* gõ được, dùng chung cho trang tạo và trang chi tiết của đơn nháp (plan điều 60, 67). Một đơn có cả dòng
 * từ yêu cầu lẫn sản phẩm ngoài yêu cầu được.
 */
export function OrderDraftLinesCard({
  draft,
  price,
  order,
  onPatchDates,
}: {
  draft: OrderDraftController
  price: LinePriceAccess
  /** Đơn đã lưu; trang tạo thì chưa có. */
  order?: ProductionOrderDetail
  onPatchDates?: (patch: OrderDatesPatch) => Promise<unknown>
}) {
  const { lines } = draft.values
  const [openKey, setOpenKey] = useState<string | null>(null)
  const [picking, setPicking] = useState(false)
  //  Theo khóa dòng chứ không theo thứ tự: bỏ hay thêm dòng khác thì hộp vẫn trỏ đúng dòng.
  const openIndex = lines.findIndex((line) => line.key === openKey)

  /** Dòng đã lưu thì hỏi trước khi bỏ; dòng mới thêm chưa lưu thì bỏ luôn (A1 chốt L28). */
  const removeLine = async (index: number) => {
    const line = lines[index]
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
        lines={lines}
        price={price}
        hintContext={draft.hintContext}
        errors={draft.lineErrors}
        onChangeLine={draft.changeLine}
        onRemoveLine={(index) => void removeLine(index)}
        onDuplicateLine={draft.duplicateLine}
        onOpenLine={(index) => setOpenKey(lines[index].key)}
        actions={
          <>
            <Button type="button" variant="outline" size="sm" onClick={() => setPicking(true)}>
              <ListPlus className="size-4" />
              Thêm từ yêu cầu đang chờ
            </Button>
            <Button type="button" variant="outline" size="sm" onClick={draft.addLine}>
              <Plus className="size-4" />
              Thêm sản phẩm ngoài yêu cầu
            </Button>
          </>
        }
      />
      <OrderDraftLineDialog
        line={openIndex >= 0 ? lines[openIndex] : null}
        lineNumber={openIndex + 1}
        order={order}
        price={price}
        onPatchDates={onPatchDates}
        onApply={(line) => draft.changeLine(openIndex, line)}
        onClose={() => setOpenKey(null)}
      />
      <WaitingLinePicker
        open={picking}
        usedLineIds={new Set(lines.map((line) => line.request_line_id).filter((id): id is number => id != null))}
        processorId={draft.values.processorId}
        onAdd={draft.addRequestLines}
        onClose={() => setPicking(false)}
      />
    </FormCard>
  )
}
