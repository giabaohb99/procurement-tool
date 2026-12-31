import { useQuery } from '@tanstack/react-query'
import { PackageOpen, Plus, X } from 'lucide-react'
import { useState } from 'react'

import { apiGet } from '@/core/api'
import type { Product } from '@/modules/production/types/product'
import { ALL_ITEM_ROLES, FINISHED_ITEM_ROLE } from '@/modules/production/utils/item-roles'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { FormCard } from '@/shared/ui/form-card'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { GRID_TABLE, stripe } from './grid-table'
import type { OrderDraftController } from '../hooks/use-order-draft'
import { EMPTY_ITEM, encodeItems, NO_ITEMS, parseSpecial, SPECIAL_FIELDS, type SpecialItem, type SpecialKey } from './special-items'

const HEADS = ['Mã', 'Tên', 'Số lượng', 'Đơn vị', 'Ghi chú']

/** Danh sách mã chỉ xem; *Không có* và chưa ghi thì là một chữ. */
export function SpecialItemsView({ value }: { value: string | null | undefined }) {
  const special = parseSpecial(value)
  if (special.kind === 'empty') return <span className="text-muted-foreground">Chưa ghi</span>
  if (special.kind === 'none') return <span>{NO_ITEMS}</span>
  if (special.kind === 'text') return <span className="whitespace-pre-wrap">{special.text}</span>
  return (
    <Table containerClassName={cn(GRID_TABLE, 'bg-card')}>
      <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{HEADS.map((head) => <TableHead key={head} className={cn(head === 'Số lượng' && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
      <TableBody>{special.items.map((item, index) => (
        <TableRow key={index} className={stripe(index)}>
          <TableCell className="font-medium">{item.code}</TableCell><TableCell className="whitespace-normal">{item.name}</TableCell><TableCell className="text-right font-semibold tabular-nums">{formatQuantity(item.qty)}</TableCell><TableCell>{item.unit}</TableCell><TableCell className="whitespace-normal">{item.note}</TableCell>
        </TableRow>
      ))}</TableBody>
    </Table>
  )
}

/** Một câu ngắn cho dải dưới dòng: *2 mã: Màng co, Hộp giấy*. */
export function specialSummary(value: string | null | undefined): string {
  const special = parseSpecial(value)
  if (special.kind === 'items') return `${special.items.length} mã: ${special.items.map((item) => item.name || item.code || 'chưa chọn').join(', ')}`
  return special.kind === 'none' ? NO_ITEMS : special.kind === 'text' ? special.text : ''
}

/** Ô bắt buộc: bấm *Không có*, hoặc *Có* rồi chọn mã trong danh mục sản phẩm. */
export function SpecialItemsField({ value, onChange, label, error }: { value: string; onChange: (value: string) => void; label: string; error?: string }) {
  const special = parseSpecial(value)
  const items = special.kind === 'items' ? special.items : []
  const put = (next: SpecialItem[]) => onChange(encodeItems(next))
  const patch = (index: number, change: Partial<SpecialItem>) => put(items.map((item, at) => (at === index ? { ...item, ...change } : item)))
  return (
    <div className="space-y-2">
      <div role="group" aria-label={label} className="flex flex-wrap items-center gap-2">
        <Button type="button" size="sm" variant={special.kind === 'none' ? 'default' : 'outline'} aria-pressed={special.kind === 'none'} onClick={() => onChange(NO_ITEMS)}>Không có</Button>
        <Button type="button" size="sm" variant={special.kind === 'items' ? 'default' : 'outline'} aria-pressed={special.kind === 'items'} onClick={() => special.kind !== 'items' && put([EMPTY_ITEM])}>Có, chọn mã hàng</Button>
        {special.kind === 'text' && <span className="text-sm text-muted-foreground">Trước đây ghi: {special.text}</span>}
        {error && <span data-line-error className="text-sm text-destructive">{error}</span>}
      </div>
      {special.kind === 'items' && (
        <>
          <Table containerClassName={cn(GRID_TABLE, 'bg-card')}>
            <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{[...HEADS, ''].map((head, index) => <TableHead key={index} className={cn(head === 'Số lượng' && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
            <TableBody>{items.map((item, index) => (
              <TableRow key={index} className={stripe(index)}>
                <TableCell className="w-48"><MaterialPick code={item.code} label={`Mã ${label} ${index + 1}`} onPick={(product) => patch(index, { code: product.code, name: product.name, unit: product.unit ?? '' })} /></TableCell>
                <TableCell className="min-w-40 whitespace-normal">{item.name || <span className="text-muted-foreground">Theo mã</span>}</TableCell>
                <TableCell className="w-32"><NumberInput className="h-8 text-right" maxDecimals={3} aria-label={`Số lượng ${label} ${index + 1}`} value={item.qty} onChange={(qty) => patch(index, { qty })} /></TableCell>
                <TableCell className="w-24">{item.unit}</TableCell>
                <TableCell className="min-w-44"><NoteInput label={`Ghi chú ${label} ${index + 1}`} value={item.note} onSave={(note) => patch(index, { note })} /></TableCell>
                <TableCell className="w-10"><Button type="button" variant="ghost" size="icon-sm" aria-label={`Bỏ ${label} ${index + 1}`} onClick={() => (items.length > 1 ? put(items.filter((_, at) => at !== index)) : onChange(''))}><X className="size-4" /></Button></TableCell>
              </TableRow>
            ))}</TableBody>
          </Table>
          <Button type="button" size="sm" variant="ghost" onClick={() => put([...items, EMPTY_ITEM])}><Plus className="size-4" />Thêm mã</Button>
        </>
      )}
    </div>
  )
}

/** Ghi khi rời ô: chữ ghi vào danh sách được cắt khoảng trắng hai đầu nên ghi từng phím thì không gõ được dấu cách. */
function NoteInput({ value, label, onSave }: { value: string; label: string; onSave: (value: string) => void }) {
  return <Input key={value} className="h-8" maxLength={120} aria-label={label} defaultValue={value} onBlur={(event) => event.target.value.trim() !== value && onSave(event.target.value)} />
}

/** Danh mục sản phẩm trừ thành phẩm: nguyên liệu, bán thành phẩm, bao bì, vật tư. */
const PICK_ROLES = ALL_ITEM_ROLES.split(',').filter((role) => role !== FINISHED_ITEM_ROLE).join(',')
function MaterialPick({ code, label, onPick }: { code: string; label: string; onPick: (product: Product) => void }) {
  const [keyword, setKeyword] = useState('')
  const search = useDebouncedValue(keyword.trim(), 250)
  const { data, isFetching } = useQuery({ queryKey: ['production-additions', 'material-pick', search], queryFn: () => apiGet<{ items: Product[] }>('/api/products', { params: { page: 1, page_size: 30, is_active: true, with_total: false, item_role: PICK_ROLES, ...(search && { search }) } }), staleTime: 60_000 })
  const rows = data?.items ?? []
  const options = rows.map((row) => ({ value: row.code, label: row.code, hint: row.name }))
  return <SearchSelect size="sm" className="w-full" value={code} options={!code || rows.some((row) => row.code === code) ? options : [{ value: code, label: code, hint: '' }, ...options]} placeholder="Chọn mã hàng" searchPlaceholder="Gõ mã hoặc tên…" emptyMessage={isFetching ? 'Đang tìm…' : 'Không tìm thấy mã hàng.'} ariaLabel={label} onSearchChange={setKeyword} onChange={(value) => { const product = rows.find((row) => row.code === value); if (product) onPick(product) }} />
}

export interface SpecialRow { key: string | number; code: string; name: string; values: Partial<Record<SpecialKey, string>> | null | undefined; errors?: Partial<Record<SpecialKey, string>>; /** Dòng từ yêu cầu trên đơn đang sửa: chỉ xem, sửa ở yêu cầu. */ locked?: boolean }

/**
 * Thẻ *NVL khách mang qua, vật tư khác*: mỗi sản phẩm hai ô, đặt ngoài popup để không bị bỏ sót. Có `onChange` thì nhập được (yêu
 * cầu còn nháp); đơn hàng và yêu cầu đã gửi duyệt chỉ xem.
 */
export function SpecialItemsCard({ rows, onChange }: { rows: SpecialRow[]; onChange?: (index: number, key: SpecialKey, value: string) => void }) {
  if (!rows.length) return null
  return (
    <FormCard title="NVL khách mang qua, vật tư khác" icon={PackageOpen}>
      <Table containerClassName={GRID_TABLE}>
        <TableHeader><TableRow className="bg-row-head hover:bg-row-head"><TableHead className="w-48">Sản phẩm</TableHead><TableHead className="w-48">Khoản</TableHead><TableHead>{onChange ? 'Chọn Không có, hoặc nhập danh sách' : 'Danh sách'}</TableHead></TableRow></TableHeader>
        <TableBody>{rows.map((row, index) => SPECIAL_FIELDS.map(({ key, label, hint }, at) => (
          <TableRow key={`${row.key}-${key}`} className={cn('[&>td]:align-top', stripe(index))}>
            {at === 0 && <TableCell rowSpan={SPECIAL_FIELDS.length} className="whitespace-normal"><b>{row.code}</b><span className="block text-xs text-muted-foreground">{row.name}</span></TableCell>}
            <TableCell className="whitespace-normal"><span className="font-medium">{label}</span>{onChange && !row.locked && <span className="text-destructive"> *</span>}{hint && <span className="block text-xs text-muted-foreground">{hint}</span>}</TableCell>
            <TableCell className="whitespace-normal">
              {onChange && !row.locked ? <SpecialItemsField label={`${label} ${row.code}`} value={row.values?.[key] ?? ''} error={row.errors?.[key]} onChange={(value) => onChange(index, key, value)} />
                : row.values ? <SpecialItemsView value={row.values[key]} /> : <span className="text-muted-foreground">Chưa ghi</span>}
            </TableCell>
          </TableRow>
        )))}</TableBody>
      </Table>
    </FormCard>
  )
}

/** Thẻ của đơn đang gõ (trang tạo, đơn nháp): sản phẩm từ yêu cầu chỉ xem, sản phẩm lên trực tiếp thì nhập ngay. */
export function OrderSpecialItems({ draft }: { draft: OrderDraftController }) {
  const { lines } = draft.values
  if (!lines.some((line) => line.product_id)) return null
  return <SpecialItemsCard rows={lines.map((line, index) => ({ key: line.key, code: line.product_code || `Dòng ${index + 1}`, name: line.product_name, locked: line.request_line_id != null, values: line.request_line_id != null ? line.request_info : line, errors: draft.lineErrors[index] }))} onChange={(index, key, value) => draft.changeLine(index, { ...lines[index], [key]: value })} />
}
