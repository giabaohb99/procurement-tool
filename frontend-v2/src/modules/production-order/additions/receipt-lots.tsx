import { ArrowRight, ChevronDown, ChevronRight, Trash2, Truck } from 'lucide-react'
import { Fragment, useState } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { isProducedKind } from '../config/production-receipt-kinds'
import type { OrderDetailLine, ProductionOrderDetail } from '../types/production-order'
import type { OrderReceipt } from '../types/production-receipt'
import { formatQty } from '../utils/format-qty'
import { RowPanel } from './approval-table'
import { GRID_TABLE, stripe } from './grid-table'
import { ReceiptDialog } from './receipt-dialog'
import { lotSpots, sitesOf, type Spot } from './receipt-stock'
import type { TripStart } from './receipt-trip-form'
import { LotTest } from './lot-test-view'
import { updateAdditions, useAdditions } from './store'
import { StageName } from './stage-name'
import type { Goods, STAGE_DOT } from './use-goods'

type Filter = 'all' | 'invoice' | 'lab'
/** Hàng làm ra mà chưa có số hóa đơn, hay đã gửi mẫu mà Lab chưa trả kết quả: hai việc hay bị quên nhất. */
export const missingInvoice = (row: OrderReceipt) => !row.is_cancelled && row.kind === 1 && !row.invoice_no
export const waitingLab = (row: OrderReceipt) => !row.is_cancelled && isProducedKind(row.kind) && Boolean(row.lab_sent_date) && row.lab_result === 0
const Chip = ({ className, children }: { className: string; children: React.ReactNode }) => <Badge variant="outline" className={cn('border-transparent', className)}>{children}</Badge>

interface LotRow { key: string; line: OrderDetailLine; lot: string; spots: Spot[]; receipts: OrderReceipt[] }

/**
 * Theo dõi theo lô: mỗi lô một dòng, thấy ngay hàng đã đi những chặng nào và đang ở đâu, kèm nút *Chuyển kho*. Mở dòng thì ra từng
 * phiếu kho riêng của lô, bấm một phiếu là mở popup để xem, sửa.
 */
export function LotList({ order, goods, onMove }: { order: ProductionOrderDetail; goods: Goods; onMove?: (start: TripStart) => void }) {
  const { files } = useAdditions()
  const [open, setOpen] = useState<string | null>(null)
  const [product, setProduct] = useState(0)
  const [filter, setFilter] = useState<Filter>('all')
  const [shown, setShown] = useState<OrderReceipt | null>(null)
  const { items } = goods
  const lots: LotRow[] = order.lines.filter((line) => !product || line.id === product).flatMap((line) => {
    const spots = new Map(lotSpots(goods.goods, line.id).map((item) => [item.lot, item.spots]))
    const names = [...new Set(items.filter((row) => row.order_line_id === line.id).map((row) => row.lot_no))]
    return names.map((lot) => ({ key: `${line.id}|${lot}`, line, lot, spots: spots.get(lot) ?? [], receipts: items.filter((row) => row.order_line_id === line.id && row.lot_no === lot) }))
  })
  const test = { all: () => true, invoice: missingInvoice, lab: waitingLab }[filter]
  const rows = lots.filter((lot) => lot.receipts.some(test))
  const chips: [Filter, string, number][] = [['all', 'Tất cả', lots.length], ['invoice', 'Thiếu hóa đơn', lots.filter((lot) => lot.receipts.some(missingInvoice)).length], ['lab', 'Chờ kết quả Lab', lots.filter((lot) => lot.receipts.some(waitingLab)).length]]
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <h3 className="mr-2 text-sm font-semibold">Theo dõi theo lô</h3>
        {chips.map(([key, label, count]) => <Button key={key} type="button" size="sm" variant={filter === key ? 'secondary' : 'ghost'} aria-pressed={filter === key} onClick={() => setFilter(key)}>{label} ({count})</Button>)}
        <div className="ml-auto flex flex-wrap items-center gap-2">
          {order.lines.length > 1 && <Select value={String(product)} onValueChange={(value) => setProduct(Number(value))}><SelectTrigger size="sm" className="w-56" aria-label="Lọc sản phẩm"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="0">Mọi sản phẩm</SelectItem>{order.lines.map((line) => <SelectItem key={line.id} value={String(line.id)}>{line.product_code} {line.product_name}</SelectItem>)}</SelectContent></Select>}
          {goods.canOpenDocs && <Button asChild size="sm" variant="outline"><Link to={`${appRoutes.inventory.stockDocs}?q=${order.code}`} target="_blank">Danh sách phiếu kho</Link></Button>}
        </div>
      </div>
      <Table containerClassName={GRID_TABLE}>
        <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['', 'Lô', 'Đã đi những chặng', 'Đang ở', 'Hóa đơn', 'Test của lô', ''].map((head, index) => <TableHead key={index} className={cn(!index && 'w-10', head === 'Lô' && 'w-[17%]', head === 'Đã đi những chặng' && 'w-[26%]', head === 'Đang ở' && 'w-[19%]')}>{head}</TableHead>)}</TableRow></TableHeader>
        <TableBody>
          {rows.length === 0 && <TableRow><TableCell colSpan={7} className="h-20 text-center text-muted-foreground">{filter === 'all' ? 'Chưa nhập lô nào.' : 'Không còn lô nào thiếu.'}</TableCell></TableRow>}
          {rows.map((lot, lotIndex) => {
            const on = open === lot.key
            const Icon = on ? ChevronDown : ChevronRight
            const live = lot.receipts.filter((row) => !row.is_cancelled)
            const made = live.filter((row) => isProducedKind(row.kind))
            const total = (kinds: number[]) => live.filter((row) => kinds.includes(row.kind)).reduce((sum, row) => sum + Number(row.qty), 0)
            const moves = goods.siteMoves.filter((move) => move.lineId === lot.line.id && move.lot === lot.lot)
            const trips = goods.goods.trips.filter((trip) => trip.lineId === lot.line.id && trip.lot === lot.lot)
            const steps: [string, number, keyof typeof STAGE_DOT][] = [['Làm xong', total([1, 2, 3]), 'make'], ['Về kho công ty', total([4]), 'company'], ['Trả nơi gia công', total([5]), 'back'], ['Giao thương hiệu', trips.reduce((sum, trip) => sum + trip.qty, 0), 'brand']]
            const invoices = [...new Set(made.map((row) => row.invoice_no).filter(Boolean))]
            const canGo = lot.spots.some((spot) => spot.place !== 'brand')
            const first = lot.spots.find((spot) => spot.place === 'processor') ?? lot.spots.find((spot) => spot.place === 'company')
            return (
              <Fragment key={lot.key}>
                <TableRow className={cn('cursor-pointer', stripe(lotIndex), on && 'bg-row-selected')} onClick={() => setOpen(on ? null : lot.key)}>
                  <TableCell className="w-10 px-2"><Button type="button" variant="ghost" size="icon-sm" aria-expanded={on} aria-label={`${on ? 'Gập' : 'Mở'} lô ${lot.lot || 'không ghi'} ${lot.line.product_code}`}><Icon className="size-4" /></Button></TableCell>
                  <TableCell className="whitespace-normal"><b>{lot.lot || 'Không ghi lô'}</b><span className="block text-xs text-muted-foreground">{lot.line.product_code} {lot.line.product_name}</span></TableCell>
                  <TableCell className="whitespace-normal"><span className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm">{steps.filter(([, qty]) => qty > 0).map(([name, qty, tone], index) => <Fragment key={name}>{index > 0 && <ArrowRight className="size-4 text-muted-foreground" />}<StageName stage={tone}>{name} <b className="tabular-nums">{formatQty(qty)}</b></StageName></Fragment>)}</span></TableCell>
                  <TableCell className="whitespace-normal"><ul className="space-y-1">{lot.spots.map((spot) => <li key={`${spot.place}${spot.site}`} className="text-sm"><StageName stage={spot.place}><b className="tabular-nums">{formatQty(spot.qty)}</b> {spot.site}</StageName></li>)}{goods.waitingMoves.filter((move) => move.lineId === lot.line.id && move.lot === lot.lot).map((move) => <li key={move.code} className="text-xs text-warning">Chờ xác nhận chuyển {formatQty(move.qty)} sang {move.to}</li>)}</ul></TableCell>
                  <TableCell className="whitespace-normal">{invoices.join(', ')}{made.some(missingInvoice) && <Chip className={TONE_CLASS.pending}>Thiếu hóa đơn</Chip>}</TableCell>
                  <TableCell onClick={(event) => event.stopPropagation()}><LotTest order={order} lineId={lot.line.id} lot={lot.lot} items={items} /></TableCell>
                  <TableCell className="text-right" onClick={(event) => event.stopPropagation()}>{onMove && canGo && first && <Button type="button" size="sm" variant="outline" onClick={() => onMove({ mode: 'move', lineId: lot.line.id, lot: lot.lot, place: first.place, site: first.site })}><Truck className="size-4" />Chuyển kho</Button>}</TableCell>
                </TableRow>
                {on && (
                  <TableRow className="bg-muted/20 hover:bg-muted/20"><TableCell colSpan={7} className="p-0"><RowPanel>
                    <p className="text-sm font-semibold">Phiếu kho của lô này <span className="font-normal text-muted-foreground">(bấm một phiếu để xem, sửa)</span></p>
                    <Table containerClassName={cn(GRID_TABLE, 'bg-card')}>
                      <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['Ngày', 'Số phiếu', 'Loại', 'Từ', 'Tới', 'Số lượng', 'Tệp'].map((head) => <TableHead key={head} className={cn(head === 'Số lượng' && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
                      <TableBody>
                        {[...lot.receipts].reverse().map((row, at) => {
                          const { from, to } = sitesOf(row.warehouse_label)
                          return (
                            <TableRow key={row.id} className={cn('cursor-pointer', stripe(at), row.is_cancelled && 'text-muted-foreground line-through')} onClick={() => setShown(row)}>
                              <TableCell>{formatDate(row.doc_date)}</TableCell><TableCell><button type="button" className="font-semibold text-primary hover:underline">{row.stock_doc_code || 'Chưa có số'}</button>{!row.is_cancelled && (row.state === 1 || row.state === 4) && <span className="block text-xs whitespace-normal text-destructive">{row.sync_error || 'Chưa vào sổ kho'}</span>}</TableCell>
                              <TableCell><StageName stage={row.kind <= 3 ? 'make' : row.kind === 4 ? 'company' : 'back'}>{row.kind_label}</StageName></TableCell><TableCell>{from}</TableCell><TableCell>{to}</TableCell>
                              <TableCell className="text-right font-semibold tabular-nums">{formatQty(row.qty)}</TableCell><TableCell>{(files[row.id]?.length ?? 0) > 0 && `${files[row.id].length} tệp`}</TableCell>
                            </TableRow>
                          )
                        })}
                        {moves.map((move, at) => {
                          const doc = goods.docOf(move.code)
                          return (
                            <TableRow key={move.code} className={stripe(lot.receipts.length + at)}>
                              <TableCell>{formatDate(move.date)}</TableCell><TableCell><Link className="font-semibold text-primary hover:underline" to={appRoutes.inventory.stockDocDetail(move.docId)} target="_blank">{move.code}</Link><span className="block text-xs text-muted-foreground">{doc ? doc.status === 2 ? 'Thủ kho đã xác nhận' : doc.status === 3 ? 'Đã hủy' : 'Chờ thủ kho xác nhận' : 'Không còn phiếu'}</span></TableCell>
                              <TableCell><StageName stage="company">Chuyển kho</StageName></TableCell><TableCell>{move.from}</TableCell><TableCell>{move.to}</TableCell><TableCell className="text-right font-semibold tabular-nums">{formatQty(move.qty)}</TableCell><TableCell />
                            </TableRow>
                          )
                        })}
                        {trips.map((trip, at) => (
                          <TableRow key={trip.id} className={stripe(lot.receipts.length + moves.length + at)}>
                            <TableCell>{formatDate(trip.date)}</TableCell><TableCell className="text-xs text-muted-foreground">Mới ghi nhớ, chưa có phiếu</TableCell><TableCell><StageName stage="brand">Giao thương hiệu</StageName></TableCell><TableCell>{trip.site}</TableCell><TableCell>Kho thương hiệu</TableCell><TableCell className="text-right font-semibold tabular-nums">{formatQty(trip.qty)}</TableCell>
                            <TableCell>{onMove && <Button type="button" variant="ghost" size="icon-sm" aria-label="Bỏ lần giao thương hiệu" onClick={async () => { if (await confirm({ title: 'Bỏ lần giao này?', message: 'Số hàng quay lại kho công ty.', confirmLabel: 'Bỏ', cancelLabel: 'Giữ lại' })) updateAdditions((draft) => { draft.brandTrips = draft.brandTrips.filter((item) => item.id !== trip.id) }) }}><Trash2 className="size-4" /></Button>}</TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </RowPanel></TableCell></TableRow>
                )}
              </Fragment>
            )
          })}
        </TableBody>
      </Table>
      <ReceiptDialog order={order} row={shown} docId={shown ? goods.docOf(shown.stock_doc_code)?.id : undefined} onClose={() => setShown(null)} />
    </div>
  )
}
