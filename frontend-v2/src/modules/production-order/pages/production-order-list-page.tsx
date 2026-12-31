import { ClipboardPlus, Plus } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { ScrollableTabsList } from '@/shared/ui/scrollable-tabs-list'
import { TAB_TRIGGER_UNDERLINE } from '@/shared/ui/tab-underline'
import { Tabs, TabsContent, TabsTrigger } from '@/shared/ui/tabs'

import { BUILD_ORDERS_PATH } from '../additions/nav'
import { OrderListTable } from '../components/order-list-table'
import { WaitingLinesTable } from '../components/waiting-lines-table'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useProductionOrderList } from '../hooks/use-production-orders'
import { MockDataBanner } from '../components/mock-data-banner'

const VIEW_LIST = 'list'
const VIEW_WAITING = 'waiting'

/**
 * M5 Đơn hàng sản xuất (bản mẫu 1.1): thẻ *Danh sách đơn* và thẻ *Chờ lên đơn* (`?view=waiting`). Thẻ Chờ lên đơn
 * hiện cho người có `production_order` create, approve hoặc cancel; chỉ người create mới tick và Lên đơn. Số trên hai thẻ lấy từ `total` và
 * `waiting_line_count` của danh sách đơn.
 */
export function ProductionOrderListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canCreate = can(PRODUCTION_ENTITY.order, 'create')
  //  Thẻ Chờ lên đơn: người lên đơn (create), người Bỏ phần còn lại (approve, Agent 5 chốt) và Quản lý sản xuất Hoàn lại (cancel)
  //  đều cần thấy (rà Agent 4 C1). Nút trong thẻ ẩn hiện theo `can_skip` / `can_restore` máy chủ trả.
  const canSeeWaiting = canCreate || can(PRODUCTION_ENTITY.order, 'approve') || can(PRODUCTION_ENTITY.order, 'cancel')
  const [view, setView] = useUrlParamState('view', VIEW_LIST)
  const activeView = view === VIEW_WAITING && canSeeWaiting ? VIEW_WAITING : VIEW_LIST
  //  Một câu nhẹ (một dòng) chỉ để lấy hai con số trên thẻ; bảng dưới tự gọi theo bộ lọc của nó.
  const { data: summary } = useProductionOrderList({ page: 1, page_size: 1 })

  return (
    <PageContainer>
      <PageHeader
        title="Đơn hàng sản xuất"
        description="Đơn hàng sản xuất gửi nơi gia công. Trạng thái tự đổi theo ngày mốc và phiếu kho."
        actions={
          canCreate && (
            <>
              <Button type="button" variant="outline" size="sm" onClick={() => void navigate(appRoutes.production.orderNew)}>
                <Plus className="size-4" />
                Đơn không từ yêu cầu
              </Button>
              {/*  Ở thẻ Chờ lên đơn đã có nút Lên đơn (n dòng) của bảng; nút đầu trang mở màn gom theo nơi gia công. */}
              {activeView !== VIEW_WAITING && (
                <Button type="button" size="sm" onClick={() => void navigate(BUILD_ORDERS_PATH)}>
                  <ClipboardPlus className="size-4" />
                  Lên đơn theo nơi gia công
                </Button>
              )}
            </>
          )
        }
      />
      <MockDataBanner areas={['order']} />
      <Tabs value={activeView} onValueChange={setView}>
        <ScrollableTabsList value={activeView} className="mb-2">
          <TabsTrigger value={VIEW_LIST} className={TAB_TRIGGER_UNDERLINE}>
            Danh sách đơn{summary ? ` (${summary.total})` : ''}
          </TabsTrigger>
          {canSeeWaiting && (
            <TabsTrigger value={VIEW_WAITING} className={TAB_TRIGGER_UNDERLINE}>
              Chờ lên đơn{summary ? ` (${summary.waiting_line_count})` : ''}
            </TabsTrigger>
          )}
        </ScrollableTabsList>
        <Card className="p-4 max-md:p-3">
          <TabsContent value={VIEW_LIST}>
            <OrderListTable />
          </TabsContent>
          {canSeeWaiting && (
            <TabsContent value={VIEW_WAITING}>
              <p className="mb-3 text-sm text-muted-foreground">
                Các dòng yêu cầu đã duyệt còn số chưa lên đơn. Tick dòng rồi bấm Lên đơn; nhiều dòng cùng nơi gia công đi chung một đơn.
              </p>
              <WaitingLinesTable />
            </TabsContent>
          )}
        </Card>
      </Tabs>
    </PageContainer>
  )
}
