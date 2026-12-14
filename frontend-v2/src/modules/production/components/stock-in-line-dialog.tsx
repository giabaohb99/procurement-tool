import { useQueryClient } from '@tanstack/react-query'
import { Loader2, Plus } from 'lucide-react'
import { useRef, useState } from 'react'
import type { FieldErrors } from 'react-hook-form'

import { usePermission } from '@/core/authorization/use-permission'
import { salesOrderApi } from '@/modules/customer/api/sales-order-api'
import { SalesOrderLineBatchesTable } from '@/modules/customer/components/sales-order-line-batches-table'
import type { SalesOrderLineBatch } from '@/modules/customer/types/sales-order'
import { queryKeys } from '@/shared/constants/query-keys'
import { notifyInvalidForm } from '@/shared/crud/form-invalid-toast'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useStockInLine } from '../hooks/use-production-board'
import type { StockInDetail } from '../types/production-board'
import { summarizeStockInBatches } from '../utils/production-board'
import { validateBatches } from '../utils/receipt-history'
import { CoordinationInfo } from './coordination-info'

/** Lần mới chưa có `id` — máy chủ thêm mới; lần đã có giữ nguyên object (đủ cột) khi sửa. */
const EMPTY_BATCH: SalesOrderLineBatch = {
  ready_date: null,
  ready_qty: 0,
  received_date: null,
  received_qty: 0,
  note: '',
  committed_date: null,
  std_days: 0,
}

interface StockInLineDialogProps {
  lineId: number
  onClose: () => void
}

/**
 * Popup **Ghi nhận hàng** của màn Quản lý nhập kho (sổ `/ui` C-01 + khuôn Chi tiết dòng C-11): số tổng của dòng, bảng *Các lần sản
 * xuất và nhận hàng* (dùng lại đúng bảng của đơn hàng, kèm phiếu giao) và bảng chỉ đọc *Nhập kho thành phẩm*. Lưu gửi CẢ BỘ các lần
 * kèm `id` qua đường của đơn hàng; lưu xong nạp lại để lần mới có id (mới tải được phiếu giao) và danh sách phía sau làm mới.
 */
export function StockInLineDialog({ lineId, onClose }: StockInLineDialogProps) {
  const { data, isLoading, isError, refetch } = useStockInLine(lineId)

  if (isLoading || isError || !data) {
    return (
      <Dialog open onOpenChange={(next) => !next && onClose()}>
        <DialogContent className="sm:max-w-3xl">
          <DialogHeader>
            <DialogTitle>Ghi nhận hàng</DialogTitle>
            <DialogDescription>{isError ? 'Không tải được dòng này.' : 'Đang tải dòng đơn sản xuất…'}</DialogDescription>
          </DialogHeader>
          {!isError && <Skeleton className="h-40 w-full" />}
        </DialogContent>
      </Dialog>
    )
  }
  return <StockInLineEditor detail={data} reload={async () => (await refetch()).data} onClose={onClose} />
}

function StockInLineEditor({
  detail,
  reload,
  onClose,
}: {
  detail: StockInDetail
  reload: () => Promise<StockInDetail | undefined>
  onClose: () => void
}) {
  const { can } = usePermission()
  const qc = useQueryClient()
  const { run, busy } = useCoordinationAction()
  const savingRef = useRef(false)
  const [batches, setBatches] = useState<SalesOrderLineBatch[]>(detail.batches ?? [])
  const [dirty, setDirty] = useState(false)

  const linked = detail.sales_order_id > 0 && detail.sales_order_line_id > 0
  const editable = can('production_order', 'write') && linked
  const totals = summarizeStockInBatches(batches)

  const change = (next: SalesOrderLineBatch[]) => {
    setBatches(next)
    setDirty(true)
  }

  const requestClose = async () => {
    if (busy) return
    if (dirty && !(await confirm({ message: 'Bạn đã sửa dở các lần sản xuất. Đóng và bỏ thay đổi?' }))) return
    onClose()
  }

  const save = async () => {
    if (savingRef.current || !editable) return
    const error = validateBatches(batches)
    if (error) {
      notifyInvalidForm({ form: { type: 'validate', message: error } } as FieldErrors)
      return
    }
    //  Lần đã lưu mà bị bỏ khỏi bảng thì máy chủ xóa luôn phiếu giao đính kèm — hỏi một lần trước khi gửi.
    const keptIds = new Set(batches.map((b) => b.id).filter(Boolean))
    const dropped = (detail.batches ?? []).filter((b) => b.id && !keptIds.has(b.id)).length
    if (dropped > 0 && !(await confirm({ message: `Lưu sẽ xóa ${dropped} lần đã ghi trước đó cùng phiếu giao đính kèm. Tiếp tục?` }))) {
      return
    }
    savingRef.current = true
    try {
      const saved = await run(
        () => salesOrderApi.setLineBatches(detail.sales_order_id, detail.sales_order_line_id, batches),
        'Đã lưu các lần sản xuất và nhận hàng',
      )
      if (saved === undefined) return
      void qc.invalidateQueries({ queryKey: queryKeys.crm.all })
      const fresh = await reload()
      if (fresh) setBatches(fresh.batches ?? [])
      setDirty(false)
    } finally {
      savingRef.current = false
    }
  }

  const supplier = detail.actual_supplier_name
  const coordinator = detail.coordinator_name
  return (
    <Dialog open onOpenChange={(next) => !next && void requestClose()}>
      <DialogContent
        className="max-h-[92vh] gap-0 overflow-y-auto p-0 sm:max-w-6xl"
        onInteractOutside={(e) => e.preventDefault()}
        onEscapeKeyDown={(e) => e.preventDefault()}
      >
        <DialogHeader className="border-b px-5 py-4">
          <DialogTitle>Ghi nhận hàng · {detail.order_code}</DialogTitle>
          <DialogDescription>
            {[
              `${detail.product_code} — ${detail.product_name}`,
              supplier ? `NCC ${supplier}` : '',
              coordinator ? `CV điều phối ${coordinator}` : '',
              detail.production_due ? `Hạn sẵn kho KD ${formatDate(detail.production_due)}` : '',
            ]
              .filter(Boolean)
              .join(' · ')}
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-5 px-5 py-4">
          <section className="grid gap-4 sm:grid-cols-3 lg:grid-cols-6">
            <CoordinationInfo label="SL cần">{qtyText(detail.qty_needed, detail.unit)}</CoordinationInfo>
            <CoordinationInfo label="Đã sẵn kho NCC">{qtyText(detail.qty_ready_total, detail.unit)}</CoordinationInfo>
            <CoordinationInfo label="Đã nhận">{qtyText(detail.qty_received_total, detail.unit)}</CoordinationInfo>
            <CoordinationInfo label="Còn tại NCC">{qtyText(detail.qty_at_supplier, detail.unit)}</CoordinationInfo>
            <CoordinationInfo label="Đã nhập kho TP">{qtyText(detail.qty_stocked, detail.unit)}</CoordinationInfo>
            <CoordinationInfo label="Còn lại cần nhập">{qtyText(detail.qty_remaining, detail.unit)}</CoordinationInfo>
          </section>

          <section className="space-y-3 border-t pt-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h4 className="text-sm font-semibold text-navy dark:text-foreground">Các lần sản xuất và nhận hàng</h4>
              {editable && (
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  onClick={() => change([...batches, { ...EMPTY_BATCH, std_days: batches.at(-1)?.std_days ?? 0 }])}
                >
                  <Plus />
                  Thêm lần
                </Button>
              )}
            </div>
            {!linked && (
              <ReadOnlyValue>Dòng chưa nối với dòng đơn CRM nên chưa ghi được các lần sản xuất.</ReadOnlyValue>
            )}
            <SalesOrderLineBatchesTable
              batches={batches}
              line={{
                qty: detail.sales_qty,
                //  Người không có quyền xem giá: máy chủ trả null — bảng tính Thành tiền theo 0, không lộ giá.
                unit_price: detail.sales_unit_price ?? 0,
                vat_pct: detail.sales_vat_pct,
                unit: detail.unit,
              }}
              orderDate={detail.order_date}
              salesDueDate={detail.production_due}
              editable={editable}
              productionDetail
              carriers={detail.carriers}
              onChange={change}
            />
            {batches.length > 0 && (
              <p className={cn('text-right text-sm', totals.received > totals.ready && 'text-destructive')}>
                Tổng sẵn kho <b className="tabular-nums">{formatQuantity(totals.ready) || 0}</b> · Tổng đã nhận{' '}
                <b className="tabular-nums">{formatQuantity(totals.received) || 0}</b> · Chi phí vận chuyển và khác{' '}
                <b className="tabular-nums">{formatMoney(totals.shipping) || 0}</b>
              </p>
            )}
          </section>

          <section className="space-y-3 border-t pt-4">
            <h4 className="text-sm font-semibold text-navy dark:text-foreground">Nhập kho thành phẩm</h4>
            <div className="overflow-x-auto rounded-lg border">
              <table className="w-full min-w-[900px] text-sm">
                <thead className="bg-row-head text-row-head-foreground">
                  <tr className="text-left">
                    <th className="px-2.5 py-2 font-semibold">Phiếu</th>
                    <th className="px-2.5 py-2 font-semibold">Lệnh gia công</th>
                    <th className="px-2.5 py-2 font-semibold">Ngày báo có hàng</th>
                    <th className="px-2.5 py-2 text-right font-semibold">SL báo</th>
                    <th className="px-2.5 py-2 text-right font-semibold">Đạt</th>
                    <th className="px-2.5 py-2 text-right font-semibold">Không đạt</th>
                    <th className="px-2.5 py-2 text-right font-semibold">Đã nhập kho</th>
                    <th className="px-2.5 py-2 font-semibold">Kho</th>
                    <th className="px-2.5 py-2 font-semibold">Lúc nhập kho</th>
                    <th className="px-2.5 py-2 font-semibold">Số lô</th>
                    <th className="px-2.5 py-2 font-semibold">KTCL</th>
                  </tr>
                </thead>
                <tbody>
                  {detail.receipts.length === 0 && (
                    <tr>
                      <td colSpan={11} className="px-2.5 py-4 text-center text-muted-foreground">
                        Chưa có lần NCC báo có hàng hay nhập kho thành phẩm nào.
                      </td>
                    </tr>
                  )}
                  {detail.receipts.map((r) => (
                    <tr key={r.receipt_id} className="border-t">
                      <td className="px-2.5 py-1.5 font-medium">{r.receipt_code}</td>
                      <td className="px-2.5 py-1.5">{r.outsource_order_code}</td>
                      <td className="px-2.5 py-1.5 tabular-nums">{formatDate(r.report_date)}</td>
                      <td className="px-2.5 py-1.5 text-right tabular-nums">{formatQuantity(r.qty) || 0}</td>
                      <td className="px-2.5 py-1.5 text-right tabular-nums">{formatQuantity(r.qty_passed) || 0}</td>
                      <td className="px-2.5 py-1.5 text-right tabular-nums">{formatQuantity(r.qty_failed) || 0}</td>
                      <td className="px-2.5 py-1.5 text-right font-semibold tabular-nums">{formatQuantity(r.qty_stocked) || 0}</td>
                      <td className="px-2.5 py-1.5">{r.stock_warehouse_code}</td>
                      <td className="px-2.5 py-1.5 tabular-nums">{formatDateTime(r.stocked_at)}</td>
                      <td className="px-2.5 py-1.5">{r.lot_no}</td>
                      <td className="px-2.5 py-1.5">{r.qc_status_label}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>

        <DialogFooter className="border-t px-5 py-3">
          <Button type="button" variant="outline" disabled={busy} onClick={() => void requestClose()}>
            Đóng
          </Button>
          {editable && (
            <Button type="button" disabled={busy || !dirty} onClick={() => void save()}>
              {busy && <Loader2 className="animate-spin" />}
              Lưu các lần
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

function qtyText(n: number, unit: string): string {
  const text = formatQuantity(n) || '0'
  return unit ? `${text} ${unit}` : text
}
