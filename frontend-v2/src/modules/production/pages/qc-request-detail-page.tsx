import { ClipboardCheck, PackageCheck, Pencil, Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { QC_KIND_CODE, QC_STATUS_CODE } from '@/shared/constants/statuses'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { CoordinationInfo } from '../components/coordination-info'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { QcInspectionDialog } from '../components/qc-inspection-dialog'
import { RecordSidePanel } from '../components/record-side-panel'
import { StockInDialog } from '../components/stock-in-dialog'
import { useQcRequest } from '../hooks/use-qc-requests'
import type { QcInspection, QcRequest } from '../types/qc-request'
import { qcConclusionTone, qcStatusTone } from '../utils/coordination-tone'
import { sortFieldOf } from '../utils/sort-field'

/**
 * Trang yêu cầu kiểm tra chất lượng (kế hoạch 261207 P15): thông tin yêu cầu, bảng phiếu kiểm (kết luận Đạt / Không đạt),
 * *Thêm phiếu kiểm* (KCS hoặc Lab tùy loại yêu cầu; một phiếu trừ khi bật kiểm nhiều lần), sửa phiếu còn nháp, *Nhập kho
 * thành phẩm* cho lần báo khi có quyền Kho (`qc_inspection.approve`) và lần báo chưa nhập. Cột phải: Trao đổi + Lịch sử.
 */
export function QcRequestDetailPage() {
  const { id } = useParams()
  const requestId = Number(id ?? 0)
  const { data: request, isLoading, isError } = useQcRequest(requestId)
  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (isError || !request) return <NotFoundPage />
  return <QcRequestView request={request} />
}

function QcRequestView({ request }: { request: QcRequest }) {
  const { can } = usePermission()
  const [editing, setEditing] = useState<QcInspection | null | undefined>(undefined)
  const [stockIn, setStockIn] = useState(false)
  const inspections = request.inspections ?? []
  const lab = request.kind === QC_KIND_CODE.LAB
  const canWrite = can('qc_inspection', 'write')
  //  Máy chủ: một phiếu cho mỗi yêu cầu, trừ khi bật kiểm nhiều lần (thêm được cả sau khi yêu cầu đã xong).
  const canAdd = canWrite && (inspections.length === 0 || request.multi_inspection)
  const canStockIn = can('qc_inspection', 'approve') && !request.receipt_stocked && !!request.receipt_id
  const hasKcsDone = !lab && inspections.some((i) => i.status === QC_STATUS_CODE.DONE)

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'code', header: 'Mã phiếu', width: 130, defaultPinned: true, hideable: false },
      { key: 'inspected_at', header: 'Ngày kiểm', width: 105 },
      { key: 'inspector_name', header: 'Người kiểm', width: 150 },
      { key: 'status', header: 'Trạng thái', width: 140 },
      { key: 'conclusion', header: 'Kết luận', width: 110 },
      ...(lab
        ? [
            { key: 'sample', header: 'Mẫu lỗi / kiểm', width: 120, align: 'right' as const },
            { key: 'criteria', header: 'Tiêu chí không đạt', width: 220, wrap: true, sortable: false },
          ]
        : [
            { key: 'qty_received', header: 'Thực nhận', width: 100, align: 'right' as const },
            { key: 'qty_passed', header: 'Đạt', width: 90, align: 'right' as const },
            { key: 'qty_failed', header: 'Không đạt', width: 100, align: 'right' as const },
            { key: 'checks', header: 'Phụ kiện · Ngoại dạng · Chứng từ', width: 220, wrap: true, sortable: false },
            { key: 'accept_stock', header: 'Đồng ý nhập kho', width: 120 },
            { key: 'lot', header: 'Lô / HSD', width: 160, compactHidden: true },
          ]),
      { key: 'defect_reason', header: 'Lý do lỗi', width: 200, wrap: true, compactHidden: true },
      ...(canWrite ? [{ key: 'actions', header: 'Thao tác', width: 100, hideable: false, sortable: false }] : []),
    ],
    [lab, canWrite],
  )

  const renderCell = (key: string, row: QcInspection) => {
    switch (key) {
      case 'inspected_at':
        return formatDate(row.inspected_at)
      case 'status':
        return <CoordinationStatusPill label={row.status_label} tone={qcStatusTone(row.status)} />
      case 'conclusion':
        return <CoordinationStatusPill label={row.conclusion_label} tone={qcConclusionTone(row.conclusion)} />
      case 'sample':
        return `${formatQuantity(row.sample_failed)} / ${formatQuantity(row.sample_qty)}`
      case 'criteria':
        return (row.criteria ?? [])
          .filter((c) => !c.passed)
          .map((c) => (c.note ? `${c.name} (${c.note})` : c.name))
          .join(', ')
      case 'qty_received':
      case 'qty_passed':
      case 'qty_failed':
        return formatQuantity(row[key])
      case 'checks':
        return [
          row.accessories_ok ? 'Phụ kiện đạt' : 'Phụ kiện lỗi',
          row.appearance_ok ? 'Ngoại dạng đạt' : 'Ngoại dạng lỗi',
          row.documents_match ? 'Chứng từ khớp' : 'Chứng từ lệch',
        ].join(' · ')
      case 'accept_stock':
        return row.status === QC_STATUS_CODE.DONE ? (row.accept_stock ? 'Có' : 'Không') : ''
      case 'lot':
        return [row.lot_no, formatDate(row.expiry_date)].filter(Boolean).join(' · ')
      case 'actions':
        return row.status !== QC_STATUS_CODE.DONE ? (
          <Button type="button" size="sm" variant="ghost" onClick={() => setEditing(row)} aria-label={`Sửa phiếu ${row.code}`}>
            <Pencil />
            Sửa
          </Button>
        ) : null
      default: {
        const value = (row as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.production.qcRequests}
        backLabel="Danh sách yêu cầu kiểm tra chất lượng"
        title={`${request.code} · ${request.kind_label}`}
        badges={<CoordinationStatusPill label={request.status_label} tone={qcStatusTone(request.status)} />}
        primaryActions={
          canAdd ? (
            <Button type="button" onClick={() => setEditing(null)}>
              <Plus />
              Thêm phiếu kiểm
            </Button>
          ) : undefined
        }
        secondaryActions={
          canStockIn ? (
            <Button type="button" variant="outline" onClick={() => setStockIn(true)}>
              <PackageCheck />
              Nhập kho thành phẩm
            </Button>
          ) : undefined
        }
      />

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <Card className="gap-4 p-5 pb-4">
            <div className="-mx-5 -mt-1 flex items-center gap-2 border-b px-5 pb-3 font-medium">
              <ClipboardCheck className="size-4 text-primary" />
              Yêu cầu kiểm tra
            </div>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              <CoordinationInfo label="Lệnh gia công">
                {request.outsource_order_id ? (
                  <Link
                    to={appRoutes.production.outsourceOrderDetail(request.outsource_order_id)}
                    className="text-primary hover:underline"
                  >
                    {request.outsource_order_code}
                  </Link>
                ) : (
                  ''
                )}
              </CoordinationInfo>
              <CoordinationInfo label="Lần NCC báo có hàng">
                {request.receipt_code}
                {request.receipt_stocked ? ' · đã nhập kho' : ''}
              </CoordinationInfo>
              <CoordinationInfo label="Thành phẩm">
                {request.product_code} — {request.product_name}
              </CoordinationInfo>
              <CoordinationInfo label={lab ? 'Số mẫu yêu cầu' : 'SL yêu cầu kiểm'}>
                {formatQuantity(request.qty_requested)}
              </CoordinationInfo>
              <CoordinationInfo label="Hạn">{formatDate(request.due_date)}</CoordinationInfo>
              <CoordinationInfo label="Người nhận">{request.assignee_name}</CoordinationInfo>
              <CoordinationInfo label="Ưu tiên">{request.priority_label}</CoordinationInfo>
              <CoordinationInfo label="Kiểm nhiều lần">{request.multi_inspection ? 'Có' : 'Không'}</CoordinationInfo>
              <CoordinationInfo label="Ngày lập">{formatDateTime(request.created_at)}</CoordinationInfo>
              {request.note && (
                <CoordinationInfo label="Ghi chú" className="sm:col-span-2 xl:col-span-3" multiline>
                  {request.note}
                </CoordinationInfo>
              )}
            </div>
            {canStockIn && !lab && !hasKcsDone && (
              <p className="text-xs text-muted-foreground">
                NCC bật cổng KCS trước nhập kho thì phải chốt phiếu KCS trước — máy chủ sẽ chặn nhập kho khi chưa có.
              </p>
            )}
          </Card>

          <LinesTable
            columns={columns}
            rows={inspections}
            storageKey={`production.qc-inspections.${lab ? 'lab' : 'kcs'}`}
            rowKey={(row) => row.id}
            renderCell={renderCell}
            getSortValue={(key, row) =>
              key === 'sample' ? row.sample_failed : key === 'lot' ? row.lot_no : sortFieldOf(row, key)
            }
            title={`Phiếu kiểm (${inspections.length})`}
            emptyMessage={canAdd ? 'Chưa có phiếu kiểm. Bấm Thêm phiếu kiểm để ghi kết quả.' : 'Chưa có phiếu kiểm.'}
          />
        </div>

        <div className="space-y-5">
          <RecordSidePanel entity="qc_inspection" entityId={request.id} />
        </div>
      </div>

      {editing !== undefined && (
        <QcInspectionDialog request={request} inspection={editing} onClose={() => setEditing(undefined)} />
      )}
      {stockIn && (
        <StockInDialog
          receiptId={request.receipt_id}
          receiptCode={request.receipt_code}
          onClose={() => setStockIn(false)}
        />
      )}
    </PageContainer>
  )
}
