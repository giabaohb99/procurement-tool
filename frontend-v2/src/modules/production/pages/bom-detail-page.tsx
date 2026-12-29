import { ArrowLeft } from 'lucide-react'
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { BomDetailPanel } from '../components/bom-detail-panel'
import { BomEditor } from '../components/bom-editor'
import { hasFormulaLines, useFormulaViewTiming } from '../hooks/use-formula-view-timing'
import { useBom } from '../hooks/use-boms'
import { getActiveBomEditState, isBomEditable } from '../utils/bom-actions'

/**
 * Trang một bản định mức (duoc-CR-824): CHẾ ĐỘ XEM (đợt 1a) và CHẾ ĐỘ SỬA (đợt 1b, nháp / chờ duyệt, cần `bom.write`; bản hiệu lực không có đơn sản xuất mở thì sửa thẳng, CR-921, 926; vào bằng nút *Sửa* hoặc `?edit=1`).
 * Vào chế độ sửa luôn tải lại chi tiết rồi mới khởi state; từ đó dữ liệu truy vấn đổi không đụng vào bản đang gõ (xem `use-bom-editor.ts`).
 * Đầu trang cũ: Thân trang dùng lại `BomDetailPanel` (đầu phiếu, cảnh báo, dòng, bung
 * lượng, lịch sử) nên *Xem công thức* và đo thời lượng (CR-818) tính theo dòng của MÁY CHỦ, không theo bản nháp đang gõ. Nút
 * vòng đời theo quyền như ở tab của mã; biểu mẫu sửa là việc của đợt 1b. Cổng quyền: mục ẩn `/production/boms` gác `bom.read`.
 * Mở trang là đúng một lượt `GET /api/boms/{id}` (panel và tiêu đề dùng chung một khóa truy vấn).
 */
export function BomDetailPage() {
  const { id } = useParams()
  //  `key` theo id: đổi bản (Quay lại / Tiến của trình duyệt) thì dựng trang mới, `editing` và `autoStarted` không dính sang bản khác (rà mã N4).
  return <BomDetailPageContent key={id ?? ''} />
}

function BomDetailPageContent() {
  const { id } = useParams()
  const bomId = Number(id)
  const validId = Number.isInteger(bomId) && bomId > 0
  const { can } = usePermission()
  const canRead = can('bom', 'read')
  const { data: bom, refetch } = useBom(validId ? bomId : null, { enabled: canRead })
  const [searchParams] = useSearchParams()
  const [editing, setEditing] = useState(false)
  const autoStarted = useRef(false)
  const canWrite = can('bom', 'write')

  //  Đo thời lượng xem công thức do TRANG giữ (theo dòng của máy chủ): vào / ra chế độ sửa không mở phiên thứ hai, và chế độ sửa vẫn được đo (CR-818).
  const timing = useFormulaViewTiming(validId && canRead ? bomId : 0, bom ? hasFormulaLines(bom.lines ?? []) : false)

  //  Tải lại THẬT: `refetch` lỗi mạng vẫn trả dữ liệu cũ trong bộ nhớ đệm; coi đó là bản mới sẽ khởi biểu mẫu từ chữ ký cũ rồi 409 vòng quanh (rà mã N2).
  const reload = useCallback(async () => {
    const result = await refetch()
    if (result.isError || result.isRefetchError || !result.data) {
      toast.error('Không tải lại được bản, hãy kiểm tra mạng rồi thử lại')
      return undefined
    }
    return result.data
  }, [refetch])
  const startEdit = useCallback(async () => {
    const fresh = await reload()
    if (!fresh) return
    const activeState = getActiveBomEditState(fresh, can)
    if (activeState === 'in-production') return void toast.error('Còn đơn sản xuất chưa đóng dùng định mức này, hãy lập bản sửa')
    if (!isBomEditable(fresh) && activeState === 'none') return void toast.error('Chỉ sửa được bản nháp hoặc chờ duyệt, hãy lập bản sửa')
    setEditing(true)
  }, [reload, can])

  //  `?edit=1` (vừa lập bản mới / bản sửa): vào chế độ sửa đúng một lần khi đã biết bản và quyền.
  const wantsEdit = searchParams.get('edit') === '1'
  const ready = validId && canRead && bom !== undefined && canWrite
  useEffect(() => {
    if (!wantsEdit || !ready || autoStarted.current) return
    autoStarted.current = true
    void startEdit()
  }, [wantsEdit, ready, startEdit])

  //  Đang gõ mà bản vừa có đơn sản xuất thì vẫn giữ biểu mẫu (khỏi mất chữ), máy chủ chặn lúc Lưu.
  const keepEditor = bom !== undefined && canWrite && (isBomEditable(bom) || getActiveBomEditState(bom, can) !== 'none')
  const backTo = bom ? `${appRoutes.production.productDetail(bom.product_id)}?tab=bom&bom=${bom.id}` : appRoutes.production.products
  return (
    <PageContainer className="max-md:pb-24">
      <PageHeader
        leading={
          <Link to={backTo} aria-label="Về trang mã sản phẩm" className="rounded-md p-1 text-muted-foreground hover:bg-muted max-md:-ml-1.5 max-md:-mr-1.5 max-md:-mt-0.5 max-md:p-1.5">
            <ArrowLeft className="size-5" />
          </Link>
        }
        title={bom ? `Định mức ${bom.code}` : 'Bản định mức'}
        description={
          bom ? (
            <Link to={appRoutes.production.productDetail(bom.product_id)} className="text-primary hover:underline max-md:block max-md:truncate max-md:text-muted-foreground">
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
        editing && bom && keepEditor ? (
          <BomEditor bom={bom} reload={reload} onExit={() => setEditing(false)} timing={timing} />
        ) : (
          <BomDetailPanel bomId={bomId} onEdit={() => void startEdit()} externalTiming={timing} />
        )
      )}
    </PageContainer>
  )
}
