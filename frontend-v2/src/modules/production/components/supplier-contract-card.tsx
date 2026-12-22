import { Building2, Handshake } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import { formatDate } from '@/shared/utils/format-date'
import { contractTypeLabel } from '../config/contract-type-options'
import type { Contract } from '../types/contract'
import { ContractExpiryCell, DaysLeftCell, ProcessingChip } from './expiry-cells'

/**
 * Một HỢP ĐỒNG ở khổ điện thoại (duoc-CR-858; màn Hợp đồng dùng lại kèm `partyName` ở duoc-CR-870), thay bảng 10 cột trong `DataTable.mobileCard`. Đầu thẻ: số hợp
 * đồng + nhãn hiệu lực; rồi từng dòng chữ: tên, loại · trạng thái, ngày ký và ngày hết hạn kèm số ngày còn lại, công ty ký; không có khung con.
 * Đã ký là trường hợp thường nên chỉ gắn nhãn khi *Chưa ký*. Mục trống bỏ hẳn. Cả thẻ là một nút mở chi tiết nên không lồng liên kết.
 */
export function SupplierContractCard({ contract, companyName, partyName }: { contract: Contract; companyName?: string; partyName?: string }) {
  const startDate = formatDate(contract.start_date)
  const endDate = formatDate(contract.end_date)
  //  Danh sách chung (có `partyName`): *Hiệu lực* là chuyện thường và dễ lẫn với nhãn hạn, chỉ nêu trạng thái khác.
  const status = partyName !== undefined && contract.status === 'active' ? '' : contract.status_label || contract.status
  const facts = [contractTypeLabel(contract.contract_type), status].filter(Boolean)
  return (
    <div className="space-y-1 text-sm">
      <div className="flex items-start justify-between gap-2">
        <span className="flex min-w-0 flex-wrap items-center gap-1.5">
          <span className="font-semibold text-primary [overflow-wrap:anywhere]">{contract.code || 'Chưa có số'}</span>
          {contract.is_processing && <ProcessingChip />}
          {!contract.signed && <Badge variant="secondary">Chưa ký</Badge>}
        </span>
        <span className="shrink-0">
          <ContractExpiryCell contract={contract} />
        </span>
      </div>
      {contract.title && <p className="font-medium [overflow-wrap:anywhere]">{contract.title}</p>}
      {partyName && (
        <p className="flex items-start gap-1.5 text-[13px]">
          <Handshake className="mt-0.5 size-3.5 shrink-0 text-muted-foreground" aria-hidden />
          <span className="min-w-0 break-words">{partyName}</span>
        </p>
      )}
      {facts.length > 0 && <p className="text-[13px] text-muted-foreground">{facts.join(' · ')}</p>}
      {(startDate || endDate) && (
        <p className="flex flex-wrap gap-x-3 text-[13px] text-muted-foreground tabular-nums">
          {startDate && <span>Ký {startDate}</span>}
          {endDate && (
            <span>
              Hết hạn {endDate}{' '}
              <DaysLeftCell
                days={contract.days_left}
                state={contract.is_processing ? (contract.processor_expiry ?? null) : undefined}
              />
            </span>
          )}
        </p>
      )}
      {companyName && (
        <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <Building2 className="size-3.5 shrink-0" aria-hidden />
          <span className="min-w-0 break-words">{companyName}</span>
        </p>
      )}
    </div>
  )
}
