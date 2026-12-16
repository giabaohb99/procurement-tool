import type { ReceiptRouteLine, StockDocLineDraft } from '../types/stock-doc'
import { summarizeReceiptRoutes } from '../utils/receipt-route'
import { SubKindBadge } from './sub-kind-badge'

interface ReceiptRouteSummaryProps {
  lines: readonly StockDocLineDraft[]
  /** Vắng: màn không hỏi máy (thiếu quyền) nên không có dòng gom, chỉ còn câu nhắc. */
  routes?: ReadonlyMap<string, ReceiptRouteLine>
}

/**
 * Dòng gom trên bảng dòng của phiếu nhập ở kho vật lý (bản phác 16/12, `mockup-phieu-nhap-tu-xep.html` mục 1): *Máy sẽ xếp:
 * Nguyên liệu · 2 dòng, Bao bì · 2 dòng, Lỗi · 1 dòng*, để người nhập thấy trước máy tách phiếu ra sao khi xác nhận. Kèm câu
 * nhắc vào kho Hủy phải đi bằng phiếu hủy. Chưa dòng nào chọn mã thì chỉ còn câu nhắc.
 */
export function ReceiptRouteSummary({ lines, routes }: ReceiptRouteSummaryProps) {
  const { groups, errors, pending } = routes ? summarizeReceiptRoutes(lines, routes) : { groups: [], errors: 0, pending: 0 }
  const hasLines = groups.length > 0 || errors > 0 || pending > 0
  return (
    <div className="mb-3 space-y-1.5">
      {hasLines && (
        <div
          role="status"
          aria-label="Máy sẽ xếp"
          className="flex flex-wrap items-center gap-2 rounded-lg border border-dashed bg-muted/40 px-3 py-2 text-sm"
        >
          <span>Máy sẽ xếp:</span>
          {groups.map((group) => (
            <SubKindBadge key={group.warehouseId} kind={group.subKind}>
              {group.name} · {group.count} dòng
            </SubKindBadge>
          ))}
          {errors > 0 && <span className="text-destructive">{errors} dòng chưa xếp được, xem cột Vào kho con</span>}
          {pending > 0 && <span className="text-muted-foreground">{pending} dòng đang xếp</span>}
          {groups.length > 1 && (
            <span className="text-xs text-muted-foreground">Xác nhận xong máy tách thành {groups.length} phiếu, mỗi kho con một phiếu.</span>
          )}
        </div>
      )}
      <p className="text-xs text-muted-foreground">
        Chỉ chọn kho và tình trạng từng dòng; máy tự đưa dòng vào kho con. Muốn đưa hàng vào kho Hủy thì dùng Chuyển chờ hủy (phiếu
        hủy), không nhập thẳng.
      </p>
    </div>
  )
}
