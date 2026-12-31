import { useQueryClient } from '@tanstack/react-query'
import { Loader2, Save, Send } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { useAuth } from '@/core/auth/use-auth'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import { Button } from '@/shared/ui/button'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { submitProductionOrder } from '../api/production-order-api'
import { MockDataBanner } from '../components/mock-data-banner'
import { PlainField } from '../components/detail-fields'
import { OrderDraftInfoCard } from '../components/order-draft-fields'
import { MaterialCard } from '../additions/material-card'
import { OrderSpecialItems } from '../additions/special-items-card'
import { OrderDraftLinesCard } from '../components/order-draft-lines-card'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useOrderDraft } from '../hooks/use-order-draft'
import { useOrderPrefill } from '../hooks/use-production-orders'
import type { OrderPrefill } from '../types/production-order'
import { parseLineIds } from '../utils/parse-line-ids'
import { Notice } from '../components/notice'
import { keepVatOnSubmit } from '../additions/order-vat'
import { CARD_STACK } from '../config/layout-style'

/**
 * M6. Trang tạo Đơn hàng sản xuất (hop-dong-api.md mục 6.3). Sửa đơn nháp làm ngay ở trang chi tiết (plan điều 60).
 * - `/new?lines=12,13`: lên đơn từ các dòng yêu cầu đã tick ở thẻ Chờ lên đơn (id đi trên đường dẫn để F5 không mất).
 * - `/new`: đơn không từ yêu cầu, chọn mã hàng tự do, có nút Thêm SP.
 */
export function ProductionOrderFormPage() {
  const [searchParams] = useSearchParams()
  const { can } = usePermission()
  const linesParam = searchParams.get('lines')
  const lineIds = useMemo(() => parseLineIds(linesParam), [linesParam])

  if (!can(PRODUCTION_ENTITY.order, 'create')) {
    return (
      <ErrorState
        title="Không có quyền lập đơn"
        description="Tài khoản của bạn chưa được cấp quyền tạo Đơn hàng sản xuất."
      />
    )
  }
  return linesParam === null ? <OrderForm key="free" prefill={null} /> : <NewFromLines lineIds={lineIds} />
}

function FormSkeleton() {
  return (
    <PageContainer>
      <Skeleton className="mb-4 h-14 w-full" />
      <Skeleton className="h-72 w-full" />
    </PageContainer>
  )
}

function NewFromLines({ lineIds }: { lineIds: number[] }) {
  const navigate = useNavigate()
  const { data: prefill, isLoading, isError, refetch } = useOrderPrefill(lineIds)
  //  Đã mở biểu mẫu thì giữ tới khi rời trang: lưu xong bộ đệm điền sẵn tải lại (số còn chờ về 0), không được gỡ
  //  biểu mẫu trước khi nó kịp chuyển sang chi tiết.
  const [opened, setOpened] = useState<{ prefill: OrderPrefill; dropped: number } | null>(null)
  if (opened) {
    const notice = opened.dropped > 0 ? `Đã bỏ ${opened.dropped} dòng không còn số chờ lên đơn.` : undefined
    return <OrderForm prefill={opened.prefill} notice={notice} />
  }
  if (lineIds.length > 0 && isLoading) return <FormSkeleton />
  //  Lỗi mạng hay máy chủ không phải "chưa chọn dòng": báo đúng và cho thử lại.
  if (isError) {
    return (
      <ErrorState title="Không tải được các dòng yêu cầu" description="Kiểm tra kết nối rồi thử lại.">
        <Button variant="outline" onClick={() => void refetch()}>
          Thử lại
        </Button>
      </ErrorState>
    )
  }
  //  Dòng đã hết số chờ (đường dẫn cũ, bấm Quay lại sau khi tạo đơn) thì bỏ khỏi đơn mới.
  const open = prefill ? { ...prefill, lines: prefill.lines.filter((line) => Number(line.qty_remaining) > 0) } : null
  if (!open?.lines.length) {
    return (
      <ErrorState
        title={prefill?.lines.length ? 'Các dòng đã chọn không còn số chờ lên đơn' : 'Chưa chọn dòng nào để lên đơn'}
        description="Vào thẻ Chờ lên đơn, tick các dòng yêu cầu cần đặt rồi bấm Lên đơn. Muốn đặt hàng không theo yêu cầu thì dùng nút Đơn không từ yêu cầu."
      >
        <Button variant="outline" onClick={() => navigate(appRoutes.production.ordersWaiting)}>
          Về thẻ Chờ lên đơn
        </Button>
      </ErrorState>
    )
  }
  setOpened({ prefill: open, dropped: (prefill?.lines.length ?? 0) - open.lines.length })
  return <FormSkeleton />
}

function OrderForm({
  prefill,
  notice,
}: {
  prefill: OrderPrefill | null
  /** Câu báo ở đầu biểu mẫu, ví dụ đã bỏ dòng hết số chờ. */
  notice?: string
}) {
  const navigate = useNavigate()
  const { user } = useAuth()
  const { can } = usePermission()
  const draft = useOrderDraft(null, prefill)
  const { attachForm } = draft
  const [savedId, setSavedId] = useState<number | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const busyRef = useRef(false)
  const queryClient = useQueryClient()

  useUnsavedGuard(draft.dirty && savedId === null)
  //  Chuyển trang SAU khi chốt chặn đã thấy là lưu xong, kẻo lưu rồi còn bị hỏi rời trang.
  useEffect(() => {
    if (savedId !== null) navigate(appRoutes.production.orderDetail(savedId), { replace: true })
  }, [savedId, navigate])

  const handleSave = async (thenSubmit: boolean) => {
    if (busyRef.current) return
    busyRef.current = true
    try {
      const saved = await draft.submitSave(thenSubmit)
      if (!saved) return
      if (thenSubmit) {
        setSubmitting(true)
        //  Gửi duyệt hỏng thì đơn vẫn đã lưu: sang chi tiết để sửa và gửi lại, lỗi máy chủ đã được báo.
        await submitProductionOrder(saved.id, saved.content_version).then(
          () => {
            keepVatOnSubmit(saved.id, draft.processorVat)
            toast.success(`Đã gửi duyệt ${saved.code}`)
          },
          () => undefined,
        )
        await queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.all })
      }
      setSavedId(saved.id)
    } finally {
      busyRef.current = false
    }
  }

  const backTo = appRoutes.production.ordersWaiting
  const busy = draft.saving || submitting || savedId !== null

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={backTo}
        backLabel="Về thẻ Chờ lên đơn"
        title="Tạo Đơn hàng sản xuất mới"
        actions={[
          {
            key: 'cancel',
            node: (
              <Button variant="outline" disabled={busy} onClick={() => navigate(backTo)}>
                Hủy
              </Button>
            ),
          },
          {
            key: 'submit',
            node: (
              <Button variant="outline" disabled={busy} onClick={() => void handleSave(true)}>
                <Send className="size-4" />
                Gửi duyệt
              </Button>
            ),
          },
          {
            key: 'save',
            primary: true,
            node: (
              <Button disabled={busy} onClick={() => void handleSave(false)}>
                {busy ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}
                Lưu
              </Button>
            ),
          },
        ]}
      />

      <MockDataBanner areas={['order']} />
      {notice && (
        <Notice role="status" className="mb-4">{notice}</Notice>
      )}
      <div ref={attachForm} className={CARD_STACK}>
        <OrderDraftInfoCard
          draft={draft}
          owner={<PlainField label="Người phụ trách">{user?.full_name}</PlainField>}
          companyHint={prefill ? 'Điền sẵn theo yêu cầu, sửa được.' : undefined}
        />
        <OrderDraftLinesCard
          draft={draft}
          price={{ show: can(PRODUCTION_ENTITY.price, 'read'), edit: can(PRODUCTION_ENTITY.price, 'read') && can(PRODUCTION_ENTITY.price, 'write') }}
        />
        <OrderSpecialItems draft={draft} />
        <MaterialCard
          canEdit
          lines={draft.values.lines.map((line) => ({ kind: 'order', id: line.id, key: line.key, requestLineId: line.request_line_id, productId: line.product_id, code: line.product_code, name: line.product_name, unit: line.unit_name.toLowerCase(), qty: line.qty_ordered, sample: line.qty_sample }))}
        />
      </div>
    </PageContainer>
  )
}
