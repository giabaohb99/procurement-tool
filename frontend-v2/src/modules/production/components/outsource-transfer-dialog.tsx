import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { stockDocApi } from '@/modules/inventory/api/stock-doc-api'
import { useWarehouseOptions } from '@/modules/inventory/hooks/use-inventory-catalog'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { SUPPLY_SOURCE_CODE } from '@/shared/constants/statuses'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { formatQuantity } from '@/shared/utils/format-money'
import { outsourceOrderApi } from '../api/outsource-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { OutsourceOrder } from '../types/outsource-order'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

/**
 * *Lập phiếu chuyển vật tư* sang kho tại NCC: máy chủ lập một PHIẾU KHO CHUYỂN KHO NHÁP (qua Trưởng bộ phận duyệt, Điều phối kho
 * ghi sổ như mọi phiếu kho). Chỉ vật tư *Công ty cấp* còn phải chuyển; SL điền sẵn phần còn lại, sửa được, xóa trắng để bỏ mã.
 */
export function OutsourceTransferDialog({ order, onClose }: { order: OutsourceOrder; onClose: () => void }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const { run, busy } = useCoordinationAction()
  const { data: warehouses } = useWarehouseOptions()
  //  Cùng khóa với `useStockDocPickOptions` (phân hệ Kho) — dùng chung bộ nhớ đệm, thêm cờ gác quyền để khỏi gọi 403.
  const { data: pick } = useQuery({
    queryKey: queryKeys.inventory.stockDocPickOptions(),
    queryFn: () => stockDocApi.pickOptions(),
    staleTime: 5 * 60_000,
    enabled: can('stock_doc', 'read'),
  })
  const materials = (order.materials ?? []).filter(
    (m) => m.supply_source === SUPPLY_SOURCE_CODE.COMPANY && m.qty_remaining_transfer > 0,
  )
  const [fromWh, setFromWh] = useState('')
  const [approver, setApprover] = useState('')
  const [qty, setQty] = useState<Record<string, number>>(() =>
    Object.fromEntries(materials.map((m) => [m.material_code, m.qty_remaining_transfer])),
  )
  const [dirty, setDirty] = useState(false)
  const lines = materials
    .map((m) => ({ material_code: m.material_code, qty: Number(qty[m.material_code]) || 0 }))
    .filter((l) => l.qty > 0)
  const sameWarehouse = !!fromWh && fromWh === order.supplier_warehouse_code

  const submit = async () => {
    const saved = await run(() =>
      outsourceOrderApi.transfer(order.id, { from_warehouse_code: fromWh, approver_user_id: Number(approver) || 0, lines }),
    )
    if (!saved) return
    const docId = saved.stock_doc_id
    toast.success(`Đã lập phiếu chuyển vật tư ${saved.stock_doc_code ?? ''}`.trim(), {
      action: docId ? { label: 'Mở phiếu kho', onClick: () => navigate(appRoutes.inventory.stockDocDetail(docId)) } : undefined,
    })
    onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title="Lập phiếu chuyển vật tư sang NCC"
      description={`Phiếu kho nháp chuyển vật tư công ty cấp từ kho của mình sang kho ${order.supplier_warehouse_code || 'tại NCC'}. Phiếu qua Trưởng bộ phận duyệt rồi Điều phối kho ghi sổ.`}
      dirty={dirty}
      pending={busy}
      confirmText="Lập phiếu chuyển"
      confirmDisabled={!fromWh || sameWarehouse || lines.length === 0 || !order.supplier_warehouse_code}
      onConfirm={() => void submit()}
      className="sm:max-w-2xl"
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <CoordinationField label="Kho xuất" htmlFor="otd-from" required hint={sameWarehouse ? 'Kho xuất phải khác kho tại NCC' : undefined}>
          <SearchSelect
            id="otd-from"
            value={fromWh}
            options={(warehouses?.items ?? []).map((w) => ({ value: w.code, label: `${w.code} — ${w.name}` }))}
            placeholder="Chọn kho đang giữ vật tư…"
            onChange={(v) => {
              setFromWh(v)
              setDirty(true)
            }}
          />
        </CoordinationField>
        <CoordinationField label="Kho nhận tại NCC">
          <ReadOnlyValue>{order.supplier_warehouse_code || 'Lệnh chưa có kho tại NCC'}</ReadOnlyValue>
        </CoordinationField>
        <CoordinationField label="Người duyệt phiếu kho" htmlFor="otd-approver" className="sm:col-span-2">
          <SearchSelect
            id="otd-approver"
            value={approver}
            clearable
            options={(pick?.approvers ?? []).map((a) => ({
              value: String(a.user_id),
              label: a.name,
              hint: a.roles.map((r) => `${r.role} · ${r.scope_label}`).join('; '),
            }))}
            placeholder="Chọn người có quyền duyệt phiếu kho…"
            onChange={(v) => {
              setApprover(v)
              setDirty(true)
            }}
          />
        </CoordinationField>
      </div>
      {materials.length === 0 ? (
        <p className="text-sm text-muted-foreground">Vật tư công ty cấp của lệnh đã được yêu cầu chuyển đủ.</p>
      ) : (
        <div className="overflow-x-auto rounded-md border">
          <table className="w-full text-sm">
            <thead className="bg-muted text-left text-xs text-muted-foreground">
              <tr>
                <th className="px-2 py-1.5 font-medium">Vật tư</th>
                <th className="px-2 py-1.5 text-right font-medium">Cần</th>
                <th className="px-2 py-1.5 text-right font-medium">Còn phải chuyển</th>
                <th className="w-36 px-2 py-1.5 text-right font-medium">SL chuyển</th>
              </tr>
            </thead>
            <tbody>
              {materials.map((m) => (
                <tr key={m.material_code} className="border-t">
                  <td className="px-2 py-1.5">
                    <span className="font-medium">{m.material_code}</span>
                    <span className="block text-xs text-muted-foreground">
                      {m.material_name} {m.role ? `· ${m.role}` : ''}
                    </span>
                  </td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{formatQuantity(m.qty_required)}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{formatQuantity(m.qty_remaining_transfer)}</td>
                  <td className="px-2 py-1.5">
                    <NumberInput
                      aria-label={`SL chuyển ${m.material_code}`}
                      value={qty[m.material_code] ?? 0}
                      className="h-8 text-right"
                      onChange={(v) => {
                        setQty((prev) => ({ ...prev, [m.material_code]: v }))
                        setDirty(true)
                      }}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </CoordinationDialog>
  )
}
