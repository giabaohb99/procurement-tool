import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/shared/ui/sheet'
import { useLegalName } from '../hooks/use-legal-names'
import type { AllowedProcessorRow } from '../types/allowed-processor'
import { LegalRecordCard } from './legal-record-card'

/**
 * Khung *chi tiết* của một dòng màn *Nơi gia công được phép* (duoc-CR-910): mở đúng hồ sơ cho phép nơi đó làm tên đó, dùng lại nguyên thẻ hồ sơ
 * của trang Tên pháp lý nên xem và sửa (phạm vi, các bên, giấy tờ) đều theo quyền sẵn có, không rời danh sách đang lọc.
 */
export function AllowedProcessorRecordSheet({ row, onClose }: { row: AllowedProcessorRow; onClose: () => void }) {
  const { data, isLoading, isError } = useLegalName(row.legal_name_id)
  const record = data?.records.find((r) => r.id === row.record_id)

  return (
    <Sheet open onOpenChange={(open) => !open && onClose()}>
      <SheetContent side="right" className="w-full gap-0 overflow-y-auto sm:max-w-3xl">
        <SheetHeader className="gap-1 border-b pr-12">
          <SheetTitle className="leading-snug">{row.legal_name}</SheetTitle>
          <SheetDescription>
            {row.processor_name} được làm tên này{row.lessee_names && `, bên được dùng tên: ${row.lessee_names}`}.{' '}
            <Link to={appRoutes.production.legalNameDetail(row.legal_name_id)} className="whitespace-nowrap text-primary hover:underline">Mở trang tên pháp lý</Link>
          </SheetDescription>
        </SheetHeader>
        <div className="p-4 max-md:p-3">
          {record ? <LegalRecordCard record={record} /> : (
            <p className="py-10 text-center text-sm text-muted-foreground" role="status">
              {isLoading ? 'Đang tải hồ sơ…' : isError ? 'Không tải được hồ sơ, hãy thử lại.' : 'Hồ sơ này không còn.'}
            </p>
          )}
        </div>
      </SheetContent>
    </Sheet>
  )
}
