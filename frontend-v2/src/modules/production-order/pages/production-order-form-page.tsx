import { FileText, Loader2, Save } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { useAuth } from '@/core/auth/use-auth'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import { Button } from '@/shared/ui/button'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { FormCard } from '@/shared/ui/form-card'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { MockDataBanner } from '../components/mock-data-banner'
import { OrderCompanyField, OrderNoteField, OrderProcessorField } from '../components/order-draft-fields'
import { OrderDraftLinesCard } from '../components/order-draft-lines-card'
import { LockedInfoField } from '../components/request-info-card'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useOrderDraft } from '../hooks/use-order-draft'
import { useOrderPrefill } from '../hooks/use-production-orders'
import type { OrderPrefill } from '../types/production-order'
import { parseLineIds } from '../utils/parse-line-ids'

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
  const draft = useOrderDraft(null, prefill)
  const { attachForm } = draft
  const [savedId, setSavedId] = useState<number | null>(null)

  useUnsavedGuard(draft.dirty && savedId === null)
  //  Chuyển trang SAU khi chốt chặn đã thấy là lưu xong, kẻo lưu rồi còn bị hỏi rời trang.
  useEffect(() => {
    if (savedId !== null) navigate(appRoutes.production.orderDetail(savedId), { replace: true })
  }, [savedId, navigate])

  const handleSave = async () => {
    const saved = await draft.submitSave()
    if (saved) setSavedId(saved.id)
  }

  const backTo = appRoutes.production.ordersWaiting
  const busy = draft.saving || savedId !== null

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
            key: 'save',
            primary: true,
            node: (
              <Button disabled={busy} onClick={() => void handleSave()}>
                {busy ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}
                Lưu
              </Button>
            ),
          },
        ]}
      />

      <MockDataBanner areas={['order']} />
      {notice && (
        <p role="status" className="mb-3 rounded-md border border-sky-300 bg-sky-50 px-3 py-2 text-sm text-sky-900 dark:border-sky-800 dark:bg-sky-950/40 dark:text-sky-200">
          {notice}
        </p>
      )}
      <div ref={attachForm} className="space-y-4">
        <FormCard title="Thông tin chung" icon={FileText}>
          {/*  Hai cột, thứ tự ô như bản mẫu 1.1 (M6). */}
          <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
            <LockedInfoField label="Ngày đơn">{formatDate(draft.orderDate)}</LockedInfoField>
            <OrderCompanyField draft={draft} hint={prefill ? 'Điền sẵn theo yêu cầu, sửa được.' : undefined} />
            <OrderProcessorField draft={draft} />
            <LockedInfoField label="Người phụ trách">{user?.full_name}</LockedInfoField>
            <OrderNoteField draft={draft} />
          </div>
        </FormCard>
        <OrderDraftLinesCard draft={draft} />
      </div>
    </PageContainer>
  )
}
