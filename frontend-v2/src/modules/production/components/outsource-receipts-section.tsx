import { FlaskConical, PackageCheck, ScanSearch } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { QC_KIND_CODE } from '@/shared/constants/statuses'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { qcRequestApi } from '../api/qc-request-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useQcRequests } from '../hooks/use-qc-requests'
import type { OutsourceOrder, OutsourceReceipt } from '../types/outsource-order'
import type { QcRequest } from '../types/qc-request'
import { qcStatusTone } from '../utils/coordination-tone'
import { sortFieldOf } from '../utils/sort-field'
import { CoordinationStatusPill } from './coordination-status-pill'
import { StockInDialog } from './stock-in-dialog'

/**
 * Bảng *Các lần NCC báo có hàng* của lệnh: mỗi lần một dòng (mã, ngày, SL, thùng, lô, KTCL, đạt / lỗi, đã nhập kho) kèm yêu
 * cầu KTCL đã lập cho lần đó. Thao tác: *Yêu cầu KCS* / *Yêu cầu kiểm Lab* (lập yêu cầu rồi mở trang yêu cầu), *Nhập kho*
 * (Kho, `qc_inspection.approve`) khi lần báo chưa nhập.
 */
export function OutsourceReceiptsSection({ order }: { order: OutsourceOrder }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const { run, busy } = useCoordinationAction()
  const [stockIn, setStockIn] = useState<OutsourceReceipt | null>(null)
  const receipts = order.receipts ?? []
  const canReadQc = can('qc_inspection', 'read')
  const canCreateQc = can('qc_inspection', 'create')
  const canStockIn = can('qc_inspection', 'approve')
  const { data: qcData } = useQcRequests({ outsource_order_id: order.id, page: 1, page_size: 100 }, canReadQc && receipts.length > 0)

  const byReceipt = useMemo(() => {
    const map = new Map<number, QcRequest[]>()
    for (const r of qcData?.items ?? []) map.set(r.receipt_id, [...(map.get(r.receipt_id) ?? []), r])
    return map
  }, [qcData])
  const hasActions = canCreateQc || canStockIn

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'code', header: 'Mã lần báo', width: 130, defaultPinned: true, hideable: false },
      { key: 'report_date', header: 'Ngày báo', width: 105 },
      { key: 'qty', header: 'SL', width: 100, align: 'right' },
      { key: 'qty_carton', header: 'Thùng', width: 80, align: 'right' },
      { key: 'lot_no', header: 'Lô', width: 100 },
      { key: 'expiry', header: 'NSX / HSD', width: 170, compactHidden: true },
      { key: 'qc_status', header: 'KTCL', width: 140 },
      { key: 'qty_passed', header: 'Đạt', width: 90, align: 'right' },
      { key: 'qty_failed', header: 'Lỗi', width: 90, align: 'right' },
      { key: 'qty_stocked', header: 'Đã nhập kho', width: 150, align: 'right' },
      ...(canReadQc ? [{ key: 'qc_requests', header: 'Yêu cầu KTCL', width: 180, wrap: true, sortable: false }] : []),
      ...(hasActions ? [{ key: 'actions', header: 'Thao tác', width: 300, hideable: false, sortable: false }] : []),
    ],
    [canReadQc, hasActions],
  )

  const requestQc = async (receipt: OutsourceReceipt, kind: number) => {
    const created = await run(
      () => qcRequestApi.create({ receipt_id: receipt.id, kind }),
      kind === QC_KIND_CODE.LAB ? 'Đã lập yêu cầu kiểm Lab' : 'Đã lập yêu cầu KCS',
    )
    if (created) navigate(appRoutes.production.qcRequestDetail(created.id))
  }

  const renderCell = (key: string, row: OutsourceReceipt) => {
    switch (key) {
      case 'report_date':
        return formatDate(row.report_date)
      case 'qty':
      case 'qty_passed':
      case 'qty_failed':
        return row[key] ? formatQuantity(row[key]) : ''
      case 'qty_carton':
        return row.qty_carton ? formatQuantity(row.qty_carton) : ''
      case 'expiry':
        return [formatDate(row.mfg_date), formatDate(row.expiry_date)].filter(Boolean).join(' → ')
      case 'qc_status':
        return <CoordinationStatusPill label={row.qc_status_label} tone={qcStatusTone(row.qc_status)} />
      case 'qty_stocked':
        return row.stocked_at ? (
          <span>
            {formatQuantity(row.qty_stocked)}
            <span className="block text-xs text-muted-foreground">kho {row.stock_warehouse_code}</span>
          </span>
        ) : (
          <span className="text-muted-foreground">Chưa nhập</span>
        )
      case 'qc_requests':
        return (
          <span className="flex flex-wrap gap-x-2 gap-y-0.5">
            {(byReceipt.get(row.id) ?? []).map((q) => (
              <Link key={q.id} to={appRoutes.production.qcRequestDetail(q.id)} className="text-primary hover:underline">
                {q.code} ({q.kind === QC_KIND_CODE.LAB ? 'Lab' : 'KCS'})
              </Link>
            ))}
          </span>
        )
      case 'actions':
        return (
          <div className="flex flex-wrap items-center gap-1">
            {canCreateQc && !row.stocked_at && (
              <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => void requestQc(row, QC_KIND_CODE.KCS)}>
                <ScanSearch />
                Yêu cầu KCS
              </Button>
            )}
            {canCreateQc && (
              <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => void requestQc(row, QC_KIND_CODE.LAB)}>
                <FlaskConical />
                Kiểm Lab
              </Button>
            )}
            {canStockIn && !row.stocked_at && (
              <Button type="button" size="sm" disabled={busy} onClick={() => setStockIn(row)}>
                <PackageCheck />
                Nhập kho
              </Button>
            )}
          </div>
        )
      default: {
        const value = (row as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  return (
    <>
      <LinesTable
        columns={columns}
        rows={receipts}
        storageKey="production.outsource-receipts"
        rowKey={(row) => row.id}
        renderCell={renderCell}
        getSortValue={(key, row) => (key === 'qc_status' ? row.qc_status : key === 'expiry' ? row.expiry_date : sortFieldOf(row, key))}
        title={`Các lần NCC báo có hàng (${receipts.length})`}
        emptyMessage="NCC chưa báo có hàng lần nào."
      />
      {stockIn && (
        <StockInDialog
          receiptId={stockIn.id}
          receiptCode={stockIn.code}
          qty={stockIn.qty}
          unit={order.unit}
          onClose={() => setStockIn(null)}
        />
      )}
    </>
  )
}
