import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { SERIAL_STATUS } from '../config/serial-status'
import { useStockSerials } from '../hooks/use-stock-serials'
import { serialItemPath } from '../utils/serial-match'

interface LeftSerialNoticeProps {
  /** Chuỗi ô tìm (đã hoãn gõ). */
  q: string
  /** Bảng đã tải xong và không có dòng nào. */
  empty: boolean
}

/**
 * Plan 261223 R3: seri đã ra mà mã hết tồn thì bảng Tồn kho, Kho tổng trống (bảng chỉ có dòng còn tồn). Hỏi sổ seri xem chuỗi
 * tìm có trùng đúng một số seri *Đã ra khỏi kho* không; có thì báo kèm link trang chi tiết mã của seri (khối Số seri ghim seri đó, bấm dòng xem lịch sử). Thủ kho chỉ giữ kho của
 * mình không thấy seri đã ra (không còn kho), coi như không khớp.
 */
export function LeftSerialNotice({ q, empty }: LeftSerialNoticeProps) {
  const { can } = usePermission()
  const serial = q.trim()
  const enabled = empty && Boolean(serial) && can('stock', 'read')
  const { data } = useStockSerials({ q: serial, status: SERIAL_STATUS.LEFT, page_size: 20 }, enabled)
  const key = serial.toLocaleLowerCase('vi')
  const hit = enabled ? (data?.items ?? []).find((row) => row.serial_no.trim().toLocaleLowerCase('vi') === key) : undefined
  if (!hit) return null
  return (
    <div
      className="flex flex-wrap items-center gap-x-2 rounded-md border bg-muted/40 px-3 py-2 text-sm"
      role="status"
      data-testid="left-serial-notice"
    >
      <span>Seri {serial} đã ra khỏi kho.</span>
      {hit.product_code && (
        <Link className="text-primary hover:underline" to={serialItemPath(hit.product_code, hit.serial_no)}>
          Xem seri ở trang mã {hit.product_code}
        </Link>
      )}
    </div>
  )
}
