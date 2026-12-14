import { useRef, useState } from 'react'
import { BadgeCheck, Ban, KeyRound, Send, Undo2, Workflow } from 'lucide-react'
import { toast } from 'sonner'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { ITEM_CODE_REQUEST_STATUS, ITEM_CODE_REQUEST_STATUS_CODE as S, labelOf } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { itemCodeRequestApi } from '../api/item-code-request-api'
import { statusBadgeVariant } from '../config/item-code-request-crud'
import { useItemCodeRequestAction } from '../hooks/use-item-code-requests'
import type { ItemCodeRequest } from '../types/item-code-request'

const GUIDE: Record<number, string> = {
  [S.DRAFT]: 'Phiếu nháp: người khai sửa được. Gửi duyệt khi đã đủ thuộc tính bắt buộc.',
  [S.PENDING]: 'Đang chờ duyệt. Người khai không tự duyệt phiếu của mình.',
  [S.APPROVED]: 'Đã duyệt. Kế toán tạo mã trên MISA rồi ghi mã về đây; hệ kích hoạt mã ngay lúc ghi.',
  [S.ACTIVATED]: 'Mã đã có trong danh mục, chọn được trên YCMH, ĐMH và định mức.',
  [S.RETURNED]: 'Bị trả lại: người khai sửa theo lý do rồi gửi duyệt lại.',
  [S.CANCELLED]: 'Phiếu đã hủy.',
}

/**
 * Thẻ "Trạng thái và thao tác" ở cột phải trang phiếu khai mã mới. Nút hiện theo trạng thái và quyền; máy chủ vẫn chặn lại
 * từng bước (người khai không tự duyệt, phiếu đang chạy luồng nhiều bước thì không duyệt thẳng ở đây).
 */
export function ItemCodeRequestActions({ row }: { row: ItemCodeRequest }) {
  const { can } = usePermission()
  const userId = useAuthStore((s) => s.user?.id)
  const action = useItemCodeRequestAction(row.id)
  const busyRef = useRef(false)
  const [dialog, setDialog] = useState<'return' | 'cancel' | 'misa' | null>(null)
  const [misaCode, setMisaCode] = useState('')

  const isRequester = !!userId && row.created_by === userId
  const editable = row.status === S.DRAFT || row.status === S.RETURNED
  const inFlow = row.approval_instance_id > 0
  const pendingOneStep = row.status === S.PENDING && !inFlow

  const run = (label: string, call: () => Promise<ItemCodeRequest>, done?: () => void) => {
    if (busyRef.current) return
    busyRef.current = true
    action.mutate(call, {
      onSuccess: () => {
        toast.success(label)
        done?.()
      },
      onSettled: () => (busyRef.current = false),
    })
  }

  return (
    <Card className="gap-3 p-5">
      <div className="-mx-5 -mt-1 flex items-center justify-between border-b px-5 pb-3">
        <span className="flex items-center gap-2 font-medium">
          <Workflow className="size-4 text-primary" />
          Trạng thái và thao tác
        </span>
        <Badge variant={statusBadgeVariant(row.status)}>{labelOf(ITEM_CODE_REQUEST_STATUS, String(row.status))}</Badge>
      </div>
      <p className="text-sm text-muted-foreground">{GUIDE[row.status]}</p>
      {row.decision_note && (row.status === S.RETURNED || row.status === S.CANCELLED) && (
        <p className="text-sm">
          <span className="text-muted-foreground">Lý do: </span>
          {row.decision_note}
        </p>
      )}
      {row.status === S.PENDING && inFlow && (
        <p className="text-sm text-muted-foreground">Phiếu đang chạy luồng phê duyệt nhiều bước: duyệt ở màn Phê duyệt.</p>
      )}

      <div className="flex flex-wrap gap-2">
        {editable && isRequester && can('item_code_request', 'create') && (
          <Button
            type="button"
            disabled={action.isPending}
            onClick={() => run('Đã gửi duyệt', () => itemCodeRequestApi.submit(row.id))}
          >
            <Send />
            Gửi duyệt
          </Button>
        )}
        {pendingOneStep && can('item_code_request', 'approve') && !isRequester && (
          <Button
            type="button"
            disabled={action.isPending}
            onClick={() => run('Đã duyệt phiếu', () => itemCodeRequestApi.approve(row.id))}
          >
            <BadgeCheck />
            Duyệt
          </Button>
        )}
        {pendingOneStep && can('item_code_request', 'approve') && (
          <Button type="button" variant="outline" disabled={action.isPending} onClick={() => setDialog('return')}>
            <Undo2 />
            Trả lại
          </Button>
        )}
        {row.status === S.APPROVED && can('item_code_request', 'write') && (
          <Button
            type="button"
            disabled={action.isPending}
            onClick={() => {
              setMisaCode(row.proposed_code)
              setDialog('misa')
            }}
          >
            <KeyRound />
            Ghi mã MISA
          </Button>
        )}
        {row.status !== S.ACTIVATED && row.status !== S.CANCELLED && (isRequester || can('item_code_request', 'cancel')) && (
          <Button type="button" variant="outline" disabled={action.isPending} onClick={() => setDialog('cancel')}>
            <Ban />
            Hủy phiếu
          </Button>
        )}
      </div>

      <ReasonConfirmDialog
        open={dialog === 'return'}
        onOpenChange={(open) => setDialog(open ? 'return' : null)}
        title="Trả lại phiếu khai mã"
        description="Người khai sẽ thấy lý do, sửa phiếu rồi gửi duyệt lại."
        confirmText="Trả lại"
        maxLength={500}
        pending={action.isPending}
        onConfirm={(reason) =>
          run('Đã trả lại phiếu', () => itemCodeRequestApi.returnToRequester(row.id, reason), () => setDialog(null))
        }
      />
      <ReasonConfirmDialog
        open={dialog === 'cancel'}
        onOpenChange={(open) => setDialog(open ? 'cancel' : null)}
        title="Hủy phiếu khai mã"
        description="Phiếu đã hủy không gửi duyệt lại được. Cần mã thì lập phiếu mới."
        confirmText="Hủy phiếu"
        destructive
        maxLength={500}
        pending={action.isPending}
        onConfirm={(reason) => run('Đã hủy phiếu', () => itemCodeRequestApi.cancel(row.id, reason), () => setDialog(null))}
      />
      <Dialog open={dialog === 'misa'} onOpenChange={(open) => setDialog(open ? 'misa' : null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Ghi mã đã tạo trên MISA</DialogTitle>
            <DialogDescription>
              Ghi xong, hệ tạo mã hàng kèm thuộc tính ngay. Mã phải đúng tiền tố, mẫu số của loại và chưa có trong danh mục.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-1.5">
            <Label htmlFor="icr-misa">Mã MISA</Label>
            <Input id="icr-misa" maxLength={50} value={misaCode} onChange={(e) => setMisaCode(e.target.value)} />
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setDialog(null)}>
              Đóng
            </Button>
            <Button
              type="button"
              disabled={action.isPending || !misaCode.trim()}
              onClick={() =>
                run(
                  'Đã ghi mã MISA và kích hoạt mã',
                  () => itemCodeRequestApi.recordMisaCode(row.id, misaCode.trim()),
                  () => setDialog(null),
                )
              }
            >
              <KeyRound />
              Ghi mã và kích hoạt
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  )
}
