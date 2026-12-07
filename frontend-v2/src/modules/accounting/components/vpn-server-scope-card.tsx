import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { VPN_ORG_KIND_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { useUpdateVpnServer, useVpnActionGate, useVpnOrgs } from '../hooks/use-vpn-admin'
import type { VpnOrgOption, VpnServer } from '../types/vpn'
import { splitVpnServerScopes } from '../utils/vpn-server-form'

type ScopeKey = 'company_ids' | 'department_ids'

const sameIds = (a: number[], b: number[]) =>
  a.length === b.length && [...a].sort().join() === [...b].sort().join()

interface ScopeTabProps {
  server: VpnServer
  field: ScopeKey
  saved: number[]
  options: VpnOrgOption[]
  placeholder: string
  searchPlaceholder: string
  note: string
  locked: boolean
}

/** Một tab phạm vi — TỰ LƯU riêng (như webvpn): lưu công ty không gửi kèm phòng ban đang sửa dở và ngược lại. */
function ScopeTab({
  server,
  field,
  saved,
  options,
  placeholder,
  searchPlaceholder,
  note,
  locked,
}: ScopeTabProps) {
  const [draft, setDraft] = useState<number[] | null>(null)
  const update = useUpdateVpnServer()
  const busy = useRef(false)
  const value = draft ?? saved
  const dirty = draft !== null && !sameIds(draft, saved)

  const save = () => {
    if (busy.current || !dirty) return
    busy.current = true
    update.mutate(
      { id: server.id, body: { [field]: value } },
      {
        onSuccess: () => {
          toast.success('Đã lưu phạm vi truy cập')
          setDraft(null)
        },
        onSettled: () => {
          busy.current = false
        },
      },
    )
  }

  return (
    <div className="grid gap-3">
      <MultiPicker
        value={value}
        onChange={(ids) => setDraft(ids)}
        options={options.map((o) => ({ id: o.id, label: o.name, hint: o.code }))}
        placeholder={placeholder}
        searchPlaceholder={searchPlaceholder}
        emptyMessage="Không có lựa chọn nào khớp."
        disabled={locked}
        chipsInTrigger
        clearInTrigger
      />
      <p className="text-xs text-muted-foreground">{note}</p>
      {dirty && (
        <div className="flex items-center justify-end gap-2">
          <Button
            type="button"
            variant="ghost"
            size="sm"
            disabled={update.isPending}
            onClick={() => setDraft(null)}
          >
            Hoàn tác
          </Button>
          <Button type="button" size="sm" disabled={locked || update.isPending} onClick={save}>
            {update.isPending ? 'Đang lưu…' : 'Lưu'}
          </Button>
        </div>
      )}
    </div>
  )
}

/**
 * Thẻ **Phạm vi truy cập** — y thẻ cùng tên của webvpn: máy chủ phục vụ công ty nào, phòng ban nào (nhân sự cùng công
 * ty hoặc phòng ban được webvpn cấp quyền tự động). Hai tab Công ty / Phòng ban, mỗi tab tự lưu. Để trống cả hai được
 * (máy "chưa phân loại", cấp tay ở Quyền kết nối). Không có `vpn_server.write` thì chỉ xem danh sách tên.
 */
export function VpnServerScopeCard({ server }: { server: VpnServer }) {
  const gate = useVpnActionGate('vpn_server', 'write')
  const orgs = useVpnOrgs(gate.visible)
  const { companyIds, departmentIds } = splitVpnServerScopes(server.scopes)
  const names = (kind: number) => server.scopes.filter((s) => s.kind === kind)

  return (
    <Card className="gap-0 py-0">
      <CardHeader className="border-b px-5 py-4 [.border-b]:pb-4">
        <CardTitle className="text-base">Phạm vi truy cập</CardTitle>
        <CardDescription>
          Nhân sự cùng công ty hoặc cùng phòng ban với máy được cấp quyền tự động. Để trống cả hai
          thì phải cấp tay ở trang Quyền kết nối.
        </CardDescription>
      </CardHeader>
      <CardContent className="p-5">
        {gate.visible ? (
          // `key` theo bản đã lưu: webhook về thì tab dựng lại từ phạm vi mới, bỏ nháp đã lưu xong.
          <Tabs key={server.synced_at} defaultValue="companies">
            <TabsList className="w-full">
              <TabsTrigger value="companies" className="flex-1">
                Công ty ({companyIds.length})
              </TabsTrigger>
              <TabsTrigger value="departments" className="flex-1">
                Phòng ban ({departmentIds.length})
              </TabsTrigger>
            </TabsList>
            <TabsContent value="companies" className="pt-3">
              <ScopeTab
                server={server}
                field="company_ids"
                saved={companyIds}
                options={orgs.data?.companies ?? []}
                placeholder="Chưa gán — chọn công ty"
                searchPlaceholder="Tìm công ty…"
                note="Gỡ công ty chỉ đổi phạm vi, quyền đã cấp vẫn còn — thu hồi ở trang Quyền kết nối."
                locked={gate.disabled}
              />
            </TabsContent>
            <TabsContent value="departments" className="pt-3">
              <ScopeTab
                server={server}
                field="department_ids"
                saved={departmentIds}
                options={orgs.data?.departments ?? []}
                placeholder="Chưa gán — chọn phòng ban"
                searchPlaceholder="Tìm phòng ban…"
                note="Để trống = mọi phòng ban của các công ty đã chọn đều dùng chung máy này."
                locked={gate.disabled}
              />
            </TabsContent>
          </Tabs>
        ) : (
          <dl className="grid gap-3">
            {[
              { label: 'Công ty', items: names(VPN_ORG_KIND_CODE.COMPANY) },
              { label: 'Phòng ban', items: names(VPN_ORG_KIND_CODE.DEPARTMENT) },
            ].map(({ label, items }) => (
              <div key={label}>
                <dt className="text-xs text-muted-foreground">{label}</dt>
                <dd className="mt-1 flex flex-wrap gap-1 text-sm">
                  {items.length
                    ? items.map((o) => (
                        <Badge key={o.id} variant="secondary">
                          {o.name}
                        </Badge>
                      ))
                    : '—'}
                </dd>
              </div>
            ))}
          </dl>
        )}
      </CardContent>
    </Card>
  )
}
