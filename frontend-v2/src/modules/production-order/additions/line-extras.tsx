import { useQueries } from '@tanstack/react-query'
import { ExternalLink, Plus, X } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { wasteSetApi } from '@/modules/production/api/waste-set-api'
import { WasteSetPicker } from '@/modules/production/components/waste-set-picker'
import { useWasteSets } from '@/modules/production/hooks/use-waste-sets'
import type { MaterialExtraInput, MaterialNeedResult } from '@/modules/production/types/bom-waste'
import { formatWasteBasis } from '@/modules/production/utils/waste-basis'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { BOM_LINE_ROLE, BOM_WASTE_BASIS_CODE, labelOf } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatQuantity } from '@/shared/utils/format-money'
import { GRID_TABLE, stripe } from './grid-table'
import { scopeOf, type BomLineRef } from './line-bom'
import { updateAdditions, useAdditions, type ExtraItem } from './store'

const { PERCENT, PER_RUN } = BOM_WASTE_BASIS_CODE
const LABEL_ROLE = 3
/** Vật tư cộng riêng được: bỏ các vai chi phí. */
const MATERIAL_ROLES = BOM_LINE_ROLE.filter((role) => Number(role.value) <= 10)
const WHOLE = 'all'
const NONE: ExtraItem[] = []

/** Khoản cộng thêm của một dòng; dòng đơn chưa khai riêng thì theo dòng yêu cầu của nó. */
export function useLineExtras(line: BomLineRef): ExtraItem[] {
  const { lineExtras } = useAdditions()
  return lineExtras[scopeOf(line)] ?? (line.kind === 'order' && line.requestLineId ? lineExtras[`request-${line.requestLineId}`] : undefined) ?? NONE
}
export const saveExtras = (line: Pick<BomLineRef, 'kind' | 'id' | 'key'>, items: ExtraItem[]) => updateAdditions((draft) => { draft.lineExtras[scopeOf(line)] = items })
/** Khoản gửi máy chủ tính: bỏ khoản chưa có tên hay số bằng 0. */
export const toPayload = (items: ExtraItem[]): MaterialExtraInput[] => items.filter((item) => item.name.trim() && item.qty > 0).map(({ name, qty, basis, role }) => ({ name: name.trim(), qty, basis, line_role: role }))
/** Mẫu Lab của đơn là một khoản cộng thêm có số cố định. */
export const sampleExtra = (qty: number): ExtraItem[] => (qty > 0 ? [{ name: 'Mẫu Lab', qty, basis: PER_RUN, role: null }] : NONE)

/** *5.000 đặt + 250 khuyến mãi + 100 hao hụt = tính vật tư cho 5.350 chai*. */
export function QtyEquation({ qty, unit, result }: { qty: number; unit: string; result: MaterialNeedResult | undefined }) {
  const parts = (result?.extras ?? []).filter((part) => part.line_role === null && Number(part.qty) > 0)
  if (!result) return null
  return (
    <p className="text-sm">
      Đặt <b className="tabular-nums">{formatQuantity(qty)}</b>
      {parts.map((part, index) => <span key={index}> + {part.name} <b className="tabular-nums">{formatQuantity(part.qty)}</b></span>)}
      {' = tính vật tư cho '}<b className="tabular-nums text-primary">{formatQuantity(result.make_qty)}</b> {unit}
    </p>
  )
}

/**
 * Bảng *Cộng thêm khi tính*: khuyến mãi bằng hàng, hao hụt chung, hao hụt riêng nhãn… Lấy nhanh từ danh mục Bộ hao hụt hay gõ
 * tay; chỉ đổi lần tính này, không sửa định mức gốc.
 */
export function ExtrasEditor({ items, onChange, unit, result }: { items: ExtraItem[]; onChange: (items: ExtraItem[]) => void; unit: string; result?: MaterialNeedResult }) {
  const canSee = usePermission().can('bom', 'read')
  const { data: sets = [] } = useWasteSets(canSee)
  const favorites = useQueries({ queries: sets.filter((set) => set.is_favorite).map((set) => ({ queryKey: queryKeys.production.wasteSet(set.id), queryFn: () => wasteSetApi.get(set.id), staleTime: 60_000 })) })
  const add = (more: ExtraItem[]) => onChange([...items, ...more.filter((item) => !items.some((own) => own.name.toLowerCase() === item.name.toLowerCase()))])
  const quick: ExtraItem[] = [
    ...favorites.flatMap((query) => query.data?.items ?? []).map((item) => ({ name: item.name, qty: Number(item.qty), basis: item.basis, role: null })),
    { name: 'Hao hụt nhãn', qty: 2, basis: PERCENT, role: LABEL_ROLE },
  ].filter((item, index, all) => all.findIndex((other) => other.name === item.name) === index && !items.some((own) => own.name.toLowerCase() === item.name.toLowerCase()))
  const patch = (index: number, value: Partial<ExtraItem>) => onChange(items.map((item, at) => (at === index ? { ...item, ...value } : item)))
  const partOf = (item: ExtraItem) => result?.extras?.find((part) => !part.from_bom && part.name === item.name.trim() && part.line_role === item.role)
  return (
    <section aria-label="Cộng thêm khi tính" className="space-y-2">
      <div className="flex flex-wrap items-center gap-2">
        <h4 className="mr-1 text-sm font-semibold">Cộng thêm khi tính</h4>
        {quick.map((item) => <Button key={item.name} type="button" size="sm" variant="outline" onClick={() => add([item])}><Plus className="size-4" />{item.name} {formatQuantity(item.qty)}{item.basis === PERCENT ? '%' : ''}</Button>)}
        <Button type="button" size="sm" variant="ghost" onClick={() => onChange([...items, { name: '', qty: 0, basis: PERCENT, role: null }])}><Plus className="size-4" />Khoản khác</Button>
        <div className="flex items-center gap-3">
          <div className="w-48"><WasteSetPicker onPick={(id) => void wasteSetApi.get(id).then((set) => add(set.items.map((item) => ({ name: item.name, qty: Number(item.qty), basis: item.basis, role: null }))))} /></div>
          <Link to={appRoutes.production.wasteSets} target="_blank" className="inline-flex items-center gap-1 text-sm font-medium text-primary hover:underline">Danh mục <ExternalLink className="size-4" /></Link>
        </div>
      </div>
      {items.length > 0 && (
        <Table containerClassName={GRID_TABLE}>
          <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['Khoản', 'Số', 'Cách tính', 'Cộng cho', 'Thành', ''].map((head, index) => <TableHead key={index} className={head === 'Thành' ? 'text-right' : undefined}>{head}</TableHead>)}</TableRow></TableHeader>
          <TableBody>{items.map((item, index) => {
            const part = partOf(item)
            return (
              <TableRow key={index} className={stripe(index)}>
                <TableCell className="min-w-44"><Input className="h-8" aria-label={`Tên khoản ${index + 1}`} placeholder="Tên khoản" maxLength={60} value={item.name} onChange={(event) => patch(index, { name: event.target.value })} /></TableCell>
                <TableCell className="w-28"><NumberInput className="h-8 text-right" aria-label={`Số của khoản ${index + 1}`} maxDecimals={3} value={item.qty} onChange={(qty) => patch(index, { qty: item.basis === PERCENT ? Math.min(100, qty) : qty })} /></TableCell>
                <TableCell className="w-52"><Select value={String(item.basis)} onValueChange={(value) => patch(index, { basis: Number(value), qty: Number(value) === PERCENT ? Math.min(100, item.qty) : item.qty })}><SelectTrigger size="sm" className="w-full" aria-label={`Cách tính khoản ${index + 1}`}><SelectValue /></SelectTrigger><SelectContent>{[...new Set([PERCENT, PER_RUN, item.basis])].map((basis) => <SelectItem key={basis} value={String(basis)}>{basis === PERCENT ? (item.role === null ? '% số lượng đặt' : '% lượng vật tư đó') : basis === PER_RUN ? 'Số cố định' : formatWasteBasis(basis, unit)}</SelectItem>)}</SelectContent></Select></TableCell>
                <TableCell className="w-52"><Select value={item.role === null ? WHOLE : String(item.role)} onValueChange={(value) => patch(index, value === WHOLE ? { role: null } : { role: Number(value), basis: item.basis === PER_RUN ? PER_RUN : PERCENT })}><SelectTrigger size="sm" className="w-full" aria-label={`Cộng cho, khoản ${index + 1}`}><SelectValue /></SelectTrigger><SelectContent><SelectItem value={WHOLE}>Cả sản phẩm</SelectItem>{MATERIAL_ROLES.map((role) => <SelectItem key={role.value} value={role.value}>Riêng {labelOf(BOM_LINE_ROLE, role.value).toLowerCase()}</SelectItem>)}</SelectContent></Select></TableCell>
                <TableCell className="text-right whitespace-nowrap tabular-nums">{part && (Number(part.qty) > 0 ? <><b>{formatQuantity(part.qty)}</b> {part.unit_name.toLowerCase()}</> : <span className="text-warning">{item.role === null ? 'Chưa tính được' : 'Định mức không có loại này'}</span>)}</TableCell>
                <TableCell className="w-10"><Button type="button" variant="ghost" size="icon-sm" aria-label={`Bỏ khoản ${item.name || index + 1}`} onClick={() => onChange(items.filter((_, at) => at !== index))}><X className="size-4" /></Button></TableCell>
              </TableRow>
            )
          })}</TableBody>
        </Table>
      )}
    </section>
  )
}
