import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircle2, Pencil, Plus, Save, Trash2, X } from 'lucide-react'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import {
  FINISHED_BOM_ROLE,
  FINISHED_BOM_STATUS_CODE,
  SUPPLY_SOURCE,
  SUPPLY_SOURCE_CODE,
} from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import {
  useApproveFinishedBom,
  useFinishedBom,
  useSaveFinishedBom,
} from '../hooks/use-finished-bom'
import { useProductPackaging } from '../hooks/use-product-related'
import type { FinishedBom, FinishedBomLineInput } from '../types/finished-bom'
import type { Product } from '../types/product'
import type { ProductPackaging } from '../types/product-related'
import {
  MAX_BOM_LINES,
  emptyBomLine,
  toBomInputLines,
  toBomPayload,
  validateBomLines,
} from '../utils/finished-bom-form'
import { formatPerUnit } from '../utils/format-per-unit'
import { splitPackagingByBom } from '../utils/merge-packaging-bom'
import { MaterialCodeSelect } from './material-code-select'
import { ProductCardRow, ProductThumb } from './product-card-row'

const GRID =
  'grid grid-cols-[9rem_minmax(12rem,1fr)_7rem_5rem_8rem_minmax(8rem,12rem)_2.5rem] items-start gap-2'
const VIEW_GRID = 'grid grid-cols-[8rem_minmax(0,1fr)_8rem_7rem] items-start gap-3'

/** Chặn Enter trong ô sửa gửi nhầm biểu mẫu cha của trang chi tiết (bẫy biểu mẫu duoc-CR-317). */
const stopEnter = (e: React.KeyboardEvent) => {
  if (e.key === 'Enter') e.preventDefault()
}

function StatusLine({ data }: { data: FinishedBom }) {
  if (!data.exists)
    return (
      <Badge variant="outline" className="text-muted-foreground">
        Chưa lập{data.suggested ? ' · đang hiện gợi ý, chưa lưu' : ''}
      </Badge>
    )
  const approved = data.status === FINISHED_BOM_STATUS_CODE.APPROVED
  return (
    <Badge
      variant="outline"
      className={cn(
        approved
          ? 'border-emerald-300 text-emerald-700 dark:text-emerald-400'
          : 'border-amber-300 text-amber-700 dark:text-amber-400',
      )}
    >
      {approved
        ? `Đã duyệt · ${data.approved_by_name} · ${formatDateTime(data.approved_at)}`
        : 'Nháp, chờ duyệt — lệnh gia công chưa dùng'}
    </Badge>
  )
}

function BomView({ data, packaging }: { data: FinishedBom; packaging?: ProductPackaging }) {
  const { cardByCode, partQtyByCode } = splitPackagingByBom(data.lines, packaging)
  if (data.lines.length === 0)
    return (
      <p className="text-sm text-muted-foreground">
        Chưa có dòng nào. Chưa có định mức bao bì và chưa khai Mã BTP ruột nên không gợi ý được.
      </p>
    )
  return (
    <div className="overflow-x-auto">
      <div className="min-w-[560px] text-sm">
        <div
          className={cn(VIEW_GRID, 'border-b py-1.5 text-xs font-semibold text-muted-foreground')}
        >
          <span>Vai trò</span>
          <span>Vật tư</span>
          <span className="text-right">Số dùng / 1 TP</span>
          <span>Bên cấp</span>
        </div>
        {data.lines.map((l) => (
          <div key={l.material_code} className={cn(VIEW_GRID, 'border-b py-2 last:border-b-0')}>
            <span>
              <Badge variant="secondary" className="h-5 py-0 text-[11px] leading-none">
                {l.role_label}
              </Badge>
            </span>
            <span className="flex min-w-0 items-start gap-3">
              <ProductThumb url={cardByCode.get(l.material_code)?.thumbnail_url} />
              <span className="min-w-0">
                {l.material_id ? (
                  <Link
                    className="font-medium text-primary hover:underline"
                    to={appRoutes.production.productDetail(l.material_id)}
                  >
                    {l.material_code}
                  </Link>
                ) : (
                  <span className="font-medium">{l.material_code}</span>
                )}
                <span
                  className="block truncate text-xs text-muted-foreground"
                  title={l.material_name}
                >
                  {l.material_name || 'Mã chưa có trên danh mục'}
                </span>
                {(cardByCode.get(l.material_code)?.specs.length ?? 0) > 0 && (
                  <span className="block text-xs text-muted-foreground">
                    {cardByCode.get(l.material_code)?.specs.join(' · ')}
                  </span>
                )}
                {l.note && <span className="block text-xs text-muted-foreground">{l.note}</span>}
              </span>
            </span>
            <span className="text-right tabular-nums">
              {l.qty_per_unit == null
                ? 'chưa tính được'
                : `${formatPerUnit(l.qty_per_unit)} ${l.unit}`}
              {partQtyByCode.has(l.material_code) && (
                <span className="block text-xs text-amber-700 dark:text-amber-400">
                  Định mức bao bì ghi {formatPerUnit(partQtyByCode.get(l.material_code) ?? 0)}
                </span>
              )}
            </span>
            <span
              className={cn(
                l.supply_source !== SUPPLY_SOURCE_CODE.COMPANY && 'text-muted-foreground',
              )}
            >
              {l.supply_source_label}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

/** Vật tư bao bì chưa nằm trong định mức thành phẩm: từ màn Định mức bao bì, và mã khai ô Mã HH liên kết trỏ về mã này. */
function PackagingExtras({ data, packaging }: { data: FinishedBom; packaging: ProductPackaging }) {
  const { missingParts, missingLinked } = splitPackagingByBom(data.lines, packaging)
  if (missingParts.length + missingLinked.length + packaging.used_in.length === 0) return null
  const heading =
    'border-b pb-1 text-xs font-semibold tracking-wider text-muted-foreground uppercase'
  return (
    <>
      {missingParts.length + missingLinked.length > 0 && (
        <section className="space-y-3">
          <h3 className={heading}>Vật tư liên kết chưa có trong định mức</h3>
          <ul className="divide-y">
            {missingParts.map((p) => (
              <ProductCardRow
                key={`part-${p.role}-${p.code}`}
                card={p}
                tag={p.role_label}
                aside={
                  <span className="text-right text-sm tabular-nums">
                    <span className="block text-xs text-muted-foreground">Định mức bao bì</span>
                    {p.qty_per_unit == null ? 'chưa tính được' : formatPerUnit(p.qty_per_unit)}
                  </span>
                }
              />
            ))}
            {missingLinked.map((c) => (
              <ProductCardRow key={`linked-${c.code}`} card={c} tag={c.code_type_name} />
            ))}
          </ul>
        </section>
      )}
      {packaging.used_in.length > 0 && (
        <section className="space-y-3">
          <h3 className={heading}>Dùng cho thành phẩm</h3>
          <ul className="divide-y">
            {packaging.used_in.map((c) => (
              <ProductCardRow
                key={`${c.source}-${c.code}`}
                card={c}
                tag={c.source === 'bom' ? c.role_label : 'Mã HH liên kết'}
              />
            ))}
          </ul>
        </section>
      )}
    </>
  )
}

function BomEditor({
  fgCode,
  initial,
  initialNote,
  saving,
  onSave,
  onCancel,
}: {
  fgCode: string
  initial: FinishedBomLineInput[]
  initialNote: string
  saving: boolean
  onSave: (note: string, lines: FinishedBomLineInput[]) => void
  onCancel: () => void
}) {
  const [lines, setLines] = useState<FinishedBomLineInput[]>(
    initial.length ? initial : [emptyBomLine()],
  )
  const [note, setNote] = useState(initialNote)
  const [error, setError] = useState<string | null>(null)
  const patch = (i: number, p: Partial<FinishedBomLineInput>) =>
    setLines((prev) => prev.map((l, j) => (j === i ? { ...l, ...p } : l)))

  const submit = () => {
    const problem = validateBomLines(lines, fgCode)
    setError(problem)
    if (!problem) onSave(note, lines)
  }

  return (
    <div className="space-y-3">
      <div className="overflow-x-auto">
        <div className="min-w-[860px] space-y-2 text-sm">
          <div className={cn(GRID, 'border-b pb-1.5 text-xs font-semibold text-muted-foreground')}>
            <span>Vai trò</span>
            <span>Mã vật tư</span>
            <span>Số dùng / 1 TP</span>
            <span>ĐVT</span>
            <span>Bên cấp</span>
            <span>Ghi chú</span>
            <span />
          </div>
          {lines.map((l, i) => (
            <div key={i} className={GRID}>
              <Select value={String(l.role)} onValueChange={(v) => patch(i, { role: Number(v) })}>
                <SelectTrigger size="sm" aria-label={`Vai trò dòng ${i + 1}`}>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {FINISHED_BOM_ROLE.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <MaterialCodeSelect
                value={l.material_code}
                onChange={(code) => patch(i, { material_code: code, unit: '' })}
              />
              <Input
                className="h-8 text-right"
                inputMode="decimal"
                aria-label={`Số dùng dòng ${i + 1}`}
                placeholder="vd 0,0025"
                value={l.qty_per_unit}
                onKeyDown={stopEnter}
                onChange={(e) => patch(i, { qty_per_unit: e.target.value })}
              />
              <Input
                className="h-8"
                aria-label={`Đơn vị tính dòng ${i + 1}`}
                placeholder="theo mã"
                maxLength={25}
                value={l.unit}
                onKeyDown={stopEnter}
                onChange={(e) => patch(i, { unit: e.target.value })}
              />
              <Select
                value={String(l.supply_source)}
                onValueChange={(v) => patch(i, { supply_source: Number(v) })}
              >
                <SelectTrigger size="sm" aria-label={`Bên cấp dòng ${i + 1}`}>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {SUPPLY_SOURCE.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Input
                className="h-8"
                aria-label={`Ghi chú dòng ${i + 1}`}
                maxLength={255}
                value={l.note}
                onKeyDown={stopEnter}
                onChange={(e) => patch(i, { note: e.target.value })}
              />
              <Button
                type="button"
                variant="ghost"
                size="icon"
                className="size-8"
                aria-label={`Xóa dòng ${i + 1}`}
                onClick={() => setLines((prev) => prev.filter((_, j) => j !== i))}
              >
                <Trash2 className="size-4" />
              </Button>
            </div>
          ))}
        </div>
      </div>
      <Button
        type="button"
        variant="outline"
        size="sm"
        disabled={lines.length >= MAX_BOM_LINES}
        onClick={() => setLines((prev) => [...prev, emptyBomLine()])}
      >
        <Plus className="size-4" /> Thêm dòng
      </Button>
      <div className="space-y-1.5">
        <Label htmlFor={`bom-note-${fgCode}`}>Ghi chú định mức</Label>
        <Textarea
          id={`bom-note-${fgCode}`}
          rows={2}
          maxLength={500}
          value={note}
          onChange={(e) => setNote(e.target.value)}
        />
      </div>
      {error && <p className="text-sm text-destructive">{error}</p>}
      <div className="flex justify-end gap-2">
        <Button type="button" variant="outline" size="sm" onClick={onCancel} disabled={saving}>
          <X className="size-4" /> Hủy
        </Button>
        <Button type="button" size="sm" onClick={submit} disabled={saving}>
          <Save className="size-4" /> Lưu nháp
        </Button>
      </div>
    </div>
  )
}

/**
 * Khối **Định mức thành phẩm** (BĐM, kế hoạch 261207, 08/12/2026): BTP ruột + mọi vật tư bao bì kể cả thùng con / hộp, số dùng
 * cho 1 thành phẩm và bên cấp từng dòng. Bản ĐÃ DUYỆT là nguồn vật tư của lệnh gia công và kế hoạch NVL; lưu là về nháp, phải
 * duyệt lại. 12/12/2026: gộp khối *Bao bì và định mức* vào đây — mỗi dòng có ảnh và thuộc tính của vật tư, quy cách thùng ở đầu
 * khối, số dùng lệch với màn Định mức bao bì thì báo ngay dưới số, vật tư liên kết chưa có trong định mức liệt kê bên dưới. Chưa
 * lập thì hiện gợi ý (Mã BTP ruột + định mức bao bì) để bấm Lập định mức rồi sửa. Sửa cần `product.write`,
 * duyệt cần `product.approve`.
 */
export function ProductFinishedBomBlock({ product }: { product: Product }) {
  const { can } = usePermission()
  const { data, isLoading, isError } = useFinishedBom(product.id)
  const { data: packaging, isError: packagingError } = useProductPackaging(product.id)
  const save = useSaveFinishedBom(product.id)
  const approve = useApproveFinishedBom(product.id)
  const [editing, setEditing] = useState(false)
  const busy = useRef(false)

  if (isLoading) return <Skeleton className="h-32 w-full" />
  if (isError || !data)
    return <p className="text-sm text-muted-foreground">Không tải được định mức thành phẩm.</p>

  const canWrite = can('product', 'write')
  const canApprove =
    can('product', 'approve') && data.exists && data.status === FINISHED_BOM_STATUS_CODE.DRAFT

  const handleSave = (note: string, lines: FinishedBomLineInput[]) => {
    if (busy.current) return
    busy.current = true
    save.mutate(toBomPayload(note, lines), {
      onSuccess: () => setEditing(false),
      onSettled: () => {
        busy.current = false
      },
    })
  }
  const handleApprove = () => {
    if (busy.current) return
    busy.current = true
    approve.mutate(undefined, {
      onSettled: () => {
        busy.current = false
      },
    })
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
          <StatusLine data={data} />
          {packaging && (
            <span className="text-sm">
              Quy cách thùng:{' '}
              <b>
                {packaging.carton_qty > 0
                  ? `${formatQuantity(packaging.carton_qty)} / thùng`
                  : 'chưa khai'}
              </b>{' '}
              <Link
                className="text-xs text-primary underline-offset-4 hover:underline"
                to={appRoutes.procurement.packagingBoms}
              >
                Định mức bao bì
              </Link>
            </span>
          )}
        </div>
        {!editing && (
          <div className="flex gap-2">
            {canWrite && (
              <Button type="button" variant="outline" size="sm" onClick={() => setEditing(true)}>
                <Pencil className="size-4" /> {data.exists ? 'Sửa định mức' : 'Lập định mức'}
              </Button>
            )}
            {canApprove && (
              <Button type="button" size="sm" onClick={handleApprove} disabled={approve.isPending}>
                <CheckCircle2 className="size-4" /> Duyệt
              </Button>
            )}
          </div>
        )}
      </div>
      {editing ? (
        <BomEditor
          fgCode={product.code}
          initial={toBomInputLines(data.lines)}
          initialNote={data.note}
          saving={save.isPending}
          onSave={handleSave}
          onCancel={() => setEditing(false)}
        />
      ) : (
        <>
          <BomView data={data} packaging={packaging} />
          {data.note && <p className="text-sm text-muted-foreground">{data.note}</p>}
          {packagingError && (
            <p className="text-sm text-muted-foreground">
              Không tải được quy cách thùng và vật tư liên kết.
            </p>
          )}
          {packaging && <PackagingExtras data={data} packaging={packaging} />}
        </>
      )}
    </div>
  )
}
