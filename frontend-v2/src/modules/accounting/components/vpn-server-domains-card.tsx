import { Check, Globe, Plus, Trash2 } from 'lucide-react'
import { type FormEvent, useRef, useState } from 'react'
import { toast } from 'sonner'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { CopyButton } from '@/shared/ui/copy-button'
import { Input } from '@/shared/ui/input'
import {
  useAddVpnServerDomain,
  useRemoveVpnServerDomain,
  useSetVpnServerPrimaryDomain,
  useVpnActionGate,
} from '../hooks/use-vpn-admin'
import type { VpnServer, VpnServerDomain } from '../types/vpn'
import { getVpnDnsZone } from '../utils/vpn-server-detail'
import { validateVpnDomainLabel } from '../utils/vpn-server-form'

/** Một lệnh đang chạy cho cả thẻ — đặt hiển thị / gỡ / gán dùng chung một chốt, khỏi bắn hai lệnh chéo nhau. */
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

interface DomainRowProps {
  server: VpnServer
  domain: VpnServerDomain
  canEdit: boolean
  guard: ReturnType<typeof useOneAtATime>
}

function DomainRow({ server, domain, canEdit, guard }: DomainRowProps) {
  const setPrimary = useSetVpnServerPrimaryDomain()
  const remove = useRemoveVpnServerDomain()
  const vars = { serverId: server.id, domainId: domain.id }
  const pending = setPrimary.isPending || remove.isPending

  const makePrimary = () =>
    guard((release) =>
      setPrimary.mutate(vars, {
        onSuccess: () => toast.success(`Đã đặt ${domain.name} làm tên miền hiển thị`),
        onSettled: release,
      }),
    )
  const detach = () =>
    guard((release) =>
      remove.mutate(vars, {
        onSuccess: () => toast.success(`Đã gỡ tên miền ${domain.name}`),
        onSettled: release,
      }),
    )

  return (
    <li className="flex items-center justify-between gap-3 py-2">
      <div className="flex min-w-0 flex-wrap items-center gap-2">
        <span className="truncate font-mono text-sm">{domain.name}</span>
        <CopyButton value={domain.name} label="tên miền" className="-ml-1" />
        {domain.is_primary && (
          <Badge variant="secondary" className="border-0 bg-primary/10 text-primary">
            Hiển thị
          </Badge>
        )}
        {domain.is_auto && (
          <Badge variant="secondary" className="border-0 font-normal">
            Tự động
          </Badge>
        )}
      </div>
      {canEdit && (
        <div className="flex shrink-0 items-center gap-1">
          {!domain.is_primary && (
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="h-8"
              disabled={pending}
              onClick={makePrimary}
            >
              <Check aria-hidden />
              Đặt hiển thị
            </Button>
          )}
          <ConfirmIconButton
            icon={Trash2}
            title={`Gỡ ${domain.name}`}
            destructive
            disabled={pending}
            confirmTitle={`Gỡ tên miền ${domain.name}?`}
            confirmDescription="Webvpn xóa bản ghi DNS của tên miền này; ai đang dùng tên này để vào máy sẽ phải đổi sang địa chỉ khác."
            confirmLabel="Gỡ"
            onConfirm={detach}
          />
        </div>
      )}
    </li>
  )
}

/**
 * Thẻ **Tên miền (mật danh)** của trang chi tiết máy chủ — y thẻ cùng tên của webvpn: ô nhập chỉ nhận NHÃN (`misa`), đuôi
 * vùng DNS hiện sẵn bên cạnh; danh sách tên miền kèm nhãn **Hiển thị** (tên chính, hiện ở danh sách và app nhân viên) và
 * **Tự động**, nút **Đặt hiển thị** và gỡ. Cần `vpn_server.write`; đang một chiều thì chỉ xem.
 */
export function VpnServerDomainsCard({ server }: { server: VpnServer }) {
  const gate = useVpnActionGate('vpn_server', 'write')
  const add = useAddVpnServerDomain()
  const guard = useOneAtATime()
  const [label, setLabel] = useState('')
  const [error, setError] = useState('')
  const canEdit = gate.visible && !gate.disabled
  const zone = getVpnDnsZone(server.domains)

  const submit = (event: FormEvent) => {
    event.preventDefault()
    const problem = validateVpnDomainLabel(label)
    setError(problem)
    if (problem) return
    const value = label.trim().toLowerCase()
    guard((release) =>
      add.mutate(
        { serverId: server.id, label: value },
        {
          onSuccess: () => {
            toast.success(`Đã gán tên miền ${zone ? `${value}.${zone}` : value}`)
            setLabel('')
          },
          onSettled: release,
        },
      ),
    )
  }

  return (
    <Card className="gap-0 py-0">
      <CardHeader className="border-b px-5 py-4 [.border-b]:pb-4">
        <CardTitle className="flex items-center gap-2 text-base">
          <Globe className="size-4 text-muted-foreground" aria-hidden />
          Tên miền (mật danh)
        </CardTitle>
        <CardDescription>
          Tên hiển thị thay cho IP thật. Một máy chủ gắn được nhiều tên miền; tên miền chính là cái
          hiện ở danh sách và trên app nhân viên.{gate.hint ? ` ${gate.hint}.` : ''}
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-3 p-5">
        {gate.visible && (
          <form onSubmit={submit} className="grid gap-1.5">
            <div className="flex items-center gap-2">
              <div className="flex min-w-0 flex-1 items-center rounded-md border pr-3 focus-within:ring-1 focus-within:ring-ring">
                <Input
                  value={label}
                  onChange={(e) => {
                    setLabel(e.target.value)
                    setError('')
                  }}
                  maxLength={63}
                  placeholder="misa"
                  aria-label="Nhãn tên miền mới"
                  disabled={!canEdit}
                  className="border-0 shadow-none focus-visible:ring-0"
                />
                {zone && <span className="shrink-0 text-sm text-muted-foreground">.{zone}</span>}
              </div>
              <Button type="submit" disabled={!canEdit || add.isPending || !label.trim()}>
                <Plus aria-hidden />
                Gán
              </Button>
            </div>
            {error ? (
              <p className="text-xs text-destructive">{error}</p>
            ) : (
              !zone && (
                <p className="text-xs text-muted-foreground">
                  Chỉ nhập nhãn — webvpn tự ghép phần đuôi tên miền.
                </p>
              )
            )}
          </form>
        )}
        {server.domains.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">
            Chưa có tên miền nào — danh sách đang hiện địa chỉ IP thật.
          </p>
        ) : (
          <ul className="divide-y">
            {server.domains.map((d) => (
              <DomainRow key={d.id} server={server} domain={d} canEdit={canEdit} guard={guard} />
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  )
}
