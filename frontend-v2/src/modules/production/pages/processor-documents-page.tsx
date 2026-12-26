import { useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import { LegalDueList } from '../components/legal-due-list'
import { ProcessorDueList } from '../components/processor-due-list'
import { ProcessorImportButton } from '../components/processor-import-button'
import { DUE_PARAM as P, useSharedDueFilters } from '../hooks/use-due-list-url'
import { useLegalExpiring, useProcessorDue } from '../hooks/use-processor-docs'
import { buildLegalDueParams, sumAttention } from '../utils/processor-documents'

const VIEW_PROCESSOR = 'processor'
const VIEW_LEGAL = 'legal'

/** Mốc nhắc mặc định của máy chủ (`processor_expiry_warn_days` để trống); dùng khi chưa đọc được mốc thật. */
const DEFAULT_WARN_DAYS = 90

/**
 * Màn *Hạn giấy tờ nơi gia công* (bao-CR-818). Mỗi lúc chỉ bày MỘT danh sách, chọn bằng hai nút đầu màn có ghi số giấy cần chú ý:
 * giấy của nơi gia công (hợp đồng, giấy phép) và giấy pháp lý sản phẩm. Trước đây hai bảng chồng nhau, bảng dưới dễ bị bỏ sót (duoc-CR-917).
 */
export function ProcessorDocumentsPage() {
  const canLegal = usePermission().can('legal_name', 'read')
  const isMobile = useIsMobile()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const { supplierId, within } = useSharedDueFilters()
  const view = canLegal && searchParams.get(P.view) === VIEW_LEGAL ? VIEW_LEGAL : VIEW_PROCESSOR

  //  Số trên hai nút: chỉ theo hai ô lọc chung. Lúc chưa lọc gì thì trùng khóa với danh sách nên không gọi máy chủ thêm lần nào.
  const page = { page: 1, size: appConfig.defaultPageSize }
  const due = useProcessorDue({ supplier_id: supplierId, within_days: within, ...page })
  const warnDays = within ?? due.data?.warn_days ?? DEFAULT_WARN_DAYS
  //  Hai danh sách CÙNG mốc nhắc (N11, rà cụm 2 N1): chờ máy chủ trả mốc rồi mới gọi giấy pháp lý. Lỗi thì vẫn gọi với mốc mặc định
  //  (rà cụm 2 vòng 2, V2), kẻo danh sách pháp lý nằm trống như thể không có giấy nào sắp hết hạn.
  const legalWithin = within ?? due.data?.warn_days ?? (due.isError ? DEFAULT_WARN_DAYS : undefined)
  const legal = useLegalExpiring({ ...buildLegalDueParams(legalWithin, supplierId), ...page }, canLegal && legalWithin !== undefined)

  //  Đổi danh sách thì bỏ bộ lọc riêng của danh sách cũ, giữ *Nơi gia công* và *Mốc nhắc* là hai ô có ở cả hai.
  const changeView = (next: string) =>
    next && setUrl({
      [P.view]: next === VIEW_LEGAL ? next : null,
      [P.q]: null, [P.state]: null, [P.kind]: null, [P.company]: null, [P.brand]: null, [P.docType]: null, [P.page]: null,
    })
  const renderItem = (value: string, label: string, count: number | undefined) => (
    <ToggleGroupItem value={value} className="gap-2 bg-card">
      {label}{' '}
      {count !== undefined && <span className="text-xs text-muted-foreground tabular-nums">{count}</span>}
    </ToggleGroupItem>
  )
  const viewToggle = canLegal && (
    <ToggleGroup type="single" variant="outline" className="shrink-0 max-md:w-full max-md:*:flex-1" aria-label="Danh sách đang xem" value={view} onValueChange={changeView}>
      {renderItem(VIEW_PROCESSOR, isMobile ? 'Nơi gia công' : 'Giấy của nơi gia công', sumAttention(due.data?.counts))}
      {renderItem(VIEW_LEGAL, isMobile ? 'Pháp lý sản phẩm' : 'Giấy pháp lý sản phẩm', sumAttention(legal.data?.counts))}
    </ToggleGroup>
  )

  return (
    <PageContainer className="space-y-4 max-md:space-y-3">
      {/*  Điện thoại (duoc-CR-871): thanh trên cùng đã ghi tên màn nên bỏ câu giới thiệu; nút nhập Excel vào hàng công cụ. */}
      {isMobile ? (
        <>
          <h1 className="sr-only">Hạn giấy tờ nơi gia công</h1>
          {viewToggle}
        </>
      ) : (
        <PageHeader
          title="Hạn giấy tờ nơi gia công"
          leading={viewToggle}
          description={!canLegal && 'Hợp đồng gia công và giấy phép của các nơi gia công sắp hết hạn, đã hết hạn, đang gia hạn hoặc thiếu ngày.'}
          actions={view === VIEW_PROCESSOR && <ProcessorImportButton kind="license" />}
        />
      )}
      {view === VIEW_LEGAL ? <LegalDueList withinDays={legalWithin} warnDays={warnDays} /> : <ProcessorDueList warnDays={warnDays} />}
    </PageContainer>
  )
}
