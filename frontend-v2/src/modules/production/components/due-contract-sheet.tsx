import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetTitle } from '@/shared/ui/sheet'
import { formatDate } from '@/shared/utils/format-date'
import { contractTypeLabel } from '../config/contract-type-options'
import { useContract } from '../hooks/use-contracts'
import type { DueItem } from '../types/processor'
import { ContractFilesCard } from './contract-files-card'
import { ContractProcessingActions } from './contract-processing-actions'
import { ContractStatusBadge } from './contract-status-badge'
import { DetailSheetRow } from './detail-sheet-row'
import { ContractExpiryCell, DaysLeftCell } from './expiry-cells'

/**
 * Khung chi tiết hợp đồng mở NGAY trên màn *Hạn giấy tờ nơi gia công* (duoc-CR-917), cùng dáng với khung giấy phép để mọi dòng của
 * bảng bấm vào đều như nhau. Khung chỉ xem và gia hạn; sửa các ô khác thì bấm *Mở trang hợp đồng*.
 */
export function DueContractSheet({ row, backTo, onClose }: { row: DueItem; backTo: string; onClose: () => void }) {
  const { can } = usePermission()
  const { data: contract, isLoading, isError } = useContract(row.id)
  const partner = row.supplier_name || row.supplier_code

  return (
    <Sheet open onOpenChange={(open) => !open && onClose()}>
      <SheetContent side="right" className="w-full overflow-y-auto sm:max-w-xl">
        <SheetHeader>
          <SheetTitle>Chi tiết hợp đồng</SheetTitle>
          <SheetDescription>
            {contract?.title || row.doc_label}
            {partner && ' với '}
            {partner &&
              (row.supplier_id && can('supplier', 'read') ? (
                <Link to={`${appRoutes.production.supplierDetail(row.supplier_id)}?tab=contracts`} className="text-primary hover:underline">{partner}</Link>
              ) : (
                partner
              ))}
          </SheetDescription>
        </SheetHeader>

        {!contract ? (
          <p className="px-4 py-10 text-center text-sm text-muted-foreground" role="status">
            {isLoading ? 'Đang tải hợp đồng…' : isError ? 'Không tải được hợp đồng, hãy đóng rồi mở lại.' : 'Hợp đồng này không còn.'}
          </p>
        ) : (
          <div className="space-y-4 px-4">
            <div className="flex flex-wrap items-center gap-2">
              <ContractExpiryCell contract={contract} />
              <DaysLeftCell days={contract.days_left} state={contract.is_processing ? (contract.processor_expiry ?? null) : undefined} />
              {!contract.signed && <Badge variant="secondary">Chưa ký</Badge>}
              {contract.status !== 'active' && <ContractStatusBadge contract={contract} />}
            </div>

            <dl className="divide-y">
              <DetailSheetRow label="Số hợp đồng">{contract.code}</DetailSheetRow>
              <DetailSheetRow label="Loại hợp đồng">{contractTypeLabel(contract.contract_type)}</DetailSheetRow>
              <DetailSheetRow label="Công ty ký">{row.company_name}</DetailSheetRow>
              <DetailSheetRow label="Ngày ký">{formatDate(contract.start_date)}</DetailSheetRow>
              <DetailSheetRow label="Ngày hết hạn">{formatDate(contract.end_date)}</DetailSheetRow>
              {contract.is_renewing && <DetailSheetRow label="Ghi chú gia hạn">{contract.renewal_note || 'Đang gia hạn'}</DetailSheetRow>}
              <DetailSheetRow label="Ghi chú">{contract.note}</DetailSheetRow>
            </dl>

            <ContractFilesCard contractId={contract.id} />
          </div>
        )}

        <SheetFooter className="flex-row flex-wrap gap-2">
          {contract && <ContractProcessingActions contract={contract} withoutForm />}
          <Button asChild variant="outline" size="sm">
            <Link to={appRoutes.production.contractDetail(row.id)} state={{ backTo }}>Mở trang hợp đồng</Link>
          </Button>
        </SheetFooter>
      </SheetContent>
    </Sheet>
  )
}
