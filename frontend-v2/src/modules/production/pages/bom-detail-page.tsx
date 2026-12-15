import { ArrowLeft } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { BomDetailPanel } from '../components/bom-detail-panel'
import { useBom } from '../hooks/use-boms'

/**
 * Trang một bản định mức (duoc-CR-824, đợt 1a): CHẾ ĐỘ XEM. Thân trang dùng lại `BomDetailPanel` (đầu phiếu, cảnh báo, dòng, bung
 * lượng, lịch sử) nên *Xem công thức* và đo thời lượng (CR-818) tính theo dòng của MÁY CHỦ, không theo bản nháp đang gõ. Nút
 * vòng đời theo quyền như ở tab của mã; biểu mẫu sửa là việc của đợt 1b. Cổng quyền: mục ẩn `/production/boms` gác `bom.read`.
 * Mở trang là đúng một lượt `GET /api/boms/{id}` (panel và tiêu đề dùng chung một khóa truy vấn).
 */
export function BomDetailPage() {
  const { id } = useParams()
  const bomId = Number(id)
  const validId = Number.isInteger(bomId) && bomId > 0
  const { can } = usePermission()
  const canRead = can('bom', 'read')
  const { data: bom } = useBom(validId ? bomId : null, { enabled: canRead })

  const backTo = bom ? `${appRoutes.production.productDetail(bom.product_id)}?tab=bom&bom=${bom.id}` : appRoutes.production.products
  return (
    <PageContainer>
      <PageHeader
        leading={
          <Link to={backTo} aria-label="Về trang mã sản phẩm" className="rounded-md p-1 text-muted-foreground hover:bg-muted">
            <ArrowLeft className="size-5" />
          </Link>
        }
        title={bom ? `Định mức ${bom.code}` : 'Bản định mức'}
        description={
          bom ? (
            <Link to={appRoutes.production.productDetail(bom.product_id)} className="text-primary hover:underline">
              {bom.product_code} · {bom.product_name}
            </Link>
          ) : undefined
        }
      />
      {!validId ? (
        <p className="py-6 text-center text-sm text-muted-foreground">Đường dẫn bản định mức không hợp lệ.</p>
      ) : !canRead ? (
        <p className="py-6 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem định mức.</p>
      ) : (
        <BomDetailPanel bomId={bomId} />
      )}
    </PageContainer>
  )
}
