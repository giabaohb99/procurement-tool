import { CircleAlert, FileSearch, Loader2, TriangleAlert } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { RequiredMark } from '@/shared/ui/required-mark'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { UnitOption } from '../api/stock-catalog-api'
import { showsHeaderField } from '../config/stock-doc-fields'
import { useCreatePoLineDelivery, usePoLines } from '../hooks/use-po-lines'
import type { PoLine, PoLineDelivery } from '../types/po-line'
import type { StockDocHeaderDraft, StockDocLineDraft } from '../types/stock-doc'
import {
  buildPickedLine,
  buildPoHeaderPatch,
  defaultPickQty,
  isSupplierReturn,
  lockedPoId,
  NEW_PO_DELIVERY,
  pickableDeliveries,
  remainingPickQty,
  resolvePickUnit,
  suggestedFactor,
  validatePick,
} from '../utils/po-line-pick'

const PAGE_SIZE = 20

interface PoLinePickerDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  docType: number
  header: StockDocHeaderDraft
  lines: StockDocLineDraft[]
  units: readonly UnitOption[]
  /** Thêm một dòng trỏ lần giao và đặt chứng từ gốc của phiếu là đơn đó. */
  onAdd: (headerPatch: Partial<StockDocHeaderDraft>, line: StockDocLineDraft) => void
}

/**
 * Ô chọn *Theo ĐMH* của phiếu kho (tài liệu Kho 03 mục 5.4): tìm dòng ĐMH cùng công ty với phiếu, chọn một lần giao (hoặc
 * *Lần nhận mới* ở phiếu nhập), gõ số theo đơn vị của dòng đơn; khác đơn vị tồn mà máy không tự đổi được thì hỏi hệ số. Dòng thêm vào phiếu trỏ lần
 * giao, không mang giá — giá ĐMH do máy điền lúc xác nhận. Máy chủ không trả giá nên hộp không có ô giá nào.
 */
export function PoLinePickerDialog({ open, onOpenChange, docType, header, lines, units, onAdd }: PoLinePickerDialogProps) {
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword.trim())
  const [page, setPage] = useState(1)
  const [selected, setSelected] = useState<PoLine | null>(null)
  const [deliveryKey, setDeliveryKey] = useState('')
  const [qty, setQty] = useState(0)
  const [factor, setFactor] = useState(0)
  const [showErrors, setShowErrors] = useState(false)
  const inFlight = useRef(false)

  const returning = isSupplierReturn(docType)
  const locked = lockedPoId(header, lines)
  //  Phiếu đã theo một đơn: lọc đơn đó tại máy chủ (lọc sau phân trang thì trang rỗng mà vẫn còn trang sau).
  const { data, isLoading, isError } = usePoLines(
    { company_id: header.company_id, po_id: locked || undefined, q: debounced || undefined, page, page_size: PAGE_SIZE },
    open,
  )
  const createDelivery = useCreatePoLineDelivery()

  const rows = (data?.items ?? []).filter((row) => !locked || row.po_id === locked)
  const lockedCode = locked ? (header.source_code || `#${locked}`) : ''

  const deliveries = selected ? pickableDeliveries(selected, docType) : []
  const delivery = deliveries.find((d) => String(d.id) === deliveryKey) ?? null
  const isNew = deliveryKey === NEW_PO_DELIVERY
  const poUnit = delivery?.po_unit || selected?.unit || ''
  //  Đơn vị tồn do máy chủ trả (`unit_plan`, cùng cách tính với màn thủ kho): khỏi gọi API mã hàng (đòi `product.read`).
  //  Máy chủ cũ chưa trả thì coi như cùng đơn vị ĐMH (không hỏi hệ số), máy chủ vẫn kiểm lúc xác nhận.
  const serverPlan = delivery?.unit_plan ?? selected?.unit_plan
  const plan = resolvePickUnit(serverPlan?.po_unit || poUnit, serverPlan?.stock_unit ?? '', units, serverPlan?.auto_factor)
  const errors = selected ? validatePick(selected, plan, { qty, factor }, header.warehouse_id, isNew) : []
  if (selected && !deliveryKey) errors.unshift('Chọn lần giao')
  const alreadyOnDoc = delivery !== null && lines.some((l) => l.preserved.source_line_id === delivery.id)

  const choose = (row: PoLine) => {
    const options = pickableDeliveries(row, docType)
    const first = returning ? options[0] : (options.find((d) => remainingPickQty(d) > 0) ?? options[0])
    setSelected(row)
    setDeliveryKey(first ? String(first.id) : returning ? '' : NEW_PO_DELIVERY)
    setQty(defaultPickQty(first ?? null, docType))
    setFactor(suggestedFactor(first?.unit_plan ?? row.unit_plan))
    setShowErrors(false)
  }

  const changeDelivery = (key: string) => {
    const next = deliveries.find((d) => String(d.id) === key) ?? null
    setDeliveryKey(key)
    setQty(defaultPickQty(next, docType))
    setFactor(suggestedFactor(next?.unit_plan ?? selected?.unit_plan))
  }

  const add = async () => {
    setShowErrors(true)
    if (!selected || errors.length || inFlight.current) return
    inFlight.current = true
    try {
      let target: PoLineDelivery | null = delivery
      if (isNew && header.warehouse_id) {
        target = await createDelivery.mutateAsync({ poItemId: selected.po_item_id, warehouseId: header.warehouse_id })
      }
      if (!target) return
      onAdd(
        buildPoHeaderPatch(header, selected, showsHeaderField(docType, 'partner_id')),
        buildPickedLine(selected, target, plan, { qty, factor }),
      )
      toast.success(`Đã thêm ${selected.product_code} theo ${selected.po_code}, lần giao ${target.delivery_no}`)
      setSelected(null)
      setDeliveryKey('')
      setShowErrors(false)
    } catch {
      //  Lỗi tạo lần nhận mới đã có toast chung của `httpClient`; hộp giữ nguyên để chọn lại.
    } finally {
      inFlight.current = false
    }
  }

  const deliveryLabel = (d: PoLineDelivery) => {
    const promised = d.promised_date ? `, hẹn ${formatDate(d.promised_date)}` : ''
    return `Lần ${d.delivery_no} (${d.created_source_label}) · giao ${formatQuantity(d.ship_qty)} ${d.ship_unit || d.po_unit}, đã nhận ${formatQuantity(d.received_qty)} ${d.po_unit}${promised}`
  }

  const total = data?.total ?? 0
  const lastPage = Math.max(Math.ceil(total / PAGE_SIZE), 1)

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng" className="sm:max-w-4xl">
        <DialogHeader>
          <DialogTitle>Chọn theo ĐMH</DialogTitle>
          <DialogDescription>
            Dòng đơn mua hàng cùng công ty với phiếu. Dòng thêm vào trỏ lần giao; giá ĐMH do máy điền lúc xác nhận.
          </DialogDescription>
        </DialogHeader>

        {!header.company_id ? (
          <p className="text-sm text-muted-foreground">Chọn công ty của phiếu trước.</p>
        ) : (
          <div className="grid min-w-0 gap-3">
            {locked > 0 && (
              <p className="text-sm text-muted-foreground">
                Phiếu đang theo đơn {lockedCode}: chỉ chọn thêm dòng của đơn này (một phiếu theo một đơn).
              </p>
            )}
            <Input
              aria-label="Tìm dòng ĐMH"
              placeholder="Tìm số ĐMH, mã MISA, nhà cung cấp, mã hàng…"
              value={keyword}
              onChange={(event) => {
                setKeyword(event.target.value)
                setPage(1)
              }}
              onKeyDown={(event) => event.key === 'Enter' && event.preventDefault()}
            />
            <div className="max-h-72 overflow-auto rounded-md border">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Số ĐMH</TableHead>
                    <TableHead>Nhà cung cấp</TableHead>
                    <TableHead>Mã hàng</TableHead>
                    <TableHead className="text-right">SL đặt</TableHead>
                    <TableHead>Kho</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {rows.map((row) => (
                    <TableRow
                      key={row.po_item_id}
                      className={cn('cursor-pointer', selected?.po_item_id === row.po_item_id && 'bg-accent')}
                      onClick={() => choose(row)}
                    >
                      <TableCell>
                        <button
                          type="button"
                          className="font-medium text-primary hover:underline"
                          onClick={(event) => {
                            event.stopPropagation()
                            choose(row)
                          }}
                        >
                          {row.po_code}
                        </button>
                        {row.misa_code && <div className="text-xs text-muted-foreground">{row.misa_code}</div>}
                      </TableCell>
                      <TableCell className="max-w-48 truncate">{row.supplier_name ?? ''}</TableCell>
                      <TableCell>
                        <div className="font-medium">{row.product_code}</div>
                        <div className="max-w-56 truncate text-xs text-muted-foreground">{row.product_name}</div>
                      </TableCell>
                      <TableCell className="text-right tabular-nums">
                        {formatQuantity(row.qty_order)} {row.unit}
                      </TableCell>
                      <TableCell>{row.warehouse_code ?? ''}</TableCell>
                    </TableRow>
                  ))}
                  {!isLoading && rows.length === 0 && (
                    <TableRow>
                      <TableCell colSpan={5} className="py-6 text-center text-sm text-muted-foreground">
                        {isError
                          ? 'Không tải được dòng ĐMH.'
                          : debounced
                            ? 'Không có dòng ĐMH nào khớp từ khóa.'
                            : 'Chưa có đơn mua hàng nào của công ty này còn dòng để nhận.'}
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </div>
            {total > PAGE_SIZE && (
              <div className="flex items-center justify-end gap-2 text-xs text-muted-foreground">
                <span>
                  Trang {page}/{lastPage}
                </span>
                <Button type="button" variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(page - 1)}>
                  Trang trước
                </Button>
                <Button type="button" variant="outline" size="sm" disabled={page >= lastPage} onClick={() => setPage(page + 1)}>
                  Trang sau
                </Button>
              </div>
            )}

            {selected && (
              <div className="grid gap-3 rounded-md border p-3">
                <div className="text-sm font-medium">
                  {selected.po_code} · {selected.product_code} {selected.product_name}
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="po-pick-delivery">
                    Lần giao
                    <RequiredMark hint="Bắt buộc" />
                  </Label>
                  <Select value={deliveryKey || undefined} onValueChange={changeDelivery}>
                    <SelectTrigger id="po-pick-delivery" aria-label="Lần giao" className="w-full">
                      <SelectValue placeholder={returning ? 'Chưa có lần giao nào đã nhận' : 'Chọn lần giao'} />
                    </SelectTrigger>
                    <SelectContent>
                      {deliveries.map((d) => (
                        <SelectItem key={d.id} value={String(d.id)}>
                          {deliveryLabel(d)}
                        </SelectItem>
                      ))}
                      {!returning && <SelectItem value={NEW_PO_DELIVERY}>Lần nhận mới (ngoài kế hoạch)</SelectItem>}
                    </SelectContent>
                  </Select>
                </div>
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="space-y-1.5">
                    <Label htmlFor="po-pick-qty">
                      Số lượng ({plan.poUnit || 'đơn vị ĐMH'})
                      <RequiredMark hint="Bắt buộc" />
                    </Label>
                    <NumberInput id="po-pick-qty" value={qty} onChange={setQty} />
                    {plan.autoFactor !== null && qty > 0 && (
                      <p className="text-xs text-muted-foreground">
                        Sổ kho ghi {formatQuantity(qty * plan.autoFactor)} {plan.stockUnit}.
                      </p>
                    )}
                  </div>
                  {plan.needsFactor && (
                    <div className="space-y-1.5">
                      <Label htmlFor="po-pick-factor">
                        Hệ số: 1 {plan.poUnit} = ? {plan.stockUnit}
                        <RequiredMark hint="Bắt buộc" />
                      </Label>
                      <NumberInput id="po-pick-factor" value={factor} onChange={setFactor} maxDecimals={6} />
                      {qty > 0 && factor > 0 && (
                        <p className="text-xs text-muted-foreground">
                          Sổ kho ghi {formatQuantity(qty * factor)} {plan.stockUnit}.
                          {factor === suggestedFactor(serverPlan) && ' Hệ số gợi ý theo lần quy đổi trước của mã này.'}
                        </p>
                      )}
                    </div>
                  )}
                </div>
                {alreadyOnDoc && (
                  <p className="flex gap-2 text-sm text-warning">
                    <TriangleAlert className="mt-0.5 size-4 shrink-0" />
                    Lần giao này đã có trên phiếu; thêm nữa là cộng hai lần.
                  </p>
                )}
                {showErrors && errors.length > 0 && (
                  <ul
                    role="alert"
                    className="space-y-1.5 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive"
                  >
                    {errors.map((text) => (
                      <li key={text} className="flex gap-2">
                        <CircleAlert className="mt-0.5 size-4 shrink-0" />
                        <span>{text}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>
        )}

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Đóng
          </Button>
          <Button type="button" disabled={!selected || createDelivery.isPending} onClick={() => void add()}>
            {createDelivery.isPending ? <Loader2 className="size-4 animate-spin" /> : <FileSearch className="size-4" />}
            Thêm vào phiếu
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
