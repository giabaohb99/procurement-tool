import { FileText, Plus } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import type { LegalRecord } from '../types/legal'
import { LegalRecordCard } from './legal-record-card'
import { PRODUCT_TAB_PRIMARY_BUTTON_CLASS } from './product-tab-header-style'

interface LegalNameRecordsTabProps {
  records: LegalRecord[]
  highlightDocId: number | null
  /** Có khi người xem có `legal_name.create`; không có thì không vẽ nút *Thêm hồ sơ* ở đâu cả. */
  onAdd?: () => void
}

/**
 * Tab *Hồ sơ* của trang một tên: các thẻ hồ sơ. Không bọc thêm một thẻ ngoài: mỗi hồ sơ đã là một thẻ có bảng giấy tờ bên trong, bọc nữa
 * là ba lớp khung lồng nhau. Chưa có hồ sơ thì một khối giữa có câu báo và nút thêm (lúc đó trang không vẽ nút ở hàng tab).
 */
export function LegalNameRecordsTab({ records, highlightDocId, onAdd }: LegalNameRecordsTabProps) {
  const addButton = onAdd && (
    <Button type="button" size="sm" className={PRODUCT_TAB_PRIMARY_BUTTON_CLASS} onClick={onAdd}>
      <Plus className="size-4" />
      Thêm hồ sơ
    </Button>
  )
  if (records.length === 0) {
    return (
      <div className="flex flex-col items-center gap-3 rounded-xl border border-dashed bg-card px-4 py-10 text-center">
        <FileText className="size-8 text-muted-foreground/50" aria-hidden />
        <p className="text-sm text-muted-foreground">Tên này chưa có hồ sơ nào.</p>
        {addButton}
      </div>
    )
  }
  // Có hồ sơ thì nút *Thêm hồ sơ* nằm cùng hàng với dải tab (trang vẽ), ở đây chỉ còn các thẻ: bỏ hàng đầu mục "Hồ sơ pháp lý N" lặp lại nhãn tab.
  return <div className="space-y-3">{records.map((r) => <LegalRecordCard key={r.id} record={r} highlightDocId={highlightDocId} />)}</div>
}
