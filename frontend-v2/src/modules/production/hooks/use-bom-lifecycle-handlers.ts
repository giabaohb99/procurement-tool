import { toast } from 'sonner'
import { useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { confirm } from '@/shared/ui/confirm-dialog'
import { bomApi } from '../api/bom-api'
import type { BomSummary } from '../types/bom'
import { getBomActions } from '../utils/bom-actions'
import { useBomLifecycle } from './use-boms'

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
 * Việc vòng đời của một bản: Lên hiệu lực, Đặt mặc định, Hết hiệu lực, Xuất Excel. Nút nào hiện do `getBomActions` quyết theo
 * trạng thái và quyền; backend vẫn chặn thật. Bấm đúp bị chặn bằng `useSingleFlight` (`busy` chỉ để báo hiệu).
 */
export function useBomLifecycleHandlers(bom: BomSummary, exportScope: BomExportScope | null) {
  const { can } = usePermission()
  const once = useSingleFlight()
  const lifecycle = useBomLifecycle(bom.product_id)
  const [exporting, setExporting] = useState(false)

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

  /** `onDone` chạy khi máy chủ nhận (để nơi gọi đóng hộp lý do). */
  const retire = (reason: string, onDone: () => void) =>
    once(async () => {
      try {
        const result = await lifecycle.retire.mutateAsync({ id: bom.id, note: reason })
        onDone()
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

  return {
    actions: getBomActions(bom, can),
    busy: lifecycle.activate.isPending || lifecycle.setDefault.isPending || lifecycle.retire.isPending,
    retiring: lifecycle.retire.isPending,
    exporting,
    activate,
    setDefault,
    retire,
    exportFile,
  }
}
