import { useQueryClient } from '@tanstack/react-query'
import { ClipboardPlus, Factory, Loader2, Plus, Trash2 } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { FormCard } from '@/shared/ui/form-card'
import { NumberInput } from '@/shared/ui/number-input'
import { PageContainer } from '@/shared/ui/page-container'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatDate } from '@/shared/utils/format-date'
import { getOrderPrefill, getProductionOrder, saveProductionOrder } from '../api/production-order-api'
import { RequestProductSelect } from '../components/request-product-select'
import { useCompanyOptions, useProcessorOptions, useWaitingLines } from '../hooks/use-production-orders'
import type { WaitingLine } from '../types/production-order'
import type { RequestProductOption } from '../types/production-request'
import { formatQty } from '../utils/format-qty'
import { parseLineIds } from '../utils/parse-line-ids'
import { todayIso } from '../utils/parse-typed-date'
import { GRID_TABLE, stripe } from './grid-table'
import { LineBomField, chooseBom } from './line-bom'
import { useAdditions } from './store'

interface Change { on?: boolean; processor?: number; qty?: number }
/** Sản phẩm thêm tay, không từ yêu cầu nào; `id` âm để không trùng dòng yêu cầu. */
interface Extra { id: number; product: RequestProductOption | null; company: number; processor: number; qty: number }
const NONE = 0

/**
 * Màn phụ mở từ Yêu cầu sản xuất (không có trên menu): các dòng chờ lên đơn gom sẵn theo nơi gia công, đổi nơi làm hay số đặt
 * rồi tạo đơn nháp. Dùng đúng đường *Chờ lên đơn* và *Tạo đơn* đang chạy. Máy chủ bắt một đơn một công ty nên mỗi công ty một đơn.
 */
export function BuildOrdersPage() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const wanted = useMemo(() => parseLineIds(params.get('lines')), [params])
  const { data, isLoading } = useWaitingLines({ page: 1, page_size: 200 })
  const { data: processors } = useProcessorOptions()
  const [changes, setChanges] = useState<Record<number, Change>>({})
  const [saving, setSaving] = useState(false)
  const busy = useRef(false)
  const { data: companies } = useCompanyOptions()
  const [extras, setExtras] = useState<Extra[]>([])
  const { lineBom } = useAdditions()
  const putExtra = (id: number, change: Partial<Extra>) => setExtras((all) => all.map((item) => (item.id === id ? { ...item, ...change } : item)))
  const put = (id: number, change: Change) => setChanges((all) => ({ ...all, [id]: { ...all[id], ...change } }))
  const waiting = (data?.items ?? []).map((line) => {
    const change = changes[line.request_line_id] ?? {}
    return { line, extra: null as Extra | null, on: change.on ?? wanted.includes(line.request_line_id), processor: change.processor ?? line.wish_processor_id ?? NONE, qty: change.qty ?? Number(line.qty_remaining) }
  }).sort((a, b) => Number(b.on) - Number(a.on) || a.line.need_date.localeCompare(b.line.need_date))
  const names = new Map((processors ?? []).map((item) => [item.id, item.name]))
  const free = extras.map((extra) => ({
    line: { request_line_id: extra.id, request_id: 0, request_code: '', product_id: extra.product?.id ?? 0, product_code: extra.product?.code ?? '', product_name: extra.product?.name ?? '', qty: '0', qty_ordered: '0', qty_remaining: '0', need_date: '', wish_processor_id: null, wish_processor_name: '', company_id: extra.company || (waiting[0]?.line.company_id ?? companies?.[0]?.id ?? 0), company_name: '' } satisfies WaitingLine as WaitingLine,
    extra: extra as Extra | null, on: true, processor: extra.processor, qty: extra.qty,
  }))
  const rows = [...free, ...waiting]
  const groups = [...new Set(rows.map((row) => row.processor))].map((id) => ({ id, name: id ? (names.get(id) ?? rows.find((row) => row.line.wish_processor_id === id)?.line.wish_processor_name ?? '') : 'Chưa chọn nơi gia công', rows: rows.filter((row) => row.processor === id) }))
    .sort((a, b) => b.rows.filter((row) => row.on).length - a.rows.filter((row) => row.on).length)
  const ready = rows.filter((row) => row.on && row.qty > 0 && row.processor && row.line.product_id)
  const keyOf = (row: (typeof ready)[number]) => `${row.processor}-${row.line.company_id}`
  const orders = [...new Set(ready.map(keyOf))].map((key) => ready.filter((row) => keyOf(row) === key))

  const create = async () => {
    if (busy.current) return
    busy.current = true
    setSaving(true)
    const done: { id: number; code: string }[] = []
    try {
      const fromRequests = ready.filter((row) => !row.extra).map((row) => row.line.request_line_id)
      const prefill = fromRequests.length ? await getOrderPrefill(fromRequests) : null
      const packs = new Map((prefill?.lines ?? []).map((line) => [line.request_line_id, line.pack_size]))
      for (const group of orders) {
        const saved = await saveProductionOrder(null, { company_id: group[0].line.company_id, processor_id: group[0].processor, order_date: todayIso(), note: '', lines: group.map(({ line, extra, qty }) => ({ request_line_id: extra ? null : line.request_line_id, product_id: line.product_id, qty_ordered: String(qty), qty_sample: '0', pack_size: (extra ? extra.product?.pack_size : packs.get(line.request_line_id)) || undefined })) })
        done.push(saved)
        const { lines } = await getProductionOrder(saved.id)
        group.forEach(({ line, extra }, index) => {
          const picked = lineBom[`order-build${line.request_line_id}`] ?? (extra ? undefined : lineBom[`request-${line.request_line_id}`])
          if (picked && lines[index]?.product_id === line.product_id) chooseBom({ kind: 'order', id: lines[index].id }, picked)
        })
      }
    } catch { /* lỗi máy chủ đã được báo; đơn tạo trước đó vẫn giữ */ }
    await Promise.all([queryKeys.productionOrder.all, queryKeys.productionRequest.all].map((queryKey) => queryClient.invalidateQueries({ queryKey })))
    busy.current = false
    setSaving(false)
    if (!done.length) return
    toast.success(`Đã tạo ${done.length} đơn nháp: ${done.map((order) => order.code).join(', ')}`)
    if (done.length === orders.length) navigate(done.length === 1 ? appRoutes.production.orderDetail(done[0].id) : appRoutes.production.orders)
  }
  return (
    <PageContainer className="space-y-4">
      <DetailPageHeader backTo={appRoutes.production.requests} backLabel="Về Yêu cầu sản xuất" title="Lên đơn hàng sản xuất"
        actions={[{ key: 'create', primary: true, node: <Button disabled={!orders.length || saving} onClick={() => void create()}>{saving ? <Loader2 className="size-4 animate-spin" /> : <ClipboardPlus className="size-4" />}Tạo {orders.length || ''} đơn hàng</Button> }, { key: 'extra', group: 'utility', node: <Button type="button" variant="outline" onClick={() => setExtras((all) => [...all, { id: -(all.length + 1), product: null, company: 0, processor: NONE, qty: 0 }])}><Plus className="size-4" />Thêm sản phẩm ngoài yêu cầu</Button> }]} />
      <p className="text-sm text-muted-foreground">Sản phẩm chờ lên đơn, gom theo nơi gia công. Tick sản phẩm cần làm, chọn định mức, đổi cột <b>Làm ở</b> để chuyển nơi khác; đặt ít hơn thì phần còn lại vẫn chờ ở đây. Mỗi nơi gia công và mỗi công ty thành một đơn nháp.</p>
      {isLoading && <Skeleton className="h-64 w-full" />}
      {!isLoading && !rows.length && <Card className="p-4 text-sm text-muted-foreground">Không còn dòng nào chờ lên đơn.</Card>}
      {groups.map((group) => (
        <FormCard key={group.id} title={group.name} icon={Factory} actions={<span className="text-sm text-muted-foreground">Chọn {group.rows.filter((row) => row.on).length}/{group.rows.length} dòng</span>}>
          <Table containerClassName={GRID_TABLE}>
            <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['', 'Sản phẩm', 'Yêu cầu, công ty', 'Còn chờ', 'Số đặt', 'Định mức', 'Làm ở'].map((head, index) => <TableHead key={head || index} className={index === 3 || index === 4 ? 'text-right' : undefined}>{head}</TableHead>)}</TableRow></TableHeader>
            <TableBody>{group.rows.map(({ line, extra, on, processor, qty }, index) => (
              <TableRow key={line.request_line_id} className={stripe(index)}>
                <TableCell className="w-10">{extra ? <Button type="button" variant="ghost" size="icon-sm" aria-label="Bỏ sản phẩm thêm tay" onClick={() => setExtras((all) => all.filter((item) => item.id !== extra.id))}><Trash2 className="size-4" /></Button> : <Checkbox checked={on} aria-label={`Chọn ${rowName(line)}`} onCheckedChange={(value) => put(line.request_line_id, { on: value === true })} />}</TableCell>
                <TableCell className="min-w-44 whitespace-normal">{extra ? <><RequestProductSelect productId={extra.product?.id ?? null} productCode={extra.product?.code ?? ''} ariaLabel="Mã hàng thêm tay" onPick={(product) => putExtra(extra.id, { product })} /><span className="block text-xs text-muted-foreground">{extra.product?.name}</span></> : <><b>{line.product_code}</b><span className="block text-xs text-muted-foreground">{line.product_name}</span></>}</TableCell>
                <TableCell className="min-w-44 whitespace-normal">
                  {extra ? <Select value={String(line.company_id || '')} onValueChange={(value) => putExtra(extra.id, { company: Number(value) })}><SelectTrigger size="sm" className="w-full" aria-label="Công ty"><SelectValue /></SelectTrigger><SelectContent>{(companies ?? []).map((item) => <SelectItem key={item.id} value={String(item.id)}>{item.name}</SelectItem>)}</SelectContent></Select>
                    : <><b className="font-medium">{line.request_code}</b>, cần {formatDate(line.need_date)}<span className="block text-xs text-muted-foreground">{line.company_name}</span></>}
                </TableCell>
                <TableCell className="text-right tabular-nums">{!extra && formatQty(line.qty_remaining)}</TableCell>
                <TableCell><span className="flex justify-end"><NumberInput className="w-28 text-right" value={qty} aria-label={`Số đặt ${rowName(line)}`} onChange={(value) => (extra ? putExtra(extra.id, { qty: value }) : put(line.request_line_id, { qty: value }))} /></span></TableCell>
                <TableCell><LineBomField className="h-9 w-52" line={{ kind: 'order', id: null, key: `build${line.request_line_id}`, requestLineId: extra ? null : line.request_line_id, productId: line.product_id || null }} label={`Định mức ${rowName(line)}`} /></TableCell>
                <TableCell><SearchSelect className="h-9 w-44" value={processor ? String(processor) : ''} options={(processors ?? []).map((item) => ({ value: String(item.id), label: item.name }))} placeholder="Chọn nơi gia công" searchPlaceholder="Tìm nơi gia công…" emptyMessage="Không tìm thấy" ariaLabel={`Làm ở ${rowName(line)}`} onChange={(value) => (extra ? putExtra(extra.id, { processor: Number(value) }) : put(line.request_line_id, { processor: Number(value) }))} />{line.wish_processor_id !== processor && line.wish_processor_name && <span className="mt-1 block text-xs text-warning">Kinh doanh đề nghị: {line.wish_processor_name}</span>}</TableCell>
              </TableRow>
            ))}</TableBody>
          </Table>
        </FormCard>
      ))}
    </PageContainer>
  )
}
const rowName = (line: WaitingLine) => `${line.product_code} ${line.request_code}`
