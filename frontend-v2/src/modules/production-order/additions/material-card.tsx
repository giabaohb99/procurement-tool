import { ChevronDown, ChevronRight, Layers } from 'lucide-react'
import { Fragment, useState } from 'react'
import { Link } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { FormCard } from '@/shared/ui/form-card'
import { Skeleton } from '@/shared/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { formatQty } from '../utils/format-qty'
import { RowPanel } from './approval-table'
import { GRID_TABLE, stripe } from './grid-table'
import { bomName, useLineBom, type BomLineRef } from './line-bom'
import { ExtrasEditor, QtyEquation, sampleExtra, saveExtras, useLineExtras } from './line-extras'
import { useNeed } from './line-material'

export interface MaterialLine extends BomLineRef { code: string; name: string; unit: string; qty: number; /** Mẫu Lab của đơn, cộng riêng để thấy số ra từ đâu. */ sample?: number }
const keyOf = (line: MaterialLine) => `${line.kind}-${line.id ?? line.key}`

/**
 * Thẻ *Định mức và vật tư*: mỗi sản phẩm một dòng, gập sẵn, chỉ ghi định mức đã chọn và có mấy mã vật tư. Bấm dòng thì mở khoản
 * cộng thêm (khuyến mãi, hao hụt) và số lượng từng vật tư. So các định mức, xem tồn kho thì ở màn Tính vật tư.
 */
export function MaterialCard({ lines, title = 'Định mức và vật tư cần', canEdit = false }: { lines: MaterialLine[]; title?: string; canEdit?: boolean }) {
  const [open, setOpen] = useState<string[]>([])
  const rows = lines.filter((line) => line.productId)
  if (!rows.length) return null
  const allOpen = rows.every((line) => open.includes(keyOf(line)))
  return (
    <FormCard title={title} icon={Layers} actions={rows.length > 1 && <Button type="button" size="sm" variant="ghost" onClick={() => setOpen(allOpen ? [] : rows.map(keyOf))}>{allOpen ? 'Gập hết' : 'Mở hết'}</Button>}>
      <Table containerClassName={GRID_TABLE}>
        <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['', 'Sản phẩm', 'Định mức', 'Số đặt', 'Tính vật tư cho', 'Vật tư cần', ''].map((head, index) => <TableHead key={index} className={cn((index === 3 || index === 4) && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
        <TableBody>{rows.map((line, index) => <ProductMaterials key={keyOf(line)} line={line} index={index} canEdit={canEdit} open={open.includes(keyOf(line))} onToggle={() => setOpen((all) => (all.includes(keyOf(line)) ? all.filter((key) => key !== keyOf(line)) : [...all, keyOf(line)]))} />)}</TableBody>
      </Table>
    </FormCard>
  )
}

function ProductMaterials({ line, index, canEdit, open, onToggle }: { line: MaterialLine; index: number; canEdit: boolean; open: boolean; onToggle: () => void }) {
  const { bom, isLoading, emptyText } = useLineBom(line)
  const extras = useLineExtras(line)
  const { lines, data } = useNeed(bom?.id ?? 0, bom ? line.qty : 0, [...sampleExtra(line.sample ?? 0), ...extras])
  const Icon = open ? ChevronDown : ChevronRight
  return (
    <Fragment>
      <TableRow className={cn('cursor-pointer', stripe(index), open && 'bg-row-selected')} onClick={onToggle}>
        <TableCell className="w-10 px-2"><Button type="button" variant="ghost" size="icon-sm" aria-expanded={open} aria-label={`${open ? 'Gập' : 'Mở'} vật tư của ${line.code}`}><Icon className="size-4" /></Button></TableCell>
        <TableCell className="whitespace-normal"><b>{line.code}</b><span className="block text-xs text-muted-foreground">{line.name}</span></TableCell>
        <TableCell className="whitespace-normal">{!isLoading && (bom ? bomName(bom) : <span className="text-destructive">{emptyText}</span>)}</TableCell>
        <TableCell className="text-right whitespace-nowrap tabular-nums">{formatQty(line.qty)} {line.unit}</TableCell>
        <TableCell className="text-right whitespace-nowrap tabular-nums">{data && <><b>{formatQuantity(data.make_qty)}</b> {line.unit}</>}</TableCell>
        <TableCell className="whitespace-nowrap">{data && <><b>{lines.length}</b> mã vật tư</>}</TableCell>
        <TableCell className="text-right" onClick={(event) => event.stopPropagation()}><Link className="text-sm whitespace-nowrap text-primary hover:underline" to={`/production/material-need/${line.productId}?qty=${line.qty}`} target="_blank">So định mức, xem tồn</Link></TableCell>
      </TableRow>
      {open && bom && (
        <TableRow className="bg-muted/20 hover:bg-muted/20"><TableCell colSpan={7} className="p-0"><RowPanel>
          {canEdit && <ExtrasEditor items={extras} onChange={(items) => saveExtras(line, items)} unit={line.unit} result={data} />}
          <QtyEquation qty={line.qty} unit={line.unit} result={data} />
          {!canEdit && extras.some((item) => item.role !== null) && <p className="text-sm">Cộng riêng: {data?.extras?.filter((part) => part.line_role !== null).map((part) => `${part.name} ${formatQuantity(part.qty)} ${part.unit_name.toLowerCase()}`).join(', ')}</p>}
          {!data ? <Skeleton className="h-32 w-full" /> : (
            <Table containerClassName={cn(GRID_TABLE, 'bg-card')}>
              <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['Mã vật tư', 'Tên vật tư', 'Loại hàng', 'Theo định mức', 'Hao hụt', 'Cần cấp', 'Đơn vị', 'Bên lo'].map((head, at) => <TableHead key={head} className={cn(at >= 3 && at <= 5 && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
              <TableBody>{lines.map((item, at) => (
                <TableRow key={at} className={stripe(at)}>
                  <TableCell className="font-medium">{item.component_code}</TableCell>
                  <TableCell className="whitespace-normal">{item.component_name || item.component_text}</TableCell>
                  <TableCell>{item.role}</TableCell>
                  <TableCell className="text-right tabular-nums">{formatQuantity(item.net_qty)}</TableCell>
                  <TableCell className="text-right tabular-nums">{Number(item.waste_qty) > 0 && <>{formatQuantity(item.waste_qty)} <span className="text-xs text-muted-foreground">({formatQuantity(item.loss_pct)}%)</span></>}</TableCell>
                  <TableCell className="text-right font-semibold tabular-nums">{formatQuantity(item.qty)}</TableCell>
                  <TableCell>{item.unit_name}</TableCell>
                  <TableCell>{item.other || 'Bên mình'}</TableCell>
                </TableRow>
              ))}</TableBody>
            </Table>
          )}
        </RowPanel></TableCell></TableRow>
      )}
    </Fragment>
  )
}
