import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/shared/ui/sheet'
import { useSupplierLicenses } from '../hooks/use-processor-docs'
import type { DueItem } from '../types/processor'
import { LicenseDetailSheet } from './license-detail-sheet'

/**
 * Khung chi tiết giấy phép mở NGAY trên màn *Hạn giấy tờ nơi gia công* (duoc-CR-917): trước đây bấm một dòng là nhảy sang trang nhà cung cấp
 * rồi mới bật khung. Dòng của màn hạn không đủ trường nên lấy giấy đầy đủ từ danh sách giấy của nơi gia công (gồm cả giấy đã thay).
 */
export function DueLicenseSheet({ row, onClose }: { row: DueItem; onClose: () => void }) {
  const supplierId = row.supplier_id ?? 0
  const { data, isLoading, isError } = useSupplierLicenses(supplierId, true)
  const license = data?.find((l) => l.id === row.id)

  if (license) {
    return <LicenseDetailSheet license={license} supplierId={supplierId} supplierName={row.supplier_name || row.supplier_code} onClose={onClose} />
  }
  return (
    <Sheet open onOpenChange={(open) => !open && onClose()}>
      <SheetContent side="right" className="w-full overflow-y-auto sm:max-w-xl">
        <SheetHeader>
          <SheetTitle>Chi tiết giấy phép</SheetTitle>
          <SheetDescription>{row.doc_label}</SheetDescription>
        </SheetHeader>
        <p className="px-4 py-10 text-center text-sm text-muted-foreground" role="status">
          {isLoading ? 'Đang tải giấy phép…' : isError ? 'Không tải được giấy phép, hãy đóng rồi mở lại.' : 'Giấy phép này không còn.'}
        </p>
      </SheetContent>
    </Sheet>
  )
}
