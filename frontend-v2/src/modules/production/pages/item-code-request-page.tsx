import { useParams } from 'react-router-dom'

import { useAuthStore } from '@/core/auth/auth-store'
import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_CODE_REQUEST_STATUS, ITEM_CODE_REQUEST_STATUS_CODE as S, labelOf } from '@/shared/constants/statuses'
import { DecisionTimeline } from '@/shared/decision-timeline'
import { Badge } from '@/shared/ui/badge'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import { ITEM_CODE_REQUEST_API } from '../api/item-code-request-api'
import { ItemCodeRequestActions } from '../components/item-code-request-actions'
import { ItemCodeRequestForm } from '../components/item-code-request-form'
import { ItemCodeRequestView } from '../components/item-code-request-view'
import { RecordSidePanel } from '../components/record-side-panel'
import { statusBadgeVariant } from '../config/item-code-request-crud'
import { useItemCodeRequest } from '../hooks/use-item-code-requests'

/**
 * Trang phiếu khai mã mới (kế hoạch 261128 P2): `/new` lập phiếu, `/:id` xem phiếu. Người khai sửa được phiếu nháp / bị
 * trả lại ngay trên trang; người khác chỉ xem. Cột phải: trạng thái và thao tác, vết quyết định, Trao đổi, Lịch sử (sổ
 * `/ui` C-02, C-03).
 */
export function ItemCodeRequestPage() {
  const { id } = useParams()
  const requestId = Number(id ?? 0)
  const isNew = !id
  const userId = useAuthStore((s) => s.user?.id)
  const { data: row, isLoading, isError } = useItemCodeRequest(requestId)

  if (!isNew && isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (!isNew && (isError || !row)) return <NotFoundPage />

  const editable =
    isNew || (!!row && row.created_by === userId && (row.status === S.DRAFT || row.status === S.RETURNED))

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.production.itemCodeRequests}
        backLabel="Danh sách phiếu khai mã"
        title={row ? `${row.code} · ${row.name}` : 'Lập phiếu khai mã mới'}
        badges={
          row ? (
            <Badge variant={statusBadgeVariant(row.status)}>{labelOf(ITEM_CODE_REQUEST_STATUS, String(row.status))}</Badge>
          ) : undefined
        }
      />
      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0">
          {editable ? <ItemCodeRequestForm key={row?.updated_at ?? 'new'} initial={row} /> : row && <ItemCodeRequestView row={row} />}
        </div>
        {row && (
          <div className="space-y-5">
            <ItemCodeRequestActions row={row} />
            <DecisionTimeline apiPath={ITEM_CODE_REQUEST_API} id={row.id} />
            <RecordSidePanel entity="item_code_request" entityId={row.id} />
          </div>
        )}
      </div>
    </PageContainer>
  )
}
