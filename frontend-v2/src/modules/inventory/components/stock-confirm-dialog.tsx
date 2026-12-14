import { CircleAlert, Loader2, TriangleAlert } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { cn } from '@/shared/utils/cn'
import type { StockPreviewResult, StockRuleIssue } from '../types/stock-doc'
import { formatStockQty, hasBlockingErrors, HIDDEN_STOCK_HINT, toNumber } from '../utils/stock-doc-form'

interface StockConfirmDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  /** Kết quả xem trước (hoặc kết quả xác nhận bị chặn / còn cảnh báo). `null` khi đang tải. */
  result: StockPreviewResult | null
  /** Mã hàng theo id dòng, để bảng tóm tắt ghi mã thay vì số dòng trơn. */
  productCodeByLine: Map<number, string>
  /** Tên kho theo id, phiếu chuyển có hai kho. */
  warehouseNameById: Map<number, string>
  pending: boolean
  onAgree: () => void
}

/**
 * Hộp thoại XÁC NHẬN phiếu kho (mục 5 tệp 05): tóm tắt tồn trước, thay đổi, tồn sau từng dòng và các cảnh báo; bấm
 * *Đồng ý xác nhận* mới ghi sổ. Có lỗi chặn thì hộp chỉ nêu lỗi, KHÔNG có nút đồng ý — câu lỗi là nguyên văn máy chủ trả.
 */
export function StockConfirmDialog({
  open,
  onOpenChange,
  result,
  productCodeByLine,
  warehouseNameById,
  pending,
  onAgree,
}: StockConfirmDialogProps) {
  const blocked = hasBlockingErrors(result)
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>{blocked ? 'Chưa xác nhận được phiếu' : 'Xác nhận phiếu kho'}</DialogTitle>
          <DialogDescription>
            {blocked
              ? 'Sửa các lỗi dưới đây rồi xác nhận lại. Phiếu vẫn là nháp, tồn chưa đổi.'
              : 'Đọc lại tồn trước, tồn sau và cảnh báo. Đồng ý thì phiếu có số chính thức và tồn đổi ngay.'}
          </DialogDescription>
        </DialogHeader>

        {!result ? (
          <p className="flex items-center gap-2 py-6 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Đang tính tồn...
          </p>
        ) : (
          <div className="max-h-[60vh] space-y-3 overflow-y-auto">
            <IssueList issues={result.errors} tone="error" />
            <IssueList issues={result.warnings} tone="warning" />
            {!blocked && result.lines.length > 0 && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-xs text-muted-foreground">
                    <th className="py-1.5 pr-2 font-medium">Dòng</th>
                    <th className="py-1.5 pr-2 font-medium">Mã hàng</th>
                    <th className="py-1.5 pr-2 font-medium">Kho</th>
                    <th className="py-1.5 pr-2 text-right font-medium">Tồn trước</th>
                    <th className="py-1.5 pr-2 text-right font-medium">Thay đổi</th>
                    <th className="py-1.5 text-right font-medium">Tồn sau</th>
                  </tr>
                </thead>
                <tbody>
                  {result.lines.map((leg, index) => {
                    const before = toNumber(leg.qty_before)
                    const after = toNumber(leg.qty_after)
                    //  Tồn bị giấu: số thay đổi cũng gạch, vì người gõ số đếm trừ ngược ra được tồn sổ.
                    //  Máy chủ che riêng `qty_change` (dòng đếm) cũng là giấu: null không bao giờ thành 0.
                    const change = before === null || after === null ? null : toNumber(leg.qty_change)
                    return (
                      <tr key={`${leg.line_id}-${index}`} className="border-b last:border-0">
                        <td className="py-1.5 pr-2 tabular-nums">{leg.line_no}</td>
                        <td className="py-1.5 pr-2 font-medium">{productCodeByLine.get(leg.line_id) ?? ''}</td>
                        <td className="py-1.5 pr-2 text-muted-foreground">{warehouseNameById.get(leg.warehouse_id) ?? ''}</td>
                        <td className="py-1.5 pr-2 text-right tabular-nums" title={before === null ? HIDDEN_STOCK_HINT : undefined}>
                          {formatStockQty(before)}
                        </td>
                        <td
                          className={cn('py-1.5 pr-2 text-right tabular-nums', change !== null && change < 0 && 'text-orange-700 dark:text-orange-400')}
                          title={change === null ? HIDDEN_STOCK_HINT : undefined}
                        >
                          {change !== null && change > 0 ? '+' : ''}
                          {formatStockQty(change)}
                        </td>
                        <td
                          className={cn('py-1.5 text-right font-semibold tabular-nums', after !== null && after < 0 && 'text-destructive')}
                          title={after === null ? HIDDEN_STOCK_HINT : undefined}
                        >
                          {formatStockQty(after)}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            )}
          </div>
        )}

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            {blocked ? 'Đóng' : 'Hủy'}
          </Button>
          {result && !blocked && (
            <Button type="button" onClick={onAgree} disabled={pending}>
              {pending && <Loader2 className="size-4 animate-spin" />}
              Đồng ý xác nhận
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

function IssueList({ issues, tone }: { issues: StockRuleIssue[]; tone: 'error' | 'warning' }) {
  if (!issues.length) return null
  const Icon = tone === 'error' ? CircleAlert : TriangleAlert
  return (
    <ul
      className={cn(
        'space-y-1.5 rounded-md border p-3 text-sm',
        tone === 'error'
          ? 'border-destructive/40 bg-red-50 text-destructive dark:bg-red-950'
          : 'border-amber-300 bg-amber-50 text-amber-900 dark:bg-amber-950 dark:text-amber-200',
      )}
    >
      {issues.map((issue, index) => (
        <li key={`${issue.rule}-${index}`} className="flex gap-2">
          <Icon className="mt-0.5 size-4 shrink-0" />
          <span>
            {issue.line_no ? <span className="font-semibold">Dòng {issue.line_no}: </span> : null}
            {issue.message}
          </span>
        </li>
      ))}
    </ul>
  )
}
