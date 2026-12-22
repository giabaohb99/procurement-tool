import { FileText } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { contractTypeLabel } from '../config/contract-type-options'
import type { Contract } from '../types/contract'
import { contractExpiryBadge } from '../utils/expiry-display'
import { ContractStatusBadge } from './contract-status-badge'
import { ContractExpiryCell, DaysLeftCell, ProcessingChip } from './expiry-cells'

/**
 * Đầu khung thông tin ở trang chi tiết hợp đồng (duoc-CR-870): tên, số và loại hợp đồng, tình trạng hạn kèm số ngày còn lại.
 * Trạng thái và chữ ký chỉ nêu khi khác thường (không còn *Hiệu lực*, *Chưa ký*).
 */
export function ContractDetailHero({ contract }: { contract: Contract }) {
  const badge = contractExpiryBadge(contract)
  return (
    <div className="-mx-3 flex items-start gap-3 border-b px-3 pb-3 sm:-mx-5 sm:px-5 sm:pb-4">
      <span className={cn('flex size-12 shrink-0 items-center justify-center rounded-xl', TONE_CLASS[badge?.tone ?? 'neutral'])}>
        <FileText className="size-6" aria-hidden />
      </span>
      <div className="min-w-0 flex-1">
        <h1 className="text-xl leading-tight font-semibold break-words text-navy">{contract.title || contract.code}</h1>
        <p className="mt-0.5 mb-2 text-sm break-words text-muted-foreground">
          {[contract.code, contractTypeLabel(contract.contract_type)].filter(Boolean).join(' · ')}
        </p>
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1.5 text-sm">
          <ContractExpiryCell contract={contract} />
          {/*  Từ `lg` thẻ Thời hạn đứng ngay bên cạnh đã ghi số ngày. */}
          <span className="lg:hidden">
            <DaysLeftCell days={contract.days_left} state={contract.is_processing ? (contract.processor_expiry ?? null) : undefined} />
          </span>
          {contract.is_processing && <ProcessingChip />}
          {!contract.signed && <Badge variant="secondary">Chưa ký</Badge>}
          {contract.status !== 'active' && <ContractStatusBadge contract={contract} />}
        </div>
      </div>
    </div>
  )
}
