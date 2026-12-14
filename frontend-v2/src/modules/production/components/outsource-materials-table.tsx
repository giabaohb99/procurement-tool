import { useMemo } from 'react'

import { SUPPLY_SOURCE_CODE } from '@/shared/constants/statuses'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import type { OutsourceOrder, OutsourceOrderMaterial } from '../types/outsource-order'
import { formatPerUnit } from '../utils/format-per-unit'

const QTY_KEYS = ['qty_required', 'qty_requested', 'qty_transferred', 'qty_consumed', 'qty_held', 'qty_remaining_transfer'] as const

/**
 * Bảng vật tư của lệnh (bản chụp định mức lúc lập): cần → đã yêu cầu chuyển → đã chuyển sang kho NCC → đã tiêu hao (trừ theo
 * định mức mỗi lần NCC báo có hàng) → đang giữ tại NCC. Huy hiệu *Đủ vật tư* khi mọi vật tư công ty cấp đã chuyển đủ.
 */
export function OutsourceMaterialsTable({ order }: { order: OutsourceOrder }) {
  const materials = order.materials ?? []
  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'material_code', header: 'Mã vật tư', width: 130, defaultPinned: true, hideable: false },
      { key: 'material_name', header: 'Tên vật tư', width: 220, wrap: true },
      { key: 'role', header: 'Vai trò', width: 90 },
      { key: 'unit', header: 'ĐVT', width: 70 },
      { key: 'supply_source', header: 'Nguồn cấp', width: 120 },
      { key: 'qty_per_unit', header: 'Định mức / SP', width: 110, align: 'right', compactHidden: true },
      { key: 'qty_required', header: 'Cần', width: 100, align: 'right' },
      { key: 'qty_requested', header: 'Đã yêu cầu chuyển', width: 130, align: 'right' },
      { key: 'qty_transferred', header: 'Đã chuyển', width: 100, align: 'right' },
      { key: 'qty_consumed', header: 'Đã tiêu hao', width: 100, align: 'right' },
      { key: 'qty_held', header: 'Đang giữ', width: 100, align: 'right' },
      { key: 'qty_remaining_transfer', header: 'Còn phải chuyển', width: 120, align: 'right', compactHidden: true },
    ],
    [],
  )

  const renderCell = (key: string, row: OutsourceOrderMaterial) => {
    if ((QTY_KEYS as readonly string[]).includes(key)) {
      const value = row[key as (typeof QTY_KEYS)[number]]
      return value ? formatQuantity(value) : ''
    }
    switch (key) {
      case 'supply_source':
        return (
          <span className={row.supply_source === SUPPLY_SOURCE_CODE.COMPANY ? undefined : 'text-muted-foreground'}>
            {row.supply_source_label}
          </span>
        )
      case 'qty_per_unit':
        return formatPerUnit(row.qty_per_unit)
      default: {
        const value = (row as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  return (
    <LinesTable
      columns={columns}
      rows={materials}
      storageKey="production.outsource-materials"
      rowKey={(row) => row.id}
      renderCell={renderCell}
      title={
        <span className="flex items-center gap-2">
          Vật tư ({materials.length})
          {materials.length > 0 && (
            <span
              className={cn(
                'rounded-full px-2 py-0.5 text-xs font-medium',
                order.materials_ready ? TONE_CLASS.done : TONE_CLASS.pending,
              )}
            >
              {order.materials_ready ? 'Đủ vật tư' : 'Chưa đủ vật tư'}
            </span>
          )}
        </span>
      }
      emptyMessage="Thành phẩm chưa có định mức vật tư — lệnh không có vật tư để chuyển."
    />
  )
}
