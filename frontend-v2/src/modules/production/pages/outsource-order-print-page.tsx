import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, Printer } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import type { PaginatedResult } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import { useOutsourceOrder } from '../hooks/use-outsource-orders'
import type { OutsourceOrder } from '../types/outsource-order'
import { buildSupplierOrderSheet } from '../utils/supplier-order-sheet'

/** Mã thành phẩm → tên pháp lý (cột "Tên pháp lý HH" của danh mục). Khóa riêng một chỗ dùng: không ai làm mất hiệu lực từ ngoài. */
const legalNameKey = (code: string) => ['production', 'products', 'legal-name', code] as const

function useLegalName(code: string, enabled: boolean) {
  return useQuery({
    queryKey: legalNameKey(code),
    queryFn: async () => {
      const res = await apiGet<PaginatedResult<{ code: string; legal_name?: string }>>('/api/products', {
        params: { page: 1, page_size: 10, search: code },
      })
      return res.items.find((p) => p.code === code)?.legal_name ?? ''
    },
    enabled: enabled && !!code,
    staleTime: 5 * 60_000,
  })
}

/**
 * Bản in *Đơn đặt hàng sản xuất* gửi NCC gia công (đứng NGOÀI khung phân hệ như mọi trang in). Chỉ in thứ NCC cần để sản xuất:
 * NCC, ngày, thành phẩm, tên pháp lý, dòng công thức, màu, ĐVT, quy cách thùng, số thùng, tổng SL gồm mẫu, hạn giao, danh sách
 * vật tư (chai / nắp / nhãn / thùng…). KHÔNG in cột nội bộ: giá, ghi chú nội bộ, diễn giải tiến độ, đơn sản xuất / khách hàng.
 *
 * Trang tự gác `outsource_order.print` (đường in này nằm dưới `/production/...` nên không đi bảng `PRINT_ROUTE_ACCESS` vốn
 * chỉ nhận đường `/print/...`). Backend vẫn là chốt chặn: `GET /api/outsource-orders/{id}` gác quyền đọc + phạm vi.
 */
export function OutsourceOrderPrintPage() {
  const { can } = usePermission()
  if (!can('outsource_order', 'print')) {
    return (
      <ErrorState
        fullScreen
        code="403"
        title="Không có quyền mở bản in"
        description="Tài khoản của bạn chưa được cấp quyền in đơn đặt hàng gửi NCC gia công."
        detail="Cần quyền outsource_order:print"
      >
        <Button asChild>
          <Link to={appRoutes.production.outsourceOrders}>Về danh sách lệnh gia công</Link>
        </Button>
      </ErrorState>
    )
  }
  return <OutsourceOrderPrintContent />
}

function OutsourceOrderPrintContent() {
  const { id } = useParams()
  const orderId = Number(id ?? 0)
  const { can } = usePermission()
  const { data: order, isLoading, isError } = useOutsourceOrder(orderId)
  const { data: legalName } = useLegalName(order?.product_code ?? '', can('product', 'read'))

  return (
    <div className="mx-auto w-full max-w-[820px] p-4 print:max-w-none print:p-0">
      <div className="mb-4 flex items-center gap-2 print:hidden">
        <Button type="button" onClick={() => window.print()} disabled={!order}>
          <Printer className="size-4" />
          In
        </Button>
        <Button type="button" variant="outline" asChild>
          <Link to={appRoutes.production.outsourceOrderDetail(orderId)}>
            <ArrowLeft className="size-4" />
            Về lệnh gia công
          </Link>
        </Button>
      </div>
      {isLoading && <Skeleton className="h-96" />}
      {(isError || (!isLoading && !order)) && <p className="text-sm text-destructive">Không tải được lệnh gia công.</p>}
      {order && <SupplierOrderSheet order={order} legalName={legalName ?? ''} />}
    </div>
  )
}

function SupplierOrderSheet({ order, legalName }: { order: OutsourceOrder; legalName: string }) {
  const sheet = buildSupplierOrderSheet(order, legalName)
  const cell = 'border border-black px-2 py-1 align-top'
  return (
    <article className="bg-white p-8 text-[13px] leading-relaxed text-black shadow print:p-0 print:shadow-none">
      <header className="mb-4 flex items-start justify-between gap-4">
        <div className="font-semibold uppercase">{sheet.companyName}</div>
        <div className="text-right text-xs">
          <div>
            Số: <span className="font-semibold">{sheet.code}</span>
          </div>
          <div>Ngày: {sheet.orderDate}</div>
        </div>
      </header>
      <h1 className="mb-1 text-center text-lg font-bold uppercase">Đơn đặt hàng sản xuất</h1>
      <p className="mb-4 text-center text-xs italic">(Gửi nhà cung cấp gia công)</p>
      <p className="mb-3">
        Kính gửi: <span className="font-semibold">{sheet.supplierName}</span>
      </p>
      <p className="mb-2">Đề nghị Quý đơn vị sản xuất gia công mặt hàng sau:</p>

      <table className="mb-4 w-full border-collapse">
        <tbody>
          <SheetRow label="Mã thành phẩm" value={sheet.productCode} cell={cell} />
          <SheetRow label="Tên thành phẩm" value={sheet.productName} cell={cell} />
          <SheetRow label="Tên pháp lý" value={sheet.legalName} cell={cell} />
          <SheetRow label="Dòng công thức" value={sheet.formula} cell={cell} />
          <SheetRow label="Màu" value={sheet.color} cell={cell} />
          <SheetRow label="Đơn vị tính" value={sheet.unit} cell={cell} />
          <SheetRow label="Quy cách thùng" value={sheet.cartonSpec} cell={cell} />
          <SheetRow label="Số thùng" value={sheet.cartons} cell={cell} />
          <SheetRow label="Tổng SL (gồm mẫu)" value={sheet.totalQty} cell={cell} />
          <SheetRow label="Hạn giao hàng" value={sheet.dueDate} cell={cell} />
        </tbody>
      </table>

      <h2 className="mb-1 font-semibold">Vật tư bao bì</h2>
      <table className="mb-6 w-full border-collapse">
        <thead>
          <tr className="text-left">
            <th className={cell}>#</th>
            <th className={cell}>Loại</th>
            <th className={cell}>Mã</th>
            <th className={cell}>Tên vật tư</th>
            <th className={cell}>ĐVT</th>
            <th className={cn(cell, 'text-right')}>SL cần</th>
            <th className={cell}>Nguồn cấp</th>
          </tr>
        </thead>
        <tbody>
          {sheet.materials.length === 0 ? (
            <tr>
              <td className={cell} colSpan={7}>
                Chưa có định mức vật tư.
              </td>
            </tr>
          ) : (
            sheet.materials.map((m, i) => (
              <tr key={m.code}>
                <td className={cell}>{i + 1}</td>
                <td className={cell}>{m.role}</td>
                <td className={cell}>{m.code}</td>
                <td className={cell}>{m.name}</td>
                <td className={cell}>{m.unit}</td>
                <td className={cn(cell, 'text-right')}>{m.qty}</td>
                <td className={cell}>{m.source}</td>
              </tr>
            ))
          )}
        </tbody>
      </table>

      <footer className="grid grid-cols-2 gap-8 text-center">
        <div>
          <div className="font-semibold">Đại diện nhà cung cấp</div>
          <div className="text-xs italic">(Ký, ghi rõ họ tên)</div>
        </div>
        <div>
          <div className="font-semibold">Đại diện {sheet.companyName || 'bên đặt hàng'}</div>
          <div className="text-xs italic">(Ký, ghi rõ họ tên)</div>
        </div>
      </footer>
    </article>
  )
}

function SheetRow({ label, value, cell }: { label: string; value: string; cell: string }) {
  return (
    <tr>
      <th className={cn(cell, 'w-48 text-left font-medium')}>{label}</th>
      <td className={cell}>{value}</td>
    </tr>
  )
}
