import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { Label } from '@/shared/ui/label'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { useLicenseMutations, useProcessorCheck, useSupplierLicenses } from '../hooks/use-processor-docs'
import type { CheckLevel, SupplierLicense } from '../types/processor'
import type { Supplier } from '../types/supplier'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'
import { LICENSE_PARAM } from '../utils/processor-documents'
import { DaysLeftCell, ToneBadge } from './expiry-cells'
import { LicenseDetailSheet } from './license-detail-sheet'
import { LicenseFormDialog } from './license-form-dialog'

const STRIP_CLASS: Record<CheckLevel, string> = {
  ok: 'border-emerald-300 bg-emerald-50 text-emerald-900 dark:border-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200',
  info: 'border-slate-300 bg-slate-50 text-slate-800 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200',
  warn: 'border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200',
  danger: 'border-red-300 bg-red-50 text-red-900 dark:border-red-800 dark:bg-red-950/40 dark:text-red-200',
}

/**
 * Tab *Giấy phép* của nơi gia công (bao-CR-818, phase-02 mục 3.3): dải tình trạng chung, bảng giấy (không cột nút, bấm
 * dòng mở khung chi tiết), ô *Xem cả giấy đã thay*, nút *Thêm giấy phép*.
 */
export function SupplierLicensesTab({ supplier }: { supplier: Supplier }) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const location = useLocation()
  const [searchParams, setSearchParams] = useSearchParams()
  const [showInactive, setShowInactive] = useState(false)
  const [adding, setAdding] = useState(false)
  const { data, isLoading, isError, refetch } = useSupplierLicenses(supplier.id, showInactive)
  const check = useProcessorCheck(supplier.id)
  const m = useLicenseMutations(supplier.id)

  const openId = Number(searchParams.get(LICENSE_PARAM) || 0)
  //  Giấy mở từ màn hạn có thể là giấy đã thay (không có trong danh sách mặc định): bật luôn ô xem cả giấy đã thay.
  const all = useSupplierLicenses(supplier.id, true, openId > 0 && !showInactive)
  const opened = openId
    ? ((data ?? []).find((l) => l.id === openId) ?? (all.data ?? []).find((l) => l.id === openId))
    : undefined

  const setOpen = (id: number | null) => {
    const next = new URLSearchParams(searchParams)
    if (id) next.set(LICENSE_PARAM, String(id))
    else next.delete(LICENSE_PARAM)
    setSearchParams(next, { replace: true })
  }
  const closeDetail = () => {
    //  Mở từ màn hạn thì đóng khung là về màn hạn (N10).
    const backTo = (location.state as { backTo?: string } | null)?.backTo
    if (backTo) navigate(backTo)
    else setOpen(null)
  }

  const columns = useMemo<DataTableColumn<SupplierLicense>[]>(
    () => [
      {
        key: 'display_name',
        header: 'Loại giấy',
        width: 300,
        wrap: true,
        hideable: false,
        cell: (l) => (
          <div className={cn(!l.is_active && 'text-muted-foreground')}>
            <div className="font-medium">{l.display_name}</div>
            {!l.is_active && (
              <div className="text-xs">
                {l.replaced_by_id ? `được thay bằng ${l.replaced_by_no || 'giấy mới'}` : 'đã ngưng dùng'}
              </div>
            )}
          </div>
        ),
      },
      { key: 'license_no', header: 'Số giấy', width: 150, cell: (l) => l.license_no },
      { key: 'issuer', header: 'Nơi cấp', width: 200, wrap: true, cell: (l) => l.issuer },
      { key: 'issued_date', header: 'Ngày cấp', width: 110, cell: (l) => formatDate(l.issued_date ?? '') },
      {
        key: 'valid_to',
        header: 'Ngày hết hạn',
        width: 120,
        cell: (l) => (l.is_perpetual ? 'Không thời hạn' : formatDate(l.valid_to ?? '')),
      },
      { key: 'days_left', header: 'Còn lại', width: 130, cell: (l) => <DaysLeftCell days={l.days_left} state={l.expiry_state} /> },
      {
        key: 'expiry_label',
        header: 'Tình trạng',
        width: 170,
        cell: (l) =>
          l.is_active ? (
            <ToneBadge badge={{ label: l.expiry_label, tone: PROCESSOR_STATE_TONE[l.expiry_state] ?? 'neutral' }} />
          ) : null,
      },
      { key: 'file_count', header: 'Số tệp', width: 80, align: 'right', cell: (l) => l.file_count || '' },
    ],
    [],
  )

  return (
    <Card className="space-y-3 p-4">
      {check.data && (
        <div className={cn('rounded-md border px-3 py-2 text-sm', STRIP_CLASS[check.data.level])}>
          {check.data.level === 'ok' ? (
            'Đủ hợp đồng và giấy phép còn hạn.'
          ) : (
            <ul className="list-disc space-y-0.5 pl-4">
              {check.data.items.map((i) => (
                <li key={`${i.code}-${i.message}`}>{i.message}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      <DataTable
        // Ô tick và nút Thêm nằm TRONG thanh công cụ của bảng, cùng một hàng với Tải lại / Cột (17/12/2026, đồng bộ theo bảng Định mức).
        // Bộ lọc là state cục bộ nên tự khai cho nút Xóa lọc của bảng (mặc định nó chỉ biết dọn URL).
        toolbarClassName="gap-2"
        filtersActive={showInactive}
        onResetFilters={() => setShowInactive(false)}
        toolbar={
          <div className="flex h-9 min-w-0 flex-1 items-center gap-2">
            <Checkbox
              id="licenses-show-inactive"
              checked={showInactive}
              onCheckedChange={(next) => setShowInactive(next === true)}
            />
            <Label htmlFor="licenses-show-inactive">Xem cả giấy đã thay</Label>
          </div>
        }
        toolbarEnd={
          can('supplier_license', 'create') && (
            <Button type="button" onClick={() => setAdding(true)}>
              <Plus />
              Thêm giấy phép
            </Button>
          )
        }
        columns={columns}
        rows={data}
        getRowId={(l) => l.id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        onRowClick={(l) => setOpen(l.id)}
        storageKey="production.supplier.licenses"
        emptyMessage="Chưa có giấy phép nào. Bấm Thêm giấy phép để ghi giấy chứng nhận, giấy phép của nơi gia công."
      />

      {opened && <LicenseDetailSheet license={opened} supplierId={supplier.id} onClose={closeDetail} />}
      {adding && (
        <LicenseFormDialog
          mode="create"
          pending={m.create.isPending}
          onClose={() => setAdding(false)}
          onSave={(body) =>
            m.create.mutate(body, {
              //  Lưu xong mở luôn khung chi tiết để đính tệp quét.
              onSuccess: (created) => {
                setAdding(false)
                setOpen(created.id)
              },
            })
          }
        />
      )}
    </Card>
  )
}
