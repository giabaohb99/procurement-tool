import { usePermission } from '@/core/authorization/use-permission'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { WasteSetListTable } from '../components/waste-set-list-table'

/** Màn *Bộ hao hụt* (duoc-CR-924). Mục menu là cái gác đường (`bom.read`); trang tự kiểm lại và không gọi API khi thiếu quyền. */
export function WasteSetListPage() {
  const { can } = usePermission()
  return (
    <PageContainer>
      <PageHeader title="Bộ hao hụt" description="Mỗi bộ chứa các khoản hao hụt hay đi cùng nhau, để chọn một lần cho định mức." />
      {can('bom', 'read') ? (
        <Card className="p-4 max-md:p-3">
          <WasteSetListTable canWrite={can('bom', 'write')} />
        </Card>
      ) : (
        <p className="py-8 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem bộ hao hụt.</p>
      )}
    </PageContainer>
  )
}
