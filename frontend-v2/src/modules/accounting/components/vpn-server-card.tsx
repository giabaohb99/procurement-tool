import { Building2, ChevronRight, Link2, Server, Unlink, Users } from 'lucide-react'

import { VPN_ACTIVE_STATUS_CODE } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import type { VpnServer } from '../types/vpn'
import { getVpnServerAddress } from '../utils/vpn-server-address'

/** Số phạm vi truy cập hiện tên trên thẻ; còn lại gộp "+N". */
const VISIBLE_SCOPES = 3

/**
 * Một MÁY CHỦ KẾ TOÁN ở chế độ màn hẹp — xem `DataTableProps.mobileCard` (duoc-CR-806, 10/12/2026 — anh Được: "ở mobile
 * là dạng card"). Bảng 7 cột (~1250px) trên máy 390px chỉ thấy Tên + một mẩu Địa chỉ, còn Trạng thái nằm sau cuộn ngang.
 *
 * Cùng dáng thẻ Quyền kết nối (`VpnAccessCard`): ô biểu tượng bên trái, tên + nhãn trạng thái nhỏ (xanh = đang dùng),
 * địa chỉ chữ đơn cách, hàng chỉ số có biểu tượng (số người có quyền · thiết bị — chưa gắn thì tô vàng vì máy chủ chưa
 * gắn thiết bị là chưa nối được), cuối cùng phạm vi truy cập một dòng (quá ba thì "+N"; không có thì bỏ hẳn dòng, không
 * ghi câu trống). Bản đầu dùng huy hiệu to + chevron đứng góc trên bị chê "không cân đối": chevron nay nằm giữa theo chiều dọc.
 *
 * Nút ba chấm (Sửa / Xóa) của bảng KHÔNG đưa lên thẻ: thẻ là một `<button>` lớn mở trang chi tiết, lồng nút vào nút là
 * HTML sai — sửa, xóa đều làm được ở trang chi tiết.
 */
export function VpnServerCard({ server }: { server: VpnServer }) {
  const active = server.status === VPN_ACTIVE_STATUS_CODE.ACTIVE
  const hiddenScopes = server.scopes.length - VISIBLE_SCOPES
  const scopeText =
    server.scopes
      .slice(0, VISIBLE_SCOPES)
      .map((o) => o.name)
      .join(', ') + (hiddenScopes > 0 ? ` +${hiddenScopes}` : '')

  return (
    <div className="flex items-center gap-3">
      <span className="flex size-10 shrink-0 items-center justify-center self-start rounded-lg bg-primary/10 text-primary">
        <Server className="size-5" aria-hidden />
      </span>

      <div className="min-w-0 flex-1 space-y-1">
        <div className="flex min-w-0 items-center gap-2">
          <span className="truncate font-medium text-foreground">{server.name}</span>
          <span
            className={cn(
              'shrink-0 rounded-full px-1.5 py-px text-[11px] font-medium',
              active
                ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300'
                : 'bg-muted text-muted-foreground',
            )}
          >
            {server.status_label}
          </span>
        </div>

        <span className="block truncate font-mono text-xs text-muted-foreground">
          {getVpnServerAddress(server)}
        </span>

        <div className="flex flex-wrap items-center gap-x-3 gap-y-1 pt-0.5 text-xs text-muted-foreground">
          <span className="inline-flex items-center gap-1">
            <Users className="size-3.5" aria-hidden />
            <span className="tabular-nums">{server.allowed_count}</span> người có quyền
          </span>
          <span
            className={cn(
              'inline-flex items-center gap-1',
              !server.has_peer && 'text-amber-600 dark:text-amber-400',
            )}
          >
            {server.has_peer ? (
              <Link2 className="size-3.5" aria-hidden />
            ) : (
              <Unlink className="size-3.5" aria-hidden />
            )}
            {server.has_peer ? 'Đã liên kết thiết bị' : 'Chưa gắn thiết bị'}
          </span>
        </div>

        {scopeText && (
          //  Phạm vi gộp thành MỘT dòng chữ có biểu tượng cùng kiểu hàng chỉ số ở trên — bản chip riêng một dòng trông như
          //  thụt lề lạc lõng giữa thẻ.
          <span className="flex min-w-0 items-center gap-1 text-xs text-muted-foreground">
            <Building2 className="size-3.5 shrink-0" aria-hidden />
            <span className="truncate">{scopeText}</span>
          </span>
        )}
      </div>
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
    </div>
  )
}
