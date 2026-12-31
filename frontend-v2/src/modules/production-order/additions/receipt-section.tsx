import { ArrowRight, Lock, PackagePlus, Save, Table2, Truck, Warehouse } from 'lucide-react'
import { useRef, useState, type ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import { FormCard } from '@/shared/ui/form-card'
import { Skeleton } from '@/shared/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { isReceiptOffline } from '../api/production-receipt-api'
import { CardEmpty } from '../components/lazy-card'
import { ProductionReceiptEditor, type ProductionReceiptEditorHandle } from '../components/production-receipt-editor'
import { useOrderLine } from '../hooks/use-production-orders'
import type { ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { GRID_TABLE, stripe } from './grid-table'
import { LotList } from './receipt-lots'
import { placeTotal, siteTotals, type Place } from './receipt-stock'
import { ReceiptTripForm, type TripStart } from './receipt-trip-form'
import { StageName } from './stage-name'
import { useGoods, type Goods } from './use-goods'
import { Notice } from '../components/notice'

/**
 * Thẻ *Nhập kho*, đọc từ trên xuống: đường hàng đi của từng sản phẩm (nút dưới số là việc kế tiếp), phiếu ghi
 * chuyến hàng (chỉ mở khi cần), rồi theo dõi theo lô. Bảng gõ kiểu Excel đủ cột của bản cũ vẫn mở được bằng nút ở cuối.
 */
export function ReceiptSection({ order, actions }: { order: ProductionOrderDetail; actions?: ReactNode }) {
  const [trip, setTrip] = useState<TripStart | null>(null)
  const [excelLine, setExcelLine] = useState<number | null>(null)
  const goods = useGoods(order)
  const formRef = useRef<HTMLDivElement>(null)
  const canAdd = Boolean(order.actions.can_edit_dates)
  const start = canAdd ? (next: TripStart) => { setTrip(next); requestAnimationFrame(() => formRef.current?.scrollIntoView({ block: 'center', behavior: 'smooth' })) } : undefined
  const hasGoods = order.lines.some((line) => siteTotals(goods.goods, line.id).some((spot) => spot.place !== 'brand'))
  if (isReceiptOffline()) return <FormCard title="Nhập kho" icon={Warehouse}><CardEmpty>Phần nhập kho chưa nối máy chủ.</CardEmpty></FormCard>
  return (
    <FormCard title="Nhập kho" icon={Warehouse} actions={<>
      {actions}
      {start && !trip && <>
        {hasGoods && <Button type="button" size="sm" variant="outline" onClick={() => start({ mode: 'move' })}><Truck className="size-4" />Chuyển kho</Button>}
        <Button type="button" size="sm" onClick={() => start({ mode: 'make' })}><PackagePlus className="size-4" />Nhập hàng làm xong</Button>
      </>}
    </>}>
      {goods.loading ? <Skeleton className="h-40 w-full" /> : (
        <div className="space-y-4">
          {!canAdd && <Notice icon={Lock}>{order.closed ? 'Đơn đã đóng nên phần này chỉ xem. Cần ghi thêm thì bấm Mở lại đơn ở đầu trang.' : 'Bạn chỉ có quyền xem phần này.'}</Notice>}
          <GoodsFlow order={order} goods={goods} onStart={start} />
          {trip && <div ref={formRef}><ReceiptTripForm key={`${trip.mode}-${trip.lineId}-${trip.lot}-${trip.site}`} order={order} goods={goods} start={trip} onClose={() => setTrip(null)} /></div>}
          {excelLine === null ? <LotList order={order} goods={goods} onMove={start} /> : (
            <div className="space-y-2">
              <div className="flex flex-wrap gap-1.5">{order.lines.map((line) => <Button key={line.id} type="button" size="sm" variant={excelLine === line.id ? 'secondary' : 'ghost'} onClick={() => setExcelLine(line.id)}>{line.product_code}</Button>)}</div>
              <InlineEditor key={excelLine} order={order} lineId={excelLine} />
            </div>
          )}
          <div className="text-right"><Button type="button" size="sm" variant="ghost" onClick={() => setExcelLine(excelLine === null ? (order.lines[0]?.id ?? null) : null)}><Table2 className="size-4" />{excelLine === null ? 'Mở bảng kiểu Excel (đủ cột)' : 'Về theo dõi theo lô'}</Button></div>
        </div>
      )}
    </FormCard>
  )
}

const HEADS: ['make' | Place, string][] = [['make', 'Nơi gia công làm xong'], ['processor', 'Đang ở nơi gia công'], ['company', 'Đang ở kho công ty'], ['brand', 'Đã tới thương hiệu']]
/** Đường hàng đi: bảng thường của ERP, bốn cột theo thứ tự hàng đi có mũi tên. Chỗ nào chưa có hàng thì số để nhạt. */
function GoodsFlow({ order, goods, onStart }: { order: ProductionOrderDetail; goods: Goods; onStart?: (start: TripStart) => void }) {
  const last = (id: number, kinds: number[]) => goods.items.filter((row) => row.order_line_id === id && !row.is_cancelled && kinds.includes(row.kind)).map((row) => row.doc_date).sort().at(-1)
  const big = (qty: number | string) => <span className={cn('text-base font-semibold tabular-nums', !Number(qty) && 'font-normal text-muted-foreground')}>{formatQty(qty)}</span>
  const move = (lineId: number, place: Place) => onStart && <Button type="button" size="sm" variant="outline" className="mt-1.5" onClick={() => onStart({ mode: 'move', lineId, place })}><Truck className="size-4" />Chuyển kho</Button>
  return (
    <Table containerClassName={GRID_TABLE}>
      <TableHeader><TableRow className="bg-row-head hover:bg-row-head">
        <TableHead>Sản phẩm</TableHead>
        {HEADS.map(([key, label], index) => <TableHead key={key}><span className="flex items-center gap-2">{index > 0 && <ArrowRight className="size-4 shrink-0 text-muted-foreground" />}<StageName stage={key}>{label}</StageName></span></TableHead>)}
      </TableRow></TableHeader>
      <TableBody>{order.lines.map((line, index) => {
        const spots = siteTotals(goods.goods, line.id)
        const [processor, company, brand] = (['processor', 'company', 'brand'] as const).map((place) => placeTotal(spots, place))
        const left = Math.max(0, Number(line.qty_remaining))
        const made = last(line.id, [1, 2, 3])
        const home = last(line.id, [4])
        return (
          <TableRow key={line.id} className={cn('align-top', stripe(index))}>
            <TableCell className="py-3 whitespace-normal"><b>{line.product_code}</b><span className="block text-xs text-muted-foreground">{line.product_name}</span></TableCell>
            <TableCell className="py-3">
              {big(line.qty_produced)} <span className="text-sm text-muted-foreground">/ {formatQty(line.qty_sent)} {line.unit_name.toLowerCase()}</span>
              {made && <span className="block text-xs text-muted-foreground">Nhập gần nhất {formatDate(made)}</span>}
              {left === 0 ? <span className="block text-xs text-emerald-700 dark:text-emerald-400">Đã làm đủ</span> : onStart ? <div><Button type="button" size="sm" variant="outline" className="mt-1.5" onClick={() => onStart({ mode: 'make', lineId: line.id })}><PackagePlus className="size-4" />Nhập thêm, còn {formatQty(left)}</Button></div> : <span className="block text-xs">Còn {formatQty(left)}</span>}
            </TableCell>
            <TableCell className="py-3">{big(processor)}<div>{processor > 0 && move(line.id, 'processor')}</div></TableCell>
            <TableCell className="py-3">
              {big(company)}
              {/*  Mới một kho thì chỉ ghi tên, không lặp lại số. */}
              {spots.filter((spot) => spot.place === 'company').map((spot, _index, all) => <span key={spot.site} className="block text-sm">{spot.site}{all.length > 1 && <>: <b className="tabular-nums">{formatQty(spot.qty)}</b></>}</span>)}
              {home && <span className="block text-xs text-muted-foreground">Nhận gần nhất {formatDate(home)}{Number(line.qty_returned) > 0 && `, đã trả lại ${formatQty(line.qty_returned)}`}</span>}
              <div>{company > 0 && move(line.id, 'company')}</div>
            </TableCell>
            <TableCell className="py-3">{big(brand)}</TableCell>
          </TableRow>
        )
      })}</TableBody>
    </Table>
  )
}

/** Bảng *Nhập kho nhiều lần* đủ cột của bản cũ; nút Lưu đi cùng cửa xác nhận tạo, sửa, hủy phiếu kho. */
function InlineEditor({ order, lineId }: { order: ProductionOrderDetail; lineId: number }) {
  const ref = useRef<ProductionReceiptEditorHandle>(null)
  const [round, setRound] = useState(0)
  const { data: line } = useOrderLine(order.id, lineId)
  if (!line) return <Skeleton className="h-48 w-full" />
  const ordered = Number(line.qty_ordered)
  const sample = Number(line.qty_sample)
  return (
    <div className="relative min-h-72 space-y-3">
      <ProductionReceiptEditor key={round} ref={ref} orderId={order.id} lineId={lineId} lineLabel={`dòng ${line.line_no} của ${order.code}`} packSize={line.pack_size} canEdit={line.can_edit_receipts}
        qtyOrdered={{ from: ordered, to: ordered }} qtySample={{ from: sample, to: sample }} onClose={() => setRound((value) => value + 1)} />
      {line.can_edit_receipts && <div className="flex justify-end"><Button type="button" onClick={() => ref.current?.requestClose()}><Save className="size-4" />Lưu bảng</Button></div>}
    </div>
  )
}
