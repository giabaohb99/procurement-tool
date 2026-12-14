import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowRightLeft, TriangleAlert } from 'lucide-react'
import { toast } from 'sonner'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { stockDocApi } from '../api/stock-doc-api'
import { useStockDocAvailability } from '../hooks/use-stock-docs'

interface StockDocShortageProps {
  docId: number
  /** Chỉ hỏi máy chủ khi phiếu có chiều xuất và chưa ghi sổ / hủy. */
  enabled: boolean
  /** Có quyền lập phiếu thì mới hiện nút lập phiếu chuyển công ty. */
  canCreate: boolean
}

/**
 * Cảnh báo thiếu tồn theo công ty sở hữu (chốt 01/12/2026). Các công ty trong tập đoàn dùng chung kho nhưng tồn và giá vốn
 * tách theo công ty: công ty sở hữu thiếu hàng thì gợi ý các công ty cùng kho đang có, bấm là lập phiếu chuyển công ty nháp
 * (số thiếu, giá vốn của công ty chuyển đi) rồi mở phiếu đó để sửa giá kèm lý do nếu cần và trình duyệt.
 */
export function StockDocShortage({ docId, enabled, canCreate }: StockDocShortageProps) {
  const navigate = useNavigate()
  const { data } = useStockDocAvailability(docId, enabled)
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  if (!enabled || !data?.short) return null

  const transfer = async (companyId: number) => {
    if (busyRef.current) return
    busyRef.current = true
    setBusy(true)
    try {
      const created = await stockDocApi.companyTransfer(docId, companyId)
      toast.success(`Đã lập phiếu chuyển công ty ${created.code}`)
      navigate(appRoutes.inventory.stockDocDetail(created.id))
    } catch {
      //  Câu lỗi của máy chủ đã được lớp gọi API báo.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  const sourceIds = [...new Set(data.lines.flatMap((ln) => ln.sources.map((s) => s.company_id)))]
  const sourceName = (id: number) =>
    data.lines.flatMap((ln) => ln.sources).find((s) => s.company_id === id)?.company_name ?? ''

  return (
    <Card className="gap-3 border-warning/50 bg-warning/5 p-5" data-testid="stock-doc-shortage">
      <div className="flex items-center gap-2 font-medium">
        <TriangleAlert className="size-4 text-warning" />
        Thiếu tồn của {data.company_name || 'công ty sở hữu'} ở kho {data.warehouse_code}
      </div>
      <p className="text-sm text-muted-foreground">
        Tồn và giá vốn tính riêng từng công ty. Phiếu này chưa trình được cho tới khi công ty sở hữu đủ hàng: chuyển phần thiếu
        từ công ty cùng kho đang có hàng (giá chuyển mặc định bằng giá vốn của công ty đó, sửa được nhưng phải ghi lý do).
      </p>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="text-left text-xs text-muted-foreground">
            <tr>
              <th className="py-1 pr-3 font-medium">Mã hàng</th>
              <th className="py-1 pr-3 text-right font-medium">Cần xuất</th>
              <th className="py-1 pr-3 text-right font-medium">Đang có</th>
              <th className="py-1 pr-3 text-right font-medium">Thiếu</th>
              <th className="py-1 font-medium">Công ty cùng kho có hàng</th>
            </tr>
          </thead>
          <tbody className="tabular-nums">
            {data.lines
              .filter((ln) => ln.short > 0)
              .map((ln) => (
                <tr key={ln.product_code} className="border-t">
                  <td className="py-1.5 pr-3">
                    <span className="font-medium">{ln.product_code}</span>
                    <span className="ml-1 text-muted-foreground">{ln.product_name}</span>
                  </td>
                  <td className="py-1.5 pr-3 text-right">{formatQuantity(ln.need)}</td>
                  <td className="py-1.5 pr-3 text-right">{formatQuantity(ln.available)}</td>
                  <td className="py-1.5 pr-3 text-right font-semibold text-destructive">{formatQuantity(ln.short)}</td>
                  <td className="py-1.5">
                    {ln.sources.length
                      ? ln.sources
                          .map((s) => `${s.company_name}: ${formatQuantity(s.available)} · giá vốn ${formatUnitPrice(s.avg_cost)} đ`)
                          .join('; ')
                      : 'Không công ty nào cùng kho có hàng'}
                  </td>
                </tr>
              ))}
          </tbody>
        </table>
      </div>
      {canCreate && sourceIds.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {sourceIds.map((id) => (
            <Button key={id} type="button" size="sm" disabled={busy} onClick={() => void transfer(id)}>
              <ArrowRightLeft />
              Lập phiếu chuyển từ {sourceName(id)}
            </Button>
          ))}
        </div>
      )}
    </Card>
  )
}
