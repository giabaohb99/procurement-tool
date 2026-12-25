import { ArrowLeft } from 'lucide-react'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { StockLotDialog } from '../components/stock-lot-dialog'
import { StockReportPicker } from '../components/stock-report-picker'
import { StockReportSummary } from '../components/stock-report-summary'
import { StockReportExportButton, StockReportTable } from '../components/stock-report-table'
import { useStockReportView } from '../hooks/use-stock-report-view'
import type { StockReportRow } from '../types/stock-report'
import { LEDGER_REPORT_CODE } from '../utils/stock-report-params'

/** Báo cáo lô và hạn dùng: bấm dòng mở chi tiết lô (thiết kế lô 08 mục 3.5, thay màn Lô riêng). */
const LOT_REPORT_CODE = 'KB05'

function lotIdOf(item: StockReportRow): number | null {
  return typeof item.lot_id === 'number' && item.lot_id > 0 ? item.lot_id : null
}

/** M6. Một báo cáo kho theo mã trên đường dẫn `/inventory/reports/:code`. */
export function StockReportPage() {
  //  Mã báo cáo so không phân biệt hoa thường (máy chủ cũng `upper()`): gõ tay `/inventory/reports/kb03` vẫn mở được.
  const code = (useParams().code ?? '').toUpperCase()
  return <StockReportView key={code} code={code} />
}

/** M5. Sổ giao dịch = báo cáo KB02 mở sẵn, có mục menu riêng (mục 2 tệp 05). */
export function StockLedgerPage() {
  return <StockReportView code={LEDGER_REPORT_CODE} />
}

/**
 * Màn chung của báo cáo kho (bao-CR-810, mục 7, 8 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`).
 *
 * Bộ lọc và thứ tự nằm trên đường dẫn; *Xuất Excel* gửi đúng bộ lọc và thứ tự đang xem. Phần bảng dùng chung với tab Sổ
 * giao dịch của màn chi tiết kho (`StockReportTable` + `useStockReportView`).
 */
function StockReportView({ code }: { code: string }) {
  const view = useStockReportView(code)
  const description = view.meta?.description
  const [lotId, setLotId] = useState<number | null>(null)
  const lotReport = code === LOT_REPORT_CODE

  return (
    //  Khung cuộn được, bảng giữ chiều cao tối thiểu: khối tóm tắt, ô lọc dài từng bóp bảng còn 1-2 dòng ở 1440 x 1000 và
    //  1024 x 768 (soát 21/12). Bảng vẫn có tiêu đề dính và thanh trang ở đáy khung bảng.
    <PageContainer fill className="overflow-y-auto max-md:h-auto">
      <PageHeader
        title={view.title}
        description={description ? <span className="max-md:hidden">{description}</span> : undefined}
        actions={
          <>
            <Button asChild type="button" variant="outline">
              <Link to={appRoutes.inventory.stockReports}>
                <ArrowLeft className="size-4" />
                <span className="max-md:sr-only">Tổng quan</span>
              </Link>
            </Button>
            <HelpArticleButton article="stockReport" />
            <StockReportPicker currentCode={code} />
            <StockReportExportButton view={view} />
          </>
        }
      />
      <StockReportSummary view={view} />
      <StockReportTable
        view={view}
        fillHeight
        className="min-h-[30rem] shrink-0 grow md:min-h-[32rem]"
        onOpenRow={lotReport ? (item) => setLotId(lotIdOf(item)) : undefined}
        canOpenRow={lotReport ? (item) => lotIdOf(item) !== null : undefined}
      />
      {lotReport && <StockLotDialog lotId={lotId} onClose={() => setLotId(null)} />}
    </PageContainer>
  )
}
