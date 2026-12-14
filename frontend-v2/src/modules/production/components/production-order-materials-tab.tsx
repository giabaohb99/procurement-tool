import { AlertTriangle, CheckCircle2, ShoppingCart } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { LinesTable, type LinesTableSelection } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatQuantity } from '@/shared/utils/format-money'
import { useMaterialPlan } from '../hooks/use-production-orders'
import type { MaterialPlanRow, ProductionOrder } from '../types/production-order'
import { isPurchasable } from '../utils/material-request'
import { MaterialPurchaseRequestDialog } from './material-purchase-request-dialog'

interface ProductionOrderMaterialsTabProps {
  order: ProductionOrder
  /** Người xem có `production_order.write` và đơn còn mở. */
  canRequest: boolean
}

const QTY_KEYS = [
  'required',
  'transferred',
  'remaining',
  'stock',
  'reserved_other',
  'available',
  'in_transit',
  'requested',
  'suggest_buy',
] as const

/**
 * Tab *Vật tư & Thu mua NVL* (MISA: Kế hoạch NVL): cần theo định mức → đã chuyển NCC → còn cần → tồn / đơn khác giữ / khả dụng
 * / đang về → THIẾU → đã lập YCMH → đề xuất mua; công ty khác có hàng (gợi ý chuyển công ty) và theo dõi YCMH đã lập. Tick
 * dòng còn thiếu rồi *Lập yêu cầu mua NVL*.
 */
export function ProductionOrderMaterialsTab({ order, canRequest }: ProductionOrderMaterialsTabProps) {
  const { data: plan, isLoading, isError } = useMaterialPlan(order.id)
  const [selected, setSelected] = useState<Set<string>>(new Set())
  const [dialogRows, setDialogRows] = useState<MaterialPlanRow[] | null>(null)
  const rows = useMemo(() => plan?.rows ?? [], [plan])
  const purchasable = rows.filter(isPurchasable)

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'material_code', header: 'Mã vật tư', width: 130, defaultPinned: true, hideable: false },
      { key: 'material_name', header: 'Tên vật tư', width: 220, wrap: true },
      { key: 'unit', header: 'ĐVT', width: 70 },
      { key: 'role', header: 'Vai trò', width: 90, compactHidden: true },
      { key: 'required', header: 'Cần', width: 100, align: 'right' },
      { key: 'transferred', header: 'Đã chuyển NCC', width: 120, align: 'right', compactHidden: true },
      { key: 'remaining', header: 'Còn cần', width: 100, align: 'right' },
      { key: 'stock', header: 'Tồn', width: 100, align: 'right', compactHidden: true },
      { key: 'reserved_other', header: 'Đơn khác giữ', width: 110, align: 'right', compactHidden: true },
      { key: 'available', header: 'Khả dụng', width: 100, align: 'right' },
      { key: 'in_transit', header: 'Đang về', width: 100, align: 'right' },
      { key: 'shortage', header: 'Thiếu', width: 100, align: 'right' },
      { key: 'requested', header: 'Đã lập YCMH', width: 110, align: 'right' },
      { key: 'suggest_buy', header: 'Đề xuất mua', width: 110, align: 'right' },
      { key: 'other_companies', header: 'Công ty khác có hàng', width: 200, wrap: true, sortable: false },
      { key: 'purchase_tracking', header: 'Theo dõi YCMH', width: 200, wrap: true, sortable: false },
    ],
    [],
  )

  const renderCell = (key: string, row: MaterialPlanRow) => {
    if ((QTY_KEYS as readonly string[]).includes(key)) {
      const value = row[key as (typeof QTY_KEYS)[number]]
      return value ? formatQuantity(value) : ''
    }
    switch (key) {
      case 'shortage':
        return row.shortage > 0 ? <span className="font-semibold text-destructive">{formatQuantity(row.shortage)}</span> : ''
      case 'other_companies':
        return row.other_companies
          .filter((c) => c.qty > 0)
          .map((c) => `${c.company_name || c.company_id}: ${formatQuantity(c.qty)}`)
          .join(' · ')
      case 'purchase_tracking':
        return (
          <span className="flex flex-wrap gap-x-2 gap-y-0.5">
            {row.purchase_tracking.map((t) => (
              <Link
                key={`${t.pr_id}-${t.qty}`}
                to={appRoutes.procurement.purchaseRequestDetail(t.pr_id)}
                className="text-primary hover:underline"
                title={t.line_status || t.pr_status}
              >
                {t.pr_code} ({formatQuantity(t.qty)})
              </Link>
            ))}
          </span>
        )
      default: {
        const value = (row as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  const selection: LinesTableSelection<MaterialPlanRow> | undefined = canRequest
    ? {
        isSelected: (row) => selected.has(row.material_code),
        onToggle: (row) =>
          setSelected((prev) => {
            const next = new Set(prev)
            if (next.has(row.material_code)) next.delete(row.material_code)
            else next.add(row.material_code)
            return next
          }),
        onToggleAll: () =>
          setSelected((prev) =>
            prev.size === purchasable.length ? new Set() : new Set(purchasable.map((r) => r.material_code)),
          ),
        allSelected: purchasable.length > 0 && purchasable.every((r) => selected.has(r.material_code)),
        someSelected: selected.size > 0,
        isSelectable: (row) => isPurchasable(row),
        unselectableReason: 'Vật tư này không thiếu',
      }
    : undefined

  if (isLoading) return <Skeleton className="h-48 w-full" />
  if (isError || !plan) return <p className="text-sm text-destructive">Không tải được kế hoạch vật tư của đơn.</p>

  const chosen = purchasable.filter((r) => selected.has(r.material_code))
  return (
    <div className="space-y-3">
      <Card className="gap-2 p-4 text-sm">
        {plan.enough ? (
          <span className="flex items-center gap-2 font-medium text-success">
            <CheckCircle2 className="size-4" />
            Đủ vật tư cho số cần sản xuất
          </span>
        ) : (
          <span className="flex items-center gap-2 font-medium text-warning">
            <AlertTriangle className="size-4" />
            {purchasable.length ? `Còn ${purchasable.length} vật tư thiếu` : 'Chưa đủ dữ liệu định mức để kết luận đủ vật tư'}
          </span>
        )}
        {plan.warnings.length > 0 && (
          <ul className="list-disc space-y-0.5 pl-5 text-muted-foreground">
            {plan.warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        )}
      </Card>
      <LinesTable
        columns={columns}
        rows={rows}
        storageKey="production.production-order-materials"
        rowKey={(row) => row.material_code}
        renderCell={renderCell}
        title={`Kế hoạch vật tư (${rows.length})`}
        emptyMessage="Thành phẩm của đơn chưa có định mức vật tư."
        defaultCompact
        selection={selection}
        actions={
          canRequest ? (
            <Button type="button" size="sm" disabled={chosen.length === 0} onClick={() => setDialogRows(chosen)}>
              <ShoppingCart />
              Lập yêu cầu mua NVL{chosen.length ? ` (${chosen.length})` : ''}
            </Button>
          ) : undefined
        }
      />
      {dialogRows && (
        <MaterialPurchaseRequestDialog
          orderId={order.id}
          orderCode={order.code}
          rows={dialogRows}
          onClose={() => {
            setDialogRows(null)
            setSelected(new Set())
          }}
        />
      )}
    </div>
  )
}
