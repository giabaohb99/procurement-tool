import { type FormEvent, useRef, useState } from 'react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { useUpdateVpnServer, useVpnActionGate, useVpnPeers } from '../hooks/use-vpn-admin'
import type { VpnServer } from '../types/vpn'
import {
  type VpnServerInfoValues,
  getVpnPeerLabel,
  toVpnServerInfoBody,
  validateVpnServerInfo,
  vpnServerToInfo,
} from '../utils/vpn-server-detail'

function ReadOnlyField({ label, value }: { label: string; value?: string | null }) {
  return (
    <div>
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="text-sm">{value || '—'}</dd>
    </div>
  )
}

/**
 * Thẻ **Thông tin** của trang chi tiết máy chủ — y thẻ cùng tên của webvpn: sửa THẲNG tại chỗ (không popup) tên máy,
 * Thiết bị (peer NetBird; chọn máy là tự điền Địa chỉ theo IP của máy), Địa chỉ + Cổng SQL, Ghi chú nhiều dòng (anh
 * Được 07/12/2026: "ghi chú nên là textarea"). Ô xếp hai cột, nút ở chân thẻ kèm câu "có thay đổi chưa lưu".
 * Nút Lưu chỉ sáng khi có thay đổi thật và chỉ gửi trường đã đổi (`PATCH /api/vpn/servers/{id}` → lệnh `server.update`).
 * Không có `vpn_server.write` thì chỉ xem; đồng bộ một chiều thì ô khóa kèm lời giải thích.
 */
export function VpnServerInfoCard({ server }: { server: VpnServer }) {
  const gate = useVpnActionGate('vpn_server', 'write')
  return (
    <Card className="gap-0 py-0">
      <CardHeader className="border-b px-5 py-4 [.border-b]:pb-4">
        <CardTitle className="text-base">Thông tin</CardTitle>
        <CardDescription>
          Máy chủ MISA và trạng thái kết nối.{gate.hint ? ` ${gate.hint}.` : ''}
        </CardDescription>
      </CardHeader>
      <CardContent className="px-0">
        {gate.visible ? (
          // `key` theo bản đã lưu: webhook về đổi máy chủ thì biểu mẫu dựng lại từ dữ liệu mới, không giữ nháp cũ.
          <VpnServerInfoForm
            key={`${server.id}-${server.synced_at}`}
            server={server}
            locked={gate.disabled}
          />
        ) : (
          <dl className="grid gap-x-6 gap-y-4 p-5 sm:grid-cols-2">
            <ReadOnlyField label="Tên máy chủ" value={server.name} />
            <ReadOnlyField label="Thiết bị" value={server.has_peer ? 'Đã liên kết' : 'Chưa gắn'} />
            <ReadOnlyField label="Địa chỉ" value={server.host} />
            <ReadOnlyField label="Cổng SQL" value={server.port ? String(server.port) : null} />
            <ReadOnlyField label="Ghi chú" value={server.description} />
          </dl>
        )}
      </CardContent>
    </Card>
  )
}

function VpnServerInfoForm({ server, locked }: { server: VpnServer; locked: boolean }) {
  const saved = vpnServerToInfo(server)
  const [values, setValues] = useState<VpnServerInfoValues>(saved)
  const [error, setError] = useState('')
  const busy = useRef(false)
  const update = useUpdateVpnServer()
  const peers = useVpnPeers()
  const body = toVpnServerInfoBody(values, saved)
  const dirty = Object.keys(body).length > 0

  const set = (patch: Partial<VpnServerInfoValues>) => {
    setValues((prev) => ({ ...prev, ...patch }))
    setError('')
  }

  const peerOptions = (peers.data ?? []).map((p) => ({ value: p.id, label: getVpnPeerLabel(p) }))
  //  Máy đang gắn có thể đã bị xóa khỏi NetBird — vẫn phải hiện được nó, không thì ô trông như chưa gắn gì.
  if (values.peerId && !peerOptions.some((o) => o.value === values.peerId)) {
    //  Chưa nạp xong danh sách thì đừng bày mã peer thô (`d9jg10c3…`) — người xem tưởng hỏng.
    const label = peers.data ? `${values.peerId} (máy không còn tồn tại)` : 'Đang tải thiết bị…'
    peerOptions.unshift({ value: values.peerId, label })
  }

  const pickPeer = (peerId: string) => {
    const peer = peers.data?.find((p) => p.id === peerId)
    set({ peerId, ...(peer?.ip ? { host: peer.ip } : {}) })
  }

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (busy.current || !dirty) return
    const problem = validateVpnServerInfo(values)
    setError(problem)
    if (problem) return
    busy.current = true
    update.mutate(
      { id: server.id, body },
      {
        onSuccess: () => toast.success(`Đã lưu máy chủ ${values.name.trim()}`),
        onSettled: () => {
          busy.current = false
        },
      },
    )
  }

  return (
    <form onSubmit={submit}>
      <div className="grid gap-x-4 gap-y-5 p-5 sm:grid-cols-2">
        <div className="grid gap-2">
          <Label htmlFor="vpn-server-name">Tên máy chủ</Label>
          <Input
            id="vpn-server-name"
            value={values.name}
            maxLength={255}
            disabled={locked}
            onChange={(e) => set({ name: e.target.value })}
            placeholder="VD: MISA-KT-01"
          />
        </div>

        <div className="grid gap-2">
          <Label>Thiết bị</Label>
          <SearchSelect
            value={values.peerId}
            onChange={pickPeer}
            options={peerOptions}
            clearable={Boolean(values.peerId)}
            disabled={locked}
            placeholder="— Chưa gán —"
            searchPlaceholder="Tìm theo tên hoặc IP…"
            emptyMessage="Không tìm thấy máy nào."
          />
          {peers.isError && (
            <p className="text-xs text-destructive">Không tải được danh sách máy từ webvpn.</p>
          )}
          {peers.data?.length === 0 && (
            <p className="text-xs text-muted-foreground">
              Chưa có máy nào — cài phần mềm kết nối trên máy MISA trước.
            </p>
          )}
        </div>

        <div className="grid gap-2">
          <Label htmlFor="vpn-server-host">Địa chỉ (IP/hostname)</Label>
          <Input
            id="vpn-server-host"
            className="font-mono"
            value={values.host}
            maxLength={255}
            disabled={locked}
            onChange={(e) => set({ host: e.target.value })}
            placeholder="VD: 192.168.1.10"
          />
          <p className="text-xs text-muted-foreground">
            Tự điền từ IP của thiết bị khi chọn; vẫn sửa lại được.
          </p>
        </div>

        <div className="grid content-start gap-2">
          <Label htmlFor="vpn-server-port">Cổng SQL</Label>
          <Input
            id="vpn-server-port"
            className="font-mono"
            value={values.port}
            inputMode="numeric"
            maxLength={5}
            disabled={locked}
            onChange={(e) => set({ port: e.target.value })}
            placeholder="1433"
          />
          <p className="text-xs text-muted-foreground">Đừng gõ cổng vào ô Địa chỉ.</p>
        </div>

        <div className="grid gap-2 sm:col-span-2">
          <Label htmlFor="vpn-server-note">Ghi chú</Label>
          <Textarea
            id="vpn-server-note"
            rows={3}
            className="min-h-20 resize-y"
            value={values.description}
            maxLength={255}
            disabled={locked}
            onChange={(e) => set({ description: e.target.value })}
            placeholder="Mô tả ngắn: máy đặt ở đâu, dùng cho pháp nhân nào…"
          />
          <p className="text-right text-xs text-muted-foreground tabular-nums">
            {values.description.length}/255
          </p>
        </div>
      </div>

      <div className="flex items-center justify-between gap-3 border-t bg-muted/30 px-5 py-3">
        <p className={cn('text-xs text-muted-foreground', error && 'text-sm text-destructive')}>
          {error || (dirty ? 'Có thay đổi chưa lưu.' : 'Chưa có thay đổi.')}
        </p>
        <div className="flex items-center gap-2">
          {dirty && (
            <Button
              type="button"
              variant="ghost"
              size="sm"
              disabled={update.isPending}
              onClick={() => setValues(saved)}
            >
              Hoàn tác
            </Button>
          )}
          <Button type="submit" size="sm" disabled={locked || !dirty || update.isPending}>
            {update.isPending ? 'Đang lưu…' : 'Lưu thay đổi'}
          </Button>
        </div>
      </div>
    </form>
  )
}
