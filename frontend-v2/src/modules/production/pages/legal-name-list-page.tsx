import { Download, Plus } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { ScrollableTabsList } from '@/shared/ui/scrollable-tabs-list'
import { TAB_TRIGGER_UNDERLINE } from '@/shared/ui/tab-underline'
import { Tabs, TabsContent, TabsTrigger } from '@/shared/ui/tabs'
import { legalApi } from '../api/legal-api'
import { LegalExpiringTable } from '../components/legal-expiring-table'
import { LegalNameFormDialog } from '../components/legal-name-form-dialog'
import { LegalNameListTable } from '../components/legal-name-list-table'
import { useLegalNameListParams } from '../hooks/use-legal-name-list-params'

const VIEW_NAMES = 'names'
const VIEW_EXPIRING = 'expiring'

/**
 * Màn *Tên pháp lý* (duoc-CR-824, đợt 1c, B10 + B11): hai tab, `?view=expiring` là *Giấy sắp hết hạn*. Cổng quyền là mục menu gác `legal_name.read`.
 * *Thêm tên* cần `legal_name.create`; *Xuất Excel* cần `legal_name.export` và xuất đúng bộ lọc, thứ tự đang xem (tối đa 5.000 dòng, quá thì máy chủ trả 400).
 */
export function LegalNameListPage() {
  const { can } = usePermission()
  const once = useSingleFlight()
  const [view, setView] = useUrlParamState('view', VIEW_NAMES)
  const [creating, setCreating] = useState(false)
  const filters = useLegalNameListParams()
  const activeView = view === VIEW_EXPIRING ? VIEW_EXPIRING : VIEW_NAMES

  const exportExcel = () =>
    once(async () => {
      try {
        await legalApi.exportXlsx({ q: filters.q, category: filters.category, is_active: filters.is_active, sort_by: filters.sort_by, sort_dir: filters.sort_dir })
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <PageContainer>
      <PageHeader
        title="Tên pháp lý"
        description="Tên pháp lý của sản phẩm, hồ sơ, giấy tờ và hạn giấy. Mỗi mã sản phẩm gắn một tên pháp lý."
        actions={
          <>
            {can('legal_name', 'export') && activeView === VIEW_NAMES && (
              <Button type="button" variant="outline" size="sm" onClick={() => void exportExcel()}>
                <Download className="size-4" />
                Xuất Excel
              </Button>
            )}
            {can('legal_name', 'create') && (
              <Button type="button" size="sm" onClick={() => setCreating(true)}>
                <Plus className="size-4" />
                Thêm tên
              </Button>
            )}
          </>
        }
      />
      <Tabs value={activeView} onValueChange={setView}>
        <ScrollableTabsList value={activeView} className="mb-2 max-md:mb-0">
          <TabsTrigger value={VIEW_NAMES} className={TAB_TRIGGER_UNDERLINE}>Tên pháp lý</TabsTrigger>
          <TabsTrigger value={VIEW_EXPIRING} className={TAB_TRIGGER_UNDERLINE}>Giấy sắp hết hạn</TabsTrigger>
        </ScrollableTabsList>
        <Card className="p-4">
          <TabsContent value={VIEW_NAMES}><LegalNameListTable /></TabsContent>
          <TabsContent value={VIEW_EXPIRING}><LegalExpiringTable /></TabsContent>
        </Card>
      </Tabs>
      {creating && <LegalNameFormDialog onClose={() => setCreating(false)} />}
    </PageContainer>
  )
}
