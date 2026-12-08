import { KeyRound, ShieldOff, X } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { useSetVpnAccessBulk, useVpnSyncMode } from '../hooks/use-vpn'
import type { VpnAccessBulkResult } from '../types/vpn'
import { getOutOfScopeErrors, summarizeVpnBulkResult } from '../utils/vpn-access-bulk'

/** Trần của máy chủ (`PUT /api/vpn/access/bulk`): 200 người, 500 ô một lượt. */
export const VPN_BULK_MAX_PEOPLE = 200
const VPN_BULK_MAX_PAIRS = 500

interface VpnAccessBulkBarProps {
  /** Id người dùng webvpn (bản gương) đang tick — giữ qua các trang. */
  selectedIds: number[]
  servers: { id: number; name: string }[]
  onClear: () => void
  /**
   * Chỉ THU quyền, không cấp, không ô chọn máy chủ — tab Người có quyền của MỘT máy chủ (ai trong danh sách cũng đã có
   * quyền nên "Cấp quyền" vô nghĩa, anh Được 08/12/2026).
   */
  revokeOnly?: boolean
}

function notify(result: VpnAccessBulkResult, allowed: boolean) {
  const { tone, message } = summarizeVpnBulkResult(result, allowed)
  toast[tone](message)
}

/**
 * Thanh cấp / thu quyền HÀNG LOẠT của ma trận Quyền kết nối (anh Được 07/12/2026: "cấp phép đồng loạt thay vì click
 * từng cái"; lượt hai "làm lại UI, hơi tệ"): thanh NỔI ở đáy màn, hàng lọc phía trên giữ nguyên. Trái: số người đã chọn
 * + Bỏ chọn; giữa: ô chọn NHIỀU máy chủ có tìm kiếm (lượt ba, anh Được:
 * "nên là select, nhiều máy chủ thì sao"; mặc định chọn hết, phải còn ít nhất một); phải: **Thu quyền** ·
 * **Cấp quyền**. Hỏi lại trước khi gửi; webvpn từ chối người ngoài phạm vi máy chủ thì người có quyền duyệt được hỏi tiếp
 * rồi gửi lại riêng các ô đó. Một chiều / quá trần thì hai nút khóa kèm lời giải thích. Chặn bấm chồng bằng `useRef`.
 */
export function VpnAccessBulkBar({
  selectedIds,
  servers,
  onClear,
  revokeOnly = false,
}: VpnAccessBulkBarProps) {
  const { can } = usePermission()
  const { data: mode } = useVpnSyncMode()
  const mutation = useSetVpnAccessBulk()
  const busy = useRef(false)
  //  Máy chủ BỎ chọn (không phải đã chọn): máy chủ mới xuất hiện trong danh sách thì mặc định được chọn luôn.
  const [excluded, setExcluded] = useState<Set<number>>(new Set())
  const twoWay = Boolean(mode?.two_way)
  const canApprove = can('vpn_access', 'approve')

  const targetServers = servers.filter((s) => !excluded.has(s.id))
  const pairs = selectedIds.length * targetServers.length
  const hint = !twoWay
    ? 'Đang đồng bộ một chiều (webvpn → ERP): sửa quyền ở webvpn, hoặc bật Hai chiều'
    : targetServers.length === 0
      ? 'Chọn ít nhất một máy chủ'
      : selectedIds.length > VPN_BULK_MAX_PEOPLE || pairs > VPN_BULK_MAX_PAIRS
        ? `Tối đa ${VPN_BULK_MAX_PEOPLE} người và ${VPN_BULK_MAX_PAIRS} ô một lượt — bỏ bớt người hoặc máy chủ`
        : undefined
  const serverLabel =
    targetServers.length === 1 ? targetServers[0].name : `${targetServers.length} máy chủ`

  const pickServers = (ids: number[]) => {
    const keep = new Set(ids)
    setExcluded(new Set(servers.filter((s) => !keep.has(s.id)).map((s) => s.id)))
  }

  const retryOutOfScope = async (first: VpnAccessBulkResult) => {
    const outOfScope = getOutOfScopeErrors(first)
    if (!canApprove || outOfScope.length === 0) return
    const names = outOfScope
      .slice(0, 5)
      .map((e) => `${e.person} (${e.server})`)
      .join(', ')
    const ok = await confirm({
      title: 'Cấp quyền ngoài phạm vi',
      message: `${outOfScope.length} ô ngoài phạm vi pháp nhân / phòng ban của máy chủ: ${names}${outOfScope.length > 5 ? '…' : ''}. Vẫn cấp quyền?`,
      confirmLabel: 'Vẫn cấp quyền',
      tone: 'default',
    })
    if (!ok) return
    //  Các ô ngoài phạm vi không nhất thiết là một tích người × máy chủ → gửi lại từng máy chủ một.
    const byServer = new Map<number, number[]>()
    outOfScope.forEach((e) =>
      byServer.set(e.server_id, [...(byServer.get(e.server_id) ?? []), e.remote_user_id]),
    )
    for (const [id, people] of byServer) {
      const again = await mutation.mutateAsync({
        remote_user_ids: people,
        server_ids: [id],
        allowed: true,
        allow_out_of_scope: true,
      })
      notify(again, true)
    }
  }

  const run = async (allowed: boolean) => {
    if (busy.current || hint) return
    busy.current = true
    try {
      const ok = await confirm({
        title: `${allowed ? 'Cấp' : 'Thu'} quyền ${serverLabel} cho ${selectedIds.length} nhân sự?`,
        message: allowed
          ? `Mỗi người được nối VPN tới ${targetServers.map((s) => s.name).join(', ')}. Lệnh gửi ngay sang webvpn; webvpn có thể từ chối người ngoài phạm vi máy chủ.`
          : `Mỗi người mất quyền nối ${targetServers.map((s) => s.name).join(', ')}; phiên đang mở tới các máy đó bị ngắt.`,
        confirmLabel: allowed ? 'Cấp quyền' : 'Thu quyền',
        tone: allowed ? 'default' : undefined,
      })
      if (!ok) return
      const result = await mutation.mutateAsync({
        remote_user_ids: selectedIds,
        server_ids: targetServers.map((s) => s.id),
        allowed,
      })
      notify(result, allowed)
      if (allowed) await retryOutOfScope(result)
      onClear()
    } catch {
      //  Lỗi HTTP (409 / 403 / 422): `httpClient` đã toast câu của máy chủ.
    } finally {
      busy.current = false
    }
  }

  const disabled = Boolean(hint) || mutation.isPending
  return (
    <div
      role="region"
      aria-label="Cấp / thu quyền hàng loạt"
      className="fixed inset-x-3 bottom-4 z-40 mx-auto flex max-w-4xl flex-wrap items-center gap-x-4 gap-y-2 rounded-xl border bg-background px-3 py-2.5 shadow-lg md:inset-x-auto md:left-1/2 md:w-max md:-translate-x-1/2"
    >
      <div className="flex items-center gap-2">
        <span className="flex h-7 min-w-7 items-center justify-center rounded-full bg-primary px-2 text-sm font-semibold text-primary-foreground">
          {selectedIds.length}
        </span>
        <span className="text-sm font-medium whitespace-nowrap">nhân sự đã chọn</span>
        <Button
          type="button"
          variant="ghost"
          size="sm"
          className="h-7 px-2 text-muted-foreground"
          onClick={onClear}
        >
          <X />
          Bỏ chọn
        </Button>
      </div>

      {!revokeOnly && (
        <div className="flex items-center gap-2 border-l pl-4 max-md:border-l-0 max-md:pl-0">
          <span className="text-xs text-muted-foreground">Máy chủ</span>
          <div className="w-60">
            <MultiPicker
              value={targetServers.map((sv) => sv.id)}
              onChange={pickServers}
              options={servers.map((sv) => ({ id: sv.id, label: sv.name }))}
              placeholder="Chọn máy chủ"
              searchPlaceholder="Tìm máy chủ…"
              emptyMessage="Không có máy chủ nào khớp."
              summaryInTrigger
            />
          </div>
        </div>
      )}

      <div className="ml-auto flex items-center gap-2" title={hint}>
        <Button
          type="button"
          size="sm"
          variant={revokeOnly ? 'destructive' : 'outline'}
          disabled={disabled}
          onClick={() => void run(false)}
        >
          <ShieldOff />
          Thu quyền
        </Button>
        {!revokeOnly && (
          <Button type="button" size="sm" disabled={disabled} onClick={() => void run(true)}>
            <KeyRound />
            Cấp quyền
          </Button>
        )}
      </div>
    </div>
  )
}
