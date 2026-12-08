import { MoreHorizontal, Pencil, Trash2 } from 'lucide-react'
import { type FormEvent, useRef, useState } from 'react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/shared/ui/dropdown-menu'
import { Input } from '@/shared/ui/input'
import { useDeleteVpnPeer, useRenameVpnPeer, useVpnActionGate } from '../hooks/use-vpn-admin'
import type { VpnPeer } from '../types/vpn'

const NAME_MAX = 200

/**
 * Menu "⋯" cuối dòng màn Thiết bị — y trang Thiết bị webvpn: **Đổi tên** (`vpn_device.write`) và **Xóa thiết bị**
 * (`vpn_device.delete`, hỏi lại vì máy phải enroll lại). Đang đồng bộ một chiều thì các mục khóa kèm lời giải thích.
 */
interface VpnPeerRowActionsProps {
  peer: VpnPeer
  /** Đang xem bản chụp vì webvpn không trả lời — đổi tên / xóa phải đi qua NetBird nên khóa. */
  locked?: boolean
}

export function VpnPeerRowActions({ peer, locked = false }: VpnPeerRowActionsProps) {
  const write = useVpnActionGate('vpn_device', 'write')
  const remove = useVpnActionGate('vpn_device', 'delete')
  const rename = useRenameVpnPeer()
  const destroy = useDeleteVpnPeer()
  const [renaming, setRenaming] = useState(false)
  const [name, setName] = useState('')
  const busy = useRef(false)
  if (!write.visible && !remove.visible) return null
  if (locked) {
    return (
      <span title="Webvpn đang không trả lời — đổi tên / xóa thiết bị tạm khóa">
        <Button type="button" variant="ghost" size="icon-sm" disabled aria-label={`Thao tác với ${peer.name || peer.id}`}>
          <MoreHorizontal aria-hidden />
        </Button>
      </span>
    )
  }

  const label = peer.name || peer.hostname || peer.id

  const guarded = (run: (release: () => void) => void) => {
    if (busy.current) return
    busy.current = true
    run(() => {
      busy.current = false
    })
  }

  const openRename = () => {
    setName(peer.name ?? '')
    setRenaming(true)
  }

  const submitRename = (event: FormEvent) => {
    event.preventDefault()
    const next = name.trim()
    if (!next) return
    guarded((release) =>
      rename.mutate(
        { peerId: peer.id, name: next },
        {
          onSuccess: () => {
            toast.success(`Đã đổi tên thiết bị thành ${next}`)
            setRenaming(false)
          },
          onSettled: release,
        },
      ),
    )
  }

  const deletePeer = async () => {
    const ok = await confirm({
      title: 'Xóa thiết bị khỏi NetBird?',
      message: `Thiết bị "${label}" sẽ bị gỡ hoàn toàn và phải enroll lại để kết nối.`,
      confirmLabel: 'Xóa',
    })
    if (!ok) return
    guarded((release) =>
      destroy.mutate(
        { peerId: peer.id, name: label },
        { onSuccess: () => toast.success(`Đã xóa thiết bị ${label}`), onSettled: release },
      ),
    )
  }

  return (
    <div className="flex justify-end" onClick={(e) => e.stopPropagation()}>
      <DropdownMenu modal={false}>
        <DropdownMenuTrigger asChild>
          <Button type="button" variant="ghost" size="icon-sm" aria-label={`Thao tác với ${label}`}>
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
            <DropdownMenuItem disabled={write.disabled} onSelect={openRename}>
              <Pencil />
              Đổi tên
            </DropdownMenuItem>
          )}
          {remove.visible && (
            <DropdownMenuItem
              variant="destructive"
              disabled={remove.disabled || destroy.isPending}
              onSelect={() => void deletePeer()}
            >
              <Trash2 />
              Xóa thiết bị
            </DropdownMenuItem>
          )}
        </DropdownMenuContent>
      </DropdownMenu>

      <Dialog open={renaming} onOpenChange={setRenaming}>
        <DialogContent>
          <form onSubmit={submitRename} className="grid gap-4">
            <DialogHeader>
              <DialogTitle>Đổi tên thiết bị</DialogTitle>
            </DialogHeader>
            <Input
              autoFocus
              value={name}
              maxLength={NAME_MAX}
              onChange={(e) => setName(e.target.value)}
              placeholder="Tên thiết bị"
            />
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setRenaming(false)}>
                Hủy
              </Button>
              <Button type="submit" disabled={rename.isPending || !name.trim()}>
                Lưu
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
