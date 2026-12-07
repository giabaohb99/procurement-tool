import { Loader2 } from 'lucide-react'
import { type FormEvent, useRef, useState } from 'react'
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
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { RequiredMark } from '@/shared/ui/required-mark'
import { Textarea } from '@/shared/ui/textarea'
import { useCreateVpnServer, useUpdateVpnServer, useVpnOrgs } from '../hooks/use-vpn-admin'
import type { VpnOrgOption, VpnServer } from '../types/vpn'
import {
  type VpnServerFormValues,
  emptyVpnServerForm,
  toVpnServerCreateBody,
  toVpnServerUpdateBody,
  validateVpnServerForm,
  vpnServerToForm,
} from '../utils/vpn-server-form'

const toOptions = (rows: VpnOrgOption[] | undefined) =>
  (rows ?? []).map((o) => ({ id: o.id, label: o.name, hint: o.code || undefined }))

interface VpnServerFormDialogProps {
  /** Có = sửa máy chủ này; không = thêm mới. */
  server?: VpnServer | null
  onClose: () => void
}

/**
 * Thêm / sửa máy chủ kế toán (duoc-CR-805). Gửi đồng bộ sang webvpn: webvpn tạo nhóm / chính sách NetBird và tự cấp
 * quyền cho người thuộc phạm vi; bị từ chối thì `httpClient` toast lý do, hộp GIỮ NGUYÊN để sửa tiếp. Sửa chỉ gửi trường
 * đã đổi. Trang chỉ dựng hộp này khi mở nên giá trị ban đầu lấy thẳng từ `server`.
 */
export function VpnServerFormDialog({ server, onClose }: VpnServerFormDialogProps) {
  const editing = Boolean(server)
  const [initial] = useState<VpnServerFormValues>(() =>
    server ? vpnServerToForm(server) : emptyVpnServerForm(),
  )
  const [values, setValues] = useState(initial)
  const [error, setError] = useState('')
  const { data: orgs, isLoading: orgsLoading } = useVpnOrgs()
  const create = useCreateVpnServer()
  const update = useUpdateVpnServer()
  const busy = useRef(false)
  const pending = create.isPending || update.isPending

  //  Sửa ô nào thì tắt câu lỗi cũ — để nó đứng đó sau khi đã sửa đúng là bảo người dùng một điều sai.
  const set = <K extends keyof VpnServerFormValues>(key: K, value: VpnServerFormValues[K]) => {
    setValues((v) => ({ ...v, [key]: value }))
    setError('')
  }

  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (busy.current) return
    const problem = validateVpnServerForm(values)
    setError(problem)
    if (problem) return
    const name = values.name.trim()
    const done = {
      onSuccess: () => {
        toast.success(editing ? `Đã lưu máy chủ ${name}` : `Đã thêm máy chủ ${name}`)
        onClose()
      },
      onSettled: () => {
        busy.current = false
      },
    }
    if (server) {
      const body = toVpnServerUpdateBody(values, initial)
      if (Object.keys(body).length === 0) {
        onClose()
        return
      }
      busy.current = true
      update.mutate({ id: server.id, body }, done)
      return
    }
    busy.current = true
    create.mutate(toVpnServerCreateBody(values), done)
  }

  return (
    <Dialog open onOpenChange={(next) => !next && !pending && onClose()}>
      <DialogContent className="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>{editing ? `Sửa máy chủ — ${server?.name}` : 'Thêm máy chủ'}</DialogTitle>
          <DialogDescription>
            {editing
              ? 'Đổi phạm vi thì webvpn thu hồi quyền người rơi ra ngoài và tự cấp cho người mới thuộc phạm vi.'
              : 'Webvpn tạo nhóm và chính sách kết nối, rồi tự cấp quyền cho người thuộc phạm vi.'}
          </DialogDescription>
        </DialogHeader>
        <form id="vpn-server-form" onSubmit={submit} className="grid gap-4">
          <div className="grid gap-4 sm:grid-cols-[1fr_1fr_6rem]">
            <div className="grid gap-1.5">
              <Label htmlFor="vpn-server-name">
                Tên máy chủ
                <RequiredMark hint="Bắt buộc" />
              </Label>
              <Input
                id="vpn-server-name"
                value={values.name}
                onChange={(e) => set('name', e.target.value)}
                maxLength={255}
              />
            </div>
            <div className="grid gap-1.5">
              <Label htmlFor="vpn-server-host">
                Địa chỉ
                <RequiredMark hint="Bắt buộc" />
              </Label>
              <Input
                id="vpn-server-host"
                value={values.host}
                onChange={(e) => set('host', e.target.value)}
                maxLength={255}
                placeholder="10.0.0.5"
              />
            </div>
            <div className="grid gap-1.5">
              <Label htmlFor="vpn-server-port">Cổng</Label>
              <Input
                id="vpn-server-port"
                inputMode="numeric"
                value={values.port}
                onChange={(e) => set('port', e.target.value)}
                maxLength={5}
              />
            </div>
          </div>
          <div className="grid gap-1.5">
            <Label htmlFor="vpn-server-description">Mô tả</Label>
            <Textarea
              id="vpn-server-description"
              rows={2}
              value={values.description}
              onChange={(e) => set('description', e.target.value)}
              maxLength={255}
            />
          </div>
          <div className="grid gap-1.5">
            <Label>
              Công ty
              <RequiredMark hint="Chọn ít nhất một công ty" />
            </Label>
            <MultiPicker
              value={values.companyIds}
              onChange={(ids) => set('companyIds', ids)}
              options={toOptions(orgs?.companies)}
              placeholder={orgsLoading ? 'Đang tải…' : 'Chọn công ty'}
              searchPlaceholder="Tìm công ty…"
              emptyMessage="Chưa có công ty nào từ webvpn."
              chipsInTrigger
            />
          </div>
          <div className="grid gap-1.5">
            <Label>Phòng ban</Label>
            <MultiPicker
              value={values.departmentIds}
              onChange={(ids) => set('departmentIds', ids)}
              options={toOptions(orgs?.departments)}
              placeholder={orgsLoading ? 'Đang tải…' : 'Chọn phòng ban'}
              searchPlaceholder="Tìm phòng ban…"
              emptyMessage="Chưa có phòng ban nào từ webvpn."
              chipsInTrigger
            />
            <p className="text-xs text-muted-foreground">Để trống = cả công ty dùng chung.</p>
          </div>
          {error && <p className="text-sm text-destructive">{error}</p>}
        </form>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose} disabled={pending}>
            Hủy
          </Button>
          <Button type="submit" form="vpn-server-form" disabled={pending}>
            {pending && <Loader2 className="animate-spin" aria-hidden />}
            {editing ? 'Lưu' : 'Thêm máy chủ'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
