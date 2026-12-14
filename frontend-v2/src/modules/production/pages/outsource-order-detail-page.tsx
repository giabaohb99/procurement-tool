import {
  Ban,
  CalendarClock,
  CheckCheck,
  Factory,
  PackagePlus,
  Pause,
  Pencil,
  Play,
  Printer,
  Send,
  Truck,
} from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { Link, useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { OUTSOURCE_ORDER_KIND_CODE, OUTSOURCE_ORDER_STATUS_CODE as S } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { SectionHeading } from '@/shared/ui/section-heading'
import { Skeleton } from '@/shared/ui/skeleton'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { outsourceOrderApi } from '../api/outsource-order-api'
import { CoordinationInfo } from '../components/coordination-info'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { CoordinationSteps } from '../components/coordination-steps'
import { OutsourceCancelDialog } from '../components/outsource-cancel-dialog'
import { OutsourceMaterialsTable } from '../components/outsource-materials-table'
import { OutsourceOrderForm } from '../components/outsource-order-form'
import { OutsourceProgressDialog } from '../components/outsource-progress-dialog'
import { OutsourceReceiptDialog } from '../components/outsource-receipt-dialog'
import { OutsourceReceiptsSection } from '../components/outsource-receipts-section'
import { OutsourceTransferDialog } from '../components/outsource-transfer-dialog'
import { RecordSidePanel } from '../components/record-side-panel'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useOutsourceOrder } from '../hooks/use-outsource-orders'
import type { OutsourceOrder } from '../types/outsource-order'
import { outsourceStatusTone, toleranceTone } from '../utils/coordination-tone'
import { latenessText } from '../utils/lateness'
import { deriveOutsourceSteps } from '../utils/outsource-steps'

type DialogKind = 'transfer' | 'progress' | 'receipt' | 'cancel' | 'pause' | 'resume'

/** Trạng thái còn chạy: lập phiếu chuyển vật tư được (máy chủ `LIVE`). */
const LIVE: number[] = [S.NOT_SENT, S.NO_SCHEDULE, S.IN_PRODUCTION, S.READY, S.PAUSED]
/** Đã gửi NCC, đang chạy: ghi NCC báo có hàng được. */
const RECEIVING: number[] = [S.NO_SCHEDULE, S.IN_PRODUCTION, S.READY]

/**
 * Trang lệnh gia công (kế hoạch 261207 P13, P14 — *Lệnh sản xuất* của MISA giao NCC gia công). Dải bước theo trạng thái,
 * nút theo từng trạng thái (Sửa · Lập phiếu chuyển vật tư · Gửi NCC · Cập nhật tiến độ · NCC báo có hàng · Tạm ngưng / Chạy lại
 * · Hoàn thành · Hủy · In đơn đặt hàng NCC), các khối Vật tư · Phiếu chuyển vật tư · Các lần NCC báo có hàng. Cột phải:
 * Trao đổi + Lịch sử (sổ `/ui` UX-02).
 */
export function OutsourceOrderDetailPage() {
  const { id } = useParams()
  const orderId = Number(id ?? 0)
  const { data: order, isLoading, isError } = useOutsourceOrder(orderId)
  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (isError || !order) return <NotFoundPage />
  return <OutsourceOrderView order={order} />
}

function OutsourceOrderView({ order }: { order: OutsourceOrder }) {
  const { can } = usePermission()
  const { run, busy } = useCoordinationAction()
  const [dialog, setDialog] = useState<DialogKind | null>(null)
  const [editing, setEditing] = useState(false)
  const canWrite = can('outsource_order', 'write')
  const status = order.status
  const live = LIVE.includes(status)

  const primary: ReactNode[] = []
  const secondary: ReactNode[] = []
  if (canWrite && status === S.NOT_SENT) {
    primary.push(
      <Button key="send" type="button" disabled={busy} onClick={() => void run(() => outsourceOrderApi.send(order.id), 'Đã gửi lệnh cho NCC')}>
        <Send />
        Gửi NCC
      </Button>,
    )
    secondary.push(
      <Button key="edit" type="button" variant="outline" disabled={busy || editing} onClick={() => setEditing(true)}>
        <Pencil />
        Sửa
      </Button>,
    )
  }
  if (canWrite && RECEIVING.includes(status)) {
    primary.push(
      <Button key="receipt" type="button" disabled={busy} onClick={() => setDialog('receipt')}>
        <PackagePlus />
        NCC báo có hàng
      </Button>,
    )
  }
  if (canWrite && live) {
    secondary.push(
      <Button key="transfer" type="button" variant="outline" disabled={busy} onClick={() => setDialog('transfer')}>
        <Truck />
        Lập phiếu chuyển vật tư
      </Button>,
    )
  }
  if (canWrite && (RECEIVING.includes(status) || status === S.PAUSED)) {
    secondary.push(
      <Button key="progress" type="button" variant="outline" disabled={busy} onClick={() => setDialog('progress')}>
        <CalendarClock />
        Cập nhật tiến độ
      </Button>,
    )
  }
  if (canWrite && RECEIVING.includes(status)) {
    secondary.push(
      <Button key="pause" type="button" variant="outline" disabled={busy} onClick={() => setDialog('pause')}>
        <Pause />
        Tạm ngưng
      </Button>,
    )
  }
  if (canWrite && status === S.PAUSED) {
    primary.push(
      <Button key="resume" type="button" disabled={busy} onClick={() => setDialog('resume')}>
        <Play />
        Chạy lại
      </Button>,
    )
  }
  if (canWrite && (status === S.READY || status === S.IN_PRODUCTION) && order.qty_produced > 0) {
    secondary.push(
      <Button
        key="complete"
        type="button"
        variant="outline"
        disabled={busy}
        onClick={() => void run(() => outsourceOrderApi.complete(order.id), `Đã hoàn thành lệnh ${order.code}`)}
      >
        <CheckCheck />
        Hoàn thành
      </Button>,
    )
  }
  if (can('outsource_order', 'print') && status !== S.CANCELLED) {
    secondary.push(
      <Button key="print" type="button" variant="outline" asChild>
        <a href={appRoutes.production.outsourceOrderPrint(order.id)} target="_blank" rel="noreferrer">
          <Printer />
          In đơn đặt hàng NCC
        </a>
      </Button>,
    )
  }
  if (can('outsource_order', 'cancel') && live) {
    secondary.push(
      <Button key="cancel" type="button" variant="outline" disabled={busy} onClick={() => setDialog('cancel')}>
        <Ban />
        Hủy lệnh
      </Button>,
    )
  }

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.production.outsourceOrders}
        backLabel="Danh sách lệnh gia công"
        title={`${order.code} · ${order.product_code}`}
        badges={
          <>
            <CoordinationStatusPill label={order.status_label} tone={outsourceStatusTone(order.status)} />
            {order.kind === OUTSOURCE_ORDER_KIND_CODE.URGENT && (
              <span className={cn('rounded-full px-2 py-0.5 text-xs font-semibold', TONE_CLASS.danger)}>Gấp</span>
            )}
            {order.is_late && (
              <span className={cn('rounded-full px-2 py-0.5 text-xs font-semibold', TONE_CLASS.danger)}>
                Trễ {latenessText(order.lateness_days)}
              </span>
            )}
          </>
        }
        primaryActions={primary.length ? <>{primary}</> : undefined}
        secondaryActions={secondary.length ? <>{secondary}</> : undefined}
      />

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <CoordinationSteps
            ariaLabel="Trạng thái lệnh gia công"
            steps={deriveOutsourceSteps(order).map((s) => ({ ...s, key: s.value }))}
          />

          {editing ? (
            <OutsourceOrderForm
              source={{ mode: 'edit', current: order }}
              onSaved={() => setEditing(false)}
              onCancel={() => setEditing(false)}
            />
          ) : (
            <OutsourceOrderInfo order={order} />
          )}

          <OutsourceMaterialsTable order={order} />

          <Card className="gap-3 p-5">
            <SectionHeading>Phiếu chuyển vật tư ({order.transfer_docs?.length ?? 0})</SectionHeading>
            {order.transfer_docs?.length ? (
              <ul className="divide-y text-sm">
                {order.transfer_docs.map((d) => (
                  <li key={d.id} className="flex flex-wrap items-center gap-x-3 gap-y-1 py-2">
                    <Link to={appRoutes.inventory.stockDocDetail(d.id)} className="font-medium text-primary hover:underline">
                      {d.code}
                    </Link>
                    <span className="text-muted-foreground">
                      {d.from_warehouse_code} → {d.to_warehouse_code}
                    </span>
                    <span className="text-xs font-medium">{d.status_label}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-muted-foreground">Chưa lập phiếu chuyển vật tư nào cho lệnh này.</p>
            )}
          </Card>

          <OutsourceReceiptsSection order={order} />
        </div>

        <div className="space-y-5">
          <RecordSidePanel entity="outsource_order" entityId={order.id} />
        </div>
      </div>

      {dialog === 'transfer' && <OutsourceTransferDialog order={order} onClose={() => setDialog(null)} />}
      {dialog === 'progress' && <OutsourceProgressDialog order={order} onClose={() => setDialog(null)} />}
      {dialog === 'receipt' && <OutsourceReceiptDialog order={order} onClose={() => setDialog(null)} />}
      {dialog === 'cancel' && <OutsourceCancelDialog order={order} onClose={() => setDialog(null)} />}
      {(dialog === 'pause' || dialog === 'resume') && (
        <ReasonConfirmDialog
          open
          onOpenChange={(value) => !value && setDialog(null)}
          title={dialog === 'pause' ? 'Tạm ngưng lệnh gia công' : 'Chạy lại lệnh gia công'}
          description={
            dialog === 'pause'
              ? 'Lệnh đứng ở trạng thái Tạm ngưng tới khi bấm Chạy lại. Ghi chú vào phần diễn giải tiến độ.'
              : 'Lệnh quay về đúng bước đang dở: đã có hàng, đã có ngày hẹn, hoặc chưa có lịch SX.'
          }
          label="Ghi chú"
          optional
          maxLength={255}
          confirmText={dialog === 'pause' ? 'Tạm ngưng' : 'Chạy lại'}
          pending={busy}
          onConfirm={(note) => {
            const paused = dialog === 'pause'
            void run(() => outsourceOrderApi.pause(order.id, paused, note), paused ? 'Đã tạm ngưng lệnh' : 'Đã chạy lại lệnh').then(
              (saved) => {
                if (saved) setDialog(null)
              },
            )
          }}
        />
      )}
    </PageContainer>
  )
}

function OutsourceOrderInfo({ order }: { order: OutsourceOrder }) {
  return (
    <Card className="gap-4 p-5 pb-4">
      <div className="-mx-5 -mt-1 flex items-center gap-2 border-b px-5 pb-3 font-medium">
        <Factory className="size-4 text-primary" />
        Thông tin lệnh
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <CoordinationInfo label="Nguồn lệnh">
          {order.production_order_id ? (
            <Link
              to={appRoutes.production.productionOrderDetail(order.production_order_id)}
              className="text-primary hover:underline"
            >
              {order.production_order_code}
            </Link>
          ) : (
            order.source_label
          )}
        </CoordinationInfo>
        <CoordinationInfo label="Thành phẩm" className="xl:col-span-2">
          {order.product_code} — {order.product_name}
        </CoordinationInfo>
        <CoordinationInfo label="NCC gia công">{order.supplier_name}</CoordinationInfo>
        <CoordinationInfo label="Công ty sở hữu">{order.company_name}</CoordinationInfo>
        <CoordinationInfo label="Kho tại NCC">{order.supplier_warehouse_code}</CoordinationInfo>
        <CoordinationInfo label="SL lệnh (gồm mẫu)">
          {formatQuantity(order.qty)} {order.unit}
          {order.qty_sample ? ` · mẫu ${formatQuantity(order.qty_sample)}` : ''}
          {order.qty_carton != null ? ` · ${formatQuantity(order.qty_carton)} thùng` : ''}
        </CoordinationInfo>
        <CoordinationInfo label="Đã SX / Đã nhập kho">
          {formatQuantity(order.qty_produced)} / {formatQuantity(order.qty_stocked)}
          {order.qty_defect ? ` · lỗi ${formatQuantity(order.qty_defect)}` : ''}
        </CoordinationInfo>
        <CoordinationInfo label="Dung sai">
          {order.tolerance_label ? (
            <CoordinationStatusPill label={order.tolerance_label} tone={toleranceTone(order.tolerance_state)} />
          ) : (
            `${order.tolerance_pct ?? 5}%`
          )}
        </CoordinationInfo>
        <CoordinationInfo label="Hạn sẵn kho NCC">{formatDate(order.due_date)}</CoordinationInfo>
        <CoordinationInfo label="Ngày gửi NCC">{formatDateTime(order.sent_at)}</CoordinationInfo>
        <CoordinationInfo label="NCC xác nhận đủ NVL">{formatDate(order.supplier_confirmed_at)}</CoordinationInfo>
        <CoordinationInfo label="NCC hẹn có hàng">{formatDate(order.expected_date)}</CoordinationInfo>
        <CoordinationInfo label="NCC xong (lần báo cuối)">{formatDate(order.finished_date)}</CoordinationInfo>
        <CoordinationInfo label="Lệch so với hạn">{latenessText(order.lateness_days)}</CoordinationInfo>
        <CoordinationInfo label="Dòng công thức">{order.formula}</CoordinationInfo>
        <CoordinationInfo label="Màu BTP">{order.color}</CoordinationInfo>
        <CoordinationInfo label="Loại / Ưu tiên">
          {order.kind_label} · {order.priority_label}
        </CoordinationInfo>
        {order.progress_note && (
          <CoordinationInfo label="Diễn giải tiến độ" className="sm:col-span-2 xl:col-span-3" multiline>
            {order.progress_note}
          </CoordinationInfo>
        )}
        {order.note && (
          <CoordinationInfo label="Ghi chú nội bộ" className="sm:col-span-2 xl:col-span-3" multiline>
            {order.note}
          </CoordinationInfo>
        )}
        {order.cancel_reason && (
          <CoordinationInfo label="Lý do hủy" className="sm:col-span-2 xl:col-span-3" multiline>
            {order.cancel_reason}
          </CoordinationInfo>
        )}
      </div>
    </Card>
  )
}
