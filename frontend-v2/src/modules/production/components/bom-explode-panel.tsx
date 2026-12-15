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

type Row = BomExplodeLine & { _id: string }

function warningItems(result: BomExplodeResult) {
  return result.warnings.map((w, i) => ({ key: `${w.code}-${i}`, text: `${w.product_code}: ${w.message}` }))
}

/**
 * Bung lượng thử: CHỈ gọi khi bấm *Bung* (đường bung ghi dấu *xem công thức*). Kết quả theo đúng thân API: không có tên thành phần,
 * vai và bên lo đổi nhãn bằng bộ mã sinh, cảnh báo của dòng chỉ là mã trần nên hiện số, câu đầy đủ ở khối cảnh báo chung.
 */
export function BomExplodePanel({ bom, onScopeChange, className }: { bom: BomDetail; onScopeChange: (scope: BomExportScope | null) => void; className?: string }) {
  const [qty, setQty] = useState(1)
  const [allLevels, setAllLevels] = useState(false)
  const explode = useBomExplode()
  const valid = qty > 0 && qty <= MAX_QTY

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (!valid || explode.isPending) return
    try {
      await explode.mutateAsync({ id: bom.id, body: { qty, ...(allLevels ? {} : { levels: 1 }) } })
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

  return (
    <section className={cn('space-y-3 rounded-lg border bg-card p-3 sm:p-4', className)}>
      <form onSubmit={(e) => void submit(e)} className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <h3 className="flex items-center gap-2 text-sm font-semibold">
          <Calculator className="size-4 text-muted-foreground" aria-hidden />
          Bung lượng thử
        </h3>
        <div className="flex items-center gap-2">
          <Label htmlFor={`bom-explode-qty-${bom.id}`} className="text-sm font-normal text-muted-foreground">
            Số lượng cần làm{bom.base_unit_name ? ` (${bom.base_unit_name})` : ''}
          </Label>
          <NumberInput
            id={`bom-explode-qty-${bom.id}`}
            className="h-8 w-32"
            value={qty}
            maxDecimals={6}
            max={MAX_QTY}
            onChange={setQty}
          />
        </div>
        <RadioGroup
          value={allLevels ? 'all' : 'one'}
          onValueChange={(v) => setAllLevels(v === 'all')}
          className="flex h-8 items-center gap-3 rounded-md border px-3"
          aria-label="Số tầng cần bung"
        >
          <Label className="flex items-center gap-1.5 text-sm font-normal">
            <RadioGroupItem value="one" /> Một tầng
          </Label>
          <Label className="flex items-center gap-1.5 text-sm font-normal">
            <RadioGroupItem value="all" /> Mọi tầng
          </Label>
        </RadioGroup>
        <Button type="submit" size="sm" disabled={!valid || explode.isPending}>
          {explode.isPending ? 'Đang bung…' : 'Bung'}
        </Button>
        {!valid && <p className="basis-full text-xs text-destructive">Số lượng phải lớn hơn 0 và tối đa 1.000.000.000.</p>}
      </form>

      {explode.data && (
        <div className="space-y-3">
          <BomWarningList title="Cảnh báo khi bung" items={warningItems(explode.data)} />
          <DataTable
            columns={columns}
            rows={rows}
            getRowId={(l) => l._id}
            idColumn={false}
            emptyMessage="Bản này không có thành phần nào để bung."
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
