import { useState } from 'react'

import { useWarehouseOptions } from '@/modules/inventory/hooks/use-inventory-catalog'
import { Checkbox } from '@/shared/ui/checkbox'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { formatQuantity } from '@/shared/utils/format-money'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { ProductionOrderLine, ProductionOrderLinePatch } from '../types/production-order'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

/** SL mẫu Lab mặc định của mỗi dòng (QT04 bước 2.5) — khác số này phải ghi lý do, máy chủ chặn y vậy. */
export const DEFAULT_SAMPLE_QTY = 2

interface ProductionOrderLineDialogProps {
  orderId: number
  line: ProductionOrderLine
  onClose: () => void
}

/**
 * Sửa một dòng đơn sản xuất: SL mẫu Lab (khác 2 phải ghi lý do), tạm giữ thành phẩm từ tồn (kho + SL, máy chủ chặn giữ quá
 * tồn chưa ai giữ) hoặc bỏ giữ. Chỉ gửi phần đã đổi để không ghi đè số người khác vừa sửa.
 */
export function ProductionOrderLineDialog({ orderId, line, onClose }: ProductionOrderLineDialogProps) {
  const { run, busy } = useCoordinationAction()
  const { data: warehouses } = useWarehouseOptions()
  const [sample, setSample] = useState(line.qty_sample)
  const [sampleNote, setSampleNote] = useState(line.sample_note)
  const [reserved, setReserved] = useState(line.reserve_released ? 0 : line.qty_reserved)
  const [warehouse, setWarehouse] = useState(line.reserve_warehouse_code)
  const [release, setRelease] = useState(false)
  const hasReservation = line.qty_reserved > 0 && !line.reserve_released

  const sampleChanged = sample !== line.qty_sample || sampleNote !== line.sample_note
  const reserveChanged = reserved !== (line.reserve_released ? 0 : line.qty_reserved) || warehouse !== line.reserve_warehouse_code
  const dirty = sampleChanged || reserveChanged || release
  const needSampleNote = sample !== DEFAULT_SAMPLE_QTY && !sampleNote.trim()
  const needWarehouse = !release && reserved > 0 && !warehouse
  const needed = line.qty_ordered + sample - (release ? 0 : reserved)

  const submit = async () => {
    const body: ProductionOrderLinePatch = {}
    if (sampleChanged) {
      body.qty_sample = sample
      body.sample_note = sampleNote.trim()
    }
    if (release) body.release_reservation = true
    else if (reserveChanged) {
      body.qty_reserved = reserved
      body.reserve_warehouse_code = reserved > 0 ? warehouse : ''
    }
    const saved = await run(() => productionOrderApi.updateLine(orderId, line.id, body), 'Đã lưu dòng')
    if (saved) onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={`Sửa dòng ${line.product_code}`}
      description={line.product_name}
      dirty={dirty}
      pending={busy}
      confirmText="Lưu dòng"
      confirmDisabled={!dirty || needSampleNote || needWarehouse}
      onConfirm={() => void submit()}
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <CoordinationField label="SL đặt">
          <ReadOnlyValue>
            {formatQuantity(line.qty_ordered)} {line.unit}
          </ReadOnlyValue>
        </CoordinationField>
        <CoordinationField label="SL mẫu Lab" htmlFor="pol-sample" hint={`Mặc định ${DEFAULT_SAMPLE_QTY}`}>
          <NumberInput id="pol-sample" value={sample} onChange={setSample} />
        </CoordinationField>
        <CoordinationField
          label="Lý do đổi SL mẫu"
          htmlFor="pol-sample-note"
          required={sample !== DEFAULT_SAMPLE_QTY}
          className="sm:col-span-2"
        >
          <Textarea
            id="pol-sample-note"
            rows={2}
            maxLength={500}
            value={sampleNote}
            onChange={(e) => setSampleNote(e.target.value)}
          />
        </CoordinationField>
        <CoordinationField label="Kho tạm giữ thành phẩm" htmlFor="pol-wh" required={!release && reserved > 0}>
          <SearchSelect
            id="pol-wh"
            value={warehouse}
            disabled={release}
            clearable
            options={(warehouses?.items ?? []).map((w) => ({ value: w.code, label: `${w.code} — ${w.name}` }))}
            placeholder="Chọn kho có tồn…"
            onChange={setWarehouse}
          />
        </CoordinationField>
        <CoordinationField label="SL tạm giữ từ tồn" htmlFor="pol-reserved" hint="Không quá SL đặt và tồn chưa ai giữ">
          <NumberInput id="pol-reserved" value={reserved} max={line.qty_ordered} disabled={release} onChange={setReserved} />
        </CoordinationField>
        {hasReservation && (
          <div className="flex items-center gap-2 sm:col-span-2">
            <Checkbox id="pol-release" checked={release} onCheckedChange={(v) => setRelease(v === true)} />
            <Label htmlFor="pol-release" className="font-normal">
              Bỏ giữ {formatQuantity(line.qty_reserved)} {line.unit} ở kho {line.reserve_warehouse_code} (trả lại tồn chung)
            </Label>
          </div>
        )}
        <CoordinationField label="Cần sản xuất sau khi lưu" className="sm:col-span-2">
          <ReadOnlyValue>
            {formatQuantity(Math.max(needed, 0))} {line.unit}
            {line.qty_planned > 0 ? ` · đã lập lệnh ${formatQuantity(line.qty_planned)}` : ''}
          </ReadOnlyValue>
        </CoordinationField>
      </div>
    </CoordinationDialog>
  )
}
