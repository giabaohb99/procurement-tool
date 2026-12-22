import { ChevronRight } from 'lucide-react'
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { AuditTimeline } from '@/shared/audit'
import { useAuditLogs } from '@/shared/audit/use-audit-logs'
import { appRoutes } from '@/shared/constants/app-routes'
import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { useSuppliers } from '../hooks/use-suppliers'
import type { Contract } from '../types/contract'
import { getTermProgress } from '../utils/contract-term'
import { contractExpiryBadge } from '../utils/expiry-display'
import { ContractFilesCard } from './contract-files-card'
import { ContractProcessingActions } from './contract-processing-actions'
import { DaysLeftCell } from './expiry-cells'

const BAR_CLASS: Record<string, string> = { danger: 'bg-destructive', pending: 'bg-amber-500', done: 'bg-emerald-500' }

function FactRow({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex justify-between gap-4 px-3 py-2.5 sm:px-5">
      <dt className="shrink-0 text-muted-foreground">{label}</dt>
      <dd className="min-w-0 text-right font-medium break-words">{children}</dd>
    </div>
  )
}

/** Thời hạn đã đi tới đâu, ghi chú gia hạn, và các nút gia công (tự ẩn khi thiếu quyền). */
function ContractTermCard({ contract, formDirty }: { contract: Contract; formDirty: boolean }) {
  const progress = getTermProgress(contract.start_date, contract.end_date, contract.days_left)
  const tone = contractExpiryBadge(contract)?.tone ?? 'neutral'
  return (
    <Card className="gap-0 overflow-hidden p-0">
      <div className="space-y-2.5 px-3 py-3 sm:px-5 sm:py-4">
        <div className="flex items-baseline justify-between gap-3 text-sm">
          <h2 className="font-semibold">Thời hạn</h2>
          {contract.end_date ? (
            <DaysLeftCell days={contract.days_left} state={contract.is_processing ? (contract.processor_expiry ?? null) : undefined} />
          ) : (
            <span className="text-muted-foreground">Không thời hạn</span>
          )}
        </div>
        {progress !== null && (
          <div className="h-1.5 overflow-hidden rounded-full bg-muted" aria-hidden>
            <div className={cn('h-full rounded-full', BAR_CLASS[tone] ?? 'bg-primary')} style={{ width: `${progress}%` }} />
          </div>
        )}
        <div className="flex justify-between gap-4 text-sm">
          <span>
            <span className="block text-xs text-muted-foreground">Ngày ký</span>
            {formatDate(contract.start_date) || 'Chưa ghi'}
          </span>
          <span className="text-right">
            <span className="block text-xs text-muted-foreground">Ngày hết hạn</span>
            {formatDate(contract.end_date) || 'Chưa ghi'}
          </span>
        </div>
        {contract.is_renewing && contract.renewal_note && (
          <p className="text-sm break-words text-muted-foreground">Gia hạn: {contract.renewal_note}</p>
        )}
      </div>
      <div className="flex flex-col gap-2 border-t px-3 py-3 empty:hidden sm:px-5">
        <ContractProcessingActions contract={contract} formDirty={formDirty} />
      </div>
    </Card>
  )
}

/**
 * Bên còn lại đứng tên trên hợp đồng, thay tab *Đối tác liên quan* cũ. Là nhà cung cấp thì tra hồ sơ theo mã.
 *
 * Lọc bằng `code`, KHÔNG bằng `search`: tham số lạ bị máy chủ bỏ qua im lặng và trả nguyên trang đầu. Lọc kiểu LIKE nên vẫn
 * phải khớp lại đúng mã, kẻo gắn hồ sơ của nhà cung cấp khác vào hợp đồng.
 */
function ContractPartnerCard({ contract }: { contract: Contract }) {
  const { can } = usePermission()
  const lookup = contract.party_type === 'supplier' && can('supplier', 'read') && Boolean(contract.party_code)
  const { data } = useSuppliers({ code: contract.party_code, page_size: 20 }, { enabled: lookup })
  const supplier = lookup ? data?.items?.find((item) => item.code === contract.party_code) : undefined
  if (!contract.party_name && !contract.party_code) return null
  return (
    <Card className="gap-0 overflow-hidden p-0">
      <div className="px-3 pt-3 pb-2.5 sm:px-5 sm:pt-4">
        <h2 className="text-sm font-semibold">{contract.party_type_label || 'Đối tác'}</h2>
        <p className="mt-1 text-sm break-words">{contract.party_name || contract.party_code}</p>
      </div>
      <dl className="divide-y border-t text-sm empty:hidden">
        {contract.party_name && contract.party_code && <FactRow label="Mã đối tác">{contract.party_code}</FactRow>}
        {supplier?.tax_code && <FactRow label="Mã số thuế">{supplier.tax_code}</FactRow>}
        {supplier?.contact_person && <FactRow label="Người liên hệ">{supplier.contact_person}</FactRow>}
        {supplier?.phone && <FactRow label="Điện thoại">{supplier.phone}</FactRow>}
      </dl>
      {lookup && data && !supplier && (
        <p className="border-t px-3 py-2.5 text-sm text-muted-foreground sm:px-5">Không có nhà cung cấp nào mang mã này trong danh mục.</p>
      )}
      {supplier && (
        <Link
          to={appRoutes.production.supplierDetail(supplier.id)}
          className="flex items-center justify-between gap-3 border-t px-3 py-2.5 text-sm font-medium text-primary hover:bg-muted/50 sm:px-5"
        >
          Xem hồ sơ nhà cung cấp
          <ChevronRight className="size-4 shrink-0" aria-hidden />
        </Link>
      )}
    </Card>
  )
}

/** Cột phải (điện thoại: phần dưới) trang chi tiết hợp đồng (duoc-CR-870): thời hạn, đối tác, tệp đính kèm, rồi lịch sử khi đã có thao tác. */
export function ContractDetailRelated({ contract, formDirty }: { contract: Contract; formDirty: boolean }) {
  const { data: logs } = useAuditLogs('contract', contract.id)
  return (
    <div className="space-y-4">
      {/*  Màn hẹp phần này đứng riêng, không thấy đầu khung bên biểu mẫu, nên nhắc lại đang xem hợp đồng nào. */}
      <p className="text-sm break-words lg:hidden">
        <span className="font-semibold">{contract.title || contract.code}</span>
        {contract.title && <span className="text-muted-foreground"> · {contract.code}</span>}
      </p>
      <ContractTermCard contract={contract} formDirty={formDirty} />
      <ContractPartnerCard contract={contract} />
      <ContractFilesCard contractId={contract.id} />
      {(logs?.length ?? 0) > 0 && <AuditTimeline dense entity="contract" entityId={contract.id} />}
    </div>
  )
}
