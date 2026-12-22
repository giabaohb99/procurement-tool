import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { PayableCard } from '@/modules/finance/components/payable-card'
import { PayableAgingBadge, PayableStatusBadge } from '@/modules/finance/components/payable-badges'
import { usePayableSummary, usePayables } from '@/modules/finance/hooks/use-payables'
import { PAYABLE_SOURCE_LABELS, type Payable } from '@/modules/finance/types/payable'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Card } from '@/shared/ui/card'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { useContracts } from '../hooks/use-contracts'
import { useSupplierKpi } from '../hooks/use-supplier-kpi'
import type { Supplier } from '../types/supplier'
import { SupplierPayablesSummary } from './supplier-payables-summary'

/** Cả kỳ. Sổ nợ của một NCC mà bó theo năm thì người đi đòi nợ đọc ra số sai. */
const ALL_YEARS = 'all'

/**
 * Tab "Công nợ & Đánh giá" của trang chi tiết NCC: một khung tóm tắt (`SupplierPayablesSummary`) rồi tới sổ nợ từng khoản.
 *
 * Bốn số công nợ tính trên CẢ sổ nợ của nhà cung cấp, không theo trang đang xem; đánh giá giao hàng tính trên toàn bộ lịch sử.
 */
export function SupplierPayablesPanel({ supplier }: { supplier: Supplier }) {
  const { can } = usePermission()
  const canReadPayable = can('payable', 'read')
  const canReadReport = can('report', 'read')

  const kpi = useSupplierKpi(supplier.name, { enabled: canReadReport })
  const debt = usePayableSummary(
    { supplier_code: supplier.code, year: ALL_YEARS },
    { enabled: canReadPayable && Boolean(supplier.code) },
  )
  // Chỉ cần con số tổng, không cần dòng nào -> xin đúng 1 dòng cho nhẹ.
  const { data: contracts } = useContracts(
    { party_code: supplier.code, page_size: 1 },
    { enabled: can('contract', 'read') && Boolean(supplier.code) },
  )

  return (
    <div className="space-y-4 max-md:space-y-3">
      <SupplierPayablesSummary
        debt={canReadPayable ? debt : undefined}
        kpi={canReadReport ? kpi : undefined}
        contractCount={contracts?.total}
      />

      {/*
        Tách hẳn thành component con để KHÔNG gọi `/api/payables` khi thiếu quyền:
        hook không có nhánh tắt, gọi là người dùng ăn ngay một toast 403 lúc mở tab.
      */}
      {canReadPayable ? (
        <SupplierPayablesTable supplierCode={supplier.code} />
      ) : (
        <Card className="p-10 text-center text-sm text-muted-foreground">
          Tài khoản của bạn chưa được cấp quyền đọc Công nợ phải trả.
        </Card>
      )}
    </div>
  )
}

function SupplierPayablesTable({ supplierCode }: { supplierCode: string }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canOpenOrder = can('purchase_order', 'read')

  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { data, isLoading, isError, refetch } = usePayables({
    supplier_code: supplierCode,
    year: ALL_YEARS,
    page,
    page_size: pageSize,
  })

  const columns = useMemo<DataTableColumn<Payable>[]>(
    () => [
      {
        key: 'po_code',
        header: 'Mã ĐMH',
        width: 150,
        hideable: false,
        defaultPinned: true,
        cell: (p) => <span className="font-semibold text-primary">{p.po_code || '—'}</span>,
      },
      {
        key: 'source_type',
        header: 'Loại nợ',
        width: 120,
        cell: (p) => PAYABLE_SOURCE_LABELS[p.source_type] ?? p.source_type,
      },
      {
        key: 'invoice_no',
        header: 'Số hóa đơn',
        width: 150,
        // Chưa có số HĐ = chưa lên được yêu cầu thanh toán. Phải nhìn ra ngay chứ
        // không để trống như một ô rỗng bình thường.
        cell: (p) => p.invoice_no || <span className="text-xs text-destructive">chưa có HĐ</span>,
      },
      {
        key: 'incur_date',
        header: 'Ngày phát sinh',
        width: 130,
        cell: (p) => formatDate(p.incur_date) || '—',
      },
      {
        key: 'due_date',
        header: 'Hạn trả',
        width: 120,
        cell: (p) => formatDate(p.due_date) || '—',
      },
      {
        key: 'aging',
        header: 'Tuổi nợ',
        width: 140,
        cell: (p) => <PayableAgingBadge aging={p.aging} />,
      },
      {
        key: 'total',
        header: 'Tổng nợ',
        width: 150,
        align: 'right',
        cell: (p) => <span className="tabular-nums">{formatMoney(p.total)}</span>,
      },
      {
        key: 'paid_amount',
        header: 'Đã trả',
        width: 150,
        align: 'right',
        cell: (p) => <span className="tabular-nums">{formatMoney(p.paid_amount)}</span>,
      },
      {
        key: 'remaining',
        header: 'Còn lại',
        width: 150,
        align: 'right',
        cell: (p) => <span className="font-semibold tabular-nums">{formatMoney(p.remaining)}</span>,
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 170,
        cell: (p) => <PayableStatusBadge status={p.status} />,
      },
    ],
    [],
  )

  //  Chưa có khoản nào: khung tóm tắt phía trên đã nói, không vẽ thêm một bảng rỗng lặp lại câu đó.
  if (!isLoading && !isError && data?.total === 0) return null

  return (
    //  Khổ điện thoại bỏ khung ngoài: danh sách thẻ đã có viền riêng, giữ cả hai là khung lồng khung.
    <Card className="p-4 max-md:rounded-none max-md:border-0 max-md:bg-transparent max-md:p-0 max-md:shadow-none">
      <DataTable
        columns={columns}
        rows={data?.items}
        getRowId={(p) => p.id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        storageKey="production.supplier.payables"
        mobileCard={(p) => <PayableCard row={p} hideSupplier />}
        emptyMessage="Nhà cung cấp này chưa phát sinh khoản công nợ nào."
        onRowClick={
          canOpenOrder
            ? (p) => {
                if (p.po_id > 0) navigate(appRoutes.procurement.purchaseOrderDetail(p.po_id))
              }
            : undefined
        }
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'khoản',
        }}
      />
    </Card>
  )
}
