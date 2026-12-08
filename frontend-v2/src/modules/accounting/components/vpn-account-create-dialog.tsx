import { Loader2, UserPlus } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { useCreateVpnAccount, useVpnAccountCandidates } from '../hooks/use-vpn-admin'

interface VpnAccountCreateDialogProps {
  onClose: () => void
}

/**
 * Cấp tài khoản app VPN cho một nhân sự ERP (duoc-CR-805, anh Được 08/12/2026: tạo nhân sự trên ERP là nhân viên đăng nhập
 * được app). Chọn nhân sự → ERP gửi mã NV, họ tên, email, công ty, phòng ban sang webvpn; webvpn tạo tài khoản vai trò
 * Nhân viên, tự cấp quyền máy chủ theo công ty / phòng ban và gửi mail đặt mật khẩu. Người mới hiện ở ma trận sau vài
 * giây, gạt thêm máy chủ ở đó. Hồ sơ chưa đủ (thiếu email, công ty / phòng ban chưa có bên webvpn) thì hiện lý do, khóa nút.
 */
export function VpnAccountCreateDialog({ onClose }: VpnAccountCreateDialogProps) {
  const [employeeId, setEmployeeId] = useState('')
  const { data, isLoading } = useVpnAccountCandidates(true)
  const create = useCreateVpnAccount()
  const busy = useRef(false)

  const options = useMemo(
    () =>
      (data ?? []).map((e) => ({
        value: String(e.id),
        label: e.full_name,
        hint: e.blocker ? `${e.code} · ${e.blocker}` : e.code,
      })),
    [data],
  )
  const picked = data?.find((e) => String(e.id) === employeeId)

  const submit = () => {
    if (!picked || picked.blocker || busy.current) return
    busy.current = true
    create.mutate(picked.id, {
      onSuccess: () => {
        toast.success(`Đã cấp tài khoản VPN cho ${picked.full_name}`, {
          description: `Mail đặt mật khẩu đã gửi tới ${picked.email}. Mật khẩu ban đầu là mã NV ${picked.code}.`,
        })
        onClose()
      },
      //  Chỉ mở lại khi LỖI: thành công là hộp đóng, mở cờ sớm thì cú bấm thứ hai của một lần bấm đúp gửi lệnh lần nữa
      //  và webvpn tạo tài khoản lần hai (hoặc báo trùng email cho một việc vừa thành công).
      onError: () => {
        busy.current = false
      },
    })
  }

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Cấp tài khoản VPN</DialogTitle>
          <DialogDescription>
            Nhân sự nhận mail đặt mật khẩu và đăng nhập app VPN bằng mã NV. Quyền máy chủ cấp tự động theo công ty /
            phòng ban; cần thêm máy nào thì gạt ở ma trận sau khi người mới hiện ra.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-1.5">
          <Label>Nhân sự</Label>
          <SearchSelect
            value={employeeId}
            onChange={setEmployeeId}
            options={options}
            disabled={isLoading}
            placeholder={isLoading ? 'Đang tải…' : 'Chọn nhân sự'}
            searchPlaceholder="Tìm theo tên hoặc mã…"
            emptyMessage="Không tìm thấy nhân sự nào."
          />
        </div>
        {picked && (
          <dl className="grid grid-cols-[7rem_1fr] gap-x-3 gap-y-1 rounded-md border p-3 text-sm">
            <dt className="text-muted-foreground">Mã NV</dt>
            <dd>{picked.code}</dd>
            <dt className="text-muted-foreground">Email</dt>
            <dd className="break-all">{picked.email || '—'}</dd>
            <dt className="text-muted-foreground">Công ty</dt>
            <dd>{picked.company_name || '—'}</dd>
            <dt className="text-muted-foreground">Phòng ban</dt>
            <dd>{picked.department_name || '—'}</dd>
          </dl>
        )}
        {picked?.blocker && <p className="text-sm text-destructive">Chưa cấp được: {picked.blocker}.</p>}
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>
            Hủy
          </Button>
          <Button type="button" disabled={!picked || Boolean(picked.blocker) || create.isPending} onClick={submit}>
            {create.isPending ? <Loader2 className="animate-spin" aria-hidden /> : <UserPlus aria-hidden />}
            Cấp tài khoản
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
