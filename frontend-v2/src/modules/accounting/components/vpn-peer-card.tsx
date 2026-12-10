import { Laptop, Server } from 'lucide-react'

import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnPeer } from '../types/vpn'
import { VpnPeerRowActions } from './vpn-peer-row-actions'

interface VpnPeerCardProps {
  peer: VpnPeer
  /** Webvpn đang tắt (đang xem bản chụp): Đổi tên / Xóa khóa lại — cùng cờ với nút "⋯" của bảng. */
  locked: boolean
}

/**
 * Một thiết bị NetBird ở màn Thiết bị, dạng THẺ cho điện thoại (duoc-CR-806, 10/12/2026). Bảng 9 cột (~1130px) trên máy
 * 390px chỉ thấy Tên + Loại, còn Trạng thái / IP / Last seen nằm sau cuộn ngang.
 *
 * Ô biểu tượng trái (máy tính hay máy chủ, chấm xanh khi online) · tên + nhãn Online / Offline · người dùng · IP (chữ đơn
 * cách) · OS · version · lần cuối online. Nút "⋯" (Đổi tên / Xóa) ở góc phải: bảng của màn này không có `onRowClick` nên
 * thẻ là khối thường, đặt nút bên trong không lồng nút vào nút.
 */
export function VpnPeerCard({ peer, locked }: VpnPeerCardProps) {
  const Icon = peer.is_server ? Server : Laptop
  const online = Boolean(peer.connected)
  const user = peer.user_name || peer.user_email
  const platform = [peer.os, peer.version && `v${peer.version}`].filter(Boolean).join(' · ')

  return (
    <div className="flex items-start gap-3">
      <span className="relative flex size-10 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
        <Icon className="size-5" aria-hidden />
        {online && (
          <span
            className="absolute -top-0.5 -right-0.5 size-2.5 rounded-full bg-emerald-500 ring-2 ring-card"
            aria-hidden
          />
        )}
      </span>

      <div className="min-w-0 flex-1 space-y-1">
        <div className="flex min-w-0 items-center gap-2">
          <span className="truncate font-medium text-foreground">
            {peer.name || peer.hostname || '—'}
          </span>
          <span
            className={cn(
              'shrink-0 rounded-full px-1.5 py-px text-[11px] font-medium',
              online
                ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300'
                : 'bg-muted text-muted-foreground',
            )}
          >
            {online ? 'Online' : 'Offline'}
          </span>
          {peer.is_server && (
            <span className="shrink-0 rounded-full bg-muted px-1.5 py-px text-[11px] text-muted-foreground">
              Máy chủ
            </span>
          )}
        </div>
        <span
          className="block truncate text-xs text-muted-foreground"
          title={peer.user_email ?? undefined}
        >
          {user || 'Chưa gắn người dùng'}
        </span>
        {/*  Chỉ IP dùng chữ đơn cách: cả dòng đơn cách thì "Windows 11 · v0.74.7" bị cắt "v0.7…" trên máy 390px. */}
        {(peer.ip || platform) && (
          <span className="block truncate text-xs text-muted-foreground">
            {peer.ip && <span className="font-mono">{peer.ip}</span>}
            {peer.ip && platform && ' · '}
            {platform}
          </span>
        )}
        {peer.last_seen && (
          <span className="block text-xs text-muted-foreground">
            Lần cuối online {formatDateTime(peer.last_seen)}
          </span>
        )}
      </div>

      <div className="-mt-1 -mr-1 shrink-0">
        <VpnPeerRowActions peer={peer} locked={locked} />
      </div>
    </div>
  )
}
