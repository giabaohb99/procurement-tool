import { useState } from 'react'

import { SearchSelect } from '@/shared/ui/search-select'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useSupplierOptions } from '../hooks/use-supplier-options'
import type { ProductionOrder } from '../types/production-order'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

/** QLSX xác nhận sản xuất và chọn NCC gia công. Điền sẵn NCC Kinh doanh đề xuất. Máy chủ trả 409 nếu chưa đủ 7 nhóm Duyệt. */
export function ConfirmProductionDialog({ order, onClose }: { order: ProductionOrder; onClose: () => void }) {
  const { run, busy } = useCoordinationAction()
  const { options } = useSupplierOptions([
    { id: order.suggested_supplier_id, name: order.suggested_supplier_name },
    { id: order.supplier_id, name: order.supplier_name },
  ])
  const [supplierId, setSupplierId] = useState(String(order.supplier_id || order.suggested_supplier_id || ''))

  const submit = async () => {
    const saved = await run(() => productionOrderApi.confirm(order.id, Number(supplierId)), `Đã xác nhận sản xuất đơn ${order.code}`)
    if (saved) onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title="Xác nhận sản xuất"
      description={`Đơn ${order.code} đã đủ 7 nhóm điều kiện. Chọn NCC gia công nhận đơn; sau bước này mới lập được lệnh gia công.`}
      pending={busy}
      confirmText="Xác nhận sản xuất"
      confirmDisabled={!supplierId}
      onConfirm={() => void submit()}
    >
      <CoordinationField
        label="NCC gia công"
        htmlFor="cpd-supplier"
        required
        hint={order.suggested_supplier_name ? `Kinh doanh đề xuất: ${order.suggested_supplier_name}` : undefined}
      >
        <SearchSelect
          id="cpd-supplier"
          value={supplierId}
          options={options}
          placeholder="Chọn NCC gia công…"
          searchPlaceholder="Gõ tên hoặc mã NCC…"
          onChange={setSupplierId}
        />
      </CoordinationField>
    </CoordinationDialog>
  )
}
