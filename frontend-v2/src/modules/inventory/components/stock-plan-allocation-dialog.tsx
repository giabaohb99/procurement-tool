import { useState } from 'react'
import { Check } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { useStockPlanOptions } from '../hooks/use-finished-stock'
import { useWarehouseOptions } from '../hooks/use-inventory-catalog'
import type { StockPlan, StockPlanAllocation, StockPlanLine } from '../types/finished-stock'
import { buildAllocations, describeLot, slotKey, sumAllocated, toAllocationDraft } from '../utils/finished-stock-rules'
import { ExpiryCell } from './stock-status-pill'

interface StockPlanAllocationDialogProps {
  plan: StockPlan
  busy: boolean
  onApprove: (body: { note: string; allocations: StockPlanAllocation[] }) => void
  onClose: () => void
}

/** Gom các chỗ lấy hàng về từng dòng đơn hàng. */
function groupByOrderLine(lines: StockPlanLine[]) {
  const groups = new Map<number, { line: StockPlanLine; need: number }>()
  for (const ln of lines) {
    const found = groups.get(ln.sales_order_line_id)
    if (found) found.need += ln.qty
    else groups.set(ln.sales_order_line_id, { line: ln, need: ln.qty })
  }
  return [...groups.values()]
}

/**
 * Hộp Điều phối sản xuất duyệt phương án: máy đã chọn sẵn lô gần hết hạn nhất, đổi được số lấy từng lô / kho và kho giao. Tổng
 * mỗi mã phải đúng số Kinh doanh đã chọn, không đủ thì trả lại chứ không tự bớt.
 */
export function StockPlanAllocationDialog({ plan, busy, onApprove, onClose }: StockPlanAllocationDialogProps) {
  const lines = plan.lines ?? []
  const groups = groupByOrderLine(lines)
  const { data: options, isLoading } = useStockPlanOptions(plan.id, true)
  const { data: warehouses } = useWarehouseOptions()
  const [draft, setDraft] = useState(() => toAllocationDraft(lines))
  const [targets, setTargets] = useState<Record<number, string>>(() =>
    Object.fromEntries(lines.map((ln) => [ln.sales_order_line_id, ln.to_warehouse_code])),
  )
  const [note, setNote] = useState('')
  const [dirty, setDirty] = useState(false)
  const warehouseOptions = (warehouses?.items ?? []).map((w) => ({ value: w.code, label: w.code, hint: w.name }))
  const ready = !isLoading && groups.every((g) => sumAllocated(draft[g.line.sales_order_line_id]) === g.need)

  const requestClose = async () => {
    if (dirty && !(await confirm({ title: 'Bỏ thay đổi?', message: 'Các lô đang đổi dở sẽ mất.', confirmLabel: 'Bỏ thay đổi', tone: 'danger' }))) return
    onClose()
  }
  const setQty = (lineId: number, key: string, value: number) => {
    setDraft((d) => ({ ...d, [lineId]: { ...d[lineId], [key]: value } }))
    setDirty(true)
  }

  return (
    <Dialog open onOpenChange={(open) => !open && void requestClose()}>
      <DialogContent
        className="flex max-h-[92vh] w-[960px] max-w-[96vw] flex-col gap-0 p-0 sm:max-w-[96vw]"
        onEscapeKeyDown={(e) => dirty && e.preventDefault()}
        onInteractOutside={(e) => e.preventDefault()}
      >
        <DialogHeader className="border-b px-5 py-3.5">
          <DialogTitle>Duyệt phương án {plan.code}</DialogTitle>
          <DialogDescription>
            Đơn {plan.sales_order_code} · {plan.customer_name}. Máy chọn sẵn lô gần hết hạn nhất, đổi số lấy từng lô nếu cần.
          </DialogDescription>
        </DialogHeader>
        <div className="min-w-0 flex-1 space-y-5 overflow-y-auto px-5 py-4">
          {isLoading && <Skeleton className="h-32 w-full" />}
          {!isLoading &&
            groups.map(({ line, need }) => {
              const lineId = line.sales_order_line_id
              const slots = options?.find((o) => o.product_code === line.product_code)?.slots ?? []
              const got = sumAllocated(draft[lineId])
              return (
                <section key={lineId} className="space-y-2">
                  <div className="flex flex-wrap items-end justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm font-semibold">
                        {line.product_code} <span className="font-normal text-muted-foreground">{line.product_name}</span>
                      </p>
                      <p className={cn('text-sm tabular-nums', got !== need && 'text-destructive')}>
                        Đã chọn {formatQuantity(got) || '0'} / cần {formatQuantity(need)} {line.unit}
                      </p>
                    </div>
                    <div className="w-56 space-y-1">
                      <Label className="text-xs text-muted-foreground">Kho giao</Label>
                      <SearchSelect
                        ariaLabel={`Kho giao ${line.product_code}`}
                        value={targets[lineId] ?? ''}
                        options={warehouseOptions}
                        placeholder="Giao từ kho đang chứa"
                        clearable
                        onChange={(v) => {
                          setTargets((t) => ({ ...t, [lineId]: v }))
                          setDirty(true)
                        }}
                      />
                    </div>
                  </div>
                  <div className="overflow-x-auto rounded-md border">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Số lô</TableHead>
                          <TableHead>Kho</TableHead>
                          <TableHead>Hạn sử dụng</TableHead>
                          <TableHead>Nơi sản xuất</TableHead>
                          <TableHead className="text-right">Còn dùng được</TableHead>
                          <TableHead className="w-36 text-right">Lấy</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {slots.map((s) => {
                          const key = slotKey(s)
                          const value = draft[lineId]?.[key] ?? 0
                          return (
                            <TableRow key={key}>
                              <TableCell className="font-medium">{describeLot(s)}</TableCell>
                              <TableCell>{s.warehouse_code}</TableCell>
                              <TableCell>
                                <ExpiryCell date={s.expiry_date} state={s.expiry_state} />
                              </TableCell>
                              <TableCell className="max-w-56 whitespace-normal">{s.producer_name}</TableCell>
                              <TableCell className="text-right tabular-nums">{formatQuantity(s.free)}</TableCell>
                              <TableCell>
                                <NumberInput
                                  aria-label={`Lấy từ ${describeLot(s)} kho ${s.warehouse_code}`}
                                  className="text-right"
                                  max={s.free}
                                  value={value}
                                  onChange={(v) => setQty(lineId, key, v)}
                                />
                              </TableCell>
                            </TableRow>
                          )
                        })}
                        {slots.length === 0 && (
                          <TableRow>
                            <TableCell colSpan={6} className="text-center text-muted-foreground">
                              Không còn lô nào dùng được cho mã này. Trả lại Kinh doanh để chọn lại.
                            </TableCell>
                          </TableRow>
                        )}
                      </TableBody>
                    </Table>
                  </div>
                </section>
              )
            })}
          <div className="space-y-1.5">
            <Label htmlFor="plan-note">Ghi chú</Label>
            <Textarea id="plan-note" rows={2} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>
        <DialogFooter className="border-t px-5 py-3">
          <Button type="button" variant="outline" onClick={() => void requestClose()}>
            Đóng
          </Button>
          <Button type="button" disabled={busy || !ready} onClick={() => onApprove({ note: note.trim(), allocations: buildAllocations(draft, targets) })}>
            <Check />
            Duyệt và giữ hàng
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
