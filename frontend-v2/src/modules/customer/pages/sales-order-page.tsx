import { useRef, useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { useQueryClient } from '@tanstack/react-query'
import { Ban, Check, Copy, Factory, Printer, Save, Send, Undo2, X } from 'lucide-react'
import { toast } from 'sonner'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'
import { CLONE_FROM_PARAM, parseCloneSourceId } from '@/shared/crud/clone-record'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { PRODUCTION_DISPATCH_STATUS_CODE, SALES_ORDER_STATUS_CODE as S } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader, type HeaderActionList } from '@/shared/ui/detail-page-header'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { formatMoneyWithCurrency } from '@/shared/utils/format-money'
import { salesOrderApi } from '../api/sales-order-api'
import { CrmStatusPill } from '../components/crm-status-pill'
import { SalesOrderDetailForm } from '../components/sales-order-detail-form'
import { SalesOrderGeneralCard } from '../components/sales-order-general-card'
import { SalesOrderLineDialog } from '../components/sales-order-line-dialog'
import { SalesOrderLines } from '../components/sales-order-lines'
import { SalesOrderStockNotice, SalesOrderStockPlanCard } from '../components/sales-order-stock-blocks'
import { SalesOrderStockChoiceDialog } from '../components/sales-order-stock-choice-dialog'
import { SalesOrderProductionTab } from '../components/sales-order-production-tab'
import { SalesOrderStockDialog } from '../components/sales-order-stock-dialog'
import { useCustomer } from '../hooks/use-customers'
import { useSalesOrder, useSalesOrderLeadDays, useSalesOrderPickOptions, useStockCheck } from '../hooks/use-sales-orders'
import type { SalesOrder, SalesOrderDraft, SalesOrderLine } from '../types/sales-order'
import {
  applyCustomerDefaults,
  EMPTY_ORDER_LINE,
  prepareOrderInput,
  toCloneDraft,
  toOrderDraft,
  type SalesOrderFormTab,
} from '../utils/sales-order-form'
import {
  canCancelOrder,
  canWithdrawProduction,
  isOrderEditable,
  roundHalfUp2,
  salesOrderStatusTone,
  sumLineAmounts,
} from '../utils/sales-order-rules'
import { canRechooseStock, needsStockChoice, planSend } from '../utils/stock-choice'

type OrderTab = Exclude<SalesOrderFormTab, 'lines'> | 'production'
type ReasonAction = 'cancel' | 'return' | 'reject'

const REASON_DIALOG: Record<ReasonAction, { title: string; description: string; confirm: string; done: string }> = {
  cancel: {
    title: 'Hủy đơn hàng',
    description: 'Đơn hủy không trình, không gửi sản xuất được nữa.',
    confirm: 'Hủy đơn',
    done: 'Đã hủy đơn hàng',
  },
  return: {
    title: 'Trả lại người lập',
    description: 'Người lập sửa đơn rồi trình lại. Ghi rõ cần sửa gì.',
    confirm: 'Trả lại',
    done: 'Đã trả lại đơn hàng',
  },
  reject: {
    title: 'Từ chối đơn hàng',
    description: 'Đơn bị từ chối thành Đã hủy.',
    confirm: 'Từ chối',
    done: 'Đã từ chối đơn hàng',
  },
}

/**
 * Trang đơn hàng (ảnh MISA B3): `/new` lập đơn (kèm `?copyFrom=<id>` khi nhân bản), `/:id` xem / sửa. Sửa được khi đơn Nháp
 * hoặc Trả lại và người xem có quyền sửa (mở là sửa ngay — sổ `/ui` UX-01); còn lại chỉ xem. Bố cục 10/12/2026 (sổ `/ui`
 * C-11): một cột bung hết bề ngang — Thông tin chung, khối Dòng hàng (bút chì mở popup Chi tiết dòng), tab Thông tin khác ·
 * Sản xuất, rồi Trao đổi và Lịch sử thao tác; khối Tóm tắt đơn hàng tạm ẩn;
 * Nút Duyệt / Trả lại / Từ chối chỉ hiện khi máy chủ báo
 * `can_approve` — máy chủ mới biết ai là người duyệt được chọn và phạm vi của họ.
 */
export function SalesOrderPage() {
  const { id } = useParams()
  const [searchParams] = useSearchParams()
  const orderId = Number(id ?? 0)
  //  Nút Nhân bản ở danh sách mở `/new?copyFrom=<id>`: đọc đơn gốc rồi điền sẵn, chưa lưu gì cho tới khi bấm Lập đơn nháp.
  const cloneId = id ? 0 : Number(parseCloneSourceId(searchParams.get(CLONE_FROM_PARAM)) ?? 0)
  const { data: order, isLoading, isError } = useSalesOrder(orderId)
  const { data: source, isLoading: sourceLoading } = useSalesOrder(cloneId)
  if ((id && isLoading) || (cloneId && sourceLoading)) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (id && (isError || !order)) return <NotFoundPage />
  return <SalesOrderEditor key={order?.updated_at ?? `new-${source?.id ?? 0}`} order={order} cloneSource={source} />
}

function SalesOrderEditor({ order, cloneSource }: { order?: SalesOrder; cloneSource?: SalesOrder }) {
  const navigate = useNavigate()
  const qc = useQueryClient()
  const { can } = usePermission()
  const userId = useAuthStore((s) => s.user?.id)
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  const [reasonAction, setReasonAction] = useState<ReasonAction | null>(null)
  const [tab, setTab] = useState<OrderTab>('detail')
  //  Popup Chi tiết dòng đang mở: chỉ số dòng, -1 = dòng mới, null = đóng.
  const [openLine, setOpenLine] = useState<number | null>(null)
  const [resubmitOpen, setResubmitOpen] = useState(false)
  const [stockOpen, setStockOpen] = useState(false)

  const editable = order ? isOrderEditable(order.status) && can('sales_order', 'write') : can('sales_order', 'create')
  const [initial] = useState(() =>
    !order && cloneSource
      ? toCloneDraft(cloneSource)
      : { draft: toOrderDraft(order), lines: order?.lines ?? [] },
  )
  const [draft, setDraft] = useState<SalesOrderDraft>(initial.draft)
  const [lines, setLines] = useState<SalesOrderLine[]>(initial.lines)
  const [dirty, setDirty] = useState(false)

  const { data: pick } = useSalesOrderPickOptions(editable)
  //  Số ngày quy định DÀI NHẤT trong các mã của đơn để tính cờ Đơn gấp ngay khi đổi mã / ngày; chưa về thì dùng số máy chủ
  //  trả kèm đơn (chỉ khi chưa đổi gì).
  const leadDays = useSalesOrderLeadDays(lines.map((ln) => ln.product_code))
  const standardDays = leadDays ?? (dirty ? undefined : order?.standard_production_days)
  const canReadCustomer = can('customer', 'read')
  const { data: customer } = useCustomer(draft.customer_id, editable && canReadCustomer)

  const patchDraft = (patch: Partial<SalesOrderDraft>) => {
    setDraft((d) => ({ ...d, ...patch }))
    setDirty(true)
  }
  const replaceLines = (next: SalesOrderLine[]) => {
    setLines(next)
    setDirty(true)
  }
  const withLine = (line: SalesOrderLine) =>
    openLine === null || openLine < 0 ? [...lines, line] : lines.map((ln, i) => (i === openLine ? line : ln))
  const canWriteProduction = !!order && order.production_order_id > 0 && can('production_order', 'write')
  const previewAmount = roundHalfUp2(sumLineAmounts(lines) * (Number(draft.exchange_rate) || 0))
  const valueForLimit = editable ? previewAmount : (order?.amount ?? 0)

  const run = async (label: string, call: () => Promise<SalesOrder>, after?: (saved: SalesOrder) => void) => {
    if (busyRef.current) return
    busyRef.current = true
    setBusy(true)
    try {
      const saved = await call()
      qc.setQueryData(queryKeys.crm.order(saved.id), saved)
      void qc.invalidateQueries({ queryKey: queryKeys.crm.all })
      toast.success(label)
      setDirty(false)
      after?.(saved)
    } catch {
      //  Câu lỗi của máy chủ (vượt hạn mức, thiếu người duyệt, chưa có hạn sản xuất…) đã được lớp gọi API báo.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  const save = (nextLines: SalesOrderLine[] = lines) => {
    const check = prepareOrderInput(draft, nextLines)
    if (!check.ok) {
      if (check.tab && check.tab !== 'lines') setTab(check.tab)
      toast.error(check.message)
      return
    }
    if (order) {
      void run('Đã lưu đơn hàng', () => salesOrderApi.update(order.id, check.body))
    } else {
      void run('Đã lập đơn hàng nháp', () => salesOrderApi.create(check.body), (saved) =>
        navigate(appRoutes.customer.orderDetail(saved.id), { replace: true }),
      )
    }
  }

  //  Đối chiếu tồn kho: khi còn sửa đơn, hoặc đơn đã duyệt mà còn chọn lại được (chưa gửi đi / Điều phối trả lại phương án).
  const rechoosable = !!order && canRechooseStock(order)
  const stockChecks = useStockCheck(lines, draft.company_id, order?.id ?? 0, editable || rechoosable)
  const send = order ? planSend(order) : null
  const submitForApproval = () => {
    if (!order) return
    //  Máy chủ cũng chặn (422); báo trước và mở luôn hộp chọn cho người dùng khỏi đi tìm.
    if (editable && lines.some((ln, i) => needsStockChoice(ln, stockChecks[i]))) {
      toast.warning('Kho còn hàng cho đơn này: chọn dùng tồn kho hay không trước khi trình duyệt', { position: 'top-center' })
      setStockOpen(true)
      return
    }
    void run('Đã trình duyệt đơn hàng', () => salesOrderApi.submit(order.id))
  }

  const sendToProduction = () => {
    if (!order || !send) return
    if (send.needsProduction && !order.production_due) {
      //  Máy chủ cũng chặn (422); báo trước và cuộn tới ô Ngày sẵn kho NCC ở khối Thông tin chung.
      document.getElementById('so-production_due')?.scrollIntoView?.({ block: 'center' })
      toast.error('Đơn chưa có Ngày sẵn kho NCC (hạn sản xuất) — nhập ngày rồi mới gửi được')
      return
    }
    void run(send.done, () => salesOrderApi.requestProduction(order.id))
  }

  //  Sản xuất trả đơn về *Trả Kinh doanh chỉnh sửa* (luồng duyệt điều phối) — kinh doanh sửa rồi Gửi lại.
  const productionReturned =
    !!order && order.production_order_id > 0 && order.production_dispatch_status === PRODUCTION_DISPATCH_STATUS_CODE.RETURNED
  //  Người lập / người phụ trách / người có quyền sửa — khớp `_ensure_owner_or_write` của máy chủ.
  const isOwnerSide =
    !!order && (order.created_by === userId || order.owner_user_id === userId || can('sales_order', 'write'))

  const actions: HeaderActionList = order
    ? [
        can('sales_order', 'create') && {
          key: 'clone',
          group: 'utility',
          node: (
            <Button
              type="button"
              variant="outline"
              onClick={() => navigate(`${appRoutes.customer.orderNew}?${CLONE_FROM_PARAM}=${order.id}`)}
            >
              <Copy />
              Nhân bản
            </Button>
          ),
        },
        can('sales_order', 'print') && {
          key: 'print',
          group: 'utility',
          node: (
            <Button type="button" variant="outline" onClick={() => window.print()}>
              <Printer />
              In
            </Button>
          ),
        },
        editable && {
          key: 'save',
          primary: true,
          node: (
            <Button type="button" onClick={() => save()} disabled={busy || !dirty}>
              <Save />
              Lưu
            </Button>
          ),
        },
        isOrderEditable(order.status) &&
          isOwnerSide && {
            key: 'submit',
            primary: true,
            node: (
              <Button
                type="button"
                disabled={busy || dirty}
                title={dirty ? 'Lưu thay đổi trước khi trình duyệt' : undefined}
                onClick={submitForApproval}
              >
                <Send />
                Trình duyệt
              </Button>
            ),
          },
        order.can_approve && {
          key: 'approve',
          primary: true,
          node: (
            <Button type="button" disabled={busy} onClick={() => void run('Đã duyệt đơn hàng', () => salesOrderApi.approve(order.id))}>
              <Check />
              Duyệt
            </Button>
          ),
        },
        order.can_approve && {
          key: 'return',
          node: (
            <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('return')}>
              <Undo2 />
              Trả lại
            </Button>
          ),
        },
        order.can_approve && {
          key: 'reject',
          node: (
            <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('reject')}>
              <X />
              Từ chối
            </Button>
          ),
        },
        !!send &&
          isOwnerSide && {
            key: 'request-production',
            primary: true,
            node: (
              <Button type="button" disabled={busy} onClick={sendToProduction}>
                <Factory />
                {send.label}
              </Button>
            ),
          },
        productionReturned &&
          can('sales_order', 'write') && {
            key: 'resubmit-production',
            primary: true,
            node: (
              <Button type="button" disabled={busy} onClick={() => setResubmitOpen(true)}>
                <Send />
                Gửi lại cho sản xuất
              </Button>
            ),
          },
        canWithdrawProduction(order) &&
          isOwnerSide && {
            key: 'withdraw-production',
            node: (
              <Button
                type="button"
                variant="outline"
                disabled={busy}
                onClick={() => void run('Đã thu hồi yêu cầu sản xuất', () => salesOrderApi.withdrawProduction(order.id))}
              >
                <Undo2 />
                Thu hồi yêu cầu sản xuất
              </Button>
            ),
          },
        canCancelOrder(order) &&
          (order.created_by === userId || can('sales_order', 'cancel')) && {
            key: 'cancel',
            node: (
              <Button type="button" variant="outline" disabled={busy} onClick={() => setReasonAction('cancel')}>
                <Ban />
                Hủy
              </Button>
            ),
          },
      ]
    : [
        editable && {
          key: 'create',
          primary: true,
          node: (
            <Button type="button" onClick={() => save()} disabled={busy}>
              <Save />
              Lập đơn nháp
            </Button>
          ),
        },
      ]

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.customer.orders}
        backLabel="Danh sách đơn hàng"
        title={
          order
            ? `${order.code} · ${formatMoneyWithCurrency(order.amount, 'VND')}`
            : cloneSource
              ? `Lập đơn hàng (nhân bản từ ${cloneSource.code})`
              : 'Lập đơn hàng'
        }
        badges={order ? <CrmStatusPill tone={salesOrderStatusTone(order.status)} label={order.status_label ?? ''} /> : undefined}
        actions={actions}
      />

      {order?.status === S.RETURNED && order.return_note && (
        <Card className="mb-5 gap-1 border-warning/50 bg-warning/5 p-4 text-sm">
          <span className="font-medium">Bị trả lại: cần sửa</span>
          <span className="whitespace-pre-line text-muted-foreground">{order.return_note}</span>
        </Card>
      )}
      {productionReturned && (
        <Card className="mb-5 gap-1 border-warning/50 bg-warning/5 p-4 text-sm">
          <span className="font-medium">Sản xuất trả về: cần kinh doanh chỉnh sửa</span>
          <span className="whitespace-pre-line text-muted-foreground">{order?.production_reject_reason}</span>
        </Card>
      )}
      {order?.status === S.CANCELLED && order.cancel_reason && (
        <Card className="mb-5 gap-1 border-destructive/40 bg-destructive/5 p-4 text-sm">
          <span className="font-medium">Đơn đã hủy</span>
          <span className="whitespace-pre-line text-muted-foreground">{order.cancel_reason}</span>
        </Card>
      )}

      {/*  Một cột bung hết bề ngang (10/12/2026): Trao đổi + Lịch sử xuống cuối cột, khối Tóm tắt đơn hàng tạm ẩn. */}
      <div className="min-w-0 space-y-5">
        <div className="min-w-0 space-y-5">
          <SalesOrderGeneralCard
            order={order}
            draft={draft}
            editable={editable}
            pick={pick}
            amount={valueForLimit}
            standardDays={standardDays}
            onChange={patchDraft}
            onPickCustomer={(option) => {
              setDraft((d) => applyCustomerDefaults(d, option))
              setDirty(true)
            }}
          />
          <SalesOrderLines
            lines={lines}
            editable={editable}
            sentToProduction={!!order && order.production_order_id > 0}
            currency={draft.currency}
            onChange={replaceLines}
            onOpenLine={setOpenLine}
            stockChecks={stockChecks}
            notice={
              (editable || (rechoosable && !order?.stock_plan)) && (
                <SalesOrderStockNotice
                  lines={lines}
                  checks={stockChecks}
                  onChoose={editable || isOwnerSide ? () => setStockOpen(true) : undefined}
                />
              )
            }
            extraActions={order ? <SalesOrderStockDialog orderId={order.id} /> : undefined}
          />

          {order?.stock_plan && (
            <SalesOrderStockPlanCard
              plan={order.stock_plan}
              onRechoose={isOwnerSide && rechoosable ? () => setStockOpen(true) : undefined}
            />
          )}

          <div className="min-w-0">
            <Tabs value={tab} onValueChange={(v) => setTab(v as OrderTab)}>
              <TabsList>
                <TabsTrigger value="detail">Thông tin khác</TabsTrigger>
                {order && <TabsTrigger value="production">Sản xuất</TabsTrigger>}
              </TabsList>
              <TabsContent value="detail" className="mt-4">
                <SalesOrderDetailForm
                  order={order}
                  draft={draft}
                  editable={editable}
                  contacts={customer?.contacts}
                  onChange={patchDraft}
                />
              </TabsContent>
              {order && (
                <TabsContent value="production" className="mt-4">
                  <SalesOrderProductionTab order={order} />
                </TabsContent>
              )}
            </Tabs>
            {editable && dirty && order && (
              <p className="mt-2 text-xs text-muted-foreground">Có thay đổi chưa lưu — lưu trước khi trình duyệt.</p>
            )}
          </div>
        </div>

        <div className="min-w-0 space-y-5">
          {order && (
            <>
              <DocumentComments entity="sales_order" entityId={order.id} />
              <AuditTimeline entity="sales_order" entityId={order.id} />
            </>
          )}
        </div>
      </div>


      {openLine !== null && (
        <SalesOrderLineDialog
          line={openLine >= 0 && lines[openLine] ? lines[openLine] : { ...EMPTY_ORDER_LINE }}
          order={order}
          companyId={draft.company_id}
          editable={editable}
          pick={pick}
          canWriteProduction={canWriteProduction}
          productionDetail={can('production_order', 'read')}
          onApply={(line) => {
            replaceLines(withLine(line))
            setOpenLine(null)
          }}
          onApplyAndSave={(line) => {
            const next = withLine(line)
            replaceLines(next)
            setOpenLine(null)
            save(next)
          }}
          onSaved={(saved) => {
            qc.setQueryData(queryKeys.crm.order(saved.id), saved)
            void qc.invalidateQueries({ queryKey: queryKeys.crm.all })
            setOpenLine(null)
          }}
          onClose={() => setOpenLine(null)}
        />
      )}

      {stockOpen && (
        <SalesOrderStockChoiceDialog
          lines={lines}
          companyId={draft.company_id}
          orderId={order?.id ?? 0}
          persisted={!editable}
          returnReason={rechoosable ? order?.stock_plan?.return_reason : undefined}
          busy={busy}
          onClose={() => setStockOpen(false)}
          onSubmit={(next, note) => {
            if (editable || !order) {
              replaceLines(next)
              setStockOpen(false)
              toast.success('Đã áp dụng lựa chọn, bấm Lưu để ghi vào đơn')
              return
            }
            void run(
              order.stock_plan ? 'Đã gửi lại lựa chọn' : 'Đã lưu lựa chọn dùng tồn kho',
              () =>
                salesOrderApi.changeStockChoice(order.id, {
                  note,
                  lines: next
                    .filter((ln) => ln.id)
                    .map((ln) => ({ line_id: ln.id ?? 0, stock_choice: ln.stock_choice, stock_use_qty: ln.stock_use_qty })),
                }),
              () => setStockOpen(false),
            )
          }}
        />
      )}

      {order && resubmitOpen && (
        <ReasonConfirmDialog
          open
          onOpenChange={(open) => !open && setResubmitOpen(false)}
          title="Gửi lại cho sản xuất"
          description="Đơn sản xuất quay lại bước chờ trưởng bộ phận sản xuất duyệt."
          label="Trả lời sản xuất (không bắt buộc)"
          confirmText="Gửi lại"
          optional
          maxLength={500}
          pending={busy}
          onConfirm={(note) =>
            void run(
              'Đã gửi lại cho sản xuất',
              async () => {
                await salesOrderApi.resubmitProduction(order.production_order_id, note.trim())
                return salesOrderApi.get(order.id)
              },
              () => setResubmitOpen(false),
            )
          }
        />
      )}

      {order && reasonAction && (
        <ReasonConfirmDialog
          open
          onOpenChange={(open) => !open && setReasonAction(null)}
          title={REASON_DIALOG[reasonAction].title}
          description={REASON_DIALOG[reasonAction].description}
          confirmText={REASON_DIALOG[reasonAction].confirm}
          destructive={reasonAction !== 'return'}
          maxLength={500}
          pending={busy}
          onConfirm={(reason) => {
            const call = {
              cancel: () => salesOrderApi.cancel(order.id, reason),
              return: () => salesOrderApi.returnToRequester(order.id, reason),
              reject: () => salesOrderApi.reject(order.id, reason),
            }[reasonAction]
            void run(REASON_DIALOG[reasonAction].done, call, () => setReasonAction(null))
          }}
        />
      )}
    </PageContainer>
  )
}
