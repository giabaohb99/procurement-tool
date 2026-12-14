import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { appRoutes } from '@/shared/constants/app-routes'
import { DatePicker } from '@/shared/ui/date-picker'
import { NumberInput } from '@/shared/ui/number-input'
import { formatQuantity } from '@/shared/utils/format-money'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { MaterialPlanRow } from '../types/production-order'
import { buildPurchaseItems, defaultPurchaseQty } from '../utils/material-request'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

interface MaterialPurchaseRequestDialogProps {
  orderId: number
  orderCode: string
  rows: MaterialPlanRow[]
  onClose: () => void
}

/**
 * *Lập yêu cầu mua NVL* (MISA: Yêu cầu mua NVL từ kế hoạch NVL): mỗi vật tư đã chọn một ô SL điền sẵn số đề xuất mua, sửa
 * được; ngày cần hàng. Máy chủ lập MỘT YCMH NHÁP nối ngược về đơn — người lập trình YCMH như thường lệ ở phân hệ Thu mua.
 */
export function MaterialPurchaseRequestDialog({ orderId, orderCode, rows, onClose }: MaterialPurchaseRequestDialogProps) {
  const navigate = useNavigate()
  const { run, busy } = useCoordinationAction()
  const [qty, setQty] = useState<Record<string, number>>(() =>
    Object.fromEntries(rows.map((r) => [r.material_code, defaultPurchaseQty(r)])),
  )
  const [needDate, setNeedDate] = useState('')
  const [dirty, setDirty] = useState(false)
  const items = buildPurchaseItems(
    rows.map((r) => r.material_code),
    qty,
  )

  const submit = async () => {
    const res = await run(() => productionOrderApi.createPurchaseRequest(orderId, { items, need_date: needDate }))
    if (!res) return
    toast.success(`Đã lập YCMH nháp ${res.pr_code} từ đơn ${orderCode}`, {
      action: { label: 'Mở YCMH', onClick: () => navigate(appRoutes.procurement.purchaseRequestDetail(res.pr_id)) },
    })
    onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title="Lập yêu cầu mua NVL"
      description={`Lập một YCMH nháp cho ${rows.length} vật tư thiếu của đơn ${orderCode}. Xóa trắng SL để bỏ một mã.`}
      dirty={dirty}
      pending={busy}
      confirmText="Lập YCMH nháp"
      confirmDisabled={items.length === 0}
      onConfirm={() => void submit()}
      className="sm:max-w-2xl"
    >
      <div className="overflow-x-auto rounded-md border">
        <table className="w-full text-sm">
          <thead className="bg-muted text-left text-xs text-muted-foreground">
            <tr>
              <th className="px-2 py-1.5 font-medium">Vật tư</th>
              <th className="px-2 py-1.5 text-right font-medium">Thiếu</th>
              <th className="px-2 py-1.5 text-right font-medium">Đề xuất</th>
              <th className="w-36 px-2 py-1.5 text-right font-medium">SL mua</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.material_code} className="border-t">
                <td className="px-2 py-1.5">
                  <span className="font-medium">{r.material_code}</span>
                  <span className="block text-xs text-muted-foreground">
                    {r.material_name} {r.unit ? `· ${r.unit}` : ''}
                  </span>
                </td>
                <td className="px-2 py-1.5 text-right tabular-nums text-destructive">{formatQuantity(r.shortage)}</td>
                <td className="px-2 py-1.5 text-right tabular-nums">{formatQuantity(r.suggest_buy)}</td>
                <td className="px-2 py-1.5">
                  <NumberInput
                    aria-label={`SL mua ${r.material_code}`}
                    value={qty[r.material_code] ?? 0}
                    onChange={(v) => {
                      setQty((prev) => ({ ...prev, [r.material_code]: v }))
                      setDirty(true)
                    }}
                    className="h-8 text-right"
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <CoordinationField label="Ngày cần hàng" htmlFor="mpr-need-date" hint="Bỏ trống thì người lập YCMH điền sau.">
        <DatePicker
          id="mpr-need-date"
          value={needDate}
          clearable
          onChange={(v) => {
            setNeedDate(v)
            setDirty(true)
          }}
        />
      </CoordinationField>
    </CoordinationDialog>
  )
}
