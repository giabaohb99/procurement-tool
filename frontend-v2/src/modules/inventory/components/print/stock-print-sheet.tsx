import { PrintSignatureBox } from '@/shared/print/print-signature-box'
import type { PrintMode } from '@/shared/print/print-modes'
import { STOCK_PRINT_TEMPLATE_CODE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { numberToVietnameseWords } from '@/shared/utils/number-to-vietnamese-words'
import { cn } from '@/shared/utils/cn'
import {
  applyCellsMode,
  buildColumnTotals,
  buildDateLine,
  buildInfoGroups,
  buildNumberLine,
  buildSheetColumns,
  buildSignDateLine,
  buildSourceLine,
  buildSubtitle,
  hasAmountInWords,
  isDenseTable,
  lotExpiryNote,
  readLineValue,
  type PrintColumnView,
} from './apply-stock-print-mode'
import type { StockDocPrint, StockPrintSheet } from './stock-print-types'

interface StockPrintSheetViewProps {
  data: StockDocPrint
  sheet: StockPrintSheet
  mode: PrintMode
  showValue: boolean
  /** Tờ không phải tờ cuối: ngắt trang sau tờ (bộ hai tờ, mục 13.6). */
  breakAfter: boolean
}

/** Cột canh trái; cột số canh phải. */
const TEXT_KINDS: ReadonlySet<PrintColumnView['kind']> = new Set(['text', 'date', 'condition'])

function formatCell(column: PrintColumnView, value: unknown): string {
  if (value === null || value === undefined || value === '') return ''
  switch (column.kind) {
    case 'qty':
      return formatQuantity(value as number | string)
    case 'price':
      return formatUnitPrice(value as number | string)
    case 'money':
      return formatMoney(value as number | string)
    case 'date':
      return formatDate(value as string)
    default:
      return String(value)
  }
}

/**
 * Tiền bằng chữ; số âm (phiếu điều chỉnh giảm, phiếu hủy) đọc *Âm ...* thay cho *Không đồng*. Âm dưới nửa đồng làm tròn về 0
 * thì đọc *Không đồng*, không phải *Âm không đồng*.
 */
function amountInWords(amount: number): string {
  if (Math.round(amount) >= 0) return numberToVietnameseWords(Math.max(amount, 0))
  const words = numberToVietnameseWords(-amount)
  return `Âm ${words.charAt(0).toLowerCase()}${words.slice(1)}`
}

function formatTotal(column: PrintColumnView, value: number | null): string {
  if (value === null) return ''
  return column.kind === 'money' ? formatMoney(value) : formatQuantity(value)
}

/**
 * Một tờ in phiếu kho (phase-02 mục 13.4 đến 13.7). Đầu trang công ty theo khối đầu trang bản in ĐMH (tên in đậm, *Địa chỉ*,
 * *Mã số thuế*), không có dòng *Đơn vị*; thương hiệu chỉ ở cột từng dòng khi phiếu có dòng đổi.
 */
export function StockPrintSheetView({ data, sheet, mode, showValue, breakAfter }: StockPrintSheetViewProps) {
  const { company, doc } = data
  const columns = buildSheetColumns(sheet, {
    template: data.template,
    mode,
    showValue,
    hasBrandChange: data.has_brand_change,
  })
  const totals = buildColumnTotals(sheet, columns)
  const firstTotal = totals.findIndex((value, index) => value !== null || columns[index]?.kind === 'qty')
  const labelSpan = firstTotal > 0 ? firstTotal : columns.length
  const cells = applyCellsMode(sheet.signature_cells, mode)
  const subtitle = buildSubtitle(sheet, mode)
  const infoGroups = buildInfoGroups(data, sheet, mode)
  const isExpense = data.template === STOCK_PRINT_TEMPLATE_CODE.EXPENSE_REQUEST

  return (
    <article
      className={cn('stock-print-sheet', breakAfter && 'stock-print-sheet--break')}
      data-sheet={sheet.key}
      aria-label={sheet.title}
    >
      {doc.is_draft && (
        <div className="stock-print-watermark" aria-hidden="true">
          NHÁP
        </div>
      )}

      <header className="flex items-start justify-between gap-4">
        <div>
          <p className="text-[14px] font-bold">{company.name}</p>
          {company.address && <p className="text-[11px]">Địa chỉ: {company.address}</p>}
          {company.tax_code && <p className="text-[11px]">Mã số thuế: {company.tax_code}</p>}
        </div>
        <div className="shrink-0 text-right text-[12px]">
          {isExpense && (
            <>
              <p>Phiên bản: 01</p>
              <p>Ngày update: ....../....../........</p>
            </>
          )}
          <p>
            Số: <b>{buildNumberLine(data, sheet, mode)}</b>
          </p>
          <p>{buildDateLine(data, sheet)}</p>
        </div>
      </header>

      {doc.is_cancelled && (
        <p
          className="mx-auto mt-3 w-fit border-2 border-black px-4 py-0.5 text-center text-[16px] font-bold tracking-widest"
          role="note"
        >
          ĐÃ HỦY
        </p>
      )}
      <h1 className="mt-3 text-center text-[18px] font-bold uppercase">{sheet.title}</h1>
      {subtitle && <p className="text-center text-[12px] italic">{subtitle}</p>}
      {doc.is_draft && (
        <p className="text-center text-[12px] italic">Phiếu chưa xác nhận, số lượng và giá là tạm tính</p>
      )}

      <div className="mt-3 space-y-2 text-[12px]">
        {infoGroups.map((group, groupIndex) => (
          <section key={group.title ?? groupIndex}>
            {group.title && <p className="font-bold">{group.title}</p>}
            <dl className="stock-print-info">
              {group.rows.map((row) => (
                <div key={row.label} className={cn('flex gap-1', row.wide && 'col-span-2')}>
                  <dt className="shrink-0 whitespace-nowrap">{row.label}:</dt>
                  <dd className="font-medium">{row.value}</dd>
                </div>
              ))}
            </dl>
          </section>
        ))}
      </div>

      <table className={cn('stock-print-table mt-3', isDenseTable(columns) && 'stock-print-table--dense')}>
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column.key}>{column.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sheet.lines.map((line) => (
            <tr key={line.no}>
              {columns.map((column) => (
                <td
                  key={column.key}
                  className={cn(!TEXT_KINDS.has(column.kind) && 'text-right', column.key === 'lot_no' && 'stock-print-lot')}
                >
                  {formatCell(column, readLineValue(line, column.key))}
                  {column.key === 'lot_no' && lotExpiryNote(line, data.template) && (
                    <div className="stock-print-lot-expiry">{lotExpiryNote(line, data.template)}</div>
                  )}
                </td>
              ))}
            </tr>
          ))}
          {firstTotal >= 0 && (
            <tr className="font-bold">
              <td colSpan={labelSpan} className="text-center">
                Tổng cộng
              </td>
              {columns.slice(labelSpan).map((column, index) => (
                <td key={column.key} className="text-right">
                  {formatTotal(column, totals[labelSpan + index] ?? null)}
                </td>
              ))}
            </tr>
          )}
        </tbody>
      </table>

      <div className="mt-2 space-y-1 text-[12px]">
        {hasAmountInWords(columns, sheet, data.template) && (
          <p>
            Tổng số tiền (viết bằng chữ): <i>{amountInWords(Number(sheet.total_amount))}</i>
          </p>
        )}
        <p>Số chứng từ gốc kèm theo: {buildSourceLine(data)}</p>
        {/* Ô *Ghi chú in trên phiếu* của màn phiếu; không nhãn để khỏi lẫn với dòng *Ghi chú* (ghi chú phiếu) ở đầu tờ. */}
        {doc.print_note && <p className="italic">{doc.print_note}</p>}
      </div>

      <div className="stock-print-sign">
        <p className="mt-3 text-right text-[12px] italic">{buildSignDateLine(data, sheet)}</p>
        {isExpense && <p className="mt-1 text-center text-[12px] font-bold">XÉT DUYỆT</p>}
        <div
          className="mt-1 grid gap-2 text-[12px]"
          style={{ gridTemplateColumns: `repeat(${Math.max(cells.length, 1)}, minmax(0, 1fr))` }}
        >
          {cells.map((cell) => (
            <div key={cell.key} data-cell={cell.key}>
              <PrintSignatureBox
                title={cell.role}
                hint="(Ký, họ tên)"
                signature={cell.signature}
                name={cell.name}
              />
            </div>
          ))}
        </div>
      </div>

      {sheet.footer_line && <p className="mt-3 text-[11.5px] italic">{sheet.footer_line}</p>}
    </article>
  )
}
