import { AlertTriangle, CalendarOff, Settings2 } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { RowLink } from '@/shared/data-table'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { SupplierProfileDialog } from '../components/supplier-profile-dialog'
import { usePlanningBoard } from '../hooks/use-production-orders'
import { useSupplierOptions } from '../hooks/use-supplier-options'
import type { PlanningSupplierGroup } from '../types/outsource-order'
import { outsourceStatusTone } from '../utils/coordination-tone'
import { latenessText } from '../utils/lateness'

/**
 * Kế hoạch theo NCC (kế hoạch 261207 P12): các lệnh gia công còn chạy có hạn trong khoảng ngày, gom theo NCC — hạn sẵn kho,
 * ngày NCC hẹn, trạng thái, cảnh báo (hạn / ngày hẹn rơi vào ngày nghỉ NCC, NCC hẹn trễ hơn hạn) và ngày nghỉ của NCC. Mặc
 * định máy chủ lấy hôm nay → 60 ngày. *Thông số NCC* mở hộp sửa hồ sơ sản xuất của NCC (cần `production_order.write`).
 */
export function ProductionPlanningPage() {
  const { can } = usePermission()
  const [from, setFrom] = useUrlParamState('from', '')
  const [to, setTo] = useUrlParamState('to', '')
  const [supplierId, setSupplierId] = useUrlParamState('supplier_id', '')
  const [profileOf, setProfileOf] = useState<{ id: number; name: string } | null>(null)
  const { options: supplierOptions } = useSupplierOptions()
  const canEditProfile = can('production_order', 'write')

  const params: { from?: string; to?: string; supplier_id?: number } = {}
  if (from) params.from = from
  if (to) params.to = to
  if (supplierId) params.supplier_id = Number(supplierId)
  const { data, isLoading, isError } = usePlanningBoard(params)
  const pickedSupplier = supplierOptions.find((o) => o.value === supplierId)

  return (
    <PageContainer>
      <PageHeader
        title="Kế hoạch theo NCC"
        description="Lệnh gia công còn chạy theo từng NCC: hạn sẵn kho, ngày NCC hẹn, cảnh báo ngày nghỉ và hẹn trễ."
        actions={
          canEditProfile && pickedSupplier ? (
            <Button
              type="button"
              variant="outline"
              onClick={() => setProfileOf({ id: Number(pickedSupplier.value), name: pickedSupplier.label })}
            >
              <Settings2 />
              Thông số NCC
            </Button>
          ) : undefined
        }
      />
      <Card className="mb-4 flex flex-row flex-wrap items-center gap-2 p-4">
        <DateRangePicker
          from={from}
          to={to}
          placeholder="Hôm nay → 60 ngày"
          onChange={(f, t) => {
            setFrom(f)
            setTo(t)
          }}
        />
        <div className="w-64">
          <SearchSelect
            value={supplierId}
            options={supplierOptions}
            placeholder="Tất cả NCC"
            searchPlaceholder="Gõ tên NCC…"
            clearable
            size="sm"
            ariaLabel="Lọc theo NCC"
            onChange={setSupplierId}
          />
        </div>
        {data && (
          <span className="ml-auto text-xs text-muted-foreground">
            {formatDate(data.from)} → {formatDate(data.to)}
          </span>
        )}
      </Card>

      {isLoading && <Skeleton className="h-64 w-full" />}
      {isError && <p className="text-sm text-destructive">Không tải được bảng kế hoạch.</p>}
      {data && data.suppliers.length === 0 && (
        <Card className="p-6 text-center text-sm text-muted-foreground">
          Không có lệnh gia công nào còn chạy có hạn sẵn kho trong khoảng này.
        </Card>
      )}
      <div className="grid gap-4 xl:grid-cols-2">
        {(data?.suppliers ?? []).map((group) => (
          <SupplierPlanCard
            key={group.supplier_id}
            group={group}
            onOpenProfile={canEditProfile ? () => setProfileOf({ id: group.supplier_id, name: group.supplier_name }) : undefined}
          />
        ))}
      </div>

      {profileOf && (
        <SupplierProfileDialog supplierId={profileOf.id} supplierName={profileOf.name} onClose={() => setProfileOf(null)} />
      )}
    </PageContainer>
  )
}

function SupplierPlanCard({ group, onOpenProfile }: { group: PlanningSupplierGroup; onOpenProfile?: () => void }) {
  const warned = group.orders.filter((o) => o.warnings.length > 0).length
  return (
    <Card className="gap-3 p-5 pb-4">
      <div className="-mx-5 -mt-1 flex flex-wrap items-center gap-2 border-b px-5 pb-3">
        <span className="font-medium">{group.supplier_name || `NCC ${group.supplier_id}`}</span>
        <span className="text-xs text-muted-foreground">{group.orders.length} lệnh</span>
        {warned > 0 && (
          <span className="flex items-center gap-1 text-xs font-medium text-warning">
            <AlertTriangle className="size-3.5" />
            {warned} lệnh cần chú ý
          </span>
        )}
        {onOpenProfile && (
          <Button type="button" size="sm" variant="ghost" className="ml-auto" onClick={onOpenProfile}>
            <Settings2 />
            Thông số NCC
          </Button>
        )}
      </div>
      <ul className="divide-y">
        {group.orders.map((o) => (
          <li key={o.id} className="space-y-1 py-2 text-sm">
            <div className="flex flex-wrap items-center gap-2">
              <RowLink to={appRoutes.production.outsourceOrderDetail(o.id)}>{o.code}</RowLink>
              <span className="min-w-0 truncate">
                {o.product_code} · {formatQuantity(o.qty)} {o.unit}
              </span>
              <CoordinationStatusPill label={o.status_label} tone={outsourceStatusTone(o.status)} className="ml-auto" />
            </div>
            <div className="flex flex-wrap gap-x-4 text-xs text-muted-foreground">
              <span>Hạn sẵn kho: {formatDate(o.due_date) || '—'}</span>
              <span>NCC hẹn: {formatDate(o.expected_date) || '—'}</span>
              {o.is_late && <span className="font-semibold text-destructive">Trễ {latenessText(o.lateness_days)}</span>}
            </div>
            {o.warnings.length > 0 && (
              <ul className="space-y-0.5 text-xs text-warning">
                {o.warnings.map((w) => (
                  <li key={w} className="flex items-start gap-1">
                    <AlertTriangle className="mt-0.5 size-3 shrink-0" />
                    {w}
                  </li>
                ))}
              </ul>
            )}
          </li>
        ))}
      </ul>
      <div className="flex flex-wrap items-center gap-1.5 border-t pt-3 text-xs">
        <CalendarOff className="size-3.5 text-muted-foreground" />
        <span className="text-muted-foreground">Ngày nghỉ:</span>
        {group.holidays.length === 0 ? (
          <span className="text-muted-foreground">chưa khai</span>
        ) : (
          group.holidays.map((d) => (
            <span key={d} className="rounded-full border px-1.5 py-0.5 tabular-nums">
              {formatDate(d)}
            </span>
          ))
        )}
      </div>
    </Card>
  )
}
