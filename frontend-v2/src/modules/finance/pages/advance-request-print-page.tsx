import { ArrowLeft, Check, Printer, X } from 'lucide-react'
import { useEffect, useState, type CSSProperties } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { ADVANCE_PAYMENT_METHOD_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { formatMoney } from '@/shared/utils/format-money'
import { numberToVietnameseWords } from '@/shared/utils/number-to-vietnamese-words'
import { useAdvanceRequestPrintData } from '../hooks/use-advance-requests'
import type { AdvancePrintTemplate } from '../types/advance-request'

const DOTS = '............................'

function dot(value: string | undefined): string {
  return value ? value : DOTS
}

/** `yyyy-mm-dd` thành "Ngày dd tháng mm năm yyyy". */
function viDate(value: string): string {
  if (!value) return ''
  const [year, month, day] = value.split('-')
  return `Ngày ${day} tháng ${month} năm ${year}`
}

const cell: CSSProperties = { border: '1px solid #888', padding: '3px 6px', fontSize: 11, verticalAlign: 'top' }
const cellRight: CSSProperties = { ...cell, textAlign: 'right' }
const cellHead: CSSProperties = { ...cell, fontWeight: 700, textAlign: 'center', verticalAlign: 'middle', background: '#eef2f6' }
const sectionHead: CSSProperties = {
  background: '#dbe5f1',
  fontWeight: 700,
  padding: '3px 8px',
  fontSize: 11.5,
  margin: '9px 0 3px',
  border: '1px solid #c6d4e6',
}
const lbl: CSSProperties = { fontSize: 11, padding: '1px 4px' }
const hcell: CSSProperties = { border: '1px solid #888', padding: '2px 5px', fontSize: 10, lineHeight: 1.4 }

/** Ô tick vẽ bằng viền để không lệ thuộc phông ký hiệu của máy in. */
function PrintCheckbox({ checked }: { checked: boolean }) {
  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        width: 12,
        height: 12,
        border: '1px solid #000',
        marginRight: 6,
        verticalAlign: 'middle',
      }}
    >
      {checked && <Check className="size-3" strokeWidth={3} />}
    </span>
  )
}

const TEMPLATES: { value: AdvancePrintTemplate; label: string }[] = [
  { value: 'noi-bo', label: 'Mẫu Nội bộ' },
  { value: 'thue', label: 'Mẫu Thuế' },
]

/**
 * Bản in Đề nghị tạm ứng — Mẫu 001/BM/PKT, hai mẫu dùng chung một bố cục.
 *
 * Mẫu **Nội bộ** in đủ người đề nghị, chức vụ, bộ phận và tên dưới ô ký. Mẫu **Thuế** để trống bốn chỗ đó (đúng hai tệp
 * Excel công ty đang dùng: bản Thuế chỉ khác bản Nội bộ ở chỗ bỏ tên người). Mở bằng `?mau=thue` để vào thẳng mẫu Thuế.
 */
export function AdvanceRequestPrintPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const requestId = Number(id)
  const { data: req, isLoading, isError } = useAdvanceRequestPrintData(requestId)
  const [template, setTemplate] = useState<AdvancePrintTemplate>(
    searchParams.get('mau') === 'thue' ? 'thue' : 'noi-bo',
  )

  useEffect(() => {
    if (!req?.code) return
    const previousTitle = document.title
    document.title = `${req.code} - Đề nghị tạm ứng`
    return () => {
      document.title = previousTitle
    }
  }, [req?.code])

  if (isLoading) {
    return (
      <main className="min-h-[100dvh] bg-slate-200 p-5">
        <Skeleton className="mx-auto mb-3 h-10 max-w-[210mm]" />
        <Skeleton className="mx-auto h-[260mm] max-w-[210mm] bg-white" />
      </main>
    )
  }

  if (isError || !req) {
    return (
      <ErrorState
        title="Không mở được bản in"
        description="Phiếu có thể đã bị xóa, hoặc bạn không có quyền in phiếu này."
      >
        <Button variant="outline" onClick={() => navigate(appRoutes.finance.advanceRequests)}>
          <ArrowLeft />
          Về danh sách
        </Button>
      </ErrorState>
    )
  }

  const company = req.company ?? {}
  const internal = template === 'noi-bo'
  const isTransfer = req.payment_method === ADVANCE_PAYMENT_METHOD_CODE.TRANSFER
  const supplier = req.supplier_name || req.supplier_code
  const signers = [
    { role: 'Giám đốc', name: '' },
    { role: 'KT trưởng/TP.Kế toán', name: '' },
    { role: 'TP/Trưởng bộ phận duyệt', name: internal ? req.dept_manager : '' },
    { role: 'Người lập phiếu', name: internal ? req.created_by_name : '' },
  ]

  return (
    <main className="pr-print-root min-h-[100dvh] bg-slate-200 p-4 text-slate-950">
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
        <div className="ml-auto inline-flex overflow-hidden rounded-md border bg-background">
          {TEMPLATES.map((tab) => (
            <button
              key={tab.value}
              type="button"
              onClick={() => setTemplate(tab.value)}
              className={cn(
                'px-4 py-1.5 text-sm font-medium transition-colors',
                template === tab.value
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-background text-muted-foreground hover:bg-accent hover:text-accent-foreground',
              )}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div
        className="pr-print-doc"
        style={{ margin: '0 auto', maxWidth: '210mm', background: '#fff', padding: '24px 30px', fontFamily: 'Arial, sans-serif', color: '#000' }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div style={{ fontWeight: 700, fontSize: 13 }}>Mã đơn vị: {company.name || ''}</div>
          <table style={{ borderCollapse: 'collapse', width: 150, tableLayout: 'fixed' }}>
            <tbody>
              <tr>
                <td style={{ ...hcell, fontWeight: 600, whiteSpace: 'nowrap' }}>Mẫu</td>
                <td style={hcell}>001/BM/PKT</td>
              </tr>
              <tr>
                <td style={{ ...hcell, fontWeight: 600, whiteSpace: 'nowrap' }}>Phiên bản</td>
                <td style={hcell}>062025</td>
              </tr>
              <tr>
                <td style={{ ...hcell, fontWeight: 600, whiteSpace: 'nowrap' }}>Ngày update</td>
                <td style={hcell}>17/6/2025</td>
              </tr>
            </tbody>
          </table>
        </div>

        <h2 style={{ textAlign: 'center', fontSize: 17, margin: '10px 0 2px' }}>ĐỀ NGHỊ TẠM ỨNG</h2>
        <div style={{ textAlign: 'center', fontSize: 12 }}>Số: {req.code}</div>
        <div style={{ textAlign: 'center', fontSize: 12, marginBottom: 4 }}>{viDate(req.request_date)}</div>

        <div style={sectionHead}>THÔNG TIN CHUNG</div>
        <div style={{ lineHeight: 1.55 }}>
          <div style={lbl}>
            <b>Người đề nghị tạm ứng:</b> {internal ? req.created_by_name : ''}
          </div>
          <div style={lbl}>
            <b>Chức vụ:</b> {internal ? dot(req.created_by_position) : ''}
          </div>
          <div style={lbl}>
            <b>Hiện công tác tại bộ phận:</b> {internal ? dot(req.created_by_dept) : ''}
          </div>
          <div style={lbl}>
            <b>Trưởng phòng ban/bộ phận:</b> {internal ? dot(req.dept_manager) : ''}
          </div>
        </div>

        <div style={sectionHead}>NỘI DUNG TẠM ỨNG</div>
        <div style={{ lineHeight: 1.55, marginBottom: 4 }}>
          <div style={lbl}>
            <b>Đối tượng:</b> {supplier}
          </div>
          <div style={lbl}>
            <b>Đơn mua hàng:</b> {req.po_code}
          </div>
          <div style={lbl}>
            <b>Nội dung:</b> {req.content}
          </div>
        </div>

        <table style={{ width: '100%', borderCollapse: 'collapse', tableLayout: 'fixed' }}>
          <colgroup>
            <col style={{ width: '6%' }} />
            <col style={{ width: '30%' }} />
            <col style={{ width: '30%' }} />
            <col style={{ width: '18%' }} />
            <col style={{ width: '16%' }} />
          </colgroup>
          <thead>
            <tr>
              <td style={cellHead}>STT</td>
              <td style={cellHead}>Hàng hóa của đơn</td>
              <td style={cellHead}>Diễn giải khoản chi</td>
              <td style={cellHead}>Số tiền tạm ứng</td>
              <td style={cellHead}>Ghi chú</td>
            </tr>
          </thead>
          <tbody>
            {req.lines.map((line, index) => (
              <tr key={line.id}>
                <td style={{ ...cell, textAlign: 'center' }}>{index + 1}</td>
                <td style={cell}>{line.po_item_id ? line.product_name || line.product_code : 'Cả đơn hàng'}</td>
                <td style={cell}>{line.description}</td>
                <td style={cellRight}>{formatMoney(line.amount)}</td>
                <td style={cell}>{line.note}</td>
              </tr>
            ))}
            <tr>
              <td style={{ ...cell, fontWeight: 700, textAlign: 'center' }} colSpan={3}>
                Cộng
              </td>
              <td style={{ ...cellRight, fontWeight: 700 }}>{formatMoney(req.total)}</td>
              <td style={cell} />
            </tr>
          </tbody>
        </table>

        <div style={{ ...lbl, marginTop: 6 }}>
          <b>Số tiền tạm ứng:</b> {formatMoney(req.total)} vnđ
        </div>
        <div style={lbl}>
          <i>(Số tiền bằng chữ: {numberToVietnameseWords(req.total)})</i>
        </div>
        <div style={lbl}>
          <b>Ghi chú (nếu có):</b> {req.note}
        </div>

        <div style={sectionHead}>HÌNH THỨC TẠM ỨNG</div>
        <div style={{ display: 'flex', fontSize: 11, lineHeight: 1.55 }}>
          <div style={{ width: '40%', paddingRight: 8 }}>
            <div style={lbl}>
              <PrintCheckbox checked={!isTransfer} />
              Tiền mặt
            </div>
            <div style={lbl}>
              <PrintCheckbox checked={isTransfer} />
              Chuyển khoản
            </div>
          </div>
          <div style={{ width: '60%' }}>
            <div style={{ ...lbl, fontWeight: 700 }}>Thông tin chuyển khoản:</div>
            <div style={lbl}>
              <b>Tên TK thụ hưởng:</b> {isTransfer ? dot(req.bank_account_name) : DOTS}
            </div>
            <div style={lbl}>
              <b>Số TK thụ hưởng:</b> {isTransfer ? dot(req.bank_account_no) : DOTS}
            </div>
            <div style={lbl}>
              <b>Ngân hàng/CN:</b> {isTransfer ? dot(req.bank_name) : DOTS}
            </div>
          </div>
        </div>

        <div style={sectionHead}>XÉT DUYỆT</div>
        <div style={{ display: 'flex', justifyContent: 'space-around', textAlign: 'center', fontSize: 11, marginTop: 6 }}>
          {signers.map((signer) => (
            <div key={signer.role} style={{ flex: 1 }}>
              <b>{signer.role}</b>
              <div style={{ fontStyle: 'italic', fontSize: 10 }}>(Ký, ghi rõ họ tên)</div>
              <div style={{ height: 44 }} />
              <div style={{ fontWeight: 700, minHeight: 14 }}>{signer.name}</div>
            </div>
          ))}
        </div>

        <div style={sectionHead}>HỒ SƠ ĐÍNH KÈM</div>
        <div style={{ fontSize: 11, padding: '2px 8px', lineHeight: 1.5 }}>
          {[1, 2, 3].map((index) => (
            <div key={index}>{index}. ............................................</div>
          ))}
        </div>

        <div style={{ marginTop: 12, fontSize: 11 }}>
          <div style={{ display: 'flex', textAlign: 'center', fontWeight: 700 }}>
            <div style={{ width: '24%' }} />
            {['KT Thanh toán', 'KT Công nợ'].map((role) => (
              <div key={role} style={{ flex: 1 }}>
                {role}
                <div style={{ fontStyle: 'italic', fontSize: 10, fontWeight: 400 }}>(Thời gian, ký tên)</div>
              </div>
            ))}
          </div>
          {['Nhận hồ sơ:', 'Chứng từ hạch toán:', 'Hồ sơ trả về:'].map((role) => (
            <div key={role} style={{ display: 'flex', alignItems: 'flex-end', marginTop: 9 }}>
              <div style={{ width: '24%', fontWeight: 700, whiteSpace: 'nowrap' }}>{role}</div>
              <div style={{ flex: 1, borderBottom: '1px solid #000', margin: '0 10px' }} />
              <div style={{ flex: 1, borderBottom: '1px solid #000', margin: '0 10px' }} />
            </div>
          ))}
        </div>
      </div>
    </main>
  )
}

const PRINT_STYLES = `
  @media print {
    @page { size: A4 portrait; margin: 12mm; }
    html, body { margin: 0 !important; background: #fff !important; }
    .no-print { display: none !important; }
    .pr-print-root { padding: 0 !important; background: #fff !important; min-height: 0 !important; }
    .pr-print-doc { max-width: none !important; padding: 0 !important; }
  }
`
