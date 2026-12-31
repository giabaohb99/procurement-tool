import { useQueryClient } from '@tanstack/react-query'
import { ClipboardCheck, FileText, FlaskConical, History, Warehouse, Paperclip, Video, X } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { FormCard } from '@/shared/ui/form-card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { productionReceiptApi } from '../api/production-receipt-api'
import { DateCellInput } from '../components/date-cell-input'
import { PlainField } from '../components/detail-fields'
import { RECEIPT_KINDS } from '../config/production-receipt-kinds'
import { useLineReceipts } from '../hooks/use-production-receipts'
import { useProductionProgress } from '../hooks/use-production-progress'
import type { LabResult, ProductionReceipt, ReceiptInput } from '../types/production-receipt'
import { formatQty } from '../utils/format-qty'
import { todayIso } from '../utils/parse-typed-date'
import { GRID_TABLE, stripe } from './grid-table'
import { lotPeers } from './lot-test'
import { localFileUrls, nowIso, testCode, updateAdditions, useAdditions, type LocalFile, type SampleTest, type TestStatus } from './store'

const LIST = '/production/test-requests'
export const testPath = (test: Pick<SampleTest, 'receiptId' | 'orderId' | 'lineId'>) => `${LIST}/${test.receiptId}?order=${test.orderId}&line=${test.lineId}`
const RESULTS = [['1', 'Đạt'], ['2', 'Không đạt'], ['3', 'Không đạt, vẫn giao khách']] as const

/** Ghi kết quả của một lô xuống mọi phiếu làm ra lô đó: một lượt lưu nên không có chuyện phiếu được phiếu không. */
export function useLabSave() {
  const client = useQueryClient()
  return async (orderId: number, lineId: number, receiptIds: number[], patch: Partial<ReceiptInput>) => {
    await productionReceiptApi.save(orderId, lineId, { qty_ordered: null, qty_sample: null, create: [], update: receiptIds.map((id) => ({ id, ...patch })), cancel: [], restore: [] })
    await Promise.all([queryKeys.productionOrder.all, queryKeys.productionProgress.all].map((queryKey) => client.invalidateQueries({ queryKey })))
  }
}
export const emptyTest = (base: Pick<SampleTest, 'receiptId' | 'orderId' | 'lineId' | 'code' | 'orderCode' | 'processor' | 'product' | 'lot' | 'qty' | 'sentAt'>, status: TestStatus): SampleTest => ({ ...base, status, receivedAt: '', tester: '', deliverAnyway: false, customer: '', note: '', files: [], history: [] })

export function TestBadge({ result, sent, test }: { result: LabResult | number | null; sent: string | null; test?: SampleTest }) {
  const [text, tone] = result === 1 ? ['Đạt', 'done' as const] : result === 2 ? (test?.deliverAnyway ? ['Không đạt, vẫn giao khách', 'returned' as const] : ['Không đạt', 'danger' as const]) : test ? [test.status, test.status === 'Đang test' ? 'progress' as const : 'pending' as const] : sent ? ['Chờ kết quả', 'pending' as const] : ['', 'neutral' as const]
  return text ? <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[tone])}>{text}</Badge> : null
}

export function LocalFiles({ receiptId, files, readOnly = false, onChange }: { receiptId: number; readOnly?: boolean; files: LocalFile[]; onChange: (files: LocalFile[]) => void }) {
  return (
    <div className="flex flex-wrap items-center gap-2 text-sm">
      {files.map((file) => (
        <span key={file.id} className="inline-flex items-center gap-2 rounded-md border bg-card px-2 py-1">
          {file.kind === 'video' ? <Video className="size-4 text-muted-foreground" /> : <FileText className="size-4 text-muted-foreground" />}
          <button type="button" className="text-primary hover:underline" onClick={() => { const url = localFileUrls.get(file.id); if (url) window.open(url); else toast.info('Tệp chỉ giữ tới khi tải lại trang ở bản xem trước') }}>{file.name}</button>
          <span className="text-xs text-muted-foreground">{file.mb.toLocaleString('vi-VN')} MB</span>
          {!readOnly && <button type="button" aria-label={`Bỏ tệp ${file.name}`} onClick={() => onChange(files.filter((item) => item.id !== file.id))}><X className="size-4 text-muted-foreground" /></button>}
        </span>
      ))}
      {readOnly && files.length === 0 && <span className="text-muted-foreground">Chưa có tệp</span>}
      {!readOnly && <Button asChild size="sm" variant="outline"><label className="cursor-pointer"><Paperclip className="size-4" />Đính tệp
        <input hidden multiple type="file" aria-label={`Đính tệp lần nhập ${receiptId}`} accept="video/*,image/*,.pdf,.doc,.docx,.xls,.xlsx" onChange={(event) => {
          const added = [...(event.target.files ?? [])].map((file): LocalFile => { const id = crypto.randomUUID(); localFileUrls.set(id, URL.createObjectURL(file)); return { id, name: file.name, kind: file.type.startsWith('video') ? 'video' : 'file', mb: Math.max(0.1, Math.round(file.size / 104857.6) / 10) } })
          event.target.value = ''
          if (added.length) onChange([...files, ...added])
        }} /></label></Button>}
    </div>
  )
}

interface Row { receiptId: number; orderId: number; lineId: number; code: string; orderCode: string; processor: string; product: string; lot: string; sentAt: string; result: number; test?: SampleTest }
/** Danh sách yêu cầu test: mỗi LÔ đã gửi mẫu là một dòng, dù lô đó có nhiều phiếu nhập. */
export function SampleTestListPage() {
  const navigate = useNavigate()
  const { tests } = useAdditions()
  const { data, isLoading, isError } = useProductionProgress({ page: 1, page_size: 100, sort: 'lab_sent_date', order: 'desc' })
  const [q, setQ] = useState('')
  const [status, setStatus] = useState('all')
  const fromOrders = (data?.items ?? []).filter((row) => row.receipt_id && row.order_id && row.lab_sent_date && (row.receipt_kind ?? 9) <= 3)
    .sort((a, b) => Number(Boolean(tests[b.receipt_id!])) - Number(Boolean(tests[a.receipt_id!])) || a.receipt_id! - b.receipt_id!)
    .filter((row, index, all) => !row.lot_no || all.findIndex((other) => other.order_line_id === row.order_line_id && other.lot_no === row.lot_no) === index)
    .map((row): Row => ({ receiptId: row.receipt_id!, orderId: row.order_id!, lineId: row.order_line_id, code: tests[row.receipt_id!]?.code ?? testCode(row.receipt_id!), orderCode: row.order_code, processor: row.processor_name, product: `${row.product_code} ${row.product_name}`, lot: row.lot_no ?? '', sentAt: row.lab_sent_date!, result: row.lab_result ?? 0, test: tests[row.receipt_id!] }))
  const stateOf = (row: Row): TestStatus => (row.result ? 'Đã có kết quả' : row.test?.status ?? 'Chờ nhận mẫu')
  const rows = fromOrders.sort((a, b) => b.sentAt.localeCompare(a.sentAt)).filter((row) => (status === 'all' || stateOf(row) === status) && `${row.code} ${row.orderCode} ${row.product} ${row.lot}`.toLowerCase().includes(q.toLowerCase()))
  const columns: DataTableColumn<Row>[] = [
    { key: 'code', header: 'Số yêu cầu', width: 120, hideable: false, cell: (row) => <span className="font-medium text-primary">{row.code}</span> },
    { key: 'product', header: 'Sản phẩm', width: 230, wrap: true, cell: (row) => row.product },
    { key: 'lot', header: 'Số lô', width: 130, cell: (row) => row.lot },
    { key: 'order', header: 'Đơn hàng', width: 120, cell: (row) => row.orderCode },
    { key: 'processor', header: 'Nơi gia công', width: 170, wrap: true, cell: (row) => row.processor },
    { key: 'sent', header: 'Ngày gửi mẫu', width: 120, cell: (row) => formatDate(row.sentAt) },
    { key: 'status', header: 'Trạng thái', width: 140, cell: stateOf },
    { key: 'result', header: 'Kết quả', width: 200, cell: (row) => row.result > 0 && <TestBadge result={row.result} sent={row.sentAt} test={row.test} /> },
  ]
  return (
    <PageContainer>
      <PageHeader title="Yêu cầu test mẫu" description="Mỗi lô một yêu cầu, tạo ở phần Theo dõi theo lô của đơn hàng. Ghi kết quả một lần thì mọi phiếu của lô cùng cập nhật." />
      <Card className="p-4">
        <DataTable columns={columns} rows={rows} getRowId={(row) => row.receiptId} idColumn={false} isLoading={isLoading} isError={isError} emptyMessage="Chưa có yêu cầu test nào." storageKey="production.sample-tests" onRowClick={(row) => navigate(testPath(row))}
          toolbar={<><SearchField value={q} onChange={setQ} placeholder="Tìm số yêu cầu, mã hàng, số lô, đơn…" className="md:max-w-xs" />
            <Select value={status} onValueChange={setStatus}><SelectTrigger className="h-9 w-48 text-xs" aria-label="Trạng thái"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="all">Tất cả trạng thái</SelectItem>{(['Chờ nhận mẫu', 'Đang test', 'Đã có kết quả'] as TestStatus[]).map((item) => <SelectItem key={item} value={item}>{item}</SelectItem>)}</SelectContent></Select></>} />
      </Card>
    </PageContainer>
  )
}

export function SampleTestDetailPage() {
  const receiptId = Number(useParams().id)
  const [params] = useSearchParams()
  const orderId = Number(params.get('order'))
  const lineId = Number(params.get('line'))
  const { data } = useLineReceipts(orderId, lineId)
  const { data: progress } = useProductionProgress({ page: 1, page_size: 100, sort: 'lab_sent_date', order: 'desc' })
  const stored = useAdditions().tests[receiptId]
  const receipt = data?.receipts.find((item) => item.id === receiptId)
  const info = progress?.items.find((item) => item.receipt_id === receiptId)
  if (!receipt) return <PageContainer><Skeleton className="h-64 w-full" /></PageContainer>
  const test = stored ?? emptyTest({ receiptId, orderId, lineId, code: testCode(receiptId), orderCode: info?.order_code ?? '', processor: info?.processor_name ?? '', product: info?.product_code ?? '', lot: receipt.lot_no, qty: receipt.qty, sentAt: receipt.lab_sent_date ?? '' }, 'Chờ nhận mẫu')
  return <TestDetail key={receiptId} test={test} receipt={receipt} lot={data?.receipts.filter((item) => (receipt.lot_no ? item.lot_no === receipt.lot_no : item.id === receipt.id)) ?? []} productName={info ? `${info.product_code} ${info.product_name}` : test.product} />
}
function TestDetail({ test, receipt, lot, productName }: { test: SampleTest; receipt: ProductionReceipt; /** Mọi phiếu của lô, kể cả chuyển kho, trả hàng, đã hủy. */ lot: ProductionReceipt[]; productName: string }) {
  const peers = lotPeers(lot, receipt.lot_no)
  const targets = peers.length ? peers.map((item) => item.id) : [test.receiptId]
  const save = useLabSave()
  const [busy, setBusy] = useState(false)
  const [result, setResult] = useState(receipt.lab_result === 2 && test.deliverAnyway ? '3' : receipt.lab_result ? String(receipt.lab_result) : '')
  const [reply, setReply] = useState(receipt.lab_reply_date ?? '')
  const [resolved, setResolved] = useState(receipt.lab_resolved)
  const edit = (change: (draft: SampleTest) => void) => updateAdditions((draft) => { change((draft.tests[test.receiptId] ??= structuredClone(test))) })
  const status: TestStatus = receipt.lab_result ? 'Đã có kết quả' : test.status
  const canType = status === 'Đang test' || status === 'Đã có kết quả'
  const failed = result === '2' || result === '3'
  const give = async () => {
    if (!result) return toast.warning('Chọn kết quả test trước đã')
    const replied = reply || todayIso()
    setBusy(true)
    try {
      await save(test.orderId, test.lineId, targets, { /*  Phiếu nào của lô còn thiếu ngày gửi, mã yêu cầu thì chép luôn. */ lab_request_code: receipt.lab_request_code, lab_sent_date: receipt.lab_sent_date, lab_result: Number(result) === 1 ? 1 : 2, lab_reply_date: replied, lab_resolved: failed && resolved })
      setReply(replied)
      edit((draft) => { draft.status = 'Đã có kết quả'; draft.deliverAnyway = result === '3'; draft.history.push({ at: nowIso(), text: `Ghi kết quả: ${RESULTS[Number(result) - 1][1]}` }) })
      toast.success(`Đã ghi kết quả cho ${targets.length} phiếu của lô, đơn ${test.orderCode} đã cập nhật`)
    } catch { /* lỗi máy chủ đã được báo */ } finally { setBusy(false) }
  }
  const live = lot.filter((item) => !item.is_cancelled)
  const total = (kinds: number[]) => live.filter((item) => kinds.includes(item.kind)).reduce((sum, item) => sum + Number(item.qty), 0)
  const each = (values: (string | null | undefined)[]) => [...new Set(values.filter(Boolean))].join(', ')
  const header: [string, string][] = [
    ['Đơn hàng sản xuất', test.orderCode], ['Nơi gia công', test.processor], ['Sản phẩm', productName],
    ['Số lô', receipt.lot_no], ['Ngày sản xuất', each(peers.map((item) => formatDate(item.mfg_date)))], ['Hạn sử dụng', each(peers.map((item) => formatDate(item.exp_date)))],
    ['Đã làm của lô', formatQty(total([1, 2, 3]))], ['Đã về kho công ty', formatQty(total([4]) - total([5]))], ['Số hóa đơn', each(peers.map((item) => item.invoice_no))],
    ['Ngày gửi mẫu', formatDate(receipt.lab_sent_date)], ['Mã của Lab', receipt.lab_request_code === test.code ? '' : receipt.lab_request_code], ['Số phiếu của lô', String(live.length)],
  ]
  return (
    <PageContainer className="space-y-4">
      <DetailPageHeader backTo={LIST} backLabel="Về danh sách yêu cầu test" title={`Test mẫu ${test.code}`} badges={receipt.lab_result ? <TestBadge result={receipt.lab_result} sent={receipt.lab_sent_date} test={test} /> : <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[status === 'Đang test' ? 'progress' : 'pending'])}>{status}</Badge>}
        actions={[
          { key: 'order', group: 'utility', node: <Button asChild variant="outline"><Link to={appRoutes.production.orderDetail(test.orderId)}>Mở đơn hàng</Link></Button> },
          status === 'Chờ nhận mẫu' && { key: 'take', primary: true, node: <Button onClick={() => { edit((draft) => { draft.status = 'Đang test'; draft.receivedAt = todayIso(); draft.history.push({ at: nowIso(), text: 'Nhận mẫu' }) }); toast.success('Đã nhận mẫu') }}><FlaskConical className="size-4" />Nhận mẫu</Button> },
          canType && { key: 'done', primary: true, node: <Button disabled={busy} onClick={() => void give()}><ClipboardCheck className="size-4" />{receipt.lab_result ? 'Lưu kết quả' : 'Trả kết quả'}</Button> },
        ]} />
      <FormCard title="Thông tin chung" icon={FileText}><div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">{header.map(([label, value]) => <PlainField key={label} label={label}>{value}</PlainField>)}</div></FormCard>
      <FormCard title="Kết quả test" icon={ClipboardCheck}>
        {receipt.lab_result > 0 && !test.receivedAt && <p className="mb-3 text-sm text-muted-foreground">Kết quả nhập từ phiếu kho, chưa qua phòng Lab.</p>}
        {!canType && <p className="mb-3 text-sm text-muted-foreground">Bấm Nhận mẫu để bắt đầu ghi kết quả.</p>}
        <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
          <PlainField label="Ngày nhận mẫu" emptyText="Chưa nhận">{formatDate(test.receivedAt)}</PlainField>
          <div className="space-y-1.5"><p className="text-sm leading-none font-semibold">Ngày Lab phản hồi</p><DateCellInput aria-label="Ngày Lab phản hồi" disabled={!canType} value={reply} onChange={setReply} /></div>
          <div className="space-y-1.5"><p className="text-sm leading-none font-semibold">Kết quả</p><Select value={result} disabled={!canType} onValueChange={setResult}><SelectTrigger className="w-full" aria-label="Kết quả"><SelectValue placeholder="Chọn" /></SelectTrigger><SelectContent>{RESULTS.map(([value, label]) => <SelectItem key={value} value={value}>{label}</SelectItem>)}</SelectContent></Select></div>
          {failed && <div className="space-y-1.5"><p className="text-sm leading-none font-semibold">Phương án khi không đạt</p><Select value={resolved ? '1' : '0'} onValueChange={(value) => setResolved(value === '1')}><SelectTrigger className="w-full" aria-label="Phương án khi không đạt"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="0">Chưa có</SelectItem><SelectItem value="1">Đã có phương án</SelectItem></SelectContent></Select></div>}
          {failed && <div className="space-y-1.5 sm:col-span-2 lg:col-span-3"><p className="text-sm leading-none font-semibold">Khách hàng phản hồi khi không đạt</p><Textarea rows={2} aria-label="Khách hàng phản hồi" defaultValue={test.customer} placeholder="Ví dụ: khách đồng ý nhận, đổi hàng, trả hàng" onBlur={(event) => edit((draft) => { draft.customer = event.target.value })} /></div>}
          <div className="space-y-1.5 sm:col-span-2 lg:col-span-3"><p className="text-sm leading-none font-semibold">Ghi chú của Lab</p><Textarea rows={2} aria-label="Ghi chú của Lab" disabled={!canType} defaultValue={test.note} onBlur={(event) => edit((draft) => { draft.note = event.target.value })} /></div>
        </div>
      </FormCard>
      <FormCard title={`Các phiếu của lô (${lot.length})`} icon={Warehouse}>
        <Table containerClassName={GRID_TABLE}>
          <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['Ngày', 'Số phiếu', 'Loại', 'Từ', 'Tới', 'Số lượng', 'Hóa đơn', 'Kết quả test'].map((head) => <TableHead key={head} className={cn(head === 'Số lượng' && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
          <TableBody>{lot.map((item, index) => (
            <TableRow key={item.id} className={cn(stripe(index), item.is_cancelled && 'text-muted-foreground line-through')}>
              <TableCell>{formatDate(item.doc_date)}</TableCell><TableCell className="font-semibold">{item.stock_doc_code || 'Chưa có số'}</TableCell><TableCell>{RECEIPT_KINDS[item.kind].label}</TableCell><TableCell className="whitespace-normal">{item.from_warehouse_label}</TableCell><TableCell className="whitespace-normal">{item.to_warehouse_label}</TableCell><TableCell className="text-right font-semibold tabular-nums">{formatQty(item.qty)}</TableCell><TableCell>{item.invoice_no}</TableCell>
              <TableCell>{!item.is_cancelled && (receipt.lab_result ? <TestBadge result={receipt.lab_result} sent={receipt.lab_sent_date} test={test} /> : status)}</TableCell>
            </TableRow>
          ))}</TableBody>
        </Table>
      </FormCard>
      <FormCard title="Báo cáo, ảnh, video" icon={Paperclip}><LocalFiles receiptId={test.receiptId} files={test.files} onChange={(files) => edit((draft) => { draft.files = files })} /></FormCard>
      <FormCard title="Lịch sử" icon={History}>{test.history.length ? <ul className="space-y-1.5 text-sm">{test.history.map((item) => <li key={item.at}><span className="text-muted-foreground">{formatDateTime(item.at)}</span> {item.text}</li>)}</ul> : <p className="text-sm text-muted-foreground">Chưa có thao tác nào trên yêu cầu này.</p>}</FormCard>
    </PageContainer>
  )
}
