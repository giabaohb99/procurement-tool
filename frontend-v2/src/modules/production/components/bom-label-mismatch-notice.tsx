import { FilePlus2, Pencil, TriangleAlert } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { useBomLabelCheck } from '../hooks/use-bom-label-check'
import { useReviseBom } from '../hooks/use-revise-bom'
import type { BomLabelProblem } from '../types/bom-label-check'
import { isBomEditable } from '../utils/bom-actions'

interface BomLabelMismatchNoticeProps {
  productId: number
  /** Bản đang mở (trang bản): nút Sửa của chính nó gọi `onEditCurrent` thay vì chuyển trang. */
  currentBomId?: number
  onEditCurrent?: () => void
  /** Đang ở chế độ sửa: ẩn mọi nút để không bấm nhầm rời biểu mẫu. */
  editing?: boolean
  className?: string
}

/**
 * Cảnh báo các định mức của cùng một mã có nhãn thiếu hoặc khác tên (duoc-CR-928): bản nào, dòng nào, đang ghi gì, kèm nút vào sửa ngay.
 * Chỉ nhắc, không chặn thao tác nào; mọi bản đã khớp thì không hiện gì.
 */
export function BomLabelMismatchNotice({ productId, currentBomId, onEditCurrent, editing = false, className }: BomLabelMismatchNoticeProps) {
  const { can } = usePermission()
  const { reviseBom, pending } = useReviseBom()
  const { data } = useBomLabelCheck(productId, can('bom', 'read'))
  if (!data || data.items.length === 0) return null
  const hasDifferent = data.items.some((b) => b.problem === 'different')

  const renderAction = (bom: BomLabelProblem) => {
    if (editing) return null
    if (bom.status === BOM_STATUS_CODE.ACTIVE && can('bom', 'create')) {
      return (
        <Button type="button" size="sm" variant="outline" className="h-7 shrink-0 bg-card" disabled={pending} onClick={() => void reviseBom(bom.id)} aria-label={`Lập bản sửa của ${bom.code}`}>
          <FilePlus2 className="size-3.5" aria-hidden />Lập bản sửa
        </Button>
      )
    }
    if (!isBomEditable(bom) || !can('bom', 'write')) {
      if (bom.id === currentBomId) return null
      return (
        <Button asChild size="sm" variant="outline" className="h-7 shrink-0 bg-card">
          <Link to={appRoutes.production.bomDetail(bom.id)}>Mở bản</Link>
        </Button>
      )
    }
    const content = <><Pencil className="size-3.5" aria-hidden />Sửa</>
    return bom.id === currentBomId ? (
      <Button type="button" size="sm" variant="outline" className="h-7 shrink-0 bg-card" onClick={onEditCurrent} aria-label={`Sửa nhãn của ${bom.code}`}>{content}</Button>
    ) : (
      <Button asChild size="sm" variant="outline" className="h-7 shrink-0 bg-card">
        <Link to={`${appRoutes.production.bomDetail(bom.id)}?edit=1`} aria-label={`Sửa nhãn của ${bom.code}`}>{content}</Link>
      </Button>
    )
  }

  return (
    <div role="alert" className={cn('rounded-md border border-warning/40 border-l-4 border-l-warning bg-warning/10 px-3 py-2 text-sm', className)}>
      <p className="flex items-center gap-2 font-medium">
        <TriangleAlert className="size-4 shrink-0 text-warning" aria-hidden />
        {hasDifferent ? 'Nhãn giữa các định mức của mã này chưa cùng tên' : 'Có định mức chưa có nhãn'}
      </p>
      {data.expected_names.length > 0 && (
        <p className="mt-1 break-words pl-6">
          Tên nhãn đúng theo bản {data.expected_bom_code}: <strong className="font-medium">{data.expected_names.join('; ')}</strong>
        </p>
      )}
      <ul className="mt-1.5 divide-y divide-warning/20 pl-6">
        {data.items.map((bom) => (
          <li key={bom.id} className="flex items-center justify-between gap-3 py-1.5">
            <div className="min-w-0 break-words">
              <span className="font-medium">{bom.code}</span>
              <span className="text-muted-foreground"> · {bom.status_label}{bom.id === currentBomId && ' · bản đang mở'}</span>
              {bom.problem === 'missing' ? (
                <p>Chưa có dòng Nhãn</p>
              ) : (
                bom.labels.map((label) => <p key={label.line_no}>Dòng {label.line_no}: {label.name || 'chưa ghi tên'}</p>)
              )}
            </div>
            {renderAction(bom)}
          </li>
        ))}
      </ul>
    </div>
  )
}
