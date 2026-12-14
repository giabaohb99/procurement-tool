import { X } from 'lucide-react'
import { useState } from 'react'

import { useWarehouseOptions } from '@/modules/inventory/hooks/use-inventory-catalog'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { formatDate } from '@/shared/utils/format-date'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useSupplierProductionProfile } from '../hooks/use-production-orders'
import type { SupplierProductionProfile } from '../types/production-order'
import { MAX_HOLIDAYS, addHoliday, toProfileInput } from '../utils/supplier-profile'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

interface SupplierProfileDialogProps {
  supplierId: number
  supplierName: string
  onClose: () => void
}

/**
 * *Thông số NCC* gia công (P12): ba mốc số ngày sản xuất tham chiếu, dung sai, đủ vật tư mới gửi đơn, KCS trước nhập kho, kho
 * tại NCC, ngày nghỉ, số ngày báo trước, giờ làm việc. NCC chưa khai thì máy chủ trả mặc định (dung sai 5 %, cổng KCS bật).
 * Chỉ mở cho người có `production_order.write` (nơi gọi gác nút) — hộp luôn ở chế độ sửa.
 */
export function SupplierProfileDialog({ supplierId, supplierName, onClose }: SupplierProfileDialogProps) {
  const { data, isLoading } = useSupplierProductionProfile(supplierId)
  return isLoading || !data ? (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={`Thông số NCC · ${supplierName}`}
      confirmText="Lưu thông số"
      confirmDisabled
      onConfirm={() => undefined}
    >
      <Skeleton className="h-64 w-full" />
    </CoordinationDialog>
  ) : (
    <SupplierProfileForm profile={data} supplierName={supplierName} onClose={onClose} />
  )
}

function SupplierProfileForm({
  profile,
  supplierName,
  onClose,
}: {
  profile: SupplierProductionProfile
  supplierName: string
  onClose: () => void
}) {
  const { run, busy } = useCoordinationAction()
  const { data: warehouses } = useWarehouseOptions()
  const [p, setP] = useState(() => toProfileInput(profile))
  const [newHoliday, setNewHoliday] = useState('')
  const [dirty, setDirty] = useState(false)
  const patch = (value: Partial<typeof p>) => {
    setP((s) => ({ ...s, ...value }))
    setDirty(true)
  }

  const submit = async () => {
    const saved = await run(
      () => productionOrderApi.saveSupplierProfile(profile.supplier_id, toProfileInput({ ...profile, ...p })),
      'Đã lưu thông số NCC',
    )
    if (saved) onClose()
  }

  const lead = (key: 'lead_days_own_materials' | 'lead_days_supplier_btp' | 'lead_days_all_supplier', label: string) => (
    <CoordinationField label={label} htmlFor={`spd-${key}`}>
      <NumberInput id={`spd-${key}`} decimals={false} max={365} value={p[key]} onChange={(v) => patch({ [key]: v })} />
    </CoordinationField>
  )

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={`Thông số NCC · ${supplierName}`}
      description={profile.exists ? undefined : 'NCC chưa khai thông số — đang hiện giá trị mặc định.'}
      dirty={dirty}
      pending={busy}
      confirmText="Lưu thông số"
      confirmDisabled={!dirty}
      onConfirm={() => void submit()}
      className="sm:max-w-2xl"
    >
      <div className="grid gap-4 sm:grid-cols-3">
        {lead('lead_days_own_materials', 'Ngày SX: BTP + VTBB bên mình')}
        {lead('lead_days_supplier_btp', 'Ngày SX: BTP do NCC')}
        {lead('lead_days_all_supplier', 'Ngày SX: tất cả do NCC')}
        <CoordinationField label="Dung sai (%)" htmlFor="spd-tol">
          <NumberInput id="spd-tol" max={100} value={p.tolerance_pct} onChange={(v) => patch({ tolerance_pct: v })} />
        </CoordinationField>
        <CoordinationField label="Báo trước khi nhận hàng (ngày)" htmlFor="spd-notice">
          <NumberInput
            id="spd-notice"
            decimals={false}
            max={60}
           
            value={p.notice_days}
            onChange={(v) => patch({ notice_days: v })}
          />
        </CoordinationField>
        <CoordinationField label="Giờ làm việc" htmlFor="spd-hours">
          <Input
            id="spd-hours"
            maxLength={100}
           
            value={p.working_hours}
            placeholder="vd 7:30–17:00, T2–T7"
            onChange={(e) => patch({ working_hours: e.target.value })}
          />
        </CoordinationField>
        <CoordinationField label="Kho tại NCC (nhận vật tư)" htmlFor="spd-wh" className="sm:col-span-3">
          <SearchSelect
            id="spd-wh"
            value={p.warehouse_code}
            clearable
           
            options={(warehouses?.items ?? []).map((w) => ({ value: w.code, label: `${w.code} — ${w.name}` }))}
            placeholder="Chọn kho đặt tại NCC…"
            onChange={(v) => patch({ warehouse_code: v })}
          />
        </CoordinationField>
        <div className="space-y-2 sm:col-span-3">
          <div className="flex items-center gap-2">
            <Checkbox
              id="spd-require"
             
              checked={p.require_materials_before_send}
              onCheckedChange={(v) => patch({ require_materials_before_send: v === true })}
            />
            <Label htmlFor="spd-require" className="font-normal">
              Chỉ gửi đơn khi đã chuyển đủ vật tư sang kho NCC
            </Label>
          </div>
          <div className="flex items-center gap-2">
            <Checkbox
              id="spd-qc"
             
              checked={p.qc_before_stock}
              onCheckedChange={(v) => patch({ qc_before_stock: v === true })}
            />
            <Label htmlFor="spd-qc" className="font-normal">
              Phải KCS trước khi nhập kho thành phẩm
            </Label>
          </div>
          <div className="flex items-start gap-2">
            <Checkbox
              id="spd-whole-packs"
              className="mt-0.5"
              checked={!!p.consume_whole_packs}
              onCheckedChange={(v) => patch({ consume_whole_packs: v === true })}
            />
            <Label htmlFor="spd-whole-packs" className="font-normal leading-snug">
              Trừ nhãn thùng, thùng, thùng con theo số thùng chẵn (2.945 gói, 400 gói / thùng: trừ 7 thùng, phần lẻ dồn
              sang lần báo sau)
            </Label>
          </div>
        </div>
        <CoordinationField label={`Ngày nghỉ của NCC (${p.holidays.length}/${MAX_HOLIDAYS})`} className="sm:col-span-3">
            <div className="flex items-center gap-2">
              <div className="w-48">
                <DatePicker value={newHoliday} clearable onChange={setNewHoliday} placeholder="Chọn ngày nghỉ…" />
              </div>
              <Button
                type="button"
                size="sm"
                variant="outline"
                disabled={!newHoliday || p.holidays.length >= MAX_HOLIDAYS}
                onClick={() => {
                  patch({ holidays: addHoliday(p.holidays, newHoliday) })
                  setNewHoliday('')
                }}
              >
                Thêm ngày
              </Button>
            </div>
          <div className="flex flex-wrap gap-1.5">
            {p.holidays.length === 0 && <span className="text-sm text-muted-foreground">Chưa khai ngày nghỉ.</span>}
            {p.holidays.map((d) => (
              <span key={d} className="inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs tabular-nums">
                {formatDate(d)}
                  <button
                    type="button"
                    aria-label={`Bỏ ngày nghỉ ${formatDate(d)}`}
                    className="text-muted-foreground hover:text-destructive"
                    onClick={() => patch({ holidays: p.holidays.filter((x) => x !== d) })}
                  >
                    <X className="size-3" />
                  </button>
              </span>
            ))}
          </div>
        </CoordinationField>
        <CoordinationField label="Ghi chú" htmlFor="spd-note" className="sm:col-span-3">
          <Textarea id="spd-note" rows={2} maxLength={500} value={p.note} onChange={(e) => patch({ note: e.target.value })} />
        </CoordinationField>
      </div>
    </CoordinationDialog>
  )
}
