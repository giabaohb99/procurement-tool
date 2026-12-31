import { useQueryClient } from '@tanstack/react-query'
import { Loader2, PackageCheck, PackagePlus, Truck, X } from 'lucide-react'
import { useRef, useState, type ReactNode } from 'react'
import { toast } from 'sonner'

import { stockApi } from '@/modules/inventory/api/stock-api'
import { stockMatrixApi } from '@/modules/inventory/api/stock-matrix-api'
import { queryKeys } from '@/shared/constants/query-keys'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { productionReceiptApi } from '../api/production-receipt-api'
import { DateCellInput } from '../components/date-cell-input'
import type { OrderDetailLine, ProductionOrderDetail } from '../types/production-order'
import type { ReceiptInput, ReceiptKind } from '../types/production-receipt'
import { formatQty } from '../utils/format-qty'
import { todayIso } from '../utils/parse-typed-date'
import { GRID_TABLE, stripe } from './grid-table'
import { inheritLab, lotPeers } from './lot-test'
import { lotSpots, type Place } from './receipt-stock'
import { LocalFiles } from './sample-test'
import { updateAdditions, type LocalFile } from './store'
import { StageName } from './stage-name'
import type { Goods } from './use-goods'
import { ACTIVE_PANEL } from '../config/layout-style'

export type Mode = 'make' | 'move'
/** Mở phiếu cho đúng chỗ vừa bấm: sản phẩm nào, lô nào, đang ở đâu. */
export interface TripStart { mode: Mode; lineId?: number; lot?: string; place?: Place; site?: string }
const KINDS: [string, string][] = [['1', 'Thành phẩm'], ['2', 'Hàng mẫu'], ['3', 'Hàng dư']]
const STAY = 'stay'
const BRAND = 'brand'
const BACK = 'back'
const TRANSFER_DOC = 3

interface FormRow { key: string; line: OrderDetailLine; lot: string; have: number; place?: Place; site: string }
interface Typed { qty?: number; lot?: string; mfg?: string }
const Cell = ({ label, children }: { label: string; children: ReactNode }) => <div className="min-w-0 space-y-1.5"><p className="text-sm leading-none font-semibold">{label}</p>{children}</div>

/**
 * Phiếu ghi một chuyến hàng, hai việc: *Nhập hàng làm xong* và *Chuyển kho*. Chuyển kho thì chọn nơi đến (kho công ty nào cũng
 * được, thương hiệu, hoặc trả nơi gia công); máy tự liệt kê lô đang có và tự chọn loại phiếu. Mỗi dòng, mỗi chặng là một phiếu.
 */
export function ReceiptTripForm({ order, goods, start, onClose }: { order: ProductionOrderDetail; goods: Goods; start: TripStart; onClose: () => void }) {
  const client = useQueryClient()
  const sites = goods.sites
  const main = sites[0]?.name ?? 'Kho công ty'
  const [mode, setMode] = useState(start.mode)
  const [dest, setDest] = useState(start.place === 'company' ? BRAND : main)
  const [form, setForm] = useState({ date: todayIso(), kind: '1', invoice: '', invoiceDate: '', vehicle: '', driver: '' })
  const [typed, setTyped] = useState<Record<string, Typed>>({})
  const [files, setFiles] = useState<LocalFile[]>([])
  const [saving, setSaving] = useState(false)
  const busy = useRef(false)
  const put = (patch: Partial<typeof form>) => setForm((value) => ({ ...value, ...patch }))
  const type = (key: string, patch: Typed) => setTyped((all) => ({ ...all, [key]: { ...all[key], ...patch } }))

  const lines = start.lineId ? [...order.lines].sort((a, b) => Number(b.id === start.lineId) - Number(a.id === start.lineId)) : order.lines
  const spots: FormRow[] = lines.flatMap((line) => lotSpots(goods.goods, line.id).flatMap(({ lot, spots: list }) => list.filter((spot) => spot.place !== 'brand').flatMap((spot) => {
    const promised = goods.waitingMoves.filter((move) => move.lineId === line.id && move.lot === lot && move.from === spot.site).reduce((sum, move) => sum + move.qty, 0)
    const have = Math.max(0, spot.qty - promised)
    return have ? [{ key: `${line.id}|${lot}|${spot.site}|${spot.place}`, line, lot, have, place: spot.place, site: spot.site }] : []
  })))
  const rows: FormRow[] = mode === 'make' ? lines.map((line) => ({ key: `make-${line.id}`, line, lot: '', have: Math.max(0, Number(line.qty_remaining)), site: '' }))
    //  Hàng đã ở đúng nơi đến thì không liệt kê.
    : spots.filter((row) => (dest === BACK ? row.place === 'company' : row.site !== dest))
  const asked = (row: FormRow) => (!start.lineId || start.lineId === row.line.id) && (start.lot === undefined || start.lot === row.lot) && (!start.place || start.place === row.place) && (!start.site || start.site === row.site)
  const qtyOf = (row: FormRow) => typed[row.key]?.qty ?? (mode === 'move' && mode === start.mode && Boolean(start.place) && asked(row) ? row.have : 0)
  const picked = rows.filter((row) => qtyOf(row) > 0)
  const over = mode === 'move' ? picked.find((row) => qtyOf(row) > row.have) : undefined
  //  Giữa hai kho công ty là phiếu chuyển kho của phân hệ Kho, thủ kho xác nhận rồi hàng mới sang.
  const between = mode === 'move' && sites.some((site) => site.name === dest) ? picked.filter((row) => row.place === 'company') : []
  const destinations: [string, string][] = [
    ...(mode === 'make' ? [[STAY, 'Để tại nơi gia công'] as [string, string]] : []),
    ...sites.map((site): [string, string] => [site.name, site.name]),
    [BRAND, mode === 'make' || start.place !== 'company' ? `Kho thương hiệu (đi qua ${main})` : 'Kho thương hiệu'],
    ...(mode === 'move' ? [[BACK, 'Trả lại nơi gia công'] as [string, string]] : []),
  ]
  //  Vì sao chưa lưu được: hiện ngay cạnh nút Lưu, không báo thoáng qua rồi mất.
  const problem = over ? `${over.line.product_code} ${over.lot}: ở ${over.site} chỉ còn ${formatQty(over.have)}.`
    : between.length && !goods.canMoveBetweenSites ? 'Chuyển giữa hai kho công ty phải lập phiếu bên Kho. Tài khoản của bạn chưa có quyền lập phiếu kho, nhờ thủ kho hoặc xin cấp quyền.'
    : ''
  const change = (next: Mode) => { setMode(next); setDest(main) }

  const save = async () => {
    if (!picked.length || problem || busy.current) return
    busy.current = true
    setSaving(true)
    const codes: string[] = []
    let failed = 0
    let done = 0
    try {
      for (const row of picked.filter((item) => !between.includes(item))) {
        const qty = qtyOf(row)
        const lot = mode === 'make' ? (typed[row.key]?.lot ?? '').trim() : row.lot
        const { warehouses, receipts } = await productionReceiptApi.ofLine(order.id, row.line.id)
        const processor = warehouses.processor?.id ?? null
        const siteId = sites.find((site) => site.name === dest)?.subId ?? warehouses.company?.id ?? null
        const fromId = sites.find((site) => site.name === row.site)?.subId ?? warehouses.company?.id ?? null
        const base: ReceiptInput = { kind: 1, doc_date: form.date, qty: String(qty), lot_no: lot, mfg_date: null, invoice_no: '', invoice_date: null, lab_request_code: '', lab_sent_date: null, lab_reply_date: null, lab_result: 0, lab_resolved: false, vehicle_no: form.vehicle.trim(), driver_name: form.driver.trim(), note: '' }
        const home = { ...base, kind: 4 as ReceiptKind, from_warehouse_id: processor, to_warehouse_id: siteId }
        const create = mode === 'make' ? [{ ...base, /*  Nhập thêm vào lô đã gửi test thì phiếu mới mang luôn kết quả của lô. */ ...inheritLab(lotPeers(receipts, lot)), kind: Number(form.kind) as ReceiptKind, mfg_date: typed[row.key]?.mfg || null, invoice_no: form.invoice.trim(), invoice_date: form.invoiceDate || null, from_warehouse_id: null, to_warehouse_id: processor }, ...(dest === STAY ? [] : [home])]
          : dest === BACK ? [{ ...base, kind: 5 as ReceiptKind, from_warehouse_id: fromId, to_warehouse_id: processor }]
          : row.place === 'processor' ? [home] : []
        if (create.length) {
          const result = await productionReceiptApi.save(order.id, row.line.id, { qty_ordered: null, qty_sample: null, update: [], cancel: [], restore: [], create })
          codes.push(...result.receipts.map((receipt) => receipt.stock_doc_code).filter(Boolean))
          failed += result.summary.failed
          if (files.length) updateAdditions((draft) => { for (const receipt of result.receipts) draft.files[receipt.id] = files })
        }
        if (dest === BRAND) updateAdditions((draft) => { draft.brandTrips.push({ id: crypto.randomUUID(), orderId: order.id, lineId: row.line.id, date: form.date, qty, lot, vehicle: form.vehicle.trim(), driver: form.driver.trim(), site: row.place === 'company' ? row.site : main }) })
        done += 1
      }
      for (const site of new Set(between.map((row) => row.site))) {
        const group = between.filter((row) => row.site === site)
        const fromId = sites.find((item) => item.name === site)?.subId
        const reason = (await stockApi.listReasons(TRANSFER_DOC)).items.find((item) => item.code === 'CHUYEN_KHO')
        const docLines = await Promise.all(group.map(async (row) => {
          //  Dòng tồn thật ở kho đi, để phiếu mang đúng thương hiệu.
          const { items } = await stockMatrixApi.lookup('sub', { q: row.line.product_code, page: 1, page_size: 100 })
          const stock = items.filter((item) => item.product_code === row.line.product_code && item.sub_id === fromId)
          const brand = row.line.request_info?.brand_name || row.line.brand_name
          return { product_id: row.line.product_id, brand_id: (stock.find((item) => item.brand_name === brand) ?? stock[0])?.brand_id ?? null, qty: String(qtyOf(row)) }
        }))
        const doc = await stockApi.createDoc({ doc_type: TRANSFER_DOC, company_id: order.company_id, warehouse_id: fromId, to_warehouse_id: sites.find((item) => item.name === dest)?.subId, reason_id: reason?.id, doc_date: form.date, vehicle_no: form.vehicle.trim(), driver_name: form.driver.trim(), note: `Chuyển kho cho đơn ${order.code}, lô ${group.map((row) => row.lot || 'không ghi').join(', ')}`, lines: docLines })
        updateAdditions((draft) => { for (const row of group) draft.siteMoves.push({ docId: doc.id, code: doc.code, orderId: order.id, lineId: row.line.id, date: form.date, qty: qtyOf(row), lot: row.lot, from: site, to: dest }) })
        codes.push(doc.code)
        done += group.length
      }
      toast.success(`Đã ghi ${done} dòng${codes.length ? `, phiếu ${codes.join(', ')}` : ''}${between.length ? '. Phiếu chuyển giữa hai kho chờ thủ kho xác nhận' : ''}`)
      if (failed) toast.warning(`${failed} phiếu đã lưu nhưng chưa vào được sổ kho, mở phiếu để ghi lại`)
      onClose()
    } catch {
      if (done) toast.warning(`Đã ghi ${done}/${picked.length} dòng, xem lại trước khi ghi tiếp`)
    } finally {
      await Promise.all([queryKeys.productionOrder.all, queryKeys.productionRequest.all, queryKeys.productionProgress.all, ['production-additions']].map((queryKey) => client.invalidateQueries({ queryKey })))
      busy.current = false
      setSaving(false)
    }
  }
  const qtyLabel = mode === 'make' ? 'Nhập lần này' : 'Chuyển lần này'
  return (
    <section aria-label="Ghi chuyến hàng" className={cn('space-y-4', ACTIVE_PANEL)}>
      <div className="flex items-start justify-between gap-3">
        <div role="radiogroup" aria-label="Việc" className="flex flex-wrap gap-2">
          {([['make', 'Nhập hàng làm xong', PackagePlus], ['move', 'Chuyển kho', Truck]] as const).map(([key, label, Icon]) => (
            <Button key={key} type="button" role="radio" aria-checked={mode === key} variant={mode === key ? 'default' : 'outline'} disabled={saving || (key === 'move' && !spots.length)} title={key === 'move' && !spots.length ? 'Chưa có hàng nào để chuyển' : undefined} onClick={() => change(key)}><Icon className="size-4" />{label}</Button>
          ))}
        </div>
        <Button type="button" size="icon-sm" variant="ghost" aria-label="Đóng phiếu" onClick={onClose}><X className="size-4" /></Button>
      </div>

      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-4">
        <Cell label={mode === 'make' ? 'Hàng đi tiếp tới' : 'Chuyển tới'}><Select value={dest} onValueChange={setDest}><SelectTrigger className="w-full bg-card" aria-label="Chuyển tới"><SelectValue /></SelectTrigger><SelectContent>{destinations.map(([value, label]) => <SelectItem key={value} value={value}>{label}</SelectItem>)}</SelectContent></Select></Cell>
        <Cell label="Ngày"><DateCellInput aria-label="Ngày của chuyến" value={form.date} onChange={(date) => put({ date })} /></Cell>
        <Cell label="Biển số xe"><Input className="bg-card" maxLength={30} aria-label="Biển số xe" value={form.vehicle} onChange={(event) => put({ vehicle: event.target.value })} /></Cell>
        <Cell label="Tài xế"><Input className="bg-card" maxLength={100} aria-label="Tài xế" value={form.driver} onChange={(event) => put({ driver: event.target.value })} /></Cell>
        {mode === 'make' && <>
          <Cell label="Loại hàng"><Select value={form.kind} onValueChange={(kind) => put({ kind })}><SelectTrigger className="w-full bg-card" aria-label="Loại hàng"><SelectValue /></SelectTrigger><SelectContent>{KINDS.map(([value, label]) => <SelectItem key={value} value={value}>{label}</SelectItem>)}</SelectContent></Select></Cell>
          <Cell label="Số hóa đơn"><Input className="bg-card" aria-label="Số hóa đơn" placeholder="Chưa có thì ghi sau" value={form.invoice} onChange={(event) => put({ invoice: event.target.value })} /></Cell>
          <Cell label="Ngày hóa đơn"><DateCellInput aria-label="Ngày hóa đơn" value={form.invoiceDate} onChange={(invoiceDate) => put({ invoiceDate })} /></Cell>
        </>}
      </div>

      <Table containerClassName={cn(GRID_TABLE, 'bg-card')}>
        <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['Sản phẩm', ...(mode === 'move' ? ['Mã lô', 'Đang ở'] : []), mode === 'make' ? 'Còn phải làm' : 'Đang có', qtyLabel, ...(mode === 'make' ? ['Mã lô', 'Ngày sản xuất'] : [])].map((head) => <TableHead key={head} className={cn(['Còn phải làm', 'Đang có', qtyLabel].includes(head) && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
        <TableBody>
          {rows.length === 0 && <TableRow><TableCell colSpan={6} className="h-16 text-center text-muted-foreground">Không có hàng nào để chuyển tới đây.</TableCell></TableRow>}
          {rows.map((row, index) => {
            const qty = qtyOf(row)
            const wrong = mode === 'move' && qty > row.have
            return (
              <TableRow key={row.key} className={stripe(index)}>
                <TableCell className="whitespace-normal"><b>{row.line.product_code}</b> <span className="max-sm:hidden">{row.line.product_name}</span></TableCell>
                {mode === 'move' && <><TableCell className="font-medium">{row.lot || <span className="text-muted-foreground">Không ghi lô</span>}</TableCell><TableCell><StageName stage={row.place!}>{row.site}</StageName></TableCell></>}
                <TableCell className="text-right tabular-nums">{row.have ? <button type="button" className="font-medium text-primary hover:underline" title="Lấy hết số này" onClick={() => type(row.key, { qty: row.have })}>{formatQty(row.have)}</button> : '0'}</TableCell>
                <TableCell><span className="flex justify-end"><NumberInput className={cn('w-20 text-right sm:w-28', wrong && 'border-destructive')} aria-label={`${qtyLabel} ${row.line.product_code}${row.lot && ` ${row.lot}`}`} value={qty} onChange={(value) => type(row.key, { qty: value })} /></span></TableCell>
                {mode === 'make' && <><TableCell><Input className="w-36" maxLength={50} aria-label={`Mã lô ${row.line.product_code}`} value={typed[row.key]?.lot ?? ''} onChange={(event) => type(row.key, { lot: event.target.value })} /></TableCell><TableCell><DateCellInput className="w-40" aria-label={`Ngày sản xuất ${row.line.product_code}`} value={typed[row.key]?.mfg ?? ''} onChange={(mfg) => type(row.key, { mfg })} /></TableCell></>}
              </TableRow>
            )
          })}
        </TableBody>
      </Table>
      <LocalFiles receiptId={0} files={files} onChange={setFiles} />
      <div className="flex flex-wrap items-center justify-end gap-3 border-t pt-3">
        {problem && <p role="alert" className="w-full text-sm font-medium text-destructive">{problem}</p>}
        <p className="mr-auto text-sm">
          {picked.length ? <>Sẽ ghi <b>{picked.length} dòng</b>.</> : 'Ghi số lượng ít nhất một dòng.'}
          {between.length > 0 && ' Chuyển giữa hai kho công ty: máy lập phiếu chuyển, thủ kho xác nhận xong hàng mới sang.'}
          {dest === BRAND && picked.length > 0 && ' Chặng tới thương hiệu mới ghi nhớ, chưa có phiếu kho.'}
        </p>
        <Button type="button" variant="outline" disabled={saving} onClick={onClose}>Bỏ qua</Button>
        <Button type="button" disabled={saving || !picked.length || Boolean(problem)} onClick={() => void save()}>{saving ? <Loader2 className="size-4 animate-spin" /> : <PackageCheck className="size-4" />}{mode === 'make' ? 'Lưu nhập hàng' : 'Lưu chuyển kho'}</Button>
      </div>
    </section>
  )
}
