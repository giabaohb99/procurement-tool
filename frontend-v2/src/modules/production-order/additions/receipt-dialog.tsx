import { ExternalLink, Loader2, Lock, RotateCcw, Save, Trash2 } from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { DateCellInput } from '../components/date-cell-input'
import { FieldGroup, PlainField } from '../components/detail-fields'
import { isProducedKind } from '../config/production-receipt-kinds'
import { useLineReceipts, useOrderReceipts, useReceiptMutations } from '../hooks/use-production-receipts'
import type { ProductionOrderDetail } from '../types/production-order'
import type { LabResult, OrderReceipt, ProductionReceipt, ReceiptInput } from '../types/production-receipt'
import { formatQty } from '../utils/format-qty'
import { packText } from '../utils/order-line-draft'
import { todayIso } from '../utils/parse-typed-date'
import { daysBetween } from '../utils/production-receipt-draft'
import { inheritLab, lotPeers, lotTestReceipt, NO_LAB, type LabFields } from './lot-test'
import { LotTest, LotTestFields } from './lot-test-view'
import { emptyTest, LocalFiles } from './sample-test'
import { testCode, updateAdditions, useAdditions } from './store'
import { Notice } from '../components/notice'

const STOCK_KEYS = ['doc_date', 'qty', 'lot_no', 'mfg_date'] as const
const RESULTS: [string, string][] = [['0', 'Chưa có'], ['1', 'Đạt'], ['2', 'Không đạt'], ['3', 'Không đạt, vẫn giao khách']]
const Field = ({ label, children }: { label: string; children: ReactNode }) => <div className="min-w-0 space-y-1.5"><p className="text-sm leading-none font-semibold">{label}</p>{children}</div>

/** Popup một phiếu kho của đơn: đủ mọi trường, sửa tại chỗ; đơn đã đóng hoặc phiếu đã hủy thì chỉ xem và nói rõ vì sao. */
export function ReceiptDialog({ order, row, docId, onClose }: { order: ProductionOrderDetail; row: OrderReceipt | null; /** Có thì hiện nút mở phiếu bên phân hệ Kho. */ docId?: number; onClose: () => void }) {
  return (
    <Dialog open={row !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-4xl" onOpenAutoFocus={(event) => { event.preventDefault(); (event.currentTarget as HTMLElement).focus({ preventScroll: true }) }}>
        {row && <ReceiptDetail order={order} row={row} docId={docId} onClose={onClose} />}
      </DialogContent>
    </Dialog>
  )
}

function ReceiptDetail({ order, row, docId, onClose }: { order: ProductionOrderDetail; row: OrderReceipt; docId?: number; onClose: () => void }) {
  const { data } = useLineReceipts(order.id, row.order_line_id)
  const receipt = data?.receipts.find((item) => item.id === row.id)
  const line = order.lines.find((item) => item.id === row.order_line_id)
  const canEdit = Boolean(data?.can_edit_receipts) && !receipt?.is_cancelled
  return (
    <>
      <DialogHeader>
        <DialogTitle className="flex flex-wrap items-center gap-2">{row.kind_label} {row.stock_doc_code}{docId && <Button asChild size="sm" variant="outline"><Link to={appRoutes.inventory.stockDocDetail(docId)} target="_blank"><ExternalLink className="size-4" />Mở bên Kho</Link></Button>}</DialogTitle>
        <DialogDescription>{row.product_code} {line?.product_name} · {order.code}</DialogDescription>
      </DialogHeader>
      {!data || !receipt ? <Skeleton className="h-40 w-full" /> : <>
        {!canEdit && <Notice icon={Lock}>{receipt.is_cancelled ? 'Phiếu này đã hủy nên chỉ xem.' : order.closed ? 'Đơn đã đóng nên chỉ xem. Cần sửa thì bấm Mở lại đơn ở đầu trang.' : 'Bạn chỉ có quyền xem phiếu này.'}</Notice>}
        <ReceiptForm key={`${receipt.id}-${receipt.stock_doc_code}`} order={order} row={row} receipt={receipt} receipts={data.receipts} canEdit={canEdit} canRetry={Boolean(data.can_retry_receipts)} onClose={onClose} />
      </>}
    </>
  )
}

function ReceiptForm({ order, row, receipt, receipts, canEdit, canRetry, onClose }: { /** Mọi phiếu của sản phẩm này trong đơn, để biết phiếu nào cùng lô. */ receipts: ProductionReceipt[]; order: ProductionOrderDetail; row: OrderReceipt; receipt: ProductionReceipt; canEdit: boolean; canRetry: boolean; onClose: () => void }) {
  const additions = useAdditions()
  const { save, retry } = useReceiptMutations(order.id, row.order_line_id)
  const [form, setForm] = useState(receipt)
  const all = useOrderReceipts(order.id).data?.items ?? []
  const source = lotTestReceipt(lotPeers(receipts, receipt.lot_no), (id) => Boolean(additions.tests[id]))
  const lotLab: LabFields = { ...NO_LAB, ...inheritLab(lotPeers(receipts, receipt.lot_no)) }
  const [pickedLab, setPickedLab] = useState(lotLab)
  const [result, setResult] = useState(lotLab.lab_result === 2 && source && additions.tests[source.id]?.deliverAnyway ? '3' : String(lotLab.lab_result))
  const [customer, setCustomer] = useState((source && additions.tests[source.id]?.customer) ?? '')
  const failed = result === '2' || result === '3'
  const put = (patch: Partial<ProductionReceipt>) => setForm((value) => ({ ...value, ...patch }))
  const made = isProducedKind(receipt.kind)
  const canLab = canEdit && made
  const packSize = order.lines.find((line) => line.id === row.order_line_id)?.pack_size ?? 0
  const daysLeft = receipt.exp_date ? daysBetween(todayIso(), receipt.exp_date) : 0
  const name = receipt.stock_doc_code || 'lần nhập này'

  const submit = async () => {
    const lab: LabFields = { ...pickedLab, lab_result: Math.min(2, Number(result)) as LabResult, lab_resolved: failed && pickedLab.lab_resolved }
    //  Chỉ gửi ô Lab khi vừa sửa ở đây; đổi số lô thì nơi lưu tự lấy kết quả của lô mới.
    const labChanged = canLab && (Object.keys(lab) as (keyof LabFields)[]).some((key) => (lab[key] || null) !== (lotLab[key] || null))
    const next: ReceiptInput = { ...form, lot_no: form.lot_no.trim(), ...(labChanged && lab) }
    if (labChanged && !next.lot_no) return toast.warning('Ghi số lô trước, kết quả test tính theo lô')
    const keys = ['doc_date', 'qty', 'lot_no', 'mfg_date', 'invoice_no', 'invoice_date', 'lab_request_code', 'lab_sent_date', 'lab_reply_date', 'lab_result', 'lab_resolved', 'vehicle_no', 'driver_name', 'note'] as const
    const changed: (typeof keys)[number][] = keys.filter((key) => (labChanged && key.startsWith('lab_')) || (key === 'qty' ? Number(next.qty) !== Number(receipt.qty) : (next[key] || null) !== (receipt[key] || null)))
    if (Number(next.qty) <= 0) return toast.warning('Số lượng phải lớn hơn 0')
    if (!next.doc_date) return toast.warning('Chưa có ngày')
    if (receipt.stock_doc_code && changed.some((key) => (STOCK_KEYS as readonly string[]).includes(key))
      && !(await confirm({ title: `Cập nhật phiếu ${name}?`, message: 'Bạn vừa đổi ngày, số lượng hoặc lô, nên phiếu trong sổ kho cũng đổi theo.', confirmLabel: 'Cập nhật', cancelLabel: 'Sửa tiếp' }))) return
    try {
      if (changed.length) await save.mutateAsync({ qty_ordered: null, qty_sample: null, create: [], cancel: [], restore: [], update: [{ id: receipt.id, ...Object.fromEntries(changed.map((key) => [key, next[key]])) }] })
      if (failed && canLab) updateAdditions((draft) => {
        const owner = source?.id ?? Math.min(receipt.id, ...lotPeers(receipts, next.lot_no).map((item) => item.id))
        const test = (draft.tests[owner] ??= emptyTest({ receiptId: owner, orderId: order.id, lineId: row.order_line_id, code: testCode(owner), orderCode: order.code, processor: order.processor_name, product: row.product_code, lot: next.lot_no, qty: receipt.qty, sentAt: lab.lab_sent_date ?? todayIso() }, 'Đã có kết quả'))
        test.deliverAnyway = result === '3'
        test.customer = customer
      })
      if (!changed.length) toast.success('Đã lưu')
      onClose()
    } catch { /* lỗi máy chủ đã được báo, giữ ô để sửa */ }
  }
  const cancel = async () => {
    if (!(await confirm({ title: `Hủy phiếu ${name}?`, message: 'Phiếu bị gạch và số hàng trả lại như trước lần này. Danh sách vẫn giữ dòng đã hủy.', confirmLabel: 'Hủy phiếu', cancelLabel: 'Giữ lại' }))) return
    try {
      await save.mutateAsync({ qty_ordered: null, qty_sample: null, create: [], update: [], restore: [], cancel: [receipt.id] })
      onClose()
    } catch { /* lỗi máy chủ đã được báo */ }
  }
  const text = (key: 'lot_no' | 'invoice_no' | 'vehicle_no' | 'driver_name' | 'note', label: string, max: number) => canEdit ? <Field label={label}><Input className="bg-card" maxLength={max} aria-label={label} value={form[key]} onChange={(event) => put({ [key]: event.target.value })} /></Field> : <PlainField label={label}>{form[key]}</PlainField>
  const date = (key: 'doc_date' | 'mfg_date' | 'invoice_date', label: string) => canEdit ? <Field label={label}><DateCellInput aria-label={label} value={form[key] ?? ''} onChange={(value) => put({ [key]: value || null })} /></Field> : <PlainField label={label}>{formatDate(form[key])}</PlainField>
  const grid = 'lg:grid-cols-3'
  return (
    <div className="space-y-4">
      <p className="text-sm">{receipt.from_warehouse_label && <><b>Từ</b> {receipt.from_warehouse_label} </>}<b>{receipt.from_warehouse_label ? 'tới' : 'Vào'}</b> {receipt.to_warehouse_label}. <b>Sổ kho:</b> {receipt.is_cancelled ? 'đã hủy' : receipt.state === 2 ? 'đã vào sổ' : receipt.state === 4 ? 'vào sổ lỗi' : 'chờ vào sổ'}</p>
      {!receipt.is_cancelled && (receipt.state === 1 || receipt.state === 4) && canRetry && <Button type="button" size="sm" variant="outline" disabled={retry.isPending} onClick={() => retry.mutate(receipt.id)}><RotateCcw className="size-4" />Ghi lại vào sổ kho</Button>}
      <FieldGroup title="Hàng" className={grid}>
        {date('doc_date', 'Ngày')}
        {canEdit ? <Field label="Số lượng"><NumberInput aria-label="Số lượng" value={Number(form.qty)} onChange={(qty) => put({ qty: String(qty) })} />{packSize > 0 && <p className="text-xs text-muted-foreground">{packText(Number(form.qty), packSize)}</p>}</Field> : <PlainField label="Số lượng">{formatQty(receipt.qty)}{packSize > 0 && <span className="ml-2 text-xs font-normal text-muted-foreground">{packText(Number(receipt.qty), packSize)}</span>}</PlainField>}
        {text('lot_no', 'Mã lô', 50)}
        {made && date('mfg_date', 'Ngày sản xuất')}
        {made && <PlainField label="Hạn sử dụng" emptyText="Máy tính từ ngày sản xuất">{receipt.exp_date && <>{formatDate(receipt.exp_date)}<span className="ml-2 text-xs font-normal text-muted-foreground">{daysLeft < 0 ? `quá hạn ${-daysLeft} ngày` : `còn ${formatQty(daysLeft)} ngày`}</span></>}</PlainField>}
        {text('vehicle_no', 'Biển số xe', 30)}{text('driver_name', 'Tài xế', 100)}{text('note', 'Ghi chú', 500)}
      </FieldGroup>
      {made && <FieldGroup title="Hóa đơn" className={grid}>{text('invoice_no', 'Số hóa đơn', 255)}{date('invoice_date', 'Ngày hóa đơn')}</FieldGroup>}
      <FieldGroup title={row.lot_no ? `Test của lô ${row.lot_no}` : 'Test mẫu'} aside={canLab && 'Chưa có phòng Lab thì nhập kết quả ở đây, máy tạo yêu cầu test và áp cho cả lô'} className={grid}>
        {!canLab ? <LotTestFields order={order} lineId={row.order_line_id} lot={receipt.lot_no} items={all} reply={source?.lab_reply_date} resolved={source?.lab_resolved} /> : <>
          <PlainField label="Yêu cầu test"><LotTest order={order} lineId={row.order_line_id} lot={receipt.lot_no} items={all} /></PlainField>
          <Field label="Mã của Lab"><Input className="bg-card" maxLength={50} aria-label="Mã của Lab" value={pickedLab.lab_request_code} onChange={(event) => setPickedLab({ ...pickedLab, lab_request_code: event.target.value })} /></Field>
          <Field label="Ngày gửi mẫu"><DateCellInput aria-label="Ngày gửi mẫu" value={pickedLab.lab_sent_date ?? ''} onChange={(value) => setPickedLab({ ...pickedLab, lab_sent_date: value || null })} /></Field>
          <Field label="Ngày Lab phản hồi"><DateCellInput aria-label="Ngày Lab phản hồi" value={pickedLab.lab_reply_date ?? ''} onChange={(value) => setPickedLab({ ...pickedLab, lab_reply_date: value || null })} /></Field>
          <Field label="Kết quả"><Select value={result} onValueChange={setResult}><SelectTrigger className="w-full bg-card" aria-label="Kết quả test"><SelectValue /></SelectTrigger><SelectContent>{RESULTS.map(([value, label]) => <SelectItem key={value} value={value}>{label}</SelectItem>)}</SelectContent></Select></Field>
          {failed && <Field label="Phương án khi không đạt"><Select value={pickedLab.lab_resolved ? '1' : '0'} onValueChange={(value) => setPickedLab({ ...pickedLab, lab_resolved: value === '1' })}><SelectTrigger className="w-full bg-card" aria-label="Phương án khi không đạt"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="0">Chưa có</SelectItem><SelectItem value="1">Đã có phương án</SelectItem></SelectContent></Select></Field>}
          {failed && <div className="col-span-full"><Field label="Khách hàng phản hồi khi không đạt"><Input className="bg-card" aria-label="Khách hàng phản hồi" value={customer} onChange={(event) => setCustomer(event.target.value)} /></Field></div>}
        </>}
      </FieldGroup>
      <FieldGroup title="Tệp" className="sm:grid-cols-1"><LocalFiles receiptId={row.id} readOnly={!canEdit} files={additions.files[row.id] ?? []} onChange={(files) => updateAdditions((draft) => { draft.files[row.id] = files })} /></FieldGroup>
      <div className="flex flex-wrap justify-end gap-2 border-t pt-3">
        {canEdit && <Button type="button" variant="outline" className="mr-auto text-destructive" disabled={save.isPending} onClick={() => void cancel()}><Trash2 className="size-4" />Hủy phiếu này</Button>}
        <Button type="button" variant="outline" onClick={onClose}>Đóng</Button>
        {canEdit && <Button type="button" disabled={save.isPending} onClick={() => void submit()}>{save.isPending ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}Lưu</Button>}
      </div>
    </div>
  )
}
