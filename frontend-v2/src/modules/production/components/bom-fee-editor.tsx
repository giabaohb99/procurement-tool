import { Pencil } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { formatMoney } from '@/shared/utils/format-money'
import { cn } from '@/shared/utils/cn'
import { useSaveBomFees } from '../hooks/use-bom-cost'
import type { BomCost, BomCostFee } from '../types/bom-cost'

const MAX_FEE = 1_000_000_000

function feeText(fee: BomCostFee): string {
  if (fee.amount !== null) return `${formatMoney(fee.amount)} đ`
  return fee.status === 'missing' ? 'Chưa có tiền' : 'Chưa nhập'
}

/** Ba loại phí gia công của bản (tiền cho 1 đơn vị đầu ra): xem, và nhập tại chỗ khi có quyền. Ô để trống là chưa có phí đó. */
export function BomFeeEditor({ cost, canEdit }: { cost: BomCost; canEdit: boolean }) {
  const [draft, setDraft] = useState<Record<number, number> | null>(null)
  const save = useSaveBomFees(cost.bom_id)
  const saving = useRef(false)

  const submit = async () => {
    if (!draft || saving.current) return
    const items = cost.fees
      .filter((f) => (draft[f.fee_role] ?? 0) !== Number(f.entered ?? 0))
      .map((f) => ({ fee_role: f.fee_role, amount: draft[f.fee_role] || null }))
    if (items.length === 0) return setDraft(null)
    saving.current = true
    try {
      await save.mutateAsync(items)
      toast.success('Đã lưu phí gia công')
      setDraft(null)
    } catch (error) {
      toast.error(extractErrorMessage(error))
    } finally {
      saving.current = false
    }
  }

  return (
    <div className="space-y-1.5">
      <div className="flex min-h-7 items-center justify-between gap-2">
        <div className="flex items-center gap-1">
          <span className="text-sm font-medium">Phí gia công</span>
          {canEdit && !draft && (
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="h-7 gap-1 px-2 text-xs text-primary"
              onClick={() => setDraft(Object.fromEntries(cost.fees.map((f) => [f.fee_role, Number(f.entered ?? 0)])))}
            >
              <Pencil className="size-3" aria-hidden />
              {cost.has_fee ? 'Sửa phí' : 'Nhập phí'}
            </Button>
          )}
        </div>
        {cost.has_fee && !draft && <span className="text-sm font-medium tabular-nums">{formatMoney(cost.fees_total)} đ</span>}
      </div>
      {cost.fees.map((fee) => (
        <div key={fee.fee_role} className="flex min-h-6 items-center justify-between gap-3 text-[13px]">
          <Label htmlFor={`bom-fee-${cost.bom_id}-${fee.fee_role}`} className="text-[13px] font-normal text-foreground/80">{fee.label}</Label>
          {draft ? (
            <div className="relative w-36">
              <NumberInput
                id={`bom-fee-${cost.bom_id}-${fee.fee_role}`}
                className="h-8 pr-6 text-right"
                value={draft[fee.fee_role] ?? 0}
                maxDecimals={2}
                max={MAX_FEE}
                placeholder="Chưa có"
                onChange={(value) => setDraft((old) => ({ ...old, [fee.fee_role]: value }))}
              />
              <span className="pointer-events-none absolute inset-y-0 right-2 flex items-center text-xs text-muted-foreground">đ</span>
            </div>
          ) : (
            <span className={cn('tabular-nums', fee.status === 'missing' && 'text-warning', fee.status === 'none' && 'text-muted-foreground')}>
              {feeText(fee)}
            </span>
          )}
        </div>
      ))}
      {draft && (
        <div className="space-y-2 pt-1">
          <p className="text-xs text-muted-foreground">Tiền cho 1 {cost.unit_name}, chưa VAT.</p>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="outline" size="sm" className="h-8" disabled={save.isPending} onClick={() => setDraft(null)}>Hủy</Button>
            <Button type="button" size="sm" className="h-8" disabled={save.isPending} onClick={() => void submit()}>
              {save.isPending ? 'Đang lưu…' : 'Lưu'}
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}
