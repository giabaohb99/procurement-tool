import { useState } from 'react'
import { ArrowRightLeft, BadgeCheck, Check, ClipboardCheck, PackageCheck, PackageOpen, Undo2 } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_PLAN_STATUS_CODE as SP } from '@/shared/constants/statuses'
import { BlockSectionHeader } from '@/shared/ui/block-section-header'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { Label } from '@/shared/ui/label'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { finishedStockApi } from '../api/finished-stock-api'
import { StockPlanAllocationDialog } from '../components/stock-plan-allocation-dialog'
import { StockPlanLinesTable } from '../components/stock-plan-lines-table'
import { StockStatusPill } from '../components/stock-status-pill'
import { useFinishedStockAction, useStockPlan } from '../hooks/use-finished-stock'
import type { StockPlan } from '../types/finished-stock'
import { deriveStockPlanActions, stockPlanTone } from '../utils/finished-stock-rules'

/** Câu đứng đầu thanh thao tác theo bước đang chờ. */
function describeStep(plan: StockPlan): string {
  switch (plan.status) {
    case SP.PENDING:
      return plan.can_decide ? 'Chờ bạn duyệt. Hàng đang được giữ tạm cho đơn.' : 'Chờ Điều phối sản xuất duyệt.'
    case SP.APPROVED:
      return plan.needs_transfer ? 'Đã duyệt. Cần luân chuyển hàng về kho giao trước khi xuất.' : 'Đã duyệt. Hàng sẵn ở kho giao, chờ xuất.'
    case SP.RETURNED:
      return 'Đang chờ Kinh doanh chọn lại. Hàng không còn bị giữ.'
    default:
      return ''
  }
}

function Info({ label, children, wide, multiline }: { label: string; children: React.ReactNode; wide?: boolean; multiline?: boolean }) {
  return (
    <div className={wide ? 'sm:col-span-2' : undefined}>
      <Label className="mb-1.5 block text-xs text-muted-foreground">{label}</Label>
      <ReadOnlyValue multiline={multiline}>{children}</ReadOnlyValue>
    </div>
  )
}

const joinWho = (name: string, at: string | null) => [name, name ? formatDateTime(at) : ''].filter(Boolean).join(' · ')

/**
 * Trang một phương án dùng tồn kho (14/12/2026): Điều phối sản xuất duyệt (đổi lô, kho giao) hoặc trả lại Kinh doanh — trả lại
 * được cả sau khi đã duyệt, miễn chưa xuất kho. Duyệt xong thì luân chuyển về kho giao nếu khác kho, rồi xuất kho.
 */
export function StockPlanPage() {
  const { id } = useParams()
  const { data: plan, isLoading, isError } = useStockPlan(Number(id ?? 0))
  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (isError || !plan) return <NotFoundPage />
  return <StockPlanView plan={plan} />
}

function StockPlanView({ plan }: { plan: StockPlan }) {
  const { can } = usePermission()
  const { run, busy } = useFinishedStockAction()
  const [approving, setApproving] = useState(false)
  const [returning, setReturning] = useState(false)
  const actions = deriveStockPlanActions(plan, can('stock_plan', 'write'))
  const step = describeStep(plan)
  const lines = plan.lines ?? []

  const issue = async () => {
    const ok = await confirm({
      title: 'Xuất kho giao khách?',
      message: `Trừ ${formatQuantity(plan.total_qty)} khỏi tồn kho cho đơn ${plan.sales_order_code}. Xuất rồi thì không trả lại phương án được nữa.`,
      confirmLabel: 'Xuất kho',
    })
    if (ok) void run(() => finishedStockApi.issuePlan(plan.id), 'Đã xuất kho')
  }

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.inventory.stockPlans}
        backLabel="Phương án dùng tồn kho"
        title={`${plan.code} · đơn ${plan.sales_order_code}`}
        badges={<StockStatusPill label={plan.status_label} tone={stockPlanTone(plan.status)} />}
      />
      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={ClipboardCheck} title="Yêu cầu dùng tồn kho" />
            <div className="grid gap-4 sm:grid-cols-2">
              <Info label="Đơn hàng">
                {can('sales_order', 'read') ? (
                  <Link className="text-primary underline-offset-2 hover:underline" to={appRoutes.customer.orderDetail(plan.sales_order_id)}>
                    {plan.sales_order_code}
                  </Link>
                ) : (
                  plan.sales_order_code
                )}
              </Info>
              <Info label="Công ty đặt hàng">{plan.company_name}</Info>
              <Info label="Khách hàng">{plan.customer_name}</Info>
              <Info label="Người gửi">{joinWho(plan.requested_by_name, plan.requested_at)}</Info>
              {plan.request_note && (
                <Info label="Ghi chú của Kinh doanh" wide multiline>
                  {plan.request_note}
                </Info>
              )}
            </div>
          </Card>

          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={BadgeCheck} title="Thông tin phê duyệt" />
            <div className="grid gap-4 sm:grid-cols-2">
              <Info label="Điều phối sản xuất">{joinWho(plan.decided_by_name, plan.decided_at)}</Info>
              <Info label="Xuất kho">{joinWho(plan.issued_by_name, plan.issued_at)}</Info>
              {plan.decision_note && (
                <Info label="Ghi chú duyệt" wide multiline>
                  {plan.decision_note}
                </Info>
              )}
              {plan.return_reason && (
                <Info label="Lý do trả lại" wide multiline>
                  {plan.return_reason}
                </Info>
              )}
            </div>
            {!!plan.problems?.length && (
              <div className="rounded-md border border-destructive/40 bg-destructive/5 px-3 py-2 text-sm">
                <p className="font-medium text-destructive">Không còn đủ điều kiện</p>
                <ul className="list-disc space-y-0.5 pl-5">
                  {plan.problems.map((p) => (
                    <li key={p}>{p}</li>
                  ))}
                </ul>
              </div>
            )}
            {step && (
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-warning/30 bg-warning/5 px-3 py-2">
                <p className="min-w-0 text-sm">{step}</p>
                <div className="flex flex-wrap items-center gap-2">
                  {actions.decide && (
                    <Button type="button" size="sm" disabled={busy} onClick={() => setApproving(true)}>
                      <Check />
                      Duyệt
                    </Button>
                  )}
                  {actions.transfer && (
                    <Button
                      type="button"
                      size="sm"
                      disabled={busy}
                      onClick={() => void run(() => finishedStockApi.transferPlan(plan.id), 'Đã luân chuyển về kho giao')}
                    >
                      <ArrowRightLeft />
                      Luân chuyển kho
                    </Button>
                  )}
                  {actions.issue && (
                    <Button type="button" size="sm" disabled={busy} onClick={() => void issue()}>
                      <PackageCheck />
                      Xuất kho
                    </Button>
                  )}
                  {actions.returnBack && (
                    <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => setReturning(true)}>
                      <Undo2 />
                      Trả lại Kinh doanh
                    </Button>
                  )}
                </div>
              </div>
            )}
          </Card>

          <Card className="gap-4 p-5 pb-4">
            <BlockSectionHeader icon={PackageOpen} title="Hàng lấy từ tồn kho" extra={`Tổng ${formatQuantity(plan.total_qty)}`} />
            <StockPlanLinesTable lines={lines} storageKey="inventory.stock-plan.lines" />
          </Card>
        </div>
        <div className="min-w-0 space-y-5">
          <DocumentComments entity="stock_plan" entityId={plan.id} />
          <AuditTimeline entity="stock_plan" entityId={plan.id} />
        </div>
      </div>

      {approving && (
        <StockPlanAllocationDialog
          plan={plan}
          busy={busy}
          onClose={() => setApproving(false)}
          onApprove={(body) =>
            void run(() => finishedStockApi.approvePlan(plan.id, body), 'Đã duyệt, hàng được giữ cho đơn').then((saved) => {
              if (saved) setApproving(false)
            })
          }
        />
      )}
      {returning && (
        <ReasonConfirmDialog
          open
          onOpenChange={(open) => !open && setReturning(false)}
          title="Trả lại Kinh doanh"
          description="Hàng đang giữ được nhả ra ngay. Kinh doanh nhận thông báo để chọn lại: dùng tồn khác hoặc sản xuất bù."
          label="Lý do trả lại"
          placeholder="Ví dụ: lô bị ẩm, hàng cần giữ cho đơn khác…"
          confirmText="Trả lại"
          maxLength={500}
          pending={busy}
          onConfirm={(reason) =>
            void run(() => finishedStockApi.returnPlan(plan.id, reason), 'Đã trả lại Kinh doanh').then((saved) => {
              if (saved) setReturning(false)
            })
          }
        />
      )}
    </PageContainer>
  )
}
