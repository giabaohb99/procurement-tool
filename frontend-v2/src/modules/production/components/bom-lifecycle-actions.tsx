import { Download } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { bomApi } from '../api/bom-api'
import { useBomLifecycle } from '../hooks/use-boms'
import type { BomDetail } from '../types/bom'
import { BOM_RETIRE_REASON_MAX, getBomActions } from '../utils/bom-actions'

/** Kết quả bung gần nhất: nếu là mọi tầng thì *Xuất Excel* xuất đúng số đó, không thì xuất một tầng. */
export interface BomExportScope {
  levels: '1' | 'all'
  qty: number
}

function errorText(error: unknown): string {
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  if (status === 409) return 'Đang có người sửa định mức, thử lại sau ít giây'
  return extractErrorMessage(error)
}

/**
 * Nút vòng đời của một bản: Lên hiệu lực, Đặt mặc định, Hết hiệu lực, Xuất Excel. Nút nào hiện do `getBomActions` quyết theo
 * trạng thái và quyền; backend vẫn chặn thật. Bấm đúp bị chặn bằng `useSingleFlight` (`disabled` chỉ để báo hiệu).
 */
export function BomLifecycleActions({ bom, exportScope }: { bom: BomDetail; exportScope: BomExportScope | null }) {
  const { can } = usePermission()
  const once = useSingleFlight()
  const lifecycle = useBomLifecycle(bom.product_id)
  const [retireOpen, setRetireOpen] = useState(false)
  const [exporting, setExporting] = useState(false)
  const actions = getBomActions(bom, can)
  const busy = lifecycle.activate.isPending || lifecycle.setDefault.isPending || lifecycle.retire.isPending

  if (actions.length === 0) return null

  const activate = () =>
    once(async () => {
      const replaced = bom.replaces_bom_id !== null
      const ok = await confirm({
        title: 'Lên hiệu lực',
        tone: 'default',
        confirmLabel: 'Lên hiệu lực',
        message: replaced
          ? `Bản ${bom.version_no} (${bom.code}) là bản thay: bản cũ sẽ hết hiệu lực và bản này nhận cờ mặc định.`
          : `Cho bản ${bom.version_no} (${bom.code}) lên hiệu lực?`,
      })
      if (!ok) return
      try {
        await lifecycle.activate.mutateAsync(bom.id)
        toast.success('Đã lên hiệu lực')
      } catch (error) {
        toast.error(errorText(error))
      }
    })

  const setDefault = () =>
    once(async () => {
      const ok = await confirm({
        title: 'Đặt mặc định',
        tone: 'default',
        confirmLabel: 'Đặt mặc định',
        message: `Đặt bản ${bom.version_no} (${bom.code}) làm mặc định? Bản mặc định cũ của cùng bộ sẽ thôi mặc định.`,
      })
      if (!ok) return
      try {
        await lifecycle.setDefault.mutateAsync(bom.id)
        toast.success('Đã đặt mặc định')
      } catch (error) {
        toast.error(errorText(error))
      }
    })

  const retire = (reason: string) =>
    once(async () => {
      try {
        const result = await lifecycle.retire.mutateAsync({ id: bom.id, note: reason })
        setRetireOpen(false)
        toast.success('Đã cho hết hiệu lực')
        // `default_lost` chỉ nằm trong phản hồi này (tải lại là mất), nên báo ngay.
        if (result.warnings?.some((w) => w.code === 'default_lost')) {
          toast.warning('Mã không còn bản mặc định cho bộ này')
        }
      } catch (error) {
        toast.error(errorText(error))
      }
    })

  const exportFile = () =>
    once(async () => {
      setExporting(true)
      try {
        await bomApi.exportFile(bom, exportScope?.levels === 'all' ? exportScope : { levels: '1' })
      } catch (error) {
        toast.error(errorText(error))
      } finally {
        setExporting(false)
      }
    })

  return (
    <div className="flex flex-wrap items-center gap-2">
      {actions.includes('activate') && (
        <Button type="button" size="sm" disabled={busy} onClick={() => void activate()}>
          Lên hiệu lực
        </Button>
      )}
      {actions.includes('setDefault') && (
        <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => void setDefault()}>
          Đặt mặc định
        </Button>
      )}
      {actions.includes('retire') && (
        <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => setRetireOpen(true)}>
          Hết hiệu lực
        </Button>
      )}
      {actions.includes('export') && (
        <Button type="button" size="sm" variant="outline" disabled={exporting} onClick={() => void exportFile()}>
          <Download className="size-4" aria-hidden />
          Xuất Excel
        </Button>
      )}
      <ReasonConfirmDialog
        open={retireOpen}
        onOpenChange={setRetireOpen}
        title="Cho bản hết hiệu lực"
        description={`Lý do được ghép vào đầu ghi chú của bản; ghi chú cũ quá dài sẽ bị cắt ở 500 ký tự. Bản đang mặc định thì bộ này không còn bản mặc định.`}
        label="Lý do (bắt buộc)"
        confirmText="Hết hiệu lực"
        destructive
        maxLength={BOM_RETIRE_REASON_MAX}
        pending={lifecycle.retire.isPending}
        onConfirm={(reason) => void retire(reason)}
      />
    </div>
  )
}
