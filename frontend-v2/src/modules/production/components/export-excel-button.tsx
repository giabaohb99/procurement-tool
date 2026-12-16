import { Download } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { downloadFile } from '@/core/api'
import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { getExportErrorMessage } from '../utils/export-error-message'

interface ExportExcelButtonProps {
  /** Đường API xuất (vd `/api/products/export`). */
  url: string
  /** Tên tệp dự phòng; tên máy chủ trả trong `Content-Disposition` thắng. */
  filename: string
  /** Đúng bộ lọc và thứ tự đang xem, đã bỏ phân trang. Khóa rỗng không gửi. */
  params: Record<string, unknown>
  /** Người xem có đủ quyền xuất không; không đủ thì không vẽ nút (máy chủ vẫn gác lại). */
  allowed: boolean
  /** Cỡ gọn cho thanh công cụ khổ điện thoại: nút vuông 32px chỉ có biểu tượng (nhãn đọc qua `aria-label`), nhường chỗ cho nút Sắp xếp. */
  compact?: boolean
  /** Class thêm cho nút cỡ thường (vd `h-9` để cùng cao với các nút khác trên thanh công cụ khổ rộng). */
  className?: string
}

/** Bỏ khóa rỗng để không gửi `q=` hay `status=` thừa lên máy chủ. */
function withoutEmpty(params: Record<string, unknown>): Record<string, unknown> {
  return Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '' && !(Array.isArray(v) && v.length === 0)),
  )
}

/**
 * Nút *Xuất Excel* của phân hệ Sản xuất (duoc-CR-824, đợt 3b): xuất ĐÚNG bộ lọc và thứ tự đang xem. Bấm đúp bị chặn bằng
 * `useSingleFlight` (`disabled` chỉ để báo hiệu). Lỗi (kể cả quá trần 5.000 dòng) báo nguyên câu của máy chủ.
 */
export function ExportExcelButton({ url, filename, params, allowed, compact, className }: ExportExcelButtonProps) {
  const once = useSingleFlight()
  const [busy, setBusy] = useState(false)
  if (!allowed) return null

  const run = () =>
    once(async () => {
      trackUiAction(UI_ACTION_CODE.EXPORT_EXCEL)
      setBusy(true)
      try {
        await downloadFile(url, filename, withoutEmpty(params))
      } catch (error) {
        toast.error(await getExportErrorMessage(error))
      } finally {
        setBusy(false)
      }
    })

  if (compact) {
    return (
      <Button type="button" variant="outline" size="icon-sm" className="shrink-0" title="Xuất Excel" aria-label="Xuất Excel" disabled={busy} onClick={() => void run()}>
        <Download className="size-3.5" aria-hidden />
      </Button>
    )
  }

  return (
    <Button type="button" variant="outline" size="sm" className={className} disabled={busy} onClick={() => void run()}>
      <Download className="size-4" aria-hidden />
      Xuất Excel
    </Button>
  )
}
