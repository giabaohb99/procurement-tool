import { Calculator } from 'lucide-react'
import { useMemo, useState, type FormEvent } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { cn } from '@/shared/utils/cn'
import { NumberInput } from '@/shared/ui/number-input'
import { RadioGroup, RadioGroupItem } from '@/shared/ui/radio-group'
import { useBomExplode } from '../hooks/use-bom-explode'
import type { BomDetail, BomExplodeLine, BomExplodeResult } from '../types/bom'
import { explodeRoleLabels, getExplodeRowId, supplierLabel } from '../utils/bom-explode-rows'
import { BomDecimalCell } from './bom-decimal-cell'
import type { BomExportScope } from '../hooks/use-bom-lifecycle-handlers'
import { BomWarningList } from './bom-warning-list'

const MAX_QTY = 1_000_000_000

/** Hai phạm vi tính của thanh phân đoạn; câu `hint` chỉ hiện cho lựa chọn đang bật (duoc-CR-859). */
const SCOPE_OPTIONS = [
  { value: 'one', label: 'Thành phần trực tiếp', hint: 'Chỉ các dòng của bản này.' },
  { value: 'all', label: 'Tính tới nguyên liệu gốc', hint: 'Mở cả bán thành phẩm bên trong.' },
] as const

type Row = BomExplodeLine & { _id: string }

function warningItems(result: BomExplodeResult) {
  return result.warnings.map((w, i) => ({ key: `${w.code}-${i}`, text: `${w.product_code}: ${w.message}` }))
}

/**
 * Tính vật tư cần dùng (trước là *Bung lượng thử*, đổi nhãn ở duoc-CR-836; logic và API giữ nguyên): CHỈ gọi khi bấm *Tính* (đường bung ghi dấu *xem công thức*). Kết quả theo đúng thân API: không có tên thành phần,
 * vai và bên lo đổi nhãn bằng bộ mã sinh, cảnh báo của dòng chỉ là mã trần nên hiện số, câu đầy đủ ở khối cảnh báo chung.
 */
export function BomExplodePanel({ bom, onScopeChange, className }: { bom: BomDetail; onScopeChange: (scope: BomExportScope | null) => void; className?: string }) {
  const [qty, setQty] = useState(1)
  const [allLevels, setAllLevels] = useState(false)
  //  Số lượng của LẦN TÍNH gần nhất: tiêu đề kết quả không đổi theo khi người dùng gõ tiếp vào ô.
  const [computed, setComputed] = useState<{ qty: number; unit: string } | null>(null)
  const explode = useBomExplode()
  const valid = qty > 0 && qty <= MAX_QTY

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (!valid || explode.isPending) return
    try {
      await explode.mutateAsync({ id: bom.id, body: { qty, ...(allLevels ? {} : { levels: 1 }) } })
      setComputed({ qty, unit: bom.base_unit_name })
      onScopeChange({ levels: allLevels ? 'all' : '1', qty })
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }

  const rows = useMemo<Row[]>(
    () => (explode.data?.lines ?? []).map((l, i) => ({ ...l, _id: getExplodeRowId(l, i) })),
    [explode.data],
  )
  const columns = useMemo<DataTableColumn<Row>[]>(
    () => [
      { key: 'level', header: 'Tầng', width: 70, hideable: false, align: 'right', cell: (l) => <span className="tabular-nums">{l.level}</span> },
      { key: 'parent', header: 'Mã cha', width: 150, hideable: false, cell: (l) => l.parent_product_code },
      {
        key: 'component',
        header: 'Mã thành phần',
        width: 190,
        hideable: false,
        cell: (l) => (l.component_code ? l.component_code : <span className="italic text-muted-foreground">{l.component_text || 'chưa có mã'}</span>),
      },
      { key: 'roles', header: 'Vai', width: 180, hideable: false, wrap: true, cell: (l) => explodeRoleLabels(l.line_roles) || <span>—</span> },
      { key: 'qty', header: 'Lượng', width: 130, hideable: false, align: 'right', cell: (l) => <BomDecimalCell value={l.qty} suffix={l.unit_name} /> },
      { key: 'supplier', header: 'Bên lo', width: 130, hideable: false, cell: (l) => supplierLabel(l.effective_supplied_by) },
      { key: 'warnings', header: 'Cảnh báo', width: 100, hideable: false, align: 'right', cell: (l) => (l.warnings.length ? <span className="tabular-nums text-warning">{l.warnings.length}</span> : <span>—</span>) },
    ],
    [],
  )

  const unit = bom.base_unit_name
  return (
    <section className={cn('space-y-3 rounded-lg border bg-card p-3 sm:p-4', className)}>
      <div className="space-y-0.5">
        <h3 className="flex items-center gap-2 text-sm font-semibold">
          <Calculator className="size-4 text-foreground/60" aria-hidden />
          Tính vật tư cần dùng
        </h3>
        <p className="text-xs text-muted-foreground">{SCOPE_OPTIONS[allLevels ? 1 : 0].hint}</p>
      </div>
      <form onSubmit={(e) => void submit(e)} className="space-y-2 sm:max-w-md">
        <RadioGroup
          value={allLevels ? 'all' : 'one'}
          onValueChange={(v) => setAllLevels(v === 'all')}
          className="grid h-8 grid-cols-2 gap-0 rounded-md bg-muted p-0.5"
          aria-label="Phạm vi tính"
        >
          {SCOPE_OPTIONS.map((option) => (
            <Label
              key={option.value}
              className="relative flex h-full cursor-pointer items-center justify-center rounded-[5px] px-1 text-center text-[13px] font-medium text-muted-foreground transition-colors has-[[data-state=checked]]:bg-background has-[[data-state=checked]]:text-foreground has-[[data-state=checked]]:shadow-sm has-[:focus-visible]:ring-2 has-[:focus-visible]:ring-ring"
            >
              <RadioGroupItem value={option.value} className="sr-only" />
              {option.label}
            </Label>
          ))}
        </RadioGroup>
        <div className="flex items-center gap-2">
          <div className="relative min-w-0 flex-1">
            <Label htmlFor={`bom-explode-qty-${bom.id}`} className="absolute inset-y-0 left-2.5 z-10 flex items-center text-[13px] font-normal text-muted-foreground">Cần làm</Label>
            <NumberInput id={`bom-explode-qty-${bom.id}`} className={cn('h-8 w-full pl-[4.5rem] font-medium', unit && 'pr-14')} value={qty} maxDecimals={6} max={MAX_QTY} onChange={setQty} />
            {unit && <span className="pointer-events-none absolute inset-y-0 right-2.5 flex items-center text-xs text-muted-foreground">{unit}</span>}
          </div>
          <Button type="submit" size="sm" className="h-8 min-w-16 shrink-0 px-3 text-[13px]" disabled={!valid || explode.isPending}>
            {explode.isPending ? 'Đang tính…' : 'Tính'}
          </Button>
        </div>
        {!valid && <p className="text-xs text-destructive">Số lượng phải lớn hơn 0 và tối đa 1.000.000.000.</p>}
      </form>

      {explode.data && (
        <div className="space-y-3">
          <h4 className="text-sm font-semibold">Cần chuẩn bị cho {computed?.qty ?? qty}{computed?.unit ? ` ${computed.unit}` : ''}</h4>
          <BomWarningList title="Cảnh báo khi tính" items={warningItems(explode.data)} />
          <DataTable
            columns={columns}
            rows={rows}
            getRowId={(l) => l._id}
            idColumn={false}
            emptyMessage="Bản này không có thành phần nào để tính."
            storageKey="production.bom-explode"
            mobileCard={(l) => (
              <div className="space-y-0.5 text-sm">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{l.component_code || l.component_text || 'chưa có mã'}</span>
                  <BomDecimalCell value={l.qty} suffix={l.unit_name} />
                </div>
                <p className="text-xs text-muted-foreground">
                  Tầng {l.level} · từ {l.parent_product_code} · {explodeRoleLabels(l.line_roles)} · {supplierLabel(l.effective_supplied_by)}
                </p>
              </div>
            )}
          />
        </div>
      )}
    </section>
  )
}
