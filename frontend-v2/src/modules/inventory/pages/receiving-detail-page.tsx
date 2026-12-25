import { Loader2, RefreshCw } from 'lucide-react'
import { useRef, useState } from 'react'
import { useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { helpHeaderAction } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader, type HeaderActionList } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { DeliveryQcDialog } from '../components/delivery-qc-dialog'
import { ReceiptCorrectDialog } from '../components/receipt-correct-dialog'
import { PendingPackDialog } from '../components/pending-pack-dialog'
import { StockFillDialog } from '../components/stock-fill-dialog'
import { ReceiptRecordDialog } from '../components/receipt-record-dialog'
import { ReceivingItemCard } from '../components/receiving-item-card'
import { RECEIVING_REASON_MAX } from '../config/receiving-options'
import { useReceivingFilterOptions, useReceivingMutations, useReceivingPo } from '../hooks/use-receiving'
import { useStockWarehouses } from '../hooks/use-stock-catalog'
import type { ReceivingDelivery, ReceivingItem, ReceivingPendingDelta, ReceivingReceipt } from '../types/receiving'
import { showServerNotes } from '../utils/server-notes'
import { canEditReceivedQty, findWarehouse, lastPoReceiptWarehouseCode } from '../utils/receipt-form'
import { arrangeReceivingWarehouses } from '../utils/receiving-warehouses'

/** Đơn vị ĐMH của lần giao chứa lần nhận (số ở *Các lần nhận* theo đơn vị này). */
function findReceiptUnit(item: ReceivingItem, receipt: ReceivingReceipt): string {
  return item.deliveries.find((d) => d.receipts.some((r) => r.doc_id === receipt.doc_id))?.po_unit ?? item.unit ?? ''
}

function parseId(raw: string | undefined): number | null {
  const id = Number(raw)
  return Number.isInteger(id) && id > 0 ? id : null
}

/** Hộp đang mở của màn — một lúc chỉ một hộp. `seq` làm `key` để mỗi lần mở là một hộp mới. */
type DialogRequest =
  | { kind: 'record'; item: ReceivingItem; deliveryKey?: string }
  | { kind: 'qc'; delivery: ReceivingDelivery }
  | { kind: 'cancel'; receipt: ReceivingReceipt }
  | { kind: 'correct'; receipt: ReceivingReceipt; unit: string; item: ReceivingItem }
  | { kind: 'fill'; delivery: ReceivingDelivery }
  | { kind: 'skip'; pending: ReceivingPendingDelta }
  | { kind: 'pack'; pending: ReceivingPendingDelta; delivery: ReceivingDelivery; item: ReceivingItem }
type OpenDialog = (DialogRequest & { seq: number }) | null

/**
 * Chi tiết một đơn ở màn thủ kho (tài liệu Kho 03 mục 5.2): đầu đơn (không ghi chú, tệp, bình luận), các dòng hàng của kho
 * mình, các lần giao và lần nhận, ba số đối chiếu, phần chờ đồng bộ.
 *
 * Thủ kho KHÔNG thấy giá: máy chủ trả dữ liệu đã cắt giá, và màn không có ô nào để hiện giá.
 */
export function ReceivingDetailPage() {
  const poId = parseId(useParams().poId)
  const { can } = usePermission()
  const canSkip = can('stock_doc', 'approve')
  const { data: po, isLoading, isError } = useReceivingPo(poId)
  //  Tra kho hiệu lực của lần giao (bật sổ hay chưa) khi kho đó không nằm trong kho chọn được của đơn.
  const { data: filterOptions } = useReceivingFilterOptions({ enabled: poId !== null })
  //  B9: danh mục kho để bỏ kho hệ thống / Hủy / kho tổng khỏi ô *Kho nhận*; thiếu quyền đọc kho thì chỉ xếp.
  const { data: catalogue } = useStockWarehouses({ enabled: poId !== null && can('warehouse', 'read') })
  const { cancel, removeDelivery, retrySync, skipDelta } = useReceivingMutations()
  const [dialog, setDialog] = useState<OpenDialog>(null)
  const seq = useRef(0)
  const busy = useRef(false)

  const open = (next: DialogRequest) => {
    seq.current += 1
    setDialog({ ...next, seq: seq.current })
  }
  const close = () => setDialog(null)

  /** Chạy một thao tác ghi, chặn bấm đúp trong cùng nhịp (bẫy biểu mẫu thứ tư). */
  const runOnce = async (task: () => Promise<unknown>) => {
    if (busy.current) return
    busy.current = true
    try {
      await task()
    } catch {
      //  Lỗi đã có toast chung của `httpClient`.
    } finally {
      busy.current = false
    }
  }

  if (!poId) {
    return (
      <PageContainer>
        <ErrorState title="Đường dẫn không hợp lệ" description="Không đọc được số đơn mua hàng trên đường dẫn." />
      </PageContainer>
    )
  }
  if (isLoading) {
    return (
      <PageContainer className="space-y-4">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-40 w-full" />
      </PageContainer>
    )
  }
  if (isError || !po) {
    return (
      <PageContainer>
        <ErrorState
          code="404"
          title="Không mở được đơn"
          description="Đơn không tồn tại, hoặc không có dòng hàng nào về kho bạn được giao."
        />
      </PageContainer>
    )
  }

  const handleRetry = () =>
    runOnce(async () => {
      const result = await retrySync.mutateAsync(po.id)
      if (result.errors.length) toast.warning(`Còn phần chưa ghi được: ${result.errors[0]}`)
      else toast.success('Đã ghi lại sổ kho')
    })

  const actions: HeaderActionList = [
    helpHeaderAction('receiving'),
    po.show_retry &&
      po.can_write && {
        key: 'retry',
        primary: true,
        node: (
          <Button type="button" variant="outline" disabled={retrySync.isPending} onClick={() => void handleRetry()}>
            {retrySync.isPending ? <Loader2 className="size-4 animate-spin" /> : <RefreshCw className="size-4" />}
            Thử ghi lại sổ kho
          </Button>
        ),
      },
  ]

  const header: Array<[string, string | null | undefined]> = [
    ['Số ĐMH', po.code],
    ['Mã đơn MISA', po.misa_code],
    ['Nhà cung cấp', po.supplier_name],
    ['Công ty', po.company_name],
    ['Ngày đặt', formatDate(po.order_date)],
    ['Người phụ trách', po.nspt],
  ]

  return (
    <PageContainer className="space-y-4">
      <DetailPageHeader
        backTo={appRoutes.inventory.receiving}
        backLabel="Về danh sách nhận hàng"
        title={`Nhận hàng ${po.code}`}
        actions={actions}
      />

      <Card className="gap-3 p-4">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {header.map(([label, value]) => (
            <div key={label} className="space-y-1">
              <div className="text-xs text-muted-foreground">{label}</div>
              <ReadOnlyValue>{value ?? ''}</ReadOnlyValue>
            </div>
          ))}
        </div>
        {!po.can_write && po.write_reasons.length > 0 && (
          <p className="text-sm text-muted-foreground">Chỉ xem: {po.write_reasons.join('; ')}.</p>
        )}
        {po.show_retry && (
          <p className="text-sm text-warning">
            Đơn còn phần chưa ghi xong giữa đơn mua hàng và sổ kho; mở từng lần giao để xem lý do.
          </p>
        )}
      </Card>

      {po.items.length === 0 ? (
        <Card className="p-4 text-sm text-muted-foreground">Đơn không có dòng hàng nào về kho bạn được giao.</Card>
      ) : (
        po.items.map((item) => (
          <ReceivingItemCard
            key={item.id}
            item={item}
            canSkip={canSkip}
            canOpenDoc={can('stock_doc', 'read')}
            onRecord={(target, deliveryKey) => open({ kind: 'record', item: target, deliveryKey })}
            onEditQc={(delivery) => open({ kind: 'qc', delivery })}
            onDeleteDelivery={(delivery) =>
              void runOnce(async () => {
                await removeDelivery.mutateAsync(delivery.id)
                toast.success('Đã xóa lần nhận')
              })
            }
            onCancelReceipt={(receipt) => open({ kind: 'cancel', receipt })}
            onFillStock={(delivery) => open({ kind: 'fill', delivery })}
            onCorrectReceipt={(receipt) => open({ kind: 'correct', receipt, unit: findReceiptUnit(item, receipt), item })}
            onSkipPending={(pending) => open({ kind: 'skip', pending })}
            onPackPending={(pending, delivery) => open({ kind: 'pack', pending, delivery, item })}
          />
        ))
      )}

      {dialog?.kind === 'record' && (
        <ReceiptRecordDialog
          key={dialog.seq}
          open
          onOpenChange={(value) => !value && close()}
          poId={po.id}
          item={dialog.item}
          warehouses={arrangeReceivingWarehouses(po.my_warehouses, catalogue?.items)}
          companyId={po.company_id ?? null}
          supplierCode={po.supplier_code ?? ''}
          initialDeliveryKey={dialog.deliveryKey}
          poLastWarehouseCode={lastPoReceiptWarehouseCode(po.items)}
        />
      )}
      {dialog?.kind === 'qc' && (
        <DeliveryQcDialog
          key={dialog.seq}
          open
          onOpenChange={(value) => !value && close()}
          delivery={dialog.delivery}
          editQuantity={canEditReceivedQty(
            dialog.delivery,
            findWarehouse(dialog.delivery.effective_warehouse_code, po.my_warehouses, filterOptions?.warehouses),
          )}
        />
      )}
      {dialog?.kind === 'cancel' && (
        <ReasonConfirmDialog
          key={dialog.seq}
          open
          onOpenChange={(value) => !value && close()}
          title={`Hủy lần nhận ${dialog.receipt.doc_no}`}
          description="Máy lập phiếu hủy ngược lại và trừ số nhận trên đơn mua hàng. Ghi sai thì hủy rồi ghi lại."
          label="Lý do hủy"
          confirmText="Hủy lần nhận"
          cancelText="Đóng"
          destructive
          maxLength={RECEIVING_REASON_MAX}
          pending={cancel.isPending}
          onConfirm={(reason) =>
            void runOnce(async () => {
              const result = await cancel.mutateAsync({ docId: dialog.receipt.doc_id, reason })
              toast.success('Đã hủy lần nhận')
              close()
              //  V5 bản rà seri: seri của lần nhận đã đi tiếp bằng phiếu khác, sổ seri giữ chỗ mới.
              showServerNotes(result.warnings ?? [])
            })
          }
        />
      )}
      {dialog?.kind === 'correct' && (
        <ReceiptCorrectDialog
          key={dialog.seq}
          open
          onOpenChange={(value) => !value && close()}
          receipt={dialog.receipt}
          unit={dialog.unit}
          item={dialog.item}
        />
      )}
      {dialog?.kind === 'fill' && (
        <StockFillDialog key={dialog.seq} open onOpenChange={(value) => !value && close()} delivery={dialog.delivery} />
      )}
      {dialog?.kind === 'pack' && (
        <PendingPackDialog
          key={dialog.seq}
          open
          onOpenChange={(value) => !value && close()}
          item={dialog.item}
          delivery={dialog.delivery}
          pending={dialog.pending}
        />
      )}
      {dialog?.kind === 'skip' && (
        <ReasonConfirmDialog
          key={dialog.seq}
          open
          onOpenChange={(value) => !value && close()}
          title="Bỏ qua phần chờ"
          description="Phần chờ này sẽ không ghi sang bên kia nữa. Chỉ bỏ qua khi đã xử lý tay xong."
          label="Lý do bỏ qua"
          confirmText="Bỏ qua"
          cancelText="Đóng"
          destructive
          maxLength={RECEIVING_REASON_MAX}
          pending={skipDelta.isPending}
          onConfirm={(reason) =>
            void runOnce(async () => {
              await skipDelta.mutateAsync({ rowId: dialog.pending.id, reason })
              toast.success('Đã bỏ qua phần chờ')
              close()
            })
          }
        />
      )}
    </PageContainer>
  )
}
