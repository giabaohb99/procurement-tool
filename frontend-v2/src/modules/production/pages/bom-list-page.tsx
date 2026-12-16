import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { BomListTable } from '../components/bom-list-table'

/**
 * Màn *Định mức* (duoc-CR-824, đợt 2, B05): mọi bản định mức của mọi mã, lọc / xếp / phân trang tại máy chủ. Cổng quyền là mục
 * menu gác `bom.read` (gác điều hướng mặc định mở, nên mục menu là cái chặn gõ thẳng đường dẫn). Danh sách không có dòng thành
 * phần nên không ghi dấu *xem công thức*; mở một bản mới ghi.
 */
export function BomListPage() {
  return (
    <PageContainer>
      <PageHeader title="Định mức" description="Công thức làm ra từng sản phẩm: bản nào đang hiệu lực, giao cho ai làm, còn dòng nào chưa có mã." />
      <Card className="p-4 max-md:p-3">
        <BomListTable />
      </Card>
    </PageContainer>
  )
}
