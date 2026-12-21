import { Fragment } from 'react'

import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import type { ReceiptRouteLine, StockDocLineDraft } from '../types/stock-doc'
import { summarizeReceiptRoutes } from '../utils/receipt-route'
import { ItemRoleBadge } from './item-role-badge'
import { SubKindBadge } from './sub-kind-badge'

interface ReceiptRouteSummaryProps {
  lines: readonly StockDocLineDraft[]
  /** Vắng: màn không hỏi máy (thiếu quyền) nên không có dòng gom, chỉ còn câu nhắc. */
  routes?: ReadonlyMap<string, ReceiptRouteLine>
}

/**
 * Dòng gom trên bảng dòng của phiếu nhập ở kho vật lý (bao-CR-810 rút gọn kho con, bản phác 16/12 khung 4): *Máy sẽ xếp: 4 dòng
 * vào Kho Dego Cần Thơ (Bao bì 2, Nguyên liệu 2) · 1 dòng vào Lỗi*, để người nhập thấy trước máy tách phiếu ra sao khi xác nhận
 * (chỉ tách khi có dòng Lỗi). Tên nơi vào đọc ở `routes` (trang đã đổi ngăn Dùng được thành tên kho). Kèm câu nhắc vào ngăn
 * Chờ hủy phải đi bằng phiếu hủy. Chưa dòng nào chọn mã thì chỉ còn câu nhắc.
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
          {groups.map((group, index) => (
            <Fragment key={group.warehouseId}>
              {index > 0 && <span className="text-muted-foreground">·</span>}
              <span className="inline-flex flex-wrap items-center gap-1">
                <SubKindBadge kind={group.subKind}>
                  {group.count} dòng vào {group.name}
                </SubKindBadge>
                {/* Loại mã chỉ kể ở nơi vào dùng được: dòng Lỗi đã rõ là hàng lỗi. */}
                {group.subKind === SUB_KIND.USABLE && group.roles.length > 0 && (
                  <span className="inline-flex flex-wrap items-center gap-1">
                    (
                    {group.roles.map((role) => (
                      <ItemRoleBadge key={role.role} role={role.role} label={role.label} suffix={String(role.count)} />
                    ))}
                    )
                  </span>
                )}
              </span>
            </Fragment>
          ))}
          {errors > 0 && <span className="text-destructive">{errors} dòng chưa xếp được, xem cột Vào ngăn</span>}
          {pending > 0 && <span className="text-muted-foreground">{pending} dòng đang xếp</span>}
          {groups.length > 1 && (
            <span className="text-xs text-muted-foreground">Xác nhận xong máy tách thành {groups.length} phiếu, mỗi nơi vào một phiếu.</span>
          )}
        </div>
      )}
      <p className="text-xs text-muted-foreground">
        Chỉ chọn kho và tình trạng hàng từng dòng (Dùng được hoặc Lỗi); máy tự đưa dòng vào kho hay ngăn Lỗi. Muốn đưa hàng vào ngăn Chờ
        hủy thì dùng Chuyển chờ hủy (phiếu hủy), không nhập thẳng.
      </p>
    </div>
  )
}
