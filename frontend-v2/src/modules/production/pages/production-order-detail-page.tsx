import { Ban, ClipboardCheck, Factory, X } from 'lucide-react'
import { useState } from 'react'
import { useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import {
  PRODUCTION_CONFIRM_STATUS_CODE as PC,
  PRODUCTION_DISPATCH_STATUS_CODE as PD,
  PRODUCTION_STATUS_CODE as PS,
} from '@/shared/constants/statuses'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { BlockSectionHeader } from '@/shared/ui/block-section-header'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { Label } from '@/shared/ui/label'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { Switch } from '@/shared/ui/switch'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/shared/ui/tooltip'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { productionOrderApi } from '../api/production-order-api'
import { ConfirmProductionDialog } from '../components/confirm-production-dialog'
import { CoordinationInfo } from '../components/coordination-info'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { CoordinationSteps } from '../components/coordination-steps'
import { DispatchApprovalBlock } from '../components/dispatch-approval-block'
import { ProcessingFlagBadge } from '../components/processing-flag-badge'
import { ProductionOrderChecksTab } from '../components/production-order-checks-tab'
import { ProductionOrderDispatchTab } from '../components/production-order-dispatch-tab'
import { ProductionOrderLinesTab } from '../components/production-order-lines-tab'
import { ProductionOrderMaterialsTab } from '../components/production-order-materials-tab'
import { ProductionOrderOutsourceTab } from '../components/production-order-outsource-tab'
import { RecordSidePanel } from '../components/record-side-panel'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import { useOutsourceOrders } from '../hooks/use-outsource-orders'
import { useMaterialPlan, useProductionOrder } from '../hooks/use-production-orders'
import type { ProductionOrder } from '../types/production-order'
import { confirmStatusTone, dispatchStatusTone, productionStatusTone } from '../utils/coordination-tone'
import { getConfirmBlockReason } from '../utils/dispatch-actions'
import { deriveProductionProgress } from '../utils/production-progress'

type ReasonAction = 'reject' | 'cancel'
const TABS = ['lines', 'dispatch', 'checks', 'materials', 'outsource'] as const

/**
 * Trang đơn sản xuất (kế hoạch 261207 P10–P11, *Đơn đặt hàng* của MISA đặt vào cách DEGO làm: không xưởng, giao NCC gia
 * công). Đầu trang: Xác nhận sản xuất (chỉ bật khi đã phân bổ điều phối và đủ 7 nhóm Duyệt), Từ chối, Hủy. Dải tiến trình suy
 * từ dữ liệu. Khối *Thông tin phê duyệt* mang thanh duyệt điều phối (TBP sản xuất duyệt một vòng, 11/12/2026). Năm tab: Hàng hóa ·
 * Sổ điều phối · Kiểm duyệt các bên · Vật tư & Thu mua NVL · Lệnh gia công. Cột phải: Trao đổi + Lịch sử (sổ `/ui` UX-02).
 */
export function ProductionOrderDetailPage() {
  const { id } = useParams()
  const orderId = Number(id ?? 0)
  const { data: order, isLoading, isError } = useProductionOrder(orderId)
  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (isError || !order) return <NotFoundPage />
  return <ProductionOrderView order={order} />
}

function ProductionOrderView({ order }: { order: ProductionOrder }) {
  const { can } = usePermission()
  const { run, busy } = useCoordinationAction()
  const [tab, setTab] = useUrlParamState('tab', 'lines')
  const [confirming, setConfirming] = useState(false)
  const [reasonAction, setReasonAction] = useState<ReasonAction | null>(null)

  const unconfirmed = order.confirm_status === PC.UNCONFIRMED
  const confirmed = order.confirm_status === PC.CONFIRMED
  const closed = order.confirm_status === PC.REJECTED || order.confirm_status === PC.CANCELLED
  const open = !closed && order.production_status !== PS.DONE
  const assigned = order.dispatch_status === PD.ASSIGNED
  const canWrite = can('production_order', 'write') && open
  const canApprove = can('production_order', 'approve')
  const canReadOutsource = can('outsource_order', 'read')
  //  Trước khi phân bổ, từ chối đi qua nút *Hủy bỏ* của thanh duyệt điều phối (lý do theo bước); nút này chỉ cho sau đó.
  const showReject = assigned && (unconfirmed || confirmed) && canApprove
  const confirmBlockReason = getConfirmBlockReason(order)
  const showCancel = !closed && can('production_order', 'cancel')

  //  Tab Vật tư nạp kế hoạch NVL; dải tiến trình dùng chung kết quả đó nếu đã có (cùng khóa query, không gọi hai lần).
  const { data: plan } = useMaterialPlan(order.id, confirmed && tab === 'materials')
  const outsource = useOutsourceOrders({ production_order_id: order.id, page: 1, page_size: 100 }, canReadOutsource)
  const steps = deriveProductionProgress({
    order,
    materialsEnough: plan?.enough,
    outsourceOrders: outsource.data?.items,
  })
  const liveOutsource = (outsource.data?.items ?? []).length

  const confirmButton = unconfirmed && canApprove && (
    <Tooltip>
      <TooltipTrigger asChild>
        {/*  Bọc span: nút `disabled` không nhận rê chuột nên chú thích lý do không hiện nếu gắn thẳng vào nút. */}
        <span tabIndex={confirmBlockReason ? 0 : -1}>
          <Button type="button" disabled={Boolean(confirmBlockReason) || busy} onClick={() => setConfirming(true)}>
            <ClipboardCheck />
            Xác nhận sản xuất
          </Button>
        </span>
      </TooltipTrigger>
      {confirmBlockReason && <TooltipContent>{confirmBlockReason}</TooltipContent>}
    </Tooltip>
  )

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.production.productionOrders}
        backLabel="Danh sách đơn sản xuất"
        title={`${order.code} · ${order.customer_name || order.sales_order_code}`}
        badges={
          <>
            <CoordinationStatusPill label={order.dispatch_status_label} tone={dispatchStatusTone(order.dispatch_status)} />
            <CoordinationStatusPill label={order.confirm_status_label} tone={confirmStatusTone(order.confirm_status)} />
            <CoordinationStatusPill
              label={order.production_status_label}
              tone={productionStatusTone(order.production_status)}
            />
            <ProcessingFlagBadge flag={order.processing_flag} />
          </>
        }
        primaryActions={confirmButton || undefined}
        secondaryActions={
          //  Không có nút nào thì để `undefined` — khổ hẹp khỏi mọc nút `⋯` mở ra một hộp rỗng.
          showReject || showCancel ? (
            <>
              {showReject && (
                <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('reject')}>
                  <X />
                  Từ chối
                </Button>
              )}
              {showCancel && (
                <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('cancel')}>
                  <Ban />
                  Hủy đơn
                </Button>
              )}
            </>
          ) : undefined
        }
      />

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <CoordinationSteps steps={steps} ariaLabel="Tiến trình đơn sản xuất" />

          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={Factory} title="Thông tin đơn" />
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              <CoordinationInfo label="Đơn CRM">{order.sales_order_code}</CoordinationInfo>
              <CoordinationInfo label="Khách hàng">{order.customer_name}</CoordinationInfo>
              <CoordinationInfo label="Công ty sở hữu">{order.company_name}</CoordinationInfo>
              <CoordinationInfo label="Hạn sẵn kho NCC">{formatDate(order.production_due)}</CoordinationInfo>
              <CoordinationInfo label="Ngày nhận đơn">{formatDateTime(order.received_at)}</CoordinationInfo>
              <CoordinationInfo label="NCC Kinh doanh đề xuất">{order.suggested_supplier_name}</CoordinationInfo>
              <CoordinationInfo label="NCC gia công">{order.supplier_name}</CoordinationInfo>
              <CoordinationInfo label="Người xác nhận">
                {order.confirmed_by_name ? `${order.confirmed_by_name} · ${formatDateTime(order.confirmed_at)}` : ''}
              </CoordinationInfo>
              {order.can_see_price && (
                <CoordinationInfo label="Giá trị đơn">{order.sales_amount != null ? formatMoney(order.sales_amount) : ''}</CoordinationInfo>
              )}
              {order.note && (
                <CoordinationInfo label="Ghi chú của Kinh doanh" className="sm:col-span-2 xl:col-span-3" multiline>
                  {order.note}
                </CoordinationInfo>
              )}
              {order.reject_reason && (
                <CoordinationInfo label="Lý do từ chối" className="sm:col-span-2 xl:col-span-3" multiline>
                  {order.reject_reason}
                </CoordinationInfo>
              )}
              {order.cancel_reason && (
                <CoordinationInfo label="Lý do hủy" className="sm:col-span-2 xl:col-span-3" multiline>
                  {order.cancel_reason}
                </CoordinationInfo>
              )}
            </div>
            {confirmed && (
              <div className="flex items-center gap-3 border-t pt-3">
                <Switch
                  id="po-all-created"
                  checked={order.all_orders_created}
                  disabled={busy || !can('production_order', 'write')}
                  onCheckedChange={(value) =>
                    void run(
                      () => productionOrderApi.setAllOrdersCreated(order.id, value),
                      value ? 'Đã đánh dấu đã lập đủ lệnh' : 'Đã bỏ đánh dấu đã lập đủ lệnh',
                    )
                  }
                />
                <Label htmlFor="po-all-created" className="font-normal">
                  Đã lập đủ lệnh gia công
                  <span className="block text-xs text-muted-foreground">
                    Đơn chỉ thành Đã hoàn thành khi bật cờ này và mọi lệnh đã xong.
                  </span>
                </Label>
              </div>
            )}
          </Card>

          <DispatchApprovalBlock order={order} />

          <Tabs value={(TABS as readonly string[]).includes(tab) ? tab : 'lines'} onValueChange={setTab}>
            <TabsList className="h-auto flex-wrap">
              <TabsTrigger value="lines">Hàng hóa</TabsTrigger>
              <TabsTrigger value="dispatch">Sổ điều phối</TabsTrigger>
              <TabsTrigger value="checks">
                Kiểm duyệt các bên ({order.checks_passed}/{order.checks_total || 7})
              </TabsTrigger>
              <TabsTrigger value="materials">Vật tư & Thu mua NVL</TabsTrigger>
              <TabsTrigger value="outsource">Lệnh gia công{canReadOutsource ? ` (${liveOutsource})` : ''}</TabsTrigger>
            </TabsList>
            <TabsContent value="lines" className="mt-3">
              <ProductionOrderLinesTab
                order={order}
                canEditLines={canWrite}
                canPlanOutsource={confirmed && open && can('outsource_order', 'create')}
              />
            </TabsContent>
            <TabsContent value="dispatch" className="mt-3">
              <ProductionOrderDispatchTab order={order} editable={canWrite && assigned} />
            </TabsContent>
            <TabsContent value="checks" className="mt-3">
              <ProductionOrderChecksTab order={order} open={open} assigned={assigned} confirmed={confirmed} />
            </TabsContent>
            <TabsContent value="materials" className="mt-3">
              <ProductionOrderMaterialsTab order={order} canRequest={canWrite} />
            </TabsContent>
            <TabsContent value="outsource" className="mt-3">
              <ProductionOrderOutsourceTab
                rows={outsource.data?.items}
                isLoading={outsource.isLoading}
                isError={outsource.isError}
                forbidden={!canReadOutsource}
              />
            </TabsContent>
          </Tabs>
        </div>

        <div className="space-y-5">
          <RecordSidePanel entity="production_order" entityId={order.id} />
        </div>
      </div>

      {confirming && <ConfirmProductionDialog order={order} onClose={() => setConfirming(false)} />}
      {reasonAction && (
        <ReasonConfirmDialog
          open
          onOpenChange={(value) => !value && setReasonAction(null)}
          title={reasonAction === 'reject' ? 'Từ chối sản xuất' : 'Hủy đơn sản xuất'}
          description={
            reasonAction === 'reject'
              ? 'Lý do hiện trên đơn CRM cho Kinh doanh đọc. Đơn đã có lệnh gia công thì không từ chối được.'
              : 'Hủy đơn nhả hàng đang tạm giữ. Còn lệnh gia công chưa hủy thì phải hủy từng lệnh trước.'
          }
          confirmText={reasonAction === 'reject' ? 'Từ chối' : 'Hủy đơn'}
          destructive
          maxLength={500}
          pending={busy}
          onConfirm={(reason) => {
            const call =
              reasonAction === 'reject'
                ? () => productionOrderApi.reject(order.id, reason)
                : () => productionOrderApi.cancel(order.id, reason)
            void run(call, reasonAction === 'reject' ? 'Đã từ chối sản xuất' : 'Đã hủy đơn sản xuất').then((saved) => {
              if (saved) setReasonAction(null)
            })
          }}
        />
      )}
    </PageContainer>
  )
}
