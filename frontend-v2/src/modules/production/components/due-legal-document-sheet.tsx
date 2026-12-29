import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'
import { Button } from '@/shared/ui/button'
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetTitle } from '@/shared/ui/sheet'
import { formatDate } from '@/shared/utils/format-date'
import type { LegalExpiringItem } from '../types/processor'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'
import { legalRowTarget } from '../utils/processor-documents'
import { DetailSheetRow } from './detail-sheet-row'
import { DaysLeftCell, ToneBadge } from './expiry-cells'

/**
 * Khung chi tiết giấy pháp lý sản phẩm mở NGAY trên màn *Hạn giấy tờ nơi gia công* (duoc-CR-917), cho cả hai bảng của màn bấm vào đều
 * mở khung. Khung để xem và đính tệp quét; sửa hay gia hạn thì bấm *Mở hồ sơ pháp lý* để tới đúng giấy trong hồ sơ.
 */
export function DueLegalDocumentSheet({ row, backTo, onClose }: { row: LegalExpiringItem; backTo: string; onClose: () => void }) {
  const { can } = usePermission()
  return (
    <Sheet open onOpenChange={(open) => !open && onClose()}>
      <SheetContent side="right" className="w-full overflow-y-auto sm:max-w-xl">
        <SheetHeader>
          <SheetTitle>Chi tiết giấy pháp lý</SheetTitle>
          <SheetDescription>{row.doc_type_label} của {row.legal_name}</SheetDescription>
        </SheetHeader>
        <div className="space-y-4 px-4">
          <div className="flex flex-wrap items-center gap-2">
            <ToneBadge badge={{ label: row.state_label, tone: PROCESSOR_STATE_TONE[row.state] ?? 'neutral' }} />
            <DaysLeftCell days={row.days_left} state={row.state} />
          </div>
          <dl className="divide-y">
            <DetailSheetRow label="Tên pháp lý">{row.legal_name}</DetailSheetRow>
            <DetailSheetRow label="Mã pháp lý">{row.legal_name_code}</DetailSheetRow>
            <DetailSheetRow label="Số giấy">{row.doc_no}</DetailSheetRow>
            <DetailSheetRow label="Ngày hết hạn">{formatDate(row.valid_to ?? '')}</DetailSheetRow>
            {row.is_renewing && <DetailSheetRow label="Ghi chú gia hạn">{row.renewal_note || 'Đang gia hạn'}</DetailSheetRow>}
            <DetailSheetRow label="Mã bị ảnh hưởng">{row.affected_products ? `${row.affected_products} mã sản phẩm` : 'Không có'}</DetailSheetRow>
          </dl>
          <DocumentAttachmentsCard entity="legal_document" entityId={row.id} canManage={can('legal_name', 'write')} />
        </div>
        <SheetFooter className="flex-row flex-wrap gap-2">
          <Button asChild size="sm">
            <Link to={legalRowTarget(row)} state={{ backTo }}>Mở hồ sơ pháp lý</Link>
          </Button>
        </SheetFooter>
      </SheetContent>
    </Sheet>
  )
}
