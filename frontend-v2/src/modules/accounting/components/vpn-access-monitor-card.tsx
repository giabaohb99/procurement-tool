import { ChevronsUpDown, RefreshCw } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { Table, TableBody, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { VPN_ONLINE_COLUMNS } from '../config/vpn-online-columns'
import { useVpnBlockedIpSet } from '../hooks/use-vpn-admin'
import type { VpnOnlinePerson } from '../types/vpn'
import { normalizeVpnIp } from '../utils/vpn-ip'
import { VpnBlockedIpDialog } from './vpn-blocked-ip-dialog'
import { VpnOnlinePersonCard } from './vpn-online-person-card'
import { VpnOnlinePersonRow } from './vpn-online-person-row'

//  Cột thời gian tự nhảy theo đồng hồ, không đợi lượt nạp lại của trang.
const TICK_MS = 30_000

interface VpnAccessMonitorCardProps {
  people: VpnOnlinePerson[]
  /** Số NGƯỜI đang online thật (danh sách có trần). */
  total: number
  isLoading: boolean
  isFetching: boolean
  onRefresh: () => void
}

/**
 * Khối "Giám sát truy cập" của trang Tổng quan — GOM THEO NGƯỜI (anh Được 08/12/2026: "user có quyền vào 3 server ...
 * không biết đang đăng nhập vào server nào, ai; có thao tác nhanh chặn"; chốt kiểu "người là dòng cha, máy chủ là dòng
 * con", rồi "hiển thị kiểu table, có đóng mở accordion"). BẢNG, mỗi người đang online một dòng `VpnOnlinePersonRow`
 * (bấm để mở / đóng các máy chủ đang nối; ô đầu tiêu đề mở / đóng hết; mặc định đóng): dòng cha có tên,
 * máy, IP, thời gian online, thao tác nhanh **Chặn IP** + **Ngắt tất cả**; mỗi máy chủ đang nối là một dòng con có nút
 * **Ngắt** riêng.
 * Đầu khối: nút **IP bị chặn** (bỏ chặn, chặn có lý do). Dữ liệu là bản gương webvpn — thao tác xong vài giây dòng mới đổi.
 */
export function VpnAccessMonitorCard({
  people,
  total,
  isLoading,
  isFetching,
  onRefresh,
}: VpnAccessMonitorCardProps) {
  //  Điện thoại: THẺ thay bảng 8 cột (duoc-CR-806) — xem `VpnOnlinePersonCard`.
  const isMobile = useIsMobile()
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), TICK_MS)
    return () => clearInterval(timer)
  }, [])
  const blockedIps = useVpnBlockedIpSet(people.length > 0)
  const sessionCount = people.reduce((n, p) => n + p.servers.length, 0)
  //  Mặc định ĐÓNG hết cho bảng gọn; dòng cha đã ghi tên các máy chủ đang nối nên không mở vẫn đọc được.
  const [openIds, setOpenIds] = useState<Set<number>>(new Set())
  const allOpen = people.length > 0 && people.every((p) => openIds.has(p.remote_user_id))
  const toggle = (id: number) =>
    setOpenIds((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  const toggleAll = () =>
    setOpenIds(allOpen ? new Set() : new Set(people.map((p) => p.remote_user_id)))

  return (
    <Card className="gap-0 py-0">
      {/*  `flex-wrap` (duoc-CR-806): thiếu nó thì trên điện thoại hai nút giữ hàng và ép tiêu đề còn một
           cột hẹp, mỗi chữ một dòng ("Giám / sát / truy / cập"). Nay hai nút tự xuống hàng dưới. */}
      <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 border-b px-4 py-3 [.border-b]:pb-3">
        <CardTitle className="flex min-w-0 flex-wrap items-center gap-x-2 gap-y-0.5 text-base">
          <span className="relative flex size-2">
            {total > 0 && (
              <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400 opacity-75" />
            )}
            <span
              className={cn(
                'relative inline-flex size-2 rounded-full',
                total > 0 ? 'bg-emerald-500' : 'bg-muted-foreground',
              )}
            />
          </span>
          Giám sát truy cập
          {!isLoading && (
            <span className="text-sm font-normal text-muted-foreground">
              ({total} người online · {sessionCount} máy chủ đang nối)
            </span>
          )}
        </CardTitle>
        <div className="ml-auto flex flex-wrap items-center gap-2">
          <VpnBlockedIpDialog />
          <Button variant="outline" size="sm" onClick={onRefresh} disabled={isFetching}>
            <RefreshCw className={cn('size-4', isFetching && 'animate-spin')} aria-hidden />
            Làm mới
          </Button>
        </div>
      </CardHeader>
      <CardContent className="px-0">
        {isLoading ? (
          <p className="py-10 text-center text-sm text-muted-foreground">Đang tải…</p>
        ) : people.length === 0 ? (
          <p className="py-10 text-center text-sm text-muted-foreground">
            Không có ai đang mở app hay đang kết nối.
          </p>
        ) : isMobile ? (
          <div className="divide-y">
            {people.map((p) => (
              <VpnOnlinePersonCard
                key={p.remote_user_id}
                person={p}
                now={now}
                blocked={blockedIps.has(normalizeVpnIp(p.client_ip))}
                open={openIds.has(p.remote_user_id)}
                onToggle={() => toggle(p.remote_user_id)}
              />
            ))}
          </div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                {VPN_ONLINE_COLUMNS.map((h, i) => (
                  <TableHead
                    key={i}
                    className={cn(
                      i === 0 && 'w-8 pl-3',
                      i === VPN_ONLINE_COLUMNS.length - 1 && 'pr-4',
                    )}
                  >
                    {i === 0 ? (
                      <button
                        type="button"
                        className="text-muted-foreground hover:text-foreground"
                        onClick={toggleAll}
                        aria-label={allOpen ? 'Đóng hết' : 'Mở hết'}
                        title={allOpen ? 'Đóng hết' : 'Mở hết'}
                      >
                        <ChevronsUpDown className="size-4" aria-hidden />
                      </button>
                    ) : (
                      h
                    )}
                  </TableHead>
                ))}
              </TableRow>
            </TableHeader>
            <TableBody>
              {people.map((p) => (
                <VpnOnlinePersonRow
                  key={p.remote_user_id}
                  person={p}
                  now={now}
                  blocked={blockedIps.has(normalizeVpnIp(p.client_ip))}
                  open={openIds.has(p.remote_user_id)}
                  onToggle={() => toggle(p.remote_user_id)}
                />
              ))}
            </TableBody>
          </Table>
        )}
        {!isLoading && total > people.length && (
          <p className="border-t py-2 text-center text-xs text-muted-foreground">
            và {total - people.length} người khác — xem ở{' '}
            <Link to={appRoutes.accounting.vpnSessions} className="text-primary hover:underline">
              Phiên kết nối
            </Link>
          </p>
        )}
      </CardContent>
    </Card>
  )
}
