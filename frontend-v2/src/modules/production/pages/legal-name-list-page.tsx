import { Download, Plus } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { CrudMobileAddButton } from '@/shared/crud/crud-mobile-toolbar'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { legalApi } from '../api/legal-api'
import { LegalExpiringTable } from '../components/legal-expiring-table'
import { LegalNameFormDialog } from '../components/legal-name-form-dialog'
import { LegalNameListTable } from '../components/legal-name-list-table'
import { LegalRecordListTable } from '../components/legal-record-list-table'
import { useLegalNameListParams } from '../hooks/use-legal-name-list-params'
import { useLegalRecordListParams } from '../hooks/use-legal-record-list-params'

const VIEW_NAMES = 'names'
const VIEW_RECORDS = 'records'
const VIEW_EXPIRING = 'expiring'
const VIEWS = [
  { value: VIEW_NAMES, label: 'Theo tên pháp lý' },
  { value: VIEW_RECORDS, label: 'Theo hồ sơ' },
  { value: VIEW_EXPIRING, label: 'Giấy sắp hết hạn' },
]

/**
 * Màn *Tên pháp lý* (duoc-CR-824, đợt 1c, B10 + B11): ô chọn *Cách xem* ở đầu thanh công cụ có ba mục, `?view=records` là *Theo hồ sơ* (duoc-CR-915), `?view=expiring` là *Giấy sắp hết hạn*. Cổng quyền là mục menu gác `legal_name.read`.
 * *Thêm tên* cần `legal_name.create`; *Xuất Excel* cần `legal_name.export` và xuất đúng bộ lọc, thứ tự của cách xem đang chọn (tối đa 5.000 dòng, quá thì máy chủ trả 400).
 */
export function LegalNameListPage() {
  const { can } = usePermission()
  const isMobile = useIsMobile()
  const once = useSingleFlight()
  const [view, setView] = useUrlParamState('view', VIEW_NAMES)
  const [creating, setCreating] = useState(false)
  const filters = useLegalNameListParams()
  const recordFilters = useLegalRecordListParams()
  const activeView = view === VIEW_EXPIRING || view === VIEW_RECORDS ? view : VIEW_NAMES

  const exportExcel = () =>
    once(async () => {
      try {
        if (activeView === VIEW_RECORDS) await legalApi.exportRecordsXlsx(recordFilters)
        else await legalApi.exportXlsx({ q: filters.q, category: filters.category, is_active: filters.is_active, sort_by: filters.sort_by, sort_dir: filters.sort_dir })
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  const mobileExportButton = can('legal_name', 'export') && (
    <Button type="button" variant="outline" size="icon" className="size-8 shrink-0" aria-label="Xuất Excel" title="Xuất Excel" onClick={() => void exportExcel()}>
      <Download className="size-3.5" />
    </Button>
  )

  const viewSelect = (
    <Select value={activeView} onValueChange={setView}>
      <SelectTrigger className="h-9 w-full font-medium md:w-44" aria-label="Cách xem"><SelectValue /></SelectTrigger>
      <SelectContent>
        {VIEWS.map((v) => <SelectItem key={v.value} value={v.value}>{v.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
  //  Điện thoại: ô chọn đứng riêng một hàng trên thanh công cụ; màn rộng: nằm đầu thanh công cụ của bảng.
  const toolbarSelect = isMobile ? undefined : viewSelect

  return (
    <PageContainer>
      {/*  Điện thoại (duoc-CR-865): thanh trên cùng đã ghi tên màn, nên bỏ câu giới thiệu và hàng nút; hai nút xuống thanh công cụ của bảng. */}
      {isMobile ? (
        <h1 className="sr-only">Tên pháp lý</h1>
      ) : (
        <PageHeader
          title="Tên pháp lý"
          description="Tên pháp lý của sản phẩm, hồ sơ, giấy tờ và hạn giấy. Mỗi mã sản phẩm gắn một tên pháp lý."
          actions={
            <>
              {can('legal_name', 'export') && activeView !== VIEW_EXPIRING && (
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
      )}
      <Card className="gap-3 p-4 max-md:p-3">
        {isMobile && viewSelect}
        {activeView === VIEW_NAMES && (
          <LegalNameListTable
            viewSelect={toolbarSelect}
            mobileAddButton={can('legal_name', 'create') && <CrudMobileAddButton label="Thêm" onClick={() => setCreating(true)} />}
            mobileExtraButton={mobileExportButton}
          />
        )}
        {activeView === VIEW_RECORDS && <LegalRecordListTable viewSelect={toolbarSelect} mobileExtraButton={mobileExportButton} />}
        {activeView === VIEW_EXPIRING && <LegalExpiringTable viewSelect={toolbarSelect} />}
      </Card>
      {creating && <LegalNameFormDialog onClose={() => setCreating(false)} />}
    </PageContainer>
  )
}
