import { Scale } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { useProductBoms } from '@/modules/production/hooks/use-boms'
import type { BomSummary } from '@/modules/production/types/bom'
import { Button } from '@/shared/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { updateAdditions, useAdditions, type Additions } from './store'

const ACTIVE = 3
export const NO_BOM_RIGHT = 'Tài khoản chưa có quyền xem định mức'
export const bomName = (bom: Pick<BomSummary, 'code' | 'note' | 'is_default'>) => `${bom.note || bom.code}${bom.is_default ? ' (mặc định)' : ''}`

/** Dòng yêu cầu hoặc dòng đơn, đã lưu (`id`) hay đang gõ (`key`). Dòng đơn lên từ yêu cầu thì theo định mức Kinh doanh đã chọn. */
export interface BomLineRef { kind: 'request' | 'order'; id: number | null; key?: string; requestLineId?: number | null; productId: number | null }
export const scopeOf = (line: Pick<BomLineRef, 'kind' | 'id' | 'key'>) => `${line.kind}-${line.id ?? line.key}`
const pickedOf = (store: Additions, line: BomLineRef) => store.lineBom[scopeOf(line)] ?? (line.kind === 'order' && line.requestLineId ? store.lineBom[`request-${line.requestLineId}`] : undefined)

/** Các bản định mức đang hiệu lực của một mã (bản mặc định đứng đầu) và bản đang chọn; chưa chọn thì là bản mặc định. */
export function useBomChoice(productId: number, picked: number | undefined) {
  const canSee = usePermission().can('bom', 'read')
  const { data, isLoading } = useProductBoms(productId, { enabled: canSee })
  const boms = (data?.items ?? []).filter((bom) => bom.status === ACTIVE).sort((a, b) => Number(b.is_default) - Number(a.is_default))
  const own = boms.find((item) => item.id === picked)
  return { boms, bom: own ?? boms[0], isPicked: Boolean(own), isLoading: canSee && productId > 0 && isLoading, /** Câu thay cho định mức khi không có gì để hiện: thiếu quyền khác hẳn với chưa lập. */ emptyText: canSee ? 'Chưa có định mức hiệu lực' : NO_BOM_RIGHT }
}
export const useLineBom = (line: BomLineRef) => useBomChoice(line.productId ?? 0, pickedOf(useAdditions(), line))
export const chooseBom = (line: Pick<BomLineRef, 'kind' | 'id' | 'key'>, bomId: number) => updateAdditions((draft) => { draft.lineBom[scopeOf(line)] = bomId })

/** Lưu xong thì dòng mới có mã thật: chuyển định mức và khoản cộng thêm từ khóa tạm sang mã đó, theo đúng thứ tự dòng. */
export function carryBom(kind: BomLineRef['kind'], before: { id: number | null; key: string; product_id: number | null }[], after: { id: number; product_id: number }[]) {
  updateAdditions((draft) => before.forEach((line, index) => {
    const from = scopeOf({ kind, id: line.id, key: line.key })
    const saved = after[index]
    if (line.id !== null) return
    const to = saved?.product_id === line.product_id ? scopeOf({ kind, id: saved.id }) : ''
    for (const store of [draft.lineBom, draft.lineExtras] as Record<string, unknown>[]) {
      if (store[from] === undefined) continue
      if (to) store[to] = store[from]
      delete store[from]
    }
  }))
}

/** Ô chọn định mức của một dòng, kèm nút mở trang so các định mức. `readOnly` thì chỉ hiện tên. */
export function LineBomField({ line, readOnly = false, label, className = 'h-8 w-full' }: { line: BomLineRef; readOnly?: boolean; label: string; className?: string }) {
  const { boms, bom, isLoading, emptyText } = useLineBom(line)
  if (!line.productId) return <span className="text-sm text-muted-foreground">Chọn mã hàng trước</span>
  if (isLoading) return null
  if (!bom) return <span className="text-sm text-muted-foreground">{emptyText}</span>
  if (readOnly) return <span className="text-sm">{bomName(bom)}</span>
  return (
    <span className="flex items-center gap-1">
      <Select value={String(bom.id)} onValueChange={(value) => chooseBom(line, Number(value))}>
        <SelectTrigger size="sm" className={className} aria-label={label}><SelectValue /></SelectTrigger>
        <SelectContent>{boms.map((item) => <SelectItem key={item.id} value={String(item.id)}>{bomName(item)}</SelectItem>)}</SelectContent>
      </Select>
      <Button asChild variant="ghost" size="icon-sm" title="So các định mức, xem tồn từng kho"><Link to={`/production/material-need/${line.productId}`} target="_blank" aria-label="So các định mức"><Scale className="size-4" /></Link></Button>
    </span>
  )
}
