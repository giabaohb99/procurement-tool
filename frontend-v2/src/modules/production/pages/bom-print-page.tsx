import { ArrowLeft, Printer, X } from 'lucide-react'
import { useEffect, useMemo } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'

import { useAuthStore } from '@/core/auth/auth-store'
import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDateTime } from '@/shared/utils/format-date'
import { BomPrintHead } from '../components/bom-print-head'
import { BomPrintTable } from '../components/bom-print-table'
import { useBomPrintData, usePrintProductLegalName } from '../hooks/use-bom-print'
import { hasFormulaLines, useFormulaViewTiming } from '../hooks/use-formula-view-timing'
import type { BomPrintData } from '../types/bom-print'
import { parsePrintOptions } from '../utils/bom-print-options'

/** Khổ giấy: một tầng in dọc, mọi tầng in ngang (nhiều cột hơn); bảng lặp tiêu đề khi qua trang, dòng không bị cắt đôi. */
const printStyles = (landscape: boolean) => `
@page { size: A4 ${landscape ? 'landscape' : 'portrait'}; margin: 12mm; }
.bom-print-sheet { font-size: 10pt; color: #111; }
.bom-print-sheet thead { display: table-header-group; }
.bom-print-sheet tr { break-inside: avoid; }
@media print {
  body { background: #fff !important; }
  .bom-print-root { background: #fff !important; padding: 0 !important; }
  .bom-print-sheet { box-shadow: none !important; margin: 0 !important; max-width: none !important; padding: 0 !important; }
}`

/** Phiếu có công thức khi có dòng nguyên liệu / phụ gia: một tầng xét `line_role`, mọi tầng xét `line_roles` của dòng đã bung. */
function printHasFormula(data: BomPrintData | undefined): boolean {
  if (!data) return false
  if (data.mode === 'levels_1') return hasFormulaLines(data.lines)
  return data.lines.some((l) => l.line_roles.some((r) => r === BOM_LINE_ROLE_CODE.RAW_MATERIAL || r === BOM_LINE_ROLE_CODE.ADDITIVE))
}

/**
 * Phiếu in một bản định mức (duoc-CR-824, đợt 2b, B04), đứng NGOÀI khung phân hệ; cổng quyền `bom.print` ở `print-route-access.ts`.
 * Mở trang là đúng một lượt `GET /api/boms/{id}/print` (máy chủ ghi dòng *in* và dấu *xem công thức*), nên bộ nhớ đệm giữ lâu để
 * tải lại / StrictMode không ghi thêm.
 * Có một phiên đo thời lượng xem công thức (CR-818) như trang bản; chỉ đo, KHÔNG hiện dòng báo trên phiếu (giấy in không có chỗ cho banner). Không in giá. Tên pháp lý lấy từ mã đầu ra, thiếu quyền thì bỏ dòng này.
 */
export function BomPrintPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const bomId = /^\d+$/.test(id ?? '') ? Number(id) : 0
  const options = useMemo(() => parsePrintOptions(params), [params])
  const { data, isLoading, isError } = useBomPrintData(bomId, options.levels, options.qty, true)
  const legalName = usePrintProductLegalName(data?.bom.product_id)
  const user = useAuthStore((s) => s.user)
  // Đóng trang (hoặc đổi sang bản khác) thì phiên kết thúc; chưa có dữ liệu hay không có công thức thì không mở phiên.
  useFormulaViewTiming(data ? bomId : 0, printHasFormula(data))
  const printedAt = useMemo(() => formatDateTime(new Date()), [])

  useEffect(() => {
    if (!data?.bom.code) return
    const previous = document.title
    document.title = `${data.bom.code} - ${options.title}`
    return () => { document.title = previous }
  }, [data?.bom.code, options.title])

  if (isLoading) {
    return (
      <main className="min-h-[100dvh] bg-slate-200 p-5">
        <Skeleton className="mx-auto mb-3 h-10 max-w-[210mm]" />
        <Skeleton className="mx-auto h-[260mm] max-w-[210mm] bg-white" />
      </main>
    )
  }
  if (bomId === 0 || isError || !data) {
    return (
      <ErrorState title="Không mở được bản in" description="Bản định mức có thể đã bị xóa, hoặc bạn không có quyền in bản này.">
        <Button variant="outline" onClick={() => void navigate(appRoutes.production.boms)}><ArrowLeft /> Về danh sách định mức</Button>
      </ErrorState>
    )
  }

  const landscape = data.mode === 'all'
  return (
    <main className="bom-print-root min-h-[100dvh] bg-slate-200 p-4 text-slate-950 [@media_screen_and_(max-width:767px)]:p-2">
      <style>{printStyles(landscape)}</style>
      <div className={`mx-auto mb-3 flex flex-wrap items-center gap-2 print:hidden ${landscape ? 'max-w-[297mm]' : 'max-w-[210mm]'}`}>
        <Button onClick={() => window.print()}><Printer /> In / Lưu PDF</Button>
        <Button variant="outline" onClick={() => window.close()}><X /> Đóng</Button>
      </div>
      <article className={`bom-print-sheet mx-auto bg-white p-[12mm] shadow [@media_screen_and_(max-width:767px)]:p-3 ${landscape ? 'max-w-[297mm]' : 'max-w-[210mm]'}`}>
        <h1 className="mb-2 text-center text-lg font-bold uppercase">{options.title}</h1>
        <BomPrintHead bom={data.bom} legalName={legalName} mode={data.mode} qty={data.qty} />
        {/*  Điện thoại (duoc-CR-838): tờ giấy giữ nguyên khổ bảng, vuốt ngang để xem hết cột; luật chỉ áp trên màn hình, KHÔNG áp khi in (khổ A4 trừ lề vẫn hẹp hơn 768px). */}
        <div className="overflow-x-auto">
          <BomPrintTable data={data} showLoss={options.showLoss} />
        </div>
        {data.warnings.length > 0 && (
          <ul className="mt-2 list-disc pl-5 text-xs">
            {data.warnings.map((w, i) => <li key={`${w.code}-${i}`}>{'product_code' in w && w.product_code ? `${w.product_code}: ` : ''}{w.message}</li>)}
          </ul>
        )}
        <p className="mt-4 border-t pt-1 text-[9pt] text-slate-600">In lúc {printedAt}{user?.full_name ? `, người in: ${user.full_name}` : ''}</p>
      </article>
    </main>
  )
}
