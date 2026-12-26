import { ArrowLeft, Download, Printer, X } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useAuthStore } from '@/core/auth/auth-store'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { downloadReceivingList } from '../api/production-order-api'
import { useReceivingList } from '../hooks/use-production-orders'
import { MockApiError } from '../mock/mock-util'
import type { ReceivingListItem } from '../types/production-order'
import { formatQty } from '../utils/format-qty'

const PRINT_STYLES = `
@page { size: A4 landscape; margin: 10mm; }
.picking-sheet { font-size: 10pt; color: #111; }
.picking-sheet thead { display: table-header-group; }
.picking-sheet tr { break-inside: avoid; }
@media print {
  body { background: #fff !important; }
  .picking-root { background: #fff !important; padding: 0 !important; }
  .picking-sheet { box-shadow: none !important; margin: 0 !important; max-width: none !important; padding: 0 !important; }
}`

const NUMBER_KEYS = new Set(['cartons', 'loose', 'total'])

function cell(item: ReceivingListItem, key: string): string {
  const value = item[key as keyof ReceivingListItem]
  if (key === 'latest_mfg_date') return formatDate(value as string | null)
  if (NUMBER_KEYS.has(key)) return formatQty(value as number | string)
  return value == null ? '' : String(value)
}

/**
 * M11 trang in *Danh sách hàng cần nhận* (thiết kế mẫu in mục 7, bản 0.5): đứng ngoài khung, cổng quyền
 * `production_order.print` ở `print-route-access.ts`. Đọc `receiving-list?format=json`; mọi số do máy chủ tính (không tính
 * hàng mẫu, plan điều 43), màn không cộng lại. Nút phụ tải tệp Excel cùng nội dung.
 */
export function ProductionOrderPickingListPrintPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const orderId = /^\d+$/.test(id ?? '') ? Number(id) : 0
  const { data, isLoading, isError } = useReceivingList(orderId)
  const user = useAuthStore((s) => s.user)
  const printedAt = useMemo(() => formatDateTime(new Date()), [])
  const [downloading, setDownloading] = useState(false)

  useEffect(() => {
    if (!data?.header.so_don) return
    const previous = document.title
    document.title = `${data.header.so_don} - Danh sách hàng cần nhận`
    return () => {
      document.title = previous
    }
  }, [data?.header.so_don])

  const download = async () => {
    if (!data || downloading) return
    setDownloading(true)
    try {
      await downloadReceivingList(orderId, data.header.so_don)
    } catch (error) {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    } finally {
      setDownloading(false)
    }
  }

  if (isLoading) {
    return (
      <main className="min-h-[100dvh] bg-slate-200 p-5">
        <Skeleton className="mx-auto mb-3 h-10 max-w-[297mm]" />
        <Skeleton className="mx-auto h-[180mm] max-w-[297mm] bg-white" />
      </main>
    )
  }
  if (orderId === 0 || isError || !data) {
    return (
      <ErrorState title="Không mở được bản in" description="Đơn có thể đã bị xóa, hoặc bạn không có quyền in đơn này.">
        <Button variant="outline" onClick={() => void navigate(appRoutes.production.orders)}>
          <ArrowLeft /> Về danh sách đơn
        </Button>
      </ErrorState>
    )
  }

  const { header, columns, items } = data
  return (
    <main className="picking-root min-h-[100dvh] bg-slate-200 p-4 text-slate-950 [@media_screen_and_(max-width:767px)]:p-2">
      <style>{PRINT_STYLES}</style>
      <div className="mx-auto mb-3 flex max-w-[297mm] flex-wrap items-center gap-2 print:hidden">
        <Button onClick={() => window.print()}>
          <Printer /> In / Lưu PDF
        </Button>
        <Button variant="outline" disabled={downloading} onClick={() => void download()}>
          <Download /> Tải tệp Excel
        </Button>
        <Button variant="outline" onClick={() => window.close()}>
          <X /> Đóng
        </Button>
      </div>
      <article className="picking-sheet mx-auto max-w-[297mm] bg-white p-[10mm] shadow [@media_screen_and_(max-width:767px)]:p-3">
        <h1 className="mb-3 text-center text-lg font-bold uppercase">Danh sách hàng hóa cần nhận</h1>
        <dl className="mb-3 grid grid-cols-1 gap-x-6 gap-y-1 text-sm sm:grid-cols-2 print:grid-cols-2 [&_dt]:whitespace-nowrap">
          <div className="flex gap-2">
            <dt>Số đơn:</dt>
            <dd className="font-semibold">{header.so_don}</dd>
          </div>
          <div className="flex gap-2">
            <dt>Nơi gia công:</dt>
            <dd className="font-semibold">{header.noi_gia_cong}</dd>
          </div>
          <div className="flex gap-2">
            <dt>Ngày in:</dt>
            {/* Máy chủ trả sẵn dd/mm/yyyy; chuỗi ISO (bản mock cũ) mới cần định dạng. */}
            <dd>{/^\d{4}-\d{2}-\d{2}/.test(header.ngay_in) ? formatDate(header.ngay_in) : header.ngay_in}</dd>
          </div>
          <div className="flex gap-2">
            <dt>Biển số xe:</dt>
            <dd className="min-w-32 border-b border-dotted border-slate-400">{header.bien_so}</dd>
          </div>
          <div className="flex gap-2">
            <dt>Tài xế:</dt>
            <dd className="min-w-32 border-b border-dotted border-slate-400">{header.tai_xe}</dd>
          </div>
        </dl>
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-xs">
            <thead>
              <tr>
                {columns.map((column) => (
                  <th key={column.key} className="border border-slate-500 px-2 py-1 text-left">
                    {column.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {items.length === 0 ? (
                <tr>
                  <td colSpan={columns.length} className="border border-slate-500 px-2 py-3 text-center text-slate-600">
                    Không còn hàng nào ở kho nơi gia công cần nhận về.
                  </td>
                </tr>
              ) : (
                items.map((item) => (
                  <tr key={item.stt}>
                    {columns.map((column) => (
                      <td
                        key={column.key}
                        className={`border border-slate-500 px-2 py-1 ${NUMBER_KEYS.has(column.key) ? 'text-right tabular-nums' : ''}`}
                      >
                        {cell(item, column.key)}
                      </td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        <div className="mt-8 grid grid-cols-2 gap-6 text-center text-sm [break-inside:avoid] [break-before:avoid]">
          <div>
            Người giao
            <p className="text-xs text-slate-600">(ký, ghi rõ họ tên)</p>
          </div>
          <div>
            Người nhận
            <p className="text-xs text-slate-600">(ký, ghi rõ họ tên)</p>
          </div>
        </div>
        <p className="mt-6 border-t pt-1 text-[9pt] text-slate-600">
          In lúc {printedAt}
          {user?.full_name ? `, người in: ${user.full_name}` : ''}
        </p>
      </article>
    </main>
  )
}
