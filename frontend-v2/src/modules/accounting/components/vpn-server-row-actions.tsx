import { Globe, MoreHorizontal, Pause, Pencil, Play, Trash2 } from 'lucide-react'
import { useRef } from 'react'
import { toast } from 'sonner'

import { VPN_ACTIVE_STATUS_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/shared/ui/dropdown-menu'
import { useDeleteVpnServer, useUpdateVpnServer, useVpnActionGate } from '../hooks/use-vpn-admin'
import type { VpnServer } from '../types/vpn'

interface VpnServerRowActionsProps {
  server: VpnServer
  onEdit: (server: VpnServer) => void
  onDomains: (server: VpnServer) => void
}

/**
 * Menu "⋯" cuối dòng máy chủ (duoc-CR-805): Sửa · Ngừng / Mở lại · Tên miền (`vpn_server.write`) và Xóa
 * (`vpn_server.delete`). Ngừng / Mở lại / Xóa hỏi xác nhận bằng hộp chung. Đang một chiều thì các mục khóa.
 */
export function VpnServerRowActions({ server, onEdit, onDomains }: VpnServerRowActionsProps) {
  const write = useVpnActionGate('vpn_server', 'write')
  const remove = useVpnActionGate('vpn_server', 'delete')
  const update = useUpdateVpnServer()
  const destroy = useDeleteVpnServer()
  const busy = useRef(false)
  if (!write.visible && !remove.visible) return null

  const active = server.status === VPN_ACTIVE_STATUS_CODE.ACTIVE
  const locked = write.disabled

  const guarded = (run: (release: () => void) => void) => {
    if (busy.current) return
    busy.current = true
    run(() => {
      busy.current = false
    })
  }

  const toggleStatus = async () => {
    const ok = await confirm(
      active
        ? {
            title: `Ngừng máy chủ ${server.name}?`,
            message: 'Mọi quyền vào máy bị thu hồi và phiên đang mở bị ngắt.',
            confirmLabel: 'Ngừng',
          }
        : {
            title: `Mở lại máy chủ ${server.name}?`,
            message: 'Máy chủ dùng lại được. Quyền đã thu hồi lúc ngừng không tự cấp lại — cấp lại ở Quyền kết nối.',
            confirmLabel: 'Mở lại',
            tone: 'default',
          },
    )
    if (!ok) return
    const status = active ? VPN_ACTIVE_STATUS_CODE.INACTIVE : VPN_ACTIVE_STATUS_CODE.ACTIVE
    guarded((release) =>
      update.mutate(
        { id: server.id, body: { status } },
        {
          onSuccess: () => toast.success(active ? `Đã ngừng máy chủ ${server.name}` : `Đã mở lại máy chủ ${server.name}`),
          onSettled: release,
        },
      ),
    )
  }

  const deleteServer = async () => {
    const ok = await confirm({
      title: `Xóa máy chủ ${server.name}?`,
      message: 'Webvpn dọn kết nối NetBird, xóa mọi quyền, phiên và tên miền của máy này. Thao tác không hoàn tác được.',
      confirmLabel: 'Xóa',
    })
    if (!ok) return
    guarded((release) =>
      destroy.mutate(server.id, {
        onSuccess: () => toast.success(`Đã xóa máy chủ ${server.name}`),
        onSettled: release,
      }),
    )
  }

  return (
    <div className="flex justify-end" onClick={(e) => e.stopPropagation()}>
      <DropdownMenu modal={false}>
        <DropdownMenuTrigger asChild>
          <Button type="button" variant="ghost" size="icon-sm" aria-label={`Thao tác với ${server.name}`}>
            <MoreHorizontal />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end" className="w-48">
          {write.hint && (
            <>
              <DropdownMenuLabel className="text-xs font-normal text-muted-foreground">{write.hint}</DropdownMenuLabel>
              <DropdownMenuSeparator />
            </>
          )}
          {write.visible && (
            <>
              <DropdownMenuItem disabled={locked} onSelect={() => onEdit(server)}>
                <Pencil />
                Sửa
              </DropdownMenuItem>
              <DropdownMenuItem disabled={locked} onSelect={() => onDomains(server)}>
                <Globe />
                Tên miền
              </DropdownMenuItem>
              <DropdownMenuItem disabled={locked || update.isPending} onSelect={() => void toggleStatus()}>
                {active ? <Pause /> : <Play />}
                {active ? 'Ngừng' : 'Mở lại'}
              </DropdownMenuItem>
            </>
          )}
          {remove.visible && (
            <>
              {write.visible && <DropdownMenuSeparator />}
              <DropdownMenuItem
                variant="destructive"
                disabled={remove.disabled || destroy.isPending}
                onSelect={() => void deleteServer()}
              >
                <Trash2 />
                Xóa
              </DropdownMenuItem>
            </>
          )}
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  )
}
