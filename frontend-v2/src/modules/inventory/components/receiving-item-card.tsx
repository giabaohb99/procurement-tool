import { BookPlus, ChevronDown, ChevronRight, ClipboardCheck, History, Lock, PackagePlus, Pencil, Trash2, Undo2 } from 'lucide-react'
import { Fragment, useLayoutEffect, useRef, useState, type RefObject } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'

import { DELIVERY_SOURCE, DELIVERY_SOURCE_CODE, labelOf, RECEIPT_DELTA_CAUSE, STOCK_DOC_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { IconTooltip } from '@/shared/ui/icon-tooltip'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { useReceivingDeliveryLog } from '../hooks/use-receiving'
import type { ReceivingDelivery, ReceivingItem, ReceivingPendingDelta, ReceivingReceipt } from '../types/receiving'
import { receivingProgressLabel } from '../utils/receipt-form'
import { hasNamedLots, lotPartLabel, lotStockQty, partSerials } from '../utils/receipt-lots'
import { SerialSummary } from './serial-summary'
import { RECEIPT_NO_BRAND_LABEL } from '../utils/stock-brand'

interface ReceivingItemCardProps {
  item: ReceivingItem
  /** Có `stock_doc.approve`: mới thấy nút *Bỏ qua* phần chờ (chủ dự án chốt mục 13.1 điểm 8). */
  canSkip: boolean
  /** Có `stock_doc.read`: mã phiếu ở *Các lần nhận* thành đường mở thẳng phiếu kho; không có thì chỉ là chữ. */
  canOpenDoc: boolean
  onRecord: (item: ReceivingItem, deliveryKey?: string) => void
  onEditQc: (delivery: ReceivingDelivery) => void
  onDeleteDelivery: (delivery: ReceivingDelivery) => void
  onCancelReceipt: (receipt: ReceivingReceipt) => void
  /** *Sửa số nhận*: máy hủy lần cũ rồi ghi lần mới; hiện cùng điều kiện với *Hủy lần nhận*. */
  onCorrectReceipt: (receipt: ReceivingReceipt) => void
  /** *Ghi vào sổ kho* phần ĐMH đã nhận mà sổ kho chưa có (`stock_gap_qty` > 0). */
  onFillStock: (delivery: ReceivingDelivery) => void
  onSkipPending: (pending: ReceivingPendingDelta) => void
  /** *Chọn quy cách* cho dòng chờ thiếu quy cách (`needs_pack`), chỉ khi lần giao ghi được (máy chủ 9961460a3). */
  onPackPending: (pending: ReceivingPendingDelta, delivery: ReceivingDelivery) => void
}

/**
 * Bề rộng NHÌN THẤY của khung cuộn ngang (G4, rà lô 21/12): phần chi tiết lần giao đặt `sticky left-0` với đúng bề rộng này nên
 * ở 1024 không bị kéo theo bảng rộng, nút *Sửa số nhận* / *Hủy lần nhận* luôn trong tầm nhìn. 0 là chưa đo (để tự giãn như cũ).
 */
function useVisibleWidth(ref: RefObject<HTMLDivElement | null>): number {
  const [width, setWidth] = useState(0)
  useLayoutEffect(() => {
    const el = ref.current
    if (!el) return
    setWidth(el.clientWidth)
    const observer = new ResizeObserver(([entry]) => setWidth(entry.target.clientWidth))
    observer.observe(el)
    return () => observer.disconnect()
  }, [ref])
  return width
}

function qty(value: number | null | undefined, unit?: string): string {
  if (value === null || value === undefined) return ''
  return unit ? `${formatQuantity(value)} ${unit}` : formatQuantity(value)
}

/**
 * Ô *Số lần nhận*: số phiếu nhập kho đã xác nhận cho lần giao. Lần giao đã nhận bên Thu mua mà chưa có phiếu kho (nhận trước
 * khi dùng sổ kho) ghi 0 kèm giải thích, không để trống (soát dev 21/12, PO02395 lần 2).
 */
function ReceiptCountCell({ count, receivedQty }: { count: number; receivedQty: number }) {
  if (count) return <TableCell className="text-right tabular-nums">{count}</TableCell>
  if (!receivedQty) return <TableCell />
  return (
    <TableCell
      className="text-right tabular-nums text-muted-foreground"
      title="Đã nhận bên Thu mua, chưa có phiếu nhập kho cho lần giao này"
    >
      0
    </TableCell>
  )
}

/** Ba số đối chiếu của lần giao (mục 8.8): ĐMH đã nhận, Sổ kho, Chờ ghi; kèm dòng nhỏ Trước bật sổ, Đã bỏ qua. */
function ReconcileCell({ delivery }: { delivery: ReceivingDelivery }) {
  return (
    <div className="space-y-0.5 text-xs">
      <div className="flex flex-wrap items-center gap-x-2">
        <span>Sổ kho {formatQuantity(delivery.stock_qty)}</span>
        {delivery.pending_qty !== 0 && <span className="text-warning">Chờ ghi {formatQuantity(delivery.pending_qty)}</span>}
        {delivery.is_mismatch && (
          <Badge variant="destructive" title={delivery.mismatch_hint || 'ĐMH đã nhận khác sổ kho cộng phần chờ, trước bật sổ và đã bỏ qua'}>
            Lệch
          </Badge>
        )}
      </div>
      {/*  Quy đổi đơn vị đợt 2 (plan mục 10): câu máy chủ ghép, hiện thẳng. */}
      {delivery.pack_diff_text && <div className="text-amber-700 dark:text-amber-400">{delivery.pack_diff_text}</div>}
      {(delivery.before_ledger_qty !== 0 || delivery.skipped_qty !== 0) && (
        <div className="text-muted-foreground">
          {delivery.before_ledger_qty !== 0 && <span>Trước bật sổ {formatQuantity(delivery.before_ledger_qty)} </span>}
          {delivery.skipped_qty !== 0 && <span>Đã bỏ qua {formatQuantity(delivery.skipped_qty)}</span>}
        </div>
      )}
    </div>
  )
}

/**
 * Một DÒNG HÀNG ở màn chi tiết thủ kho (tài liệu Kho 03 mục 5.2): mã, tên, quy cách, thương hiệu, số đặt / đã nhận / còn
 * lại, nút *Ghi lần nhận*; bên dưới là bảng các lần giao (kế hoạch + ngoài kế hoạch), mỗi lần giao mở ra các lần nhận và
 * phần chờ đồng bộ.
 *
 * Bảng lần giao có hàng mở rộng nên dựng bằng khung `Table` thường (như các bảng nhỏ trong thẻ chi tiết khác), không qua
 * `DataTable` vốn dành cho màn danh sách. Không có cột giá nào, không có cột Thao tác (luật D16): bấm dòng mở phần chi
 * tiết của lần giao, nút Ghi lần nhận / Xóa nằm trong đó.
 */
export function ReceivingItemCard({
  item,
  canSkip,
  canOpenDoc,
  onRecord,
  onEditQc,
  onDeleteDelivery,
  onCancelReceipt,
  onCorrectReceipt,
  onFillStock,
  onSkipPending,
  onPackPending,
}: ReceivingItemCardProps) {
  const [openIds, setOpenIds] = useState<Set<number>>(() => new Set())
  const tableBoxRef = useRef<HTMLDivElement>(null)
  const visibleWidth = useVisibleWidth(tableBoxRef)
  const toggle = (id: number) =>
    setOpenIds((current) => {
      const next = new Set(current)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  //  Chặn bấm đúp ngay trong tick: một lần xóa, một hộp xác nhận.
  const deleting = useRef(false)
  const deleteDelivery = async (delivery: ReceivingDelivery) => {
    if (deleting.current) return
    deleting.current = true
    try {
      const ok = await confirm({
        title: `Xóa lần nhận ngoài kế hoạch ${delivery.delivery_no}?`,
        message: 'Lần giao này chưa nhận gì và không có phiếu kho nào trỏ tới.',
        confirmLabel: 'Xóa',
        cancelLabel: 'Đóng',
      })
      if (ok) onDeleteDelivery(delivery)
    } finally {
      deleting.current = false
    }
  }

  return (
    <Card className="gap-3 p-4" aria-label={`Dòng hàng ${item.product_code}`} role="region">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-semibold">{item.product_code}</span>
            <span className="break-words">{item.product_name}</span>
            {item.is_not_ordered && (
              <Badge
                variant="secondary"
                className="border-0 bg-warning/10 text-warning"
                title="Dòng của đơn chưa tới bước Đã đặt hàng bên Thu mua; vẫn ghi lần nhận được."
              >
                Đơn chưa tới bước Đã đặt hàng
              </Badge>
            )}
            {/*  Demo dev 21/12 (N4): dòng đã nhận đủ vẫn mang nhãn tiến độ của Thu mua (*Đã đặt hàng*); kho ghi *Đã nhận đủ*. */}
            {!item.is_not_ordered && receivingProgressLabel(item) && <Badge variant="outline">{receivingProgressLabel(item)}</Badge>}
          </div>
          <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-muted-foreground">
            {item.spec && <span>Quy cách: {item.spec}</span>}
            {/*  Mã chưa gán thương hiệu: mọi lối nhập ghi DEGO (70c8dca1c), cùng chữ ô lọc của máy chủ. */}
            <span>Thương hiệu: {item.brand_name || RECEIPT_NO_BRAND_LABEL}</span>
            <span>Đơn vị: {item.unit}</span>
          </div>
          <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
            <span>
              Đặt <b className="tabular-nums">{formatQuantity(item.qty_order)}</b>
            </span>
            <span>
              Đã nhận <b className="tabular-nums">{formatQuantity(item.qty_received)}</b>
            </span>
            <span>
              Còn lại <b className="tabular-nums">{formatQuantity(item.qty_remaining)}</b>
            </span>
          </div>
        </div>
        <div className="flex flex-col items-end gap-1">
          <Button
            type="button"
            disabled={!item.can_write}
            title={item.can_write ? undefined : item.write_reasons.join('; ')}
            onClick={() => onRecord(item)}
          >
            <PackagePlus className="size-4" />
            Ghi lần nhận
          </Button>
          {!item.can_write && item.write_reasons.length > 0 && (
            <span className="max-w-64 text-right text-xs text-muted-foreground">{item.write_reasons.join('; ')}</span>
          )}
        </div>
      </div>

      {item.deliveries.length === 0 ? (
        <p className="text-sm text-muted-foreground">Chưa có lần giao nào; bấm Ghi lần nhận để thêm lần nhận ngoài kế hoạch.</p>
      ) : (
        <Table containerClassName="rounded-md border" containerRef={tableBoxRef}>
          <TableHeader>
            <TableRow>
              <TableHead className="w-10">
                <span className="sr-only">Mở lần giao</span>
              </TableHead>
              <TableHead>Lần</TableHead>
              <TableHead>Kho</TableHead>
              <TableHead>Vận chuyển</TableHead>
              <TableHead className="text-right">SL giao</TableHead>
              <TableHead>Ngày hẹn</TableHead>
              <TableHead className="text-right">Đã nhận</TableHead>
              <TableHead className="text-right">Số lần nhận</TableHead>
              <TableHead>Nhận gần nhất</TableHead>
              <TableHead>Đối chiếu</TableHead>
              <TableHead>Kiểm lúc giao</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {item.deliveries.map((delivery) => {
              const open = openIds.has(delivery.id)
              const Chevron = open ? ChevronDown : ChevronRight
              const locked = !delivery.can_write && delivery.write_reasons.length > 0
              return (
                <Fragment key={delivery.id}>
                  {/*  Luật D16 (bao-CR-810): không có cột Thao tác. Bấm vào dòng mở phần chi tiết của lần giao; các nút
                       Ghi lần nhận, Xóa nằm trong phần đó. Bàn phím đi qua nút mũi tên ở ô đầu (Enter / Space). */}
                  <TableRow className="cursor-pointer" onClick={() => toggle(delivery.id)}>
                    <TableCell>
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon-sm"
                        aria-expanded={open}
                        aria-label={`${open ? 'Gập' : 'Mở'} lần nhận của lần giao ${delivery.delivery_no}`}
                        onClick={(event) => {
                          event.stopPropagation()
                          toggle(delivery.id)
                        }}
                      >
                        <Chevron className="size-4" />
                      </Button>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-1.5 whitespace-nowrap">
                        <span>{delivery.delivery_no}</span>
                        <Badge
                          variant="secondary"
                          className={cn(
                            'border-0',
                            delivery.created_source === DELIVERY_SOURCE_CODE.WAREHOUSE && 'bg-info/10 text-info',
                          )}
                        >
                          {delivery.created_source_label || labelOf(DELIVERY_SOURCE, String(delivery.created_source))}
                        </Badge>
                        {locked && (
                          //  Máy chủ khóa lần giao này: dấu khóa ngay trên dòng, lý do đủ câu trong phần chi tiết.
                          <span className="text-muted-foreground" title={delivery.write_reasons.join('; ')}>
                            <Lock className="size-3.5" aria-hidden />
                            <span className="sr-only">{delivery.write_reasons.join('; ')}</span>
                          </span>
                        )}
                      </div>
                    </TableCell>
                    <TableCell>{delivery.effective_warehouse_name || delivery.effective_warehouse_code}</TableCell>
                    <TableCell>{delivery.carrier_name ?? ''}</TableCell>
                    <TableCell className="text-right tabular-nums">
                      {/*  N4: lần nhận ngoài kế hoạch (kho thêm) không có số giao: để trống, không ghi *0 Cái*. */}
                      {delivery.created_source === DELIVERY_SOURCE_CODE.WAREHOUSE && !delivery.ship_qty
                        ? ''
                        : qty(delivery.ship_qty, delivery.ship_unit || delivery.po_unit)}
                    </TableCell>
                    <TableCell>{formatDate(delivery.promised_date)}</TableCell>
                    <TableCell className="text-right tabular-nums">{qty(delivery.received_qty, delivery.po_unit)}</TableCell>
                    <ReceiptCountCell count={delivery.receipt_count} receivedQty={delivery.received_qty} />
                    <TableCell>{formatDate(delivery.last_receipt_date || delivery.received_date)}</TableCell>
                    <TableCell>
                      <ReconcileCell delivery={delivery} />
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-1">
                        <span>{delivery.qc_result ?? ''}</span>
                        {delivery.can_write && (
                          //  Bút chì chỉ sửa kết quả kiểm; chủ dự án từng hiểu là sửa số (A1 19/12). Sửa số ở *Các lần nhận*.
                          <IconTooltip label="Sửa kiểm lúc giao (không đổi số lượng)">
                            <Button
                              type="button"
                              variant="ghost"
                              size="icon-sm"
                              aria-label={`Sửa kiểm lúc giao lần giao ${delivery.delivery_no}`}
                              onClick={(event) => {
                                event.stopPropagation()
                                onEditQc(delivery)
                              }}
                            >
                              <Pencil className="size-3.5" />
                            </Button>
                          </IconTooltip>
                        )}
                      </div>
                    </TableCell>
                  </TableRow>
                  {open && (
                    <TableRow className="bg-muted hover:bg-muted">
                      <TableCell colSpan={11} className="p-0">
                        <div
                          className="sticky left-0 space-y-3 py-3 pr-2 pl-12 whitespace-normal"
                          style={visibleWidth ? { width: visibleWidth } : undefined}
                        >
                          <DeliveryActions
                            delivery={delivery}
                            canRecord={delivery.can_write && item.can_write}
                            onRecord={() => onRecord(item, String(delivery.id))}
                            onDelete={() => void deleteDelivery(delivery)}
                            onFillStock={() => onFillStock(delivery)}
                          />
                          {delivery.receipts.length > 0 && (
                            <ReceiptList
                              receipts={delivery.receipts}
                              unit={delivery.po_unit}
                              canOpenDoc={canOpenDoc}
                              onCancel={onCancelReceipt}
                              onCorrect={onCorrectReceipt}
                            />
                          )}
                          {delivery.pending.length > 0 && (
                            <PendingList
                              pending={delivery.pending}
                              unit={delivery.po_unit}
                              canSkip={canSkip}
                              onSkip={onSkipPending}
                              canPack={delivery.can_write}
                              onPack={(row) => onPackPending(row, delivery)}
                            />
                          )}
                          {delivery.receipts.length === 0 && delivery.pending.length === 0 && (
                            <p className="text-sm text-muted-foreground">Lần giao này chưa có lần nhận nào.</p>
                          )}
                          <DeliveryLog delivery={delivery} />
                        </div>
                      </TableCell>
                    </TableRow>
                  )}
                </Fragment>
              )
            })}
          </TableBody>
        </Table>
      )}
    </Card>
  )
}

/** Thanh thao tác của MỘT lần giao, nằm trong phần chi tiết mở ra khi bấm dòng (thay cột Thao tác cũ, luật D16). */
function DeliveryActions({
  delivery,
  canRecord,
  onRecord,
  onDelete,
  onFillStock,
}: {
  delivery: ReceivingDelivery
  canRecord: boolean
  onRecord: () => void
  onDelete: () => void
  onFillStock: () => void
}) {
  const locked = !delivery.can_write && delivery.write_reasons.length > 0
  const gap = delivery.can_write ? (delivery.stock_gap_qty ?? 0) : 0
  if (!locked && !canRecord && !delivery.can_delete && gap <= 0) return null
  return (
    <div className="flex flex-wrap items-center gap-2">
      {locked && (
        //  Máy chủ khóa lần giao này: nói lý do thay vì để người dùng đoán vì sao không có nút.
        <span className="inline-flex items-center gap-1 text-sm text-muted-foreground">
          <Lock className="size-3.5" aria-hidden />
          {delivery.write_reasons.join('; ')}
        </span>
      )}
      {canRecord && (
        <Button
          type="button"
          variant="outline"
          size="sm"
          aria-label={`Ghi lần nhận cho lần giao ${delivery.delivery_no}`}
          onClick={onRecord}
        >
          <ClipboardCheck className="size-4" />
          Ghi lần nhận cho lần giao này
        </Button>
      )}
      {gap > 0 && (
        //  Lần giao Lệch: ĐMH đã nhận mà sổ kho chưa có (thường là số Thu mua ghi trước khi có sổ). Không dùng hộp Ghi lần nhận,
        //  vì phiếu đó cộng thêm vào ĐMH (A1 chốt 19/12, phương án A).
        <Button
          type="button"
          variant="outline"
          size="sm"
          aria-label={`Ghi vào sổ kho lần giao ${delivery.delivery_no}`}
          onClick={onFillStock}
        >
          <BookPlus className="size-4" />
          Ghi vào sổ kho {qty(gap, delivery.po_unit)}
        </Button>
      )}
      {delivery.can_delete && (
        <Button
          type="button"
          variant="outline"
          size="sm"
          className="text-destructive"
          aria-label={`Xóa lần nhận ngoài kế hoạch ${delivery.delivery_no}`}
          onClick={onDelete}
        >
          <Trash2 className="size-4" />
          Xóa lần nhận ngoài kế hoạch
        </Button>
      )}
    </div>
  )
}

/**
 * Nhật ký của MỘT lần giao: ai ghi nhận, hủy lần nhận, sửa kết quả kiểm / số nhận, lúc nào. Chỉ tải khi bấm mở (đỡ gọi
 * máy chủ cho mọi lần giao đang mở). Câu nhật ký do máy chủ dựng, không có giá.
 */
function DeliveryLog({ delivery }: { delivery: ReceivingDelivery }) {
  const [shown, setShown] = useState(false)
  const { data, isLoading, isError } = useReceivingDeliveryLog(delivery.id, shown)
  const entries = data?.items ?? []
  return (
    <div className="space-y-1">
      <Button
        type="button"
        variant="ghost"
        size="sm"
        aria-expanded={shown}
        aria-label={`${shown ? 'Ẩn' : 'Xem'} nhật ký lần giao ${delivery.delivery_no}`}
        onClick={() => setShown((value) => !value)}
      >
        <History className="size-4" />
        {shown ? 'Ẩn nhật ký' : 'Nhật ký'}
      </Button>
      {shown &&
        (isLoading ? (
          <p className="text-sm text-muted-foreground">Đang tải nhật ký...</p>
        ) : isError ? (
          <p className="text-sm text-destructive">Không tải được nhật ký lần giao này.</p>
        ) : entries.length === 0 ? (
          <p className="text-sm text-muted-foreground">Chưa có thao tác nào được ghi.</p>
        ) : (
          <ul className="divide-y rounded-md border bg-card">
            {entries.map((entry) => (
              <li key={entry.id} className="flex flex-wrap gap-x-3 gap-y-0.5 px-3 py-1.5 text-sm">
                <span className="tabular-nums text-muted-foreground">{formatDateTime(entry.at)}</span>
                <span className="font-medium">{entry.by}</span>
                <span className="min-w-0 break-words">{entry.message}</span>
              </li>
            ))}
          </ul>
        ))}
    </div>
  )
}

function ReceiptList({
  receipts,
  unit,
  canOpenDoc,
  onCancel,
  onCorrect,
}: {
  receipts: ReceivingReceipt[]
  unit: string
  canOpenDoc: boolean
  onCancel: (receipt: ReceivingReceipt) => void
  onCorrect: (receipt: ReceivingReceipt) => void
}) {
  return (
    <div className="space-y-1">
      <div className="text-xs font-medium text-muted-foreground">Các lần nhận</div>
      <ul className="divide-y rounded-md border bg-card">
        {receipts.map((receipt) => (
          <li key={receipt.doc_id} className="flex flex-wrap items-center gap-x-4 gap-y-1 px-3 py-2 text-sm">
            {canOpenDoc ? (
              <Link
                to={appRoutes.inventory.stockDocDetail(receipt.doc_id)}
                className="font-medium text-primary hover:underline"
                aria-label={`Mở phiếu kho ${receipt.doc_no}`}
              >
                {receipt.doc_no}
              </Link>
            ) : (
              <span className="font-medium">{receipt.doc_no}</span>
            )}
            <span>{formatDate(receipt.doc_date)}</span>
            <span className="tabular-nums">{qty(receipt.qty, unit)}</span>
            {receipt.entry_unit_name && receipt.entry_qty ? (
              <span className="text-xs text-muted-foreground tabular-nums">
                {formatQuantity(receipt.entry_qty)} {receipt.entry_unit_name}
                {receipt.entry_factor ? ` × ${formatQuantity(receipt.entry_factor)}` : ', không quy cách'}
                {receipt.stock_qty !== null && receipt.stock_qty !== undefined
                  ? `, vào kho ${formatQuantity(receipt.stock_qty)} ${receipt.stock_unit ?? ''}`
                  : ''}
              </span>
            ) : null}
            {receipt.pack_diff_text && (
              <span className="text-xs text-amber-700 dark:text-amber-400">{receipt.pack_diff_text}</span>
            )}
            <span className="flex items-center gap-1">
              {receipt.warehouse_name || receipt.warehouse_code}
              {receipt.is_defect && <Badge variant="destructive">Lỗi</Badge>}
            </span>
            <span className="text-muted-foreground">Nguồn: {receipt.source_label}</span>
            <span className="text-muted-foreground">{receipt.created_by_name}</span>
            {receipt.status === STOCK_DOC_STATUS_CODE.DRAFT && (
              <Badge variant="secondary" className="border-0 bg-warning/10 text-warning">
                Nháp, chưa xác nhận
              </Badge>
            )}
            {receipt.status === STOCK_DOC_STATUS_CODE.CANCELLED && <Badge variant="outline">Đã hủy</Badge>}
            {receipt.can_cancel && receipt.qty !== null && receipt.qty > 0 && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                className="ml-auto"
                aria-label={`Sửa số nhận ${receipt.doc_no}`}
                onClick={() => onCorrect(receipt)}
              >
                <Pencil className="size-4" />
                Sửa số nhận
              </Button>
            )}
            {receipt.can_cancel && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                className={receipt.qty !== null && receipt.qty > 0 ? undefined : 'ml-auto'}
                onClick={() => onCancel(receipt)}
              >
                <Undo2 className="size-4" />
                Hủy lần nhận
              </Button>
            )}
            {hasNamedLots(receipt) && (
              //  Lô của lần nhận (08 mục 5): một phiếu nhiều lô là một lần nhận, mỗi lô một dòng nhỏ bên dưới.
              <ul className="basis-full space-y-0.5 text-xs text-muted-foreground" aria-label={`Lô của ${receipt.doc_no}`}>
                {(receipt.lots ?? []).map((part) => (
                  <li key={part.line_id} className="flex flex-wrap gap-x-3">
                    <span className={part.lot_no ? 'font-medium text-foreground' : undefined}>{lotPartLabel(part)}</span>
                    <span className="tabular-nums">
                      {lotStockQty(receipt, part) !== null
                        ? qty(lotStockQty(receipt, part), receipt.stock_unit ?? '')
                        : qty(part.qty, unit)}
                    </span>
                    <SerialSummary serials={partSerials(receipt, part)} />
                  </li>
                ))}
              </ul>
            )}
            {!hasNamedLots(receipt) && (receipt.serial_nos ?? receipt.lots?.[0]?.serial_nos)?.length ? (
              <p className="basis-full text-xs text-muted-foreground" aria-label={`Seri của ${receipt.doc_no}`}>
                <SerialSummary serials={receipt.serial_nos ?? receipt.lots?.[0]?.serial_nos} />
              </p>
            ) : null}
          </li>
        ))}
      </ul>
    </div>
  )
}

function PendingList({
  pending,
  unit,
  canSkip,
  onSkip,
  canPack,
  onPack,
}: {
  pending: ReceivingPendingDelta[]
  unit: string
  canSkip: boolean
  onSkip: (row: ReceivingPendingDelta) => void
  canPack: boolean
  onPack: (row: ReceivingPendingDelta) => void
}) {
  return (
    <div className="space-y-1">
      <div className="text-xs font-medium text-warning">Phần chờ ghi sang bên kia</div>
      <ul className="divide-y rounded-md border border-warning/40 bg-card">
        {pending.map((row) => (
          <li key={row.id} className="flex flex-wrap items-center gap-x-4 gap-y-1 px-3 py-2 text-sm">
            <span className="tabular-nums">{qty(row.qty_delta, unit)}</span>
            <span>{labelOf(RECEIPT_DELTA_CAUSE, String(row.cause))}</span>
            {row.warehouse_code && <span className="text-muted-foreground">Kho {row.warehouse_code}</span>}
            {row.error && <span className="text-destructive">{row.error}</span>}
            {canPack && row.needs_pack && (
              <Button type="button" size="sm" className="ml-auto" onClick={() => onPack(row)}>
                Chọn quy cách
              </Button>
            )}
            {canSkip && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                className={canPack && row.needs_pack ? undefined : 'ml-auto'}
                onClick={() => onSkip(row)}
              >
                Bỏ qua
              </Button>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}
