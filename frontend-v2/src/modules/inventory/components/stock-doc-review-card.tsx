import { Loader2, RotateCcw, TriangleAlert, Undo2 } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { useAuthStore } from '@/core/auth/auth-store'
import { ApprovalTrailCard } from '@/modules/approval/components/approval-trail-card'
import { useApprovalTrail } from '@/modules/approval/hooks/use-approvals'
import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_DOC_STATUS_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { formatDateTime } from '@/shared/utils/format-date'
import type { StockDoc } from '../types/stock-doc'
import { binLabel, siteSubLabel } from '../utils/warehouse-label'
import { displayDocNo } from '../utils/stock-doc-form'
import { canWithdrawStockReview } from '../utils/stock-review-withdraw'
import { StockDocWithdrawDialog } from './stock-doc-withdraw-dialog'
import { isSendDoc } from './transit-steps'

interface StockDocReviewCardProps {
  doc: StockDoc
  restarting: boolean
  onRestart: () => void
}

interface WarehouseStep {
  key: string
  who: string
  what: string
  when: string
}

/** *Các bước kho* đọc từ chính phiếu (không phải bước của luồng duyệt): lập, xác nhận (xuất), các lần nhận của chuyến. */
export function buildWarehouseSteps(doc: StockDoc): WarehouseStep[] {
  const steps: WarehouseStep[] = [
    { key: 'created', who: doc.created_by_name ?? '', what: `Lập phiếu ${displayDocNo(doc)}`, when: doc.created_at ?? '' },
  ]
  if (doc.posted_at) {
    const send = isSendDoc(doc)
    steps.push({
      key: 'posted',
      who: doc.posted_by_name ?? '',
      what: send ? `Xác nhận xuất khỏi ${siteSubLabel(doc.warehouse_site_name, doc.warehouse_name, doc.warehouse_kind)}` : 'Xác nhận phiếu',
      when: doc.posted_at,
    })
  }
  if (isSendDoc(doc)) {
    for (const item of doc.transit?.followups ?? []) {
      if (item.status !== STOCK_DOC_STATUS_CODE.POSTED) continue
      steps.push({
        key: `followup-${item.id}`,
        who: item.posted_by_name ?? '',
        what: `Nhận hàng tại ${doc.transit?.dest_site_name || 'kho đến'}: ${item.doc_no}${item.to_warehouse_name ? ` vào ${binLabel(item.to_warehouse_name, item.to_warehouse_kind)}` : ''}`,
        when: item.posted_at || item.doc_date,
      })
    }
  }
  return steps
}

/**
 * Thẻ *Lịch sử duyệt* dưới phần dòng hàng của màn phiếu kho (phase-02 mục 12.5; bản phác màn 8): các bước kho, rồi các bước
 * duyệt bằng thẻ dùng chung của phân hệ Duyệt (không nút duyệt, không nút In vì phiếu kho có bản in riêng).
 */
export function StockDocReviewCard({ doc, restarting, onRestart }: StockDocReviewCardProps) {
  const review = doc.review
  const steps = buildWarehouseSteps(doc)
  //  Agent 2 (4e870c566): start-review gác bằng `stock_doc.read`, ai được gửi lại do `may_restart` quyết, cũng là luật tính
  //  `can_restart` (người nộp lần cuối, người có approve phủ phiếu mang phiên, người nhận được chuyến). Nút chỉ theo cờ này.
  const showRestart = Boolean(review?.can_restart)
  //  Agent 2 chốt 15/12: `review = null` là phiếu không thuộc diện duyệt (không ghi gì); phiếu nhận / hao hụt của chuyến mang
  //  phiên của phiếu gửi (`send_doc_id`); `instance_id` trống là phiếu thuộc diện mà chưa có phiên.
  const sendDocId = review?.send_doc_id ?? null
  //  Agent 2 (318c8bb72, N3): gửi kiểm duyệt lại qua phiếu nhận hay phiếu gửi như nhau, máy chủ mở phiên trên phiếu gửi. Phiếu
  //  nhận chỉ hiện dòng này khi máy chủ cho mở lại; còn lại câu *Chuyến này duyệt một lần...* đã đủ.
  const showNoFlow =
    Boolean(review) && (sendDocId ? Boolean(review?.can_restart) : !review?.instance_id || Boolean(review?.can_restart))
  const stopped = Boolean(review?.instance_id) && Boolean(review?.can_restart)
  //  Rút chỉ trên phiếu giữ phiên (phiếu nhận của chuyến mượn phiên của phiếu gửi thì rút ở phiếu gửi). Cùng khóa query với
  //  `ApprovalTrailCard` bên dưới nên không thêm lượt gọi.
  const ownInstanceId = !sendDocId ? (review?.instance_id ?? undefined) : undefined
  const { data: trail } = useApprovalTrail(ownInstanceId)
  const employeeId = useAuthStore((state) => state.user?.employee_id)
  const canWithdraw = Boolean(ownInstanceId) && canWithdrawStockReview(trail, employeeId)
  const [withdrawOpen, setWithdrawOpen] = useState(false)

  return (
    <div className="space-y-3">
      <Card className="gap-3 p-4">
        <h2 className="text-base font-semibold">Lịch sử duyệt</h2>
        <div>
          <p className="mb-1 text-xs font-medium text-muted-foreground uppercase">Các bước kho</p>
          <ul className="space-y-1 text-sm">
            {steps.map((step) => (
              <li key={step.key} className="flex flex-wrap gap-x-2">
                <span className="font-medium">{step.who || 'Không rõ người'}</span>
                <span>{step.what}</span>
                {step.when && <span className="text-muted-foreground">{formatDateTime(step.when)}</span>}
              </li>
            ))}
          </ul>
        </div>
        {review?.changed_after_approval && (
          <p role="status" className="flex gap-2 rounded-md border border-amber-300 bg-amber-50 p-2 text-sm text-amber-900 dark:bg-amber-950 dark:text-amber-200">
            <TriangleAlert className="mt-0.5 size-4 shrink-0" />
            Dữ liệu phiếu đã đổi sau khi duyệt.
          </p>
        )}
        {sendDocId ? (
          <p className="text-sm text-muted-foreground">
            Chuyến này duyệt một lần trên phiếu gửi{' '}
            <Link to={appRoutes.inventory.stockDocDetail(sendDocId)} className="text-primary hover:underline">
              {doc.transit?.send_doc_no || 'phiếu gửi'}
            </Link>
            ; các bước duyệt dưới đây là của phiếu đó.
          </p>
        ) : null}
        {showNoFlow && (
          <div className="flex flex-wrap items-center gap-2 rounded-md border border-dashed bg-muted/40 px-3 py-2 text-sm">
            <span className="text-muted-foreground">
              {stopped
                ? 'Phiên duyệt trước đã dừng. Gửi kiểm duyệt lại để duyệt lần nữa; chưa duyệt xong thì ô ký trên bản in để trống.'
                : 'Phiếu này chưa vào luồng duyệt. Ô kế toán, trưởng bộ phận trên bản in để trống để ký tay.'}
            </span>
            {showRestart && (
              <Button type="button" size="sm" variant="outline" className="ml-auto" onClick={onRestart} disabled={restarting}>
                {restarting ? <Loader2 className="size-4 animate-spin" /> : <RotateCcw className="size-4" />}
                Gửi kiểm duyệt lại
              </Button>
            )}
          </div>
        )}
        {canWithdraw && ownInstanceId ? (
          <div className="flex flex-wrap items-center gap-2 text-sm">
            <span className="text-muted-foreground">Bạn trình phiên này và chưa ai duyệt, có thể rút lại.</span>
            <Button type="button" size="sm" variant="outline" className="ml-auto" onClick={() => setWithdrawOpen(true)}>
              <Undo2 className="size-4" />
              Rút phiên duyệt
            </Button>
          </div>
        ) : null}
      </Card>
      {withdrawOpen && ownInstanceId ? (
        <StockDocWithdrawDialog instanceId={ownInstanceId} open onOpenChange={setWithdrawOpen} />
      ) : null}
      {review?.instance_id ? <ApprovalTrailCard instanceId={review.instance_id} hidePrint /> : null}
    </div>
  )
}
