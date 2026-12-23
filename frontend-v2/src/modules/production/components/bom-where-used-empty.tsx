import { Button } from '@/shared/ui/button'

interface BomWhereUsedEmptyProps {
  productCode: string
  onOpenBomTab: () => void
  onIncludeInactive: () => void
}

/**
 * Tab *Dùng trong sản phẩm* khi chưa bản định mức hiệu lực nào dùng mã (duoc-CR-873): nói tab để làm gì và chỉ sang tab *Định mức*, thay
 * cho bảng rỗng chín cột kèm bộ lọc. Gặp nhiều nhất ở thành phẩm, vốn ít khi là thành phần của mã khác.
 */
export function BomWhereUsedEmpty({ productCode, onOpenBomTab, onIncludeInactive }: BomWhereUsedEmptyProps) {
  return (
    <div className="mx-auto max-w-xl space-y-3 px-2 py-8 text-center max-md:py-5">
      <p className="text-sm font-semibold">Chưa có sản phẩm nào đang dùng mã <span className="font-mono">{productCode}</span></p>
      <p className="text-sm text-muted-foreground">
        Tab này cho biết mã đang xem là thành phần của những sản phẩm nào, để biết chỗ bị ảnh hưởng khi mã hết hàng, đổi giá hay ngưng
        dùng. Muốn xem mã này làm từ gì thì mở tab Định mức.
      </p>
      <div className="flex flex-wrap justify-center gap-2">
        <Button type="button" variant="outline" size="sm" onClick={onOpenBomTab}>Mở tab Định mức</Button>
        <Button type="button" variant="ghost" size="sm" onClick={onIncludeInactive}>Tìm cả bản nháp, bản cũ</Button>
      </div>
    </div>
  )
}
