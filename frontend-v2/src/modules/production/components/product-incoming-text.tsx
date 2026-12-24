import { usePermission } from '@/core/authorization/use-permission'
import { useStockItem } from '@/modules/inventory/hooks/use-stock-matrix'
import { qtyText, toNum, UNCONVERTED_HINT, unconvertedText } from '@/modules/inventory/utils/stock-matrix'
import { HelpHint } from '@/shared/ui/help-hint'

const INCOMING_HINT =
  'Số còn chờ nhận ở các đơn mua hàng đang mở, đã đổi ra đơn vị tồn của mã. Chưa nằm trong tổng tồn.'

/**
 * Số **Đang về** của một mã ở tab Tồn kho (duoc-CR-879), đọc `GET /api/stock/items/<mã>` để ra đúng con số của trang *Chi tiết một
 * mã* bên Kho. Từ bao-CR-810 máy chủ đổi số đặt sang đơn vị tồn; phần đặt theo đơn vị mà mã chưa từng nhận (chưa biết quy cách) trả
 * riêng ở `incoming_unconverted` nên ghi riêng, KHÔNG cộng 10 Thùng với 480 Chai.
 *
 * Cần `stock.read` và `purchase_order.read` (máy chủ trả null khi thiếu); thiếu thì không gọi. Không có gì đang về, đang tải, lỗi, hay
 * dữ liệu còn là của mã xem trước (`isPlaceholderData`) thì không vẽ.
 */
export function ProductIncomingText({ productCode, unit }: { productCode: string; unit?: string }) {
  const { can } = usePermission()
  const allowed = can('stock', 'read') && can('purchase_order', 'read')
  const { data, isError, isPlaceholderData } = useStockItem(allowed ? productCode : '', {})
  if (!allowed || isError || isPlaceholderData || !data || data.can_see_incoming === false || data.scope_message) return null

  const incoming = toNum(data.kpi?.incoming_qty) ?? 0
  const unconverted = unconvertedText(data.kpi?.incoming_unconverted)
  if (incoming <= 0 && !unconverted) return null
  const stockUnit = data.product.unit_name || unit || ''
  return (
    <span className="inline-flex flex-wrap items-center gap-x-1 text-xs font-normal text-muted-foreground">
      <span>Đang về:</span>
      {incoming > 0 && (
        <span className="font-medium tabular-nums text-foreground">{`${qtyText(incoming)} ${stockUnit}`.trim()}</span>
      )}
      {unconverted && (
        <span className="text-amber-700 dark:text-amber-400">
          {incoming > 0 ? 'và ' : ''}
          {unconverted} chưa quy đổi
        </span>
      )}
      <HelpHint label="Đang về là gì">{unconverted ? `${INCOMING_HINT} ${UNCONVERTED_HINT}.` : INCOMING_HINT}</HelpHint>
    </span>
  )
}
