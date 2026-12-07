import { Plus, Star, Trash2 } from 'lucide-react'
import { type FormEvent, useRef, useState } from 'react'
import { toast } from 'sonner'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import {
  useAddVpnServerDomain,
  useRemoveVpnServerDomain,
  useSetVpnServerPrimaryDomain,
  useVpnActionGate,
} from '../hooks/use-vpn-admin'
import type { VpnServer, VpnServerDomain } from '../types/vpn'
import { validateVpnDomainLabel } from '../utils/vpn-server-form'

/** Một lệnh đang chạy cho cả hộp — đặt chính / gỡ / thêm dùng chung một chốt, khỏi bắn hai lệnh chéo nhau. */
function useOneAtATime() {
  const busy = useRef(false)
  return (start: (release: () => void) => void) => {
    if (busy.current) return
    busy.current = true
    start(() => {
      busy.current = false
    })
  }
}

function DomainRow({ server, domain, disabled, guard }: {
  server: VpnServer
  domain: VpnServerDomain
  disabled: boolean
  guard: ReturnType<typeof useOneAtATime>
}) {
  const setPrimary = useSetVpnServerPrimaryDomain()
  const remove = useRemoveVpnServerDomain()
  const vars = { serverId: server.id, domainId: domain.id }
  const pending = setPrimary.isPending || remove.isPending

  const makePrimary = () =>
    guard((release) =>
      setPrimary.mutate(vars, {
        onSuccess: () => toast.success(`Đã đặt ${domain.name} làm tên miền chính`),
        onSettled: release,
      }),
    )
  const detach = () =>
    guard((release) =>
      remove.mutate(vars, { onSuccess: () => toast.success(`Đã gỡ tên miền ${domain.name}`), onSettled: release }),
    )

  return (
    <li className="flex items-center gap-2 border-b py-2 last:border-b-0">
      <span className="min-w-0 flex-1 truncate text-sm tabular-nums">{domain.name}</span>
      {domain.is_primary ? (
        <Badge variant="default">Chính</Badge>
      ) : (
        <Button type="button" variant="ghost" size="sm" disabled={disabled || pending} onClick={makePrimary}>
          <Star aria-hidden />
          Đặt làm chính
        </Button>
      )}
      <ConfirmIconButton
        icon={Trash2}
        label="Gỡ"
        title={`Gỡ tên miền ${domain.name}`}
        destructive
        disabled={disabled || pending}
        confirmTitle={`Gỡ tên miền ${domain.name}?`}
        confirmDescription="Webvpn xóa bản ghi DNS của tên miền này; ai đang dùng tên này để vào máy sẽ phải đổi sang địa chỉ khác."
        confirmLabel="Gỡ"
        onConfirm={detach}
      />
    </li>
  )
}

interface VpnServerDomainsDialogProps {
  /** Đọc từ danh sách máy chủ đang nạp — thêm / gỡ xong bản gương đổi thì hộp tự cập nhật. */
  server: VpnServer
  onClose: () => void
}

/**
 * Tên miền của một máy chủ (duoc-CR-805): danh sách kèm "Đặt làm chính" / "Gỡ", và ô thêm NHÃN (webvpn ghép vùng DNS).
 * Cần `vpn_server.write`; đang một chiều thì mọi nút khóa.
 */
export function VpnServerDomainsDialog({ server, onClose }: VpnServerDomainsDialogProps) {
  const gate = useVpnActionGate('vpn_server', 'write')
  const add = useAddVpnServerDomain()
  const guard = useOneAtATime()
  const [label, setLabel] = useState('')
  const [error, setError] = useState('')
  const canEdit = gate.visible && !gate.disabled

  const submit = (e: FormEvent) => {
    e.preventDefault()
    const problem = validateVpnDomainLabel(label)
    setError(problem)
    if (problem) return
    const value = label.trim().toLowerCase()
    guard((release) =>
      add.mutate(
        { serverId: server.id, label: value },
        {
          onSuccess: () => {
            toast.success(`Đã thêm tên miền ${value}`)
            setLabel('')
          },
          onSettled: release,
        },
      ),
    )
  }

  return (
    <Dialog open onOpenChange={(next) => !next && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Tên miền — {server.name}</DialogTitle>
          <DialogDescription>
            Tên miền chính hiện ở cột Địa chỉ. Thay đổi hiện ra sau vài giây.
            {gate.hint && ` ${gate.hint}.`}
          </DialogDescription>
        </DialogHeader>
        {gate.visible && (
          <form onSubmit={submit} className="grid gap-1.5">
            <div className="flex gap-2">
              <Input
                value={label}
                onChange={(e) => {
                  setLabel(e.target.value)
                  setError('')
                }}
                maxLength={63}
                placeholder="Nhãn, vd misa"
                aria-label="Nhãn tên miền mới"
                disabled={!canEdit}
              />
              <Button type="submit" disabled={!canEdit || add.isPending || !label.trim()}>
                <Plus aria-hidden />
                Thêm
              </Button>
            </div>
            {error ? (
              <p className="text-xs text-destructive">{error}</p>
            ) : (
              <p className="text-xs text-muted-foreground">Chỉ nhập nhãn — webvpn tự ghép phần đuôi tên miền.</p>
            )}
          </form>
        )}
        {server.domains.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">Máy chủ chưa có tên miền nào.</p>
        ) : (
          <ul className="max-h-[50vh] overflow-y-auto">
            {server.domains.map((d) => (
              <DomainRow key={d.id} server={server} domain={d} disabled={!canEdit} guard={guard} />
            ))}
          </ul>
        )}
      </DialogContent>
    </Dialog>
  )
}
