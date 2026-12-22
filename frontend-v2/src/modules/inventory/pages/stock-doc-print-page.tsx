import { Layers, Printer, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'

import {
  DEFAULT_PRINT_TEMPLATE,
  PRINT_TEMPLATE_PARAM,
  PRINT_TEMPLATES,
  readCommonPrintTemplate,
  resolveCommonPrintMode,
} from '@/shared/print/print-modes'
import { appRoutes } from '@/shared/constants/app-routes'
import { labelOf, STOCK_PRINT_TEMPLATE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'
import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectLabel,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { StockPrintSheetView } from '../components/print/stock-print-sheet'
import { decodeStockPrintChoice, encodeStockPrintChoice } from '../components/print/stock-print-choice'
import { useStockDocPrint } from '../components/print/use-stock-doc-print'

/** Tham số URL mang mẫu phiếu (`StockPrintTemplate`), khác `mau` là chế độ in. */
const TEMPLATE_PARAM = 'template'

function readTemplateParam(value: string | null): number | null {
  const code = Number(value)
  return value && Number.isInteger(code) && code > 0 ? code : null
}

/**
 * Trang in phiếu kho `/print/stock-doc/:id?template=<mã>&mau=<chế độ>` (bao-CR-810 phase-02 mục 13). Đứng ngoài `ModuleLayout`
 * như mọi trang in; quyền mở trang ở `print-route-access.ts` (`stock_doc.print`).
 *
 * Một ô *Mẫu in* chia nhóm theo mẫu phiếu được phép (`templates` máy chủ gửi), mỗi nhóm ba chế độ. Công tắc *In giá* chỉ có
 * với người có quyền xem giá; mặc định theo máy chủ (mục 13.8), đổi mẫu thì về lại mặc định của mẫu mới.
 */
export function StockDocPrintPage() {
  const { id } = useParams()
  const docId = Number(id)
  const [searchParams, setSearchParams] = useSearchParams()
  const templateParam = readTemplateParam(searchParams.get(TEMPLATE_PARAM))
  const mode = readCommonPrintTemplate(searchParams.get(PRINT_TEMPLATE_PARAM))
  //  null: theo mặc định máy chủ; người in bấm công tắc thì giữ lựa chọn tới khi đổi mẫu phiếu.
  const [valueChoice, setValueChoice] = useState<{ template: number | null; on: boolean } | null>(null)
  const showValueParam = valueChoice && valueChoice.template === templateParam ? valueChoice.on : null
  const { data, isLoading, isError } = useStockDocPrint(docId, { template: templateParam, showValue: showValueParam })

  useEffect(() => {
    if (!data?.doc.code) return
    const previousTitle = document.title
    document.title = `${data.doc.doc_no || data.doc.code} - Phiếu kho`
    return () => {
      document.title = previousTitle
    }
  }, [data?.doc.code, data?.doc.doc_no])

  if (isLoading) {
    return (
      <main className="min-h-[100dvh] bg-slate-200 p-5">
        <Skeleton className="mx-auto mb-3 h-10 max-w-[210mm]" />
        <Skeleton className="mx-auto h-[280mm] max-w-[210mm] bg-white" />
      </main>
    )
  }

  if (isError || !data) {
    return (
      <ErrorState
        title="Không mở được bản in"
        description="Phiếu có thể đã bị xóa, bạn không có quyền in phiếu này, hoặc bản in phiếu kho chưa sẵn sàng."
      >
        <Button variant="outline" onClick={() => window.close()}>
          <X />
          Đóng
        </Button>
      </ErrorState>
    )
  }

  const printMode = resolveCommonPrintMode(mode)
  const valueAllowed = data.value_toggle.allowed
  const showValue = valueAllowed && (showValueParam ?? data.value_toggle.default_on)
  //  Ô chọn phải có mẫu đang in, kể cả khi máy chủ quên đưa nó vào `templates` (không thì ô chọn trống).
  const templates = data.templates.includes(data.template) ? data.templates : [data.template, ...data.templates]

  function handleChoice(value: string) {
    const choice = decodeStockPrintChoice(value)
    if (!choice) return
    const next = new URLSearchParams(searchParams)
    //  Chỉ ghi mẫu phiếu khi đổi mẫu thật: đổi chế độ của cùng mẫu giữ nguyên URL nên công tắc *In giá* giữ lựa chọn.
    if (choice.template !== data?.template) next.set(TEMPLATE_PARAM, String(choice.template))
    if (choice.mode === DEFAULT_PRINT_TEMPLATE) next.delete(PRINT_TEMPLATE_PARAM)
    else next.set(PRINT_TEMPLATE_PARAM, choice.mode)
    setSearchParams(next, { replace: true })
  }

  return (
    <main className="stock-print-root min-h-[100dvh] bg-slate-200 p-6 text-slate-950">
      <style>{PRINT_STYLES}</style>

      <div className="no-print mx-auto mb-3 flex max-w-[210mm] flex-wrap items-center gap-2">
        <Button onClick={() => window.print()}>
          <Printer />
          In / Lưu PDF
        </Button>
        <Button variant="outline" onClick={() => window.close()}>
          <X />
          Đóng
        </Button>
        {/* Phiếu nhận, phiếu hao hụt: mở bản in phiếu gửi để in cả bộ hai tờ của chuyến (mục 13.6). */}
        {data.doc.send_doc_id && data.doc.send_doc_id !== docId && (
          <Button variant="outline" asChild>
            <Link to={appRoutes.inventory.stockDocPrint(data.doc.send_doc_id)}>
              <Layers />
              In cả bộ của chuyến{data.doc.send_doc_no ? ` ${data.doc.send_doc_no}` : ''}
            </Link>
          </Button>
        )}

        <div className="ml-auto flex flex-wrap items-center gap-3">
          <label className="flex items-center gap-2 text-[13px] font-medium whitespace-nowrap">
            Mẫu in:
            <Select value={encodeStockPrintChoice(data.template, mode)} onValueChange={handleChoice}>
              <SelectTrigger className="h-9 w-[520px] max-w-full bg-card" aria-label="Mẫu in">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {templates.map((template) => (
                  <SelectGroup key={template}>
                    <SelectLabel>{labelOf(STOCK_PRINT_TEMPLATE, String(template))}</SelectLabel>
                    {PRINT_TEMPLATES.map((option) => (
                      <SelectItem key={option.value} value={encodeStockPrintChoice(template, option.value)}>
                        {templates.length > 1
                          ? `${labelOf(STOCK_PRINT_TEMPLATE, String(template))} · ${option.label}`
                          : option.label}
                      </SelectItem>
                    ))}
                  </SelectGroup>
                ))}
              </SelectContent>
            </Select>
          </label>
          {valueAllowed && (
            <label className="flex cursor-pointer items-center gap-2 text-[13px] font-medium whitespace-nowrap">
              <input
                type="checkbox"
                checked={showValue}
                onChange={(event) => setValueChoice({ template: templateParam, on: event.target.checked })}
              />
              In giá
            </label>
          )}
        </div>
      </div>

      {data.sheets.map((sheet, index) => (
        <StockPrintSheetView
          key={sheet.key}
          data={data}
          sheet={sheet}
          mode={printMode}
          showValue={showValue}
          breakAfter={index < data.sheets.length - 1}
        />
      ))}
    </main>
  )
}

/**
 * Khổ A4 dọc. Bộ hai tờ ngắt trang sau tờ 1 (`stock-print-sheet--break`). `@page { margin: 0 }` như bản in ĐMH: trình duyệt
 * không còn chỗ vẽ ngày giờ, đường dẫn vào lề giấy; lề thật nằm ở padding của tờ.
 */
const PRINT_STYLES = `
  .stock-print-sheet {
    position: relative;
    margin: 0 auto 16px;
    max-width: 210mm;
    background: #fff;
    color: #000;
    font-family: Arial, Helvetica, sans-serif;
    padding: 24px 28px;
  }
  .stock-print-watermark {
    position: absolute;
    top: 40%;
    left: 0;
    right: 0;
    text-align: center;
    font-size: 120px;
    font-weight: 700;
    font-style: italic;
    color: rgba(0, 0, 0, 0.08);
    transform: rotate(-20deg);
    pointer-events: none;
  }
  .stock-print-info { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 16px; row-gap: 2px; }
  .stock-print-table { width: 100%; border-collapse: collapse; }
  .stock-print-table th,
  .stock-print-table td {
    border: 1px solid #555;
    padding: 4px 6px;
    font-size: 11px;
    vertical-align: top;
  }
  /* Bảng rộng quá (hàm isDenseTable): thu nhỏ để không tràn lề phải của A4 dọc. Số lô dài, viết liền thì ngắt dòng trong ô. */
  .stock-print-table--dense th,
  .stock-print-table--dense td { padding: 3px; font-size: 9.5px; }
  .stock-print-table td.stock-print-lot { min-width: 64px; overflow-wrap: anywhere; }
  .stock-print-lot-expiry { font-size: 9px; white-space: nowrap; }
  .stock-print-table th { background: #eef2f6; font-weight: 700; text-align: center; }

  @media print {
    @page { size: A4 portrait; margin: 0; }
    html, body { margin: 0 !important; background: #fff !important; }
    .no-print { display: none !important; }
    .stock-print-root { padding: 0 !important; background: #fff !important; min-height: 0 !important; }
    .stock-print-sheet {
      max-width: none !important;
      margin: 0 !important;
      padding: 8mm 12mm !important;
      -webkit-box-decoration-break: clone;
      box-decoration-break: clone;
    }
    /* Dòng bảng và khối ô ký không bị cắt đôi khi sang trang. */
    .stock-print-table tr,
    .stock-print-sign { break-inside: avoid; page-break-inside: avoid; }
    .stock-print-sheet--break { break-after: page; page-break-after: always; }
  }
`
