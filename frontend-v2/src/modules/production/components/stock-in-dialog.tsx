import { useState } from 'react'
import { toast } from 'sonner'

import { useWarehouseOptions } from '@/modules/inventory/hooks/use-inventory-catalog'
import { SearchSelect } from '@/shared/ui/search-select'
import { formatQuantity } from '@/shared/utils/format-money'
import { qcRequestApi } from '../api/qc-request-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

interface StockInDialogProps {
  receiptId: number
  receiptCode: string
  /** SL của lần báo — chỉ để nhắc, số nhập thật do máy chủ tính (phần đạt KCS hoặc cả lần báo khi NCC tắt cổng KCS). */
  qty?: number
  unit?: string
  onClose: () => void
}

/**
 * *Nhập kho thành phẩm* một lần NCC báo có hàng (Kho, quyền `qc_inspection.approve`): phần đạt vào tồn thực tế, phần không đạt
 * vào tồn lỗi. NCC bật cổng *KCS trước nhập kho* mà chưa có phiếu KCS hoàn thành thì máy chủ trả 409 và câu đó hiện lên.
 */
export function StockInDialog({ receiptId, receiptCode, qty, unit = '', onClose }: StockInDialogProps) {
  const { run, busy } = useCoordinationAction()
  const { data: warehouses } = useWarehouseOptions()
  const [warehouse, setWarehouse] = useState('')

  const submit = async () => {
    const res = await run(() => qcRequestApi.stockIn(receiptId, warehouse))
    if (!res) return
    toast.success(
      `Đã nhập kho ${`${formatQuantity(res.qty_stocked)} ${unit}`.trim()}${res.qty_defect ? `, ${formatQuantity(res.qty_defect)} vào tồn lỗi` : ''}`,
    )
    onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={`Nhập kho thành phẩm lần báo ${receiptCode}`}
      description={`${qty != null ? `Lần báo ${formatQuantity(qty)} ${unit}`.trim() + '. ' : ''}Phần KCS đạt vào tồn thực tế, phần không đạt vào tồn lỗi.`}
      dirty={!!warehouse}
      pending={busy}
      confirmText="Nhập kho"
      confirmDisabled={!warehouse}
      onConfirm={() => void submit()}
    >
      <CoordinationField label="Kho nhập thành phẩm" htmlFor="sid-wh" required>
        <SearchSelect
          id="sid-wh"
          value={warehouse}
          options={(warehouses?.items ?? []).map((w) => ({ value: w.code, label: `${w.code} — ${w.name}` }))}
          placeholder="Chọn kho thành phẩm…"
          onChange={setWarehouse}
        />
      </CoordinationField>
    </CoordinationDialog>
  )
}
