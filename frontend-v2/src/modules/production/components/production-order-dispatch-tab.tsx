import { Eye, Pencil } from 'lucide-react'
import { useMemo, useState } from 'react'

import { useAuthStore } from '@/core/auth/auth-store'
import { BTP_SOURCE, PRODUCTION_LINE_STAGE, RECEIPT_INVOICE_STATUS } from '@/shared/constants/statuses'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { getStatusRank } from '@/shared/utils/status-rank'
import type { ProductionOrder, ProductionOrderLine, ProductionOrderLineSales } from '../types/production-order'
import { invoiceStatusTone, lineStageTone } from '../utils/coordination-tone'
import { summarizeReceipts } from '../utils/receipt-history'
import { CoordinationStatusPill } from './coordination-status-pill'
import { ProductionOrderCoordinationDialog } from './production-order-coordination-dialog'

interface ProductionOrderDispatchTabProps {
  order: ProductionOrder
  /** Có `production_order.write`, đơn còn mở và đã phân bổ điều phối — bút chì mở popup ở chế độ sửa. */
  editable: boolean
}

/** Cột lấy từ dòng đơn CRM gốc (`line.sales.*`). */
const SALES_KEYS = new Set<keyof ProductionOrderLineSales>([
  'line_code',
  'legal_name',
  'formula_line',
  'btp_color',
  'proposed_supplier_name',
  'other_requirements',
  'customer_materials',
  'extra_packaging',
])
const QTY_KEYS = new Set([
  'qty_materials_ready',
  'qty_not_produced',
  'qty_ready_not_received',
  'qty_sent_to_supplier',
  'qty_received_total',
])
const DATE_KEYS = new Set(['materials_ready_date', 'supplier_ready_date', 'receive_plan_date', 'lot_date'])

function readSales(row: ProductionOrderLine, key: string): string {
  return SALES_KEYS.has(key as keyof ProductionOrderLineSales) ? (row.sales?.[key as keyof ProductionOrderLineSales] ?? '') : ''
}

/**
 * Tab *Sổ điều phối* — chép đúng sheet ĐIỀU PHỐI (10/12/2026): mỗi dòng hàng một dòng sổ, thông tin Kinh doanh khai (chỉ xem) đứng
 * cạnh các cột điều phối viên ghi (kế hoạch sản xuất, kế hoạch nhận hàng, các lần nhận). Bảng là `LinesTable` (kéo giãn / ẩn / ghim
 * cột), khóa bố cục kèm id người dùng để mỗi tài khoản nhớ bố cục riêng (sổ `/ui` C-11). Bút chì đầu dòng mở popup *Điều phối
 * dòng*; không đủ điều kiện sửa thì là con mắt mở popup chỉ xem. Cột trạng thái xếp theo dòng đời của bộ mã, cột tóm tắt xếp theo
 * số đã nhận (luật xếp cột §8).
 */
export function ProductionOrderDispatchTab({ order, editable }: ProductionOrderDispatchTabProps) {
  const userId = useAuthStore((s) => s.user?.id ?? 0)
  const [openLineId, setOpenLineId] = useState<number | null>(null)
  const lines = order.lines ?? []
  const openLine = lines.find((l) => l.id === openLineId) ?? null

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'open', header: 'Điều phối', width: 56, hideable: false, sortable: false, defaultPinned: true },
      { key: 'line_no', header: '#', width: 48 },
      { key: 'product_code', header: 'Mã hàng', width: 130, defaultPinned: true, hideable: false },
      { key: 'product_name', header: 'Tên hàng', width: 220, wrap: true },
      { key: 'line_code', header: 'Mã YC dòng', width: 130 },
      { key: 'legal_name', header: 'Tên pháp lý', width: 200, wrap: true, compactHidden: true },
      { key: 'formula_line', header: 'Dòng công thức', width: 120, compactHidden: true },
      { key: 'btp_color', header: 'Màu BTP', width: 110, compactHidden: true },
      { key: 'proposed_supplier_name', header: 'NCC đề xuất', width: 180, wrap: true, compactHidden: true },
      { key: 'actual_supplier_name', header: 'NCC SX thực tế', width: 180, wrap: true },
      { key: 'coordinator_name', header: 'NV điều phối', width: 160, wrap: true },
      { key: 'stage', header: 'Trạng thái đơn', width: 150 },
      { key: 'materials_ready_date', header: 'Ngày NCC xác nhận đủ NVL', width: 130, sortDescFirst: true },
      { key: 'qty_materials_ready', header: 'SL đủ NVL', width: 100, align: 'right' },
      { key: 'supplier_ready_date', header: 'Ngày sẵn kho NCC', width: 130, sortDescFirst: true },
      { key: 'plan_note', header: 'Diễn giải biến động KHSX', width: 220, wrap: true, compactHidden: true },
      { key: 'qty_not_produced', header: 'SL chưa SX', width: 100, align: 'right' },
      { key: 'qty_ready_not_received', header: 'TP sẵn kho NCC chưa nhận', width: 130, align: 'right' },
      { key: 'invoice_status', header: 'Trạng thái HĐ nhận hàng', width: 170 },
      { key: 'qty_sent_to_supplier', header: 'SL gửi đơn NCC', width: 110, align: 'right' },
      { key: 'receive_plan_date', header: 'Kế hoạch ngày nhận', width: 130, sortDescFirst: true },
      { key: 'receive_vehicle', header: 'Xe + tài xế', width: 160, wrap: true, compactHidden: true },
      { key: 'lot_no', header: 'Số lô', width: 110 },
      { key: 'lot_date', header: 'Date', width: 110, sortDescFirst: true },
      { key: 'stock_out_no', header: 'Phiếu xuất kho', width: 130, compactHidden: true },
      { key: 'qty_received_total', header: 'SL đã nhận', width: 100, align: 'right' },
      { key: 'receipt_history', header: 'Lịch sử nhận', width: 220, wrap: true, compactHidden: true },
      { key: 'btp_source', header: 'Nguồn BTP', width: 110, compactHidden: true },
      { key: 'coordinator_note', header: 'Ghi chú điều phối', width: 220, wrap: true, compactHidden: true },
      { key: 'other_requirements', header: 'Yêu cầu khác', width: 220, wrap: true, compactHidden: true },
      { key: 'customer_materials', header: 'NVL khách mang qua', width: 200, wrap: true, compactHidden: true },
      { key: 'extra_packaging', header: 'VTBB phát sinh', width: 200, wrap: true, compactHidden: true },
    ],
    [],
  )

  const renderCell = (key: string, row: ProductionOrderLine) => {
    if (SALES_KEYS.has(key as keyof ProductionOrderLineSales)) return readSales(row, key)
    if (QTY_KEYS.has(key)) return formatQuantity((row as Record<string, unknown>)[key] as number | undefined)
    if (DATE_KEYS.has(key)) return formatDate((row as Record<string, unknown>)[key] as string | null | undefined)
    switch (key) {
      case 'open':
        return (
          <Button
            type="button"
            size="icon"
            variant="ghost"
            className="size-7"
            aria-label={`${editable ? 'Điều phối' : 'Xem điều phối'} dòng ${row.product_code}`}
            onClick={() => setOpenLineId(row.id)}
          >
            {editable ? <Pencil /> : <Eye />}
          </Button>
        )
      case 'stage':
        return <CoordinationStatusPill label={row.stage_label ?? ''} tone={lineStageTone(row.stage)} />
      case 'invoice_status':
        return <CoordinationStatusPill label={row.invoice_status_label ?? ''} tone={invoiceStatusTone(row.invoice_status)} />
      case 'btp_source':
        return row.btp_source_label ?? ''
      case 'receipt_history':
        return summarizeReceipts(row.batches)
      default: {
        const value = (row as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  const getSortValue = (key: string, row: ProductionOrderLine) => {
    if (SALES_KEYS.has(key as keyof ProductionOrderLineSales)) return readSales(row, key) || null
    switch (key) {
      case 'stage':
        return getStatusRank(PRODUCTION_LINE_STAGE, row.stage ? String(row.stage) : null)
      case 'invoice_status':
        return getStatusRank(RECEIPT_INVOICE_STATUS, row.invoice_status ? String(row.invoice_status) : null)
      case 'btp_source':
        return getStatusRank(BTP_SOURCE, row.btp_source ? String(row.btp_source) : null)
      case 'receipt_history':
        return row.qty_received_total ?? null
      default: {
        const value = (row as Record<string, unknown>)[key]
        //  Chuỗi rỗng là ô trống: trả `null` để bảng dồn xuống cuối cả hai chiều.
        return typeof value === 'string' ? value || null : typeof value === 'number' ? value : null
      }
    }
  }

  return (
    <>
      <LinesTable
        columns={columns}
        rows={lines}
        storageKey={`production.production-order-dispatch.v1.${userId}`}
        rowKey={(row) => row.id}
        renderCell={renderCell}
        getSortValue={getSortValue}
        defaultCompact
        title={`Sổ điều phối (${lines.length} dòng)`}
        emptyMessage="Đơn chưa có dòng hàng."
      />
      {openLine && (
        <ProductionOrderCoordinationDialog
          order={order}
          line={openLine}
          editable={editable}
          onClose={() => setOpenLineId(null)}
        />
      )}
    </>
  )
}
