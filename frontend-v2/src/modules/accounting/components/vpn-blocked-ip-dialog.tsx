import { Ban, ShieldOff } from 'lucide-react'
import { type FormEvent, useRef, useState } from 'react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { formatDateTime } from '@/shared/utils/format-date'
import { useBlockVpnIp, useUnblockVpnIp, useVpnActionGate, useVpnBlockedIps } from '../hooks/use-vpn-admin'
import type { VpnBlockedIp } from '../types/vpn'

/** Form "Chặn IP" ở đầu hộp. Enter trong ô = chặn (form riêng, không lọt form nào khác). */
function BlockIpForm({ disabled, hint }: { disabled: boolean; hint?: string }) {
  const block = useBlockVpnIp()
  const busy = useRef(false)
  const [ip, setIp] = useState('')
  const [reason, setReason] = useState('')

  const submit = (e: FormEvent) => {
    e.preventDefault()
    const value = ip.trim()
    if (!value || busy.current) return
    busy.current = true
    block.mutate(
      { ip: value, reason: reason.trim() },
      {
        onSuccess: () => {
          toast.success(`Đã chặn IP ${value}`)
          setIp('')
          setReason('')
        },
        onSettled: () => {
          busy.current = false
        },
      },
    )
  }

  return (
    <form onSubmit={submit} className="grid gap-2 rounded-md border p-3 sm:grid-cols-[10rem_1fr_auto] sm:items-end">
      <div className="grid gap-1.5">
        <Label htmlFor="vpn-block-ip" className="text-xs text-muted-foreground">
          Địa chỉ IP
        </Label>
        <Input id="vpn-block-ip" value={ip} onChange={(e) => setIp(e.target.value)} maxLength={45} placeholder="vd 203.0.113.10" />
      </div>
      <div className="grid gap-1.5">
        <Label htmlFor="vpn-block-reason" className="text-xs text-muted-foreground">
          Lý do
        </Label>
        <Input
          id="vpn-block-reason"
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          maxLength={255}
          placeholder="Không bắt buộc"
        />
      </div>
      <span title={hint}>
        <Button type="submit" variant="destructive" disabled={disabled || !ip.trim() || block.isPending}>
          <Ban aria-hidden />
          Chặn IP
        </Button>
      </span>
    </form>
  )
}

function BlockedIpRow({ row, canWrite, disabled }: { row: VpnBlockedIp; canWrite: boolean; disabled: boolean }) {
  const unblock = useUnblockVpnIp()
  const busy = useRef(false)
  const run = () => {
    if (busy.current) return
    busy.current = true
    unblock.mutate(row.id, {
      onSuccess: () => toast.success(`Đã bỏ chặn IP ${row.ip}`),
      onSettled: () => {
        busy.current = false
      },
    })
  }
  return (
    <li className="flex items-center gap-3 border-b py-2.5 last:border-b-0">
      <div className="min-w-0 flex-1">
        <p className="text-sm font-medium tabular-nums">{row.ip}</p>
        <p className="truncate text-xs text-muted-foreground">
          {[row.reason || 'Không ghi lý do', row.blocked_at && formatDateTime(row.blocked_at)].filter(Boolean).join(' · ')}
        </p>
      </div>
      {canWrite && (
        <ConfirmIconButton
          icon={ShieldOff}
          label="Bỏ chặn"
          title={`Bỏ chặn IP ${row.ip}`}
          disabled={disabled || unblock.isPending}
          confirmTitle={`Bỏ chặn IP ${row.ip}?`}
          confirmDescription="Người dùng lại đăng nhập / kết nối VPN được từ địa chỉ này."
          confirmLabel="Bỏ chặn"
          onConfirm={run}
        />
      )}
    </li>
  )
}

/**
 * Nút "IP bị chặn (n)" ở đầu khối Giám sát truy cập (Tổng quan) + hộp quản lý (duoc-CR-805): danh sách IP webvpn đang chặn, mỗi dòng có
 * "Bỏ chặn"; người có `vpn_session.write` thấy thêm form "Chặn IP". Danh sách là bản gương — đổi xong vài giây mới
 * thấy (hook đã nạp lại hai lượt).
 */
export function VpnBlockedIpDialog() {
  const [open, setOpen] = useState(false)
  const gate = useVpnActionGate('vpn_session', 'write')
  const { data, isLoading, isError } = useVpnBlockedIps()
  const rows = data ?? []

  return (
    <>
      <Button type="button" variant="outline" size="sm" onClick={() => setOpen(true)}>
        <Ban aria-hidden />
        IP bị chặn{data ? ` (${rows.length})` : ''}
      </Button>
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle>IP bị chặn</DialogTitle>
            <DialogDescription>
              Webvpn từ chối đăng nhập và kết nối từ các địa chỉ này. Thay đổi hiện ra sau vài giây.
            </DialogDescription>
          </DialogHeader>
          {gate.visible && <BlockIpForm disabled={gate.disabled} hint={gate.hint} />}
          <div className="max-h-[50vh] overflow-y-auto">
            {isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">Đang tải…</p>
            ) : isError ? (
              <p className="py-6 text-center text-sm text-destructive">Không tải được danh sách IP bị chặn.</p>
            ) : rows.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">Chưa chặn IP nào.</p>
            ) : (
              <ul>
                {rows.map((row) => (
                  <BlockedIpRow key={row.id} row={row} canWrite={gate.visible} disabled={gate.disabled} />
                ))}
              </ul>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </>
  )
}
