import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnLoginDevice } from '../types/vpn'

/**
 * Khúc **Thiết bị** của trang chi tiết nhân sự VPN: các máy người này đã đăng nhập app / kết nối (anh Được 08/12/2026:
 * "show thiết bị mà user họ đăng nhập"). Mỗi máy: tên gọn · Online / Offline (lúc chụp NetBird) · hệ điều hành + phiên
 * bản · lần cuối · số lần đăng nhập · IP đã dùng. Máy không còn trên NetBird thì ghi "Không còn trên NetBird" thay vì
 * đoán Offline.
 */
export function VpnPersonLoginDeviceList({ items }: { items: VpnLoginDevice[] }) {
  if (items.length === 0) {
    return <p className="py-2 text-sm text-muted-foreground">Chưa đăng nhập app trên máy nào.</p>
  }
  return (
    <ul>
      {items.map((d) => (
        <li key={d.device_name} className="border-b py-2.5 last:border-b-0">
          <div className="flex items-center justify-between gap-2">
            <span className="truncate text-sm font-medium" title={d.device_name}>
              {d.name}
            </span>
            {d.online === null ? (
              <span className="shrink-0 text-xs text-muted-foreground">Không còn trên NetBird</span>
            ) : (
              <Badge
                variant={d.online ? 'default' : 'secondary'}
                className={cn('shrink-0', d.online && 'bg-emerald-600 text-white hover:bg-emerald-600')}
              >
                {d.online ? 'Online' : 'Offline'}
              </Badge>
            )}
          </div>
          <div className="truncate text-xs text-muted-foreground">
            {[d.os, d.version && `NetBird ${d.version}`, d.virtual_ip && `IP ảo ${d.virtual_ip}`]
              .filter(Boolean)
              .join(' · ') || 'Chưa có thông tin máy'}
          </div>
          <div className="truncate text-xs text-muted-foreground">
            Lần cuối {formatDateTime(d.last_seen)}
            {d.logins > 0 && ` · ${d.logins} lần đăng nhập`}
            {d.ips.length > 0 && ` · ${d.ips.join(', ')}`}
          </div>
        </li>
      ))}
    </ul>
  )
}
