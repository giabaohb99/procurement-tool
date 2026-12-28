import type { AxiosError } from 'axios'
import { Check, Loader2 } from 'lucide-react'
import { useImperativeHandle, useLayoutEffect, useRef, useState, type Ref } from 'react'
import { flushSync } from 'react-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { Progress } from '@/shared/ui/progress'
import { Skeleton } from '@/shared/ui/skeleton'
import { isReceiptOffline } from '../api/production-receipt-api'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import {
  useLineReceipts,
  usePostingQueue,
  useReceiptMutations,
  useReceiptOrderNotice,
} from '../hooks/use-production-receipts'
import type { ReceiptKind, ReceiptWarehouses } from '../types/production-receipt'
import { formatQty } from '../utils/format-qty'
import { readFieldErrors } from '../utils/order-line-draft'
import { todayIso } from '../utils/parse-typed-date'
import {
  addReceipt,
  buildReceiptRows,
  countReceiptChanges,
  EMPTY_RECEIPT_DRAFT,
  parseReceiptErrors,
  patchReceipt,
  postingOrder,
  receiptQtyId,
  toggleRemoveReceipt,
  toReceiptSaveInput,
  validateReceipts,
  type ReceiptChanges,
  type ReceiptErrors,
  type ReceiptField,
  type ReceiptFields,
  type ReceiptRow,
} from '../utils/production-receipt-draft'
import { ProductionReceiptGrid } from './production-receipt-grid'

/** Số gốc và số đang gõ ở ô của popup; `to` khác `from` là có đổi. */
export interface QtyChange {
  from: number
  to: number
}

export interface ProductionReceiptEditorHandle {
  /** Cửa đóng DUY NHẤT của popup: nút Đóng, Lưu, x, Esc, bấm ra ngoài đều gọi hàm này. */
  requestClose: () => void
}

interface ProductionReceiptEditorProps {
  ref?: Ref<ProductionReceiptEditorHandle>
  orderId: number
  lineId: number
  /** Cho câu *Bạn vừa ghi cho ...*, ví dụ *dòng 1 của DHSX00031*. */
  lineLabel: string
  packSize: number
  canEdit: boolean
  qtyOrdered: QtyChange
  qtySample: QtyChange
  /** Đóng popup thật: không có gì đổi, đã lưu xong, hoặc người dùng chọn không lưu. */
  onClose: () => void
}

const NO_WAREHOUSES: ReceiptWarehouses = { processor: null, company: null }

/**
 * Nửa dưới của popup dòng đơn (M8): bảng *Nhập kho nhiều lần* cùng hộp hỏi khi đóng. Đang gõ chỉ là nháp; đóng popup
 * mà có thay đổi thì hỏi một lần rồi lưu cả lần nhập lẫn số đặt, số mẫu trong một lượt (hợp đồng mục 7.2). Lần nhập nào
 * lưu rồi mà chưa vào được sổ kho thì popup ở lại để bấm *Làm lại*.
 */
export function ProductionReceiptEditor({
  ref,
  orderId,
  lineId,
  lineLabel,
  packSize,
  canEdit,
  qtyOrdered,
  qtySample,
  onClose,
}: ProductionReceiptEditorProps) {
  const offline = isReceiptOffline()
  const { can } = usePermission()
  const { data, isLoading, isError } = useLineReceipts(orderId, lineId)
  const { save, saveQty, retry, refresh } = useReceiptMutations(orderId, lineId)
  const posting = usePostingQueue(orderId, lineId, refresh)
  const orderNotice = useReceiptOrderNotice(orderId)
  const [draft, setDraft] = useState(EMPTY_RECEIPT_DRAFT)
  const [errors, setErrors] = useState<Record<string, ReceiptErrors>>({})
  const [invalidDates, setInvalidDates] = useState<ReadonlySet<string>>(new Set())
  const [asking, setAsking] = useState(false)
  /** Lưu mà máy chủ lỗi giữa chừng: lần nhập có thể đã vào rồi, bấm lưu lại là thành phiếu đôi. */
  const [maybeSaved, setMaybeSaved] = useState(false)
  const nextKeyRef = useRef(0)
  //  `disabled` chưa kịp đổi giữa hai cú bấm đúp. Lưu xong mà đóng hộp thì giữ nguyên cờ: hộp còn nằm đó một nhịp để
  //  chạy hiệu ứng, bấm trúng lúc ấy là tạo phiếu lần hai.
  const busyRef = useRef(false)

  const editable = canEdit && (data?.can_edit_receipts ?? false)
  //  Đơn đóng hay hủy khi còn lần chờ ghi sổ thì bảng khóa, nhưng hàng đã nhập vẫn phải vào sổ: máy chủ nhận `retry` với
  //  người có quyền sửa đơn, bất kể trạng thái đơn.
  //  Cờ máy chủ `can_retry_receipts` xét cả phạm vi đơn (người ngoài phạm vi không thấy nút); máy chủ cũ thì luật cũ.
  const canPost = data?.can_retry_receipts ?? (editable || can(PRODUCTION_ENTITY.order, 'write'))
  const warehouses = data?.warehouses ?? NO_WAREHOUSES
  const rows = buildReceiptRows(data?.receipts ?? [], draft)
  const changes = countReceiptChanges(rows)
  const receiptChanged = changes.created + changes.updated + changes.infoOnly + changes.cancelled + changes.restored > 0
  const qtyChanged = qtyOrdered.from !== qtyOrdered.to || qtySample.from !== qtySample.to
  const pending = save.isPending || saveQty.isPending
  const waitingIds = data?.pending_ids ?? postingOrder(data?.receipts ?? [])

  const clearErrors = (row: ReceiptRow) => setErrors(({ [row.key]: _fixed, ...rest }) => rest)

  const patchRow = (row: ReceiptRow, patch: Partial<ReceiptFields>) => {
    setDraft((current) => patchReceipt(current, row, patch))
    clearErrors(row)
  }

  const toggleRemove = (row: ReceiptRow) => {
    setDraft((current) => toggleRemoveReceipt(current, row))
    clearErrors(row)
    //  Ô ngày sai của dòng bị bỏ đi thì không còn gì để sửa.
    setInvalidDates((current) => new Set([...current].filter((item) => !item.startsWith(`${row.key}.`))))
  }

  const addRow = (kind: ReceiptKind) => {
    nextKeyRef.current += 1
    const key = `new-${nextKeyRef.current}`
    setDraft((current) => addReceipt(current, buildReceiptRows(data?.receipts ?? [], current), kind, key, todayIso()))
    setTimeout(() => document.getElementById(receiptQtyId(key))?.focus())
  }

  const markDateInvalid = (row: ReceiptRow, field: ReceiptField, invalid: boolean) =>
    setInvalidDates((current) => {
      const next = new Set(current)
      if (invalid) next.add(`${row.key}.${field}`)
      else next.delete(`${row.key}.${field}`)
      return next
    })

  const askOrClose = () => {
    if (pending) return
    //  Đang hỏi mà bấm Esc hay bấm ra ngoài là quay lại nhập tiếp, không phải bỏ những gì đã gõ.
    if (asking) return setAsking(false)
    if (receiptChanged || qtyChanged || changes.blank > 0 || invalidDates.size > 0) return setAsking(true)
    onClose()
  }
  const askOrCloseRef = useRef(askOrClose)
  useLayoutEffect(() => {
    askOrCloseRef.current = askOrClose
  })
  useImperativeHandle(
    ref,
    () => ({
      requestClose: () => {
        //  Ô ngày và ô số chỉ ghi khi rời ô: Esc giữa lúc gõ thì phải cho ô ghi xong rồi mới xét có đổi hay không.
        flushSync(() => {
          if (document.activeElement instanceof HTMLElement) document.activeElement.blur()
        })
        askOrCloseRef.current()
      },
    }),
    [],
  )

  const showErrors = (found: Record<string, ReceiptErrors>) => {
    setErrors(found)
    setAsking(false)
    //  Đợi các câu lỗi vẽ ra rồi mới cuộn tới câu đầu tiên.
    setTimeout(() => document.querySelector('[data-receipt-error]')?.scrollIntoView?.({ block: 'center', inline: 'center' }))
  }

  const confirmSave = async () => {
    if (busyRef.current) return
    const found = validateReceipts(rows, todayIso())
    if (Object.keys(found).length > 0 || invalidDates.size > 0) {
      showErrors(found)
      toast.error('Còn ô chưa đúng, xem các ô báo đỏ trong bảng nhập kho')
      return
    }
    if (qtyOrdered.to <= 0) {
      setAsking(false)
      toast.error('Số đặt phải lớn hơn 0')
      return
    }
    const ordered = qtyOrdered.from === qtyOrdered.to ? null : String(qtyOrdered.to)
    const sample = qtySample.from === qtySample.to ? null : String(qtySample.to)
    busyRef.current = true
    try {
      if (!receiptChanged) {
        await saveQty.mutateAsync({ ...(ordered && { qty_ordered: ordered }), ...(sample && { qty_sample: sample }) })
        return onClose()
      }
      setMaybeSaved(false)
      const { receipts, summary } = await save.mutateAsync(toReceiptSaveInput(rows, warehouses, { ordered, sample }))
      const queue = receipts.filter((receipt) => receipt.state === 1).map((receipt) => receipt.id)
      if (summary.failed === 0 && queue.length === 0) return onClose()
      //  Lần nhập đã lưu hết, chỉ là chưa vào sổ: nháp xong việc, ở lại để ghi sổ tiếp hoặc xem lỗi và bấm Làm lại.
      setDraft(EMPTY_RECEIPT_DRAFT)
      setErrors({})
      setAsking(false)
      if (queue.length > 0 && (await posting.run(queue)) && summary.failed === 0) return onClose()
      busyRef.current = false
    } catch (error) {
      busyRef.current = false
      //  Câu lỗi chung đã được báo; ở đây chỉ tô đỏ đúng ô máy chủ chỉ ra và giữ nguyên chữ đã gõ.
      showErrors(parseReceiptErrors(readFieldErrors(error), rows))
      const status = (error as AxiosError).response?.status
      if (receiptChanged && !(status && status < 500)) {
        setMaybeSaved(true)
        void refresh()
      }
    }
  }

  return (
    <>
      {offline ? (
        <p role="note" className="rounded-md border border-dashed px-3 py-2 text-sm text-muted-foreground">
          Phần nhập kho chưa nối máy chủ.
        </p>
      ) : isLoading ? (
        <Skeleton className="h-40 w-full" />
      ) : isError || !data ? (
        <p role="alert" className="text-sm text-destructive">
          Không tải được các lần nhập kho.
        </p>
      ) : (
        <div className="space-y-2">
          {maybeSaved && (
            <p role="alert" className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm text-warning">
              Máy chủ lỗi giữa chừng, lần nhập vừa ghi có thể đã được lưu. Xem lại bảng: dòng nào đã có thì xóa dòng mới
              trùng với nó rồi hãy lưu tiếp.
            </p>
          )}
          {editable && orderNotice && (
            <p role="note" className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm text-warning">
              {orderNotice}. Vẫn ghi được lần nhập.
            </p>
          )}
          {editable && !(warehouses.processor && warehouses.company) && (
            <p role="note" className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm text-warning">
              {warehouses.processor ? 'Công ty' : 'Nơi gia công'} chưa có kho bật sổ. Lần nhập vẫn lưu được nhưng chưa vào
              được sổ kho; nhờ quản lý kho bật sổ rồi bấm Làm lại.
            </p>
          )}
          {posting.progress ? (
            <div role="status" className="space-y-1.5 rounded-md border bg-muted/50 px-3 py-2 text-sm">
              <p>
                Đang ghi sổ {posting.progress.done + 1}/{posting.progress.total}. Đóng hộp thì các lần còn lại vẫn chờ ghi
                sổ.
              </p>
              <Progress value={(posting.progress.done / posting.progress.total) * 100} className="h-1.5" />
            </div>
          ) : (
            canPost &&
            waitingIds.length > 0 && (
              <div className="flex flex-wrap items-center gap-3 rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm text-warning">
                <span>Còn {waitingIds.length} lần nhập chờ ghi sổ; số trên đơn chưa tính các lần này.</span>
                <Button type="button" size="sm" variant="outline" onClick={() => void posting.run(waitingIds)}>
                  Ghi sổ tiếp
                </Button>
              </div>
            )
          )}
          <ProductionReceiptGrid
            rows={rows}
            //  Đang ghi sổ thì khóa bảng: sửa một lần vừa gửi đi ghi là không biết sổ ăn theo số nào.
            canEdit={editable && posting.progress === null}
            canRetry={canPost && posting.progress === null}
            warehouses={warehouses}
            shelfLifeDays={data.shelf_life_days}
            packSize={packSize}
            errors={errors}
            retryingId={posting.progress?.currentId ?? (retry.isPending ? retry.variables : null)}
            onPatch={patchRow}
            onToggleRemove={toggleRemove}
            onAdd={addRow}
            onRetry={(receiptId) => retry.mutate(receiptId)}
            onDateInvalid={markDateInvalid}
          />
        </div>
      )}
      {asking && (
        <ConfirmPanel
          lineLabel={lineLabel}
          changes={changes}
          qtyOrdered={qtyOrdered}
          qtySample={qtySample}
          hasInvalidDate={invalidDates.size > 0}
          canSave={receiptChanged || qtyChanged}
          pending={pending}
          onBack={() => setAsking(false)}
          onDiscard={onClose}
          onConfirm={() => void confirmSave()}
        />
      )}
    </>
  )
}

/** Hộp hỏi đè trong popup (thiết kế màn hình mục 5.3, plan điều 17): nói rõ sẽ tạo, cập nhật, hủy bao nhiêu phiếu kho. */
function ConfirmPanel({
  lineLabel,
  changes,
  qtyOrdered,
  qtySample,
  hasInvalidDate,
  canSave,
  pending,
  onBack,
  onDiscard,
  onConfirm,
}: {
  lineLabel: string
  changes: ReceiptChanges
  qtyOrdered: QtyChange
  qtySample: QtyChange
  hasInvalidDate: boolean
  canSave: boolean
  pending: boolean
  onBack: () => void
  onDiscard: () => void
  onConfirm: () => void
}) {
  const { created, updated, infoOnly, cancelled, restored, blank } = changes
  const touchesStock = created + updated + cancelled > 0
  const title = touchesStock ? 'Xác nhận tạo và cập nhật phiếu kho?' : canSave ? 'Lưu thay đổi của dòng?' : 'Đóng mà không lưu?'
  return (
    <div className="absolute inset-0 z-40 flex items-center justify-center rounded-lg bg-background/80 p-4">
      <div role="alertdialog" aria-label={title} className="w-full max-w-md space-y-3 rounded-lg border bg-background p-5 shadow-lg">
        <h3 className="text-base font-semibold">{title}</h3>
        <p className="text-sm text-muted-foreground">Bạn vừa ghi cho {lineLabel}:</p>
        <ul className="list-disc space-y-1 pl-5 text-sm">
          {created > 0 && (
            <li>
              {created} lần nhập mới: máy <b>tạo {created} phiếu kho</b>
            </li>
          )}
          {updated > 0 && (
            <li>
              {updated} lần nhập có sửa: máy <b>cập nhật {updated} phiếu kho</b>
            </li>
          )}
          {cancelled > 0 && (
            <li>
              {cancelled} lần nhập bị bỏ: máy <b>hủy {cancelled} phiếu kho</b>
            </li>
          )}
          {restored > 0 && <li>{restored} lần nhập thôi bỏ: giữ lại phiếu kho đang có</li>}
          {infoOnly > 0 && <li>{infoOnly} lần nhập chỉ sửa hóa đơn, Lab, xe hoặc ghi chú: không lập lại phiếu kho</li>}
          {qtyOrdered.from !== qtyOrdered.to && (
            <li>
              Số đặt: {formatQty(qtyOrdered.from)} thành {formatQty(qtyOrdered.to)}
            </li>
          )}
          {qtySample.from !== qtySample.to && (
            <li>
              Số mẫu Lab: {formatQty(qtySample.from)} thành {formatQty(qtySample.to)}
            </li>
          )}
          {blank > 0 && <li className="text-destructive">{blank} dòng mới chưa có số lượng sẽ bị bỏ qua</li>}
          {hasInvalidDate && <li className="text-destructive">Còn ô ngày ghi sai, cần sửa trước khi lưu</li>}
        </ul>
        <div className="flex flex-wrap justify-end gap-2">
          <Button type="button" variant="outline" autoFocus disabled={pending} onClick={onBack}>
            Nhập tiếp
          </Button>
          <Button type="button" variant="outline" className="text-destructive" disabled={pending} onClick={onDiscard}>
            Đóng, không lưu
          </Button>
          {canSave && (
            <Button type="button" disabled={pending} onClick={onConfirm}>
              {pending ? <Loader2 className="size-4 animate-spin" /> : <Check className="size-4" />}
              Xác nhận
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}
