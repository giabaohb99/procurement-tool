import { useRef } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { BadgeCheck, Undo2 } from 'lucide-react'
import { toast } from 'sonner'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { queryKeys } from '@/shared/constants/query-keys'
import { getCrudDetailKey, getCrudRootKey } from '@/shared/crud'
import { SUPPLIER_ITEM_MAP_STATUS, SUPPLIER_ITEM_MAP_STATUS_CODE, labelOf } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { formatDateTime } from '@/shared/utils/format-date'
import { itemMasterApi } from '../api/item-master-api'
import type { SupplierItemMap } from '../types/supplier-item-map'

const API_PATH = '/api/supplier-item-maps'

/**
 * Khối "Trạng thái chốt" ở cột phải trang chi tiết mã NCC gia công (câu 11: QLDL chốt, NCC không cần xác nhận). Chỉ dòng ĐÃ
 * CHỐT dùng để tự đổi mã khi nạp tồn / công nợ NCC gửi. Sửa mã của dòng đã chốt thì máy chủ tự đưa về Chưa chốt.
 * Người nhập và người chốt là hai người (chốt 30/11/2026): ai đã tạo / sửa dòng thì thấy lời nhắc thay cho nút Chốt —
 * máy chủ cũng chặn, đây chỉ để khỏi bấm rồi mới biết.
 */
export function SupplierItemMapStatusCard({ row }: { row: SupplierItemMap }) {
  const { can } = usePermission()
  const qc = useQueryClient()
  const busyRef = useRef(false)
  const confirmed = row.status === SUPPLIER_ITEM_MAP_STATUS_CODE.CONFIRMED
  const inactive = row.status === SUPPLIER_ITEM_MAP_STATUS_CODE.INACTIVE
  const userId = useAuthStore((s) => s.user?.id)
  const isMaker = !!userId && (row.created_by === userId || row.updated_by === userId)
  const canApprove = can('supplier_item_map', 'approve') && !inactive

  const mutation = useMutation({
    mutationFn: (confirm: boolean) =>
      confirm ? itemMasterApi.confirmMaps([row.id]) : itemMasterApi.unconfirmMaps([row.id]),
    onSuccess: (_, confirm) => {
      void qc.invalidateQueries({ queryKey: getCrudDetailKey(API_PATH, String(row.id)) })
      void qc.invalidateQueries({ queryKey: getCrudRootKey(API_PATH) })
      void qc.invalidateQueries({ queryKey: queryKeys.decisions.byRecord(API_PATH, row.id) })
      toast.success(confirm ? 'Đã chốt cặp mã' : 'Đã bỏ chốt cặp mã')
    },
    onSettled: () => {
      busyRef.current = false
    },
  })
  const run = (confirm: boolean) => {
    if (busyRef.current) return
    busyRef.current = true
    mutation.mutate(confirm)
  }

  return (
    <Card className="gap-3 p-5">
      <div className="-mx-5 -mt-1 flex items-center justify-between border-b px-5 pb-3">
        <span className="flex items-center gap-2 font-medium">
          <BadgeCheck className="size-4 text-primary" />
          Trạng thái chốt
        </span>
        <Badge variant={confirmed ? 'default' : 'secondary'}>
          {labelOf(SUPPLIER_ITEM_MAP_STATUS, String(row.status))}
        </Badge>
      </div>
      {confirmed ? (
        <p className="text-sm text-muted-foreground">
          {row.confirmed_by_name || 'Không rõ người chốt'} chốt lúc {formatDateTime(row.confirmed_at) || '—'}.
        </p>
      ) : (
        <p className="text-sm text-muted-foreground">
          {inactive
            ? 'Cặp mã đang ngưng dùng, không chốt được.'
            : 'Chưa chốt: chưa dùng để tự đổi mã khi nạp tồn hay công nợ NCC gửi.'}
        </p>
      )}
      {row.product_exists === false && (
        <p className="text-sm text-destructive">Mã DEGO {row.product_code} không có trong danh mục mã hàng.</p>
      )}
      {canApprove && !confirmed && isMaker && (
        <p className="text-sm text-muted-foreground">Bạn đã nhập hoặc sửa dòng này nên cần người khác chốt.</p>
      )}
      {canApprove && (confirmed || !isMaker) && (
        <Button
          type="button"
          variant={confirmed ? 'outline' : 'default'}
          disabled={mutation.isPending || (!confirmed && row.product_exists === false)}
          onClick={() => run(!confirmed)}
        >
          {confirmed ? <Undo2 /> : <BadgeCheck />}
          {confirmed ? 'Bỏ chốt' : 'Chốt cặp mã'}
        </Button>
      )}
    </Card>
  )
}
