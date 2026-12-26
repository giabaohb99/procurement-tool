import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetTitle } from '@/shared/ui/sheet'
import { formatDate } from '@/shared/utils/format-date'
import { useLicenseMutations } from '../hooks/use-processor-docs'
import type { SupplierLicense } from '../types/processor'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'
import { MarkRenewingDialog } from './contract-processing-actions'
import { DetailSheetRow } from './detail-sheet-row'
import { DaysLeftCell, ToneBadge } from './expiry-cells'
import type { LicenseFormMode } from '../utils/license-form'
import { LicenseFormDialog } from './license-form-dialog'

/**
 * Khung *Chi tiết giấy phép* bên phải (bao-CR-818, phase-02 mục 3.3): đủ thông tin, tệp quét, và các nút ở chân khung.
 *
 * Không có `supplier_license.write` thì chỉ xem. Giấy đã thay / đã ngưng cũng chỉ xem và tải tệp (máy chủ trả 409 nếu ghi).
 * Nút *Xóa* chỉ cho giấy lẻ (chưa thay giấy nào, chưa bị thay) và cần `supplier_license.delete`.
 */
export function LicenseDetailSheet({
  license,
  supplierId,
  supplierName,
  onClose,
}: {
  license: SupplierLicense
  supplierId: number
  /** Truyền khi khung mở ngoài trang nhà cung cấp: hiện tên nơi gia công kèm đường sang trang đó. */
  supplierName?: string
  onClose: () => void
}) {
  const { can } = usePermission()
  const m = useLicenseMutations(supplierId)
  const [dialog, setDialog] = useState<LicenseFormMode | 'renewing' | 'deactivate' | null>(null)

  const editable = license.is_active && can('supplier_license', 'write')
  const lone = !license.replaces_id && !license.replaced_by_id
  const canDelete = lone && can('supplier_license', 'delete')
  const hasEndDate = Boolean(license.valid_to) && !license.is_perpetual

  const onDelete = async () => {
    const ok = await confirm({
      title: 'Xóa giấy phép?',
      message: `Xóa hẳn ${license.display_name} ${license.license_no} và tệp đính kèm. Không hoàn tác được. Muốn giữ lịch sử thì dùng Ngưng dùng.`,
      confirmLabel: 'Xóa',
    })
    if (ok) m.remove.mutate(license.id, { onSuccess: onClose })
  }

  return (
    <Sheet open onOpenChange={(open) => !open && onClose()}>
      <SheetContent side="right" className="w-full overflow-y-auto sm:max-w-xl">
        <SheetHeader>
          <SheetTitle>Chi tiết giấy phép</SheetTitle>
          <SheetDescription>
            {license.display_name}
            {supplierName && (
              <>
                {' của '}
                <Link to={`${appRoutes.production.supplierDetail(supplierId)}?tab=licenses`} className="text-primary hover:underline">{supplierName}</Link>
              </>
            )}
          </SheetDescription>
        </SheetHeader>

        <div className="space-y-4 px-4">
          <div className="flex flex-wrap items-center gap-2">
            {license.is_active ? (
              <ToneBadge
                badge={{ label: license.expiry_label, tone: PROCESSOR_STATE_TONE[license.expiry_state] ?? 'neutral' }}
              />
            ) : (
              <span className="text-sm text-muted-foreground">
                {license.replaced_by_id ? `Đã thay bằng giấy ${license.replaced_by_no || 'mới'}` : 'Đã ngưng dùng'}
              </span>
            )}
            <DaysLeftCell days={license.days_left} state={license.expiry_state} />
          </div>

          <dl className="divide-y">
            <DetailSheetRow label="Loại giấy">{license.license_type_label}</DetailSheetRow>
            {license.license_name && <DetailSheetRow label="Tên giấy">{license.license_name}</DetailSheetRow>}
            <DetailSheetRow label="Số giấy">{license.license_no}</DetailSheetRow>
            <DetailSheetRow label="Nơi cấp">{license.issuer}</DetailSheetRow>
            <DetailSheetRow label="Ngày cấp">{formatDate(license.issued_date ?? '')}</DetailSheetRow>
            <DetailSheetRow label="Ngày hết hạn">
              {license.is_perpetual ? 'Không thời hạn' : formatDate(license.valid_to ?? '')}
            </DetailSheetRow>
            {license.is_renewing && <DetailSheetRow label="Ghi chú gia hạn">{license.renewal_note || 'Đang gia hạn'}</DetailSheetRow>}
            <DetailSheetRow label="Ghi chú">{license.note}</DetailSheetRow>
          </dl>

          <DocumentAttachmentsCard entity="supplier_license" entityId={license.id} canManage={editable} />
        </div>

        {(editable || canDelete) && (
          <SheetFooter className="flex-row flex-wrap gap-2">
            {editable && hasEndDate && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={m.update.isPending}
                onClick={() =>
                  license.is_renewing
                    ? m.update.mutate({ id: license.id, body: { is_renewing: false } })
                    : setDialog('renewing')
                }
              >
                {license.is_renewing ? 'Bỏ đánh dấu đang gia hạn' : 'Đánh dấu đang gia hạn'}
              </Button>
            )}
            {editable && (
              <>
                <Button type="button" size="sm" onClick={() => setDialog('renew')}>
                  Gia hạn
                </Button>
                <Button type="button" variant="outline" size="sm" onClick={() => setDialog('edit')}>
                  Sửa
                </Button>
                <Button type="button" variant="outline" size="sm" onClick={() => setDialog('deactivate')}>
                  Ngưng dùng
                </Button>
              </>
            )}
            {canDelete && (
              <Button type="button" variant="destructive" size="sm" disabled={m.remove.isPending} onClick={onDelete}>
                Xóa
              </Button>
            )}
          </SheetFooter>
        )}

        {dialog === 'renewing' && (
          <MarkRenewingDialog
            pending={m.update.isPending}
            onClose={() => setDialog(null)}
            onSave={(note) =>
              m.update.mutate(
                { id: license.id, body: { is_renewing: true, renewal_note: note } },
                { onSuccess: () => setDialog(null) },
              )
            }
          />
        )}
        {(dialog === 'edit' || dialog === 'renew') && (
          <LicenseFormDialog
            mode={dialog}
            license={license}
            pending={m.update.isPending || m.renew.isPending}
            onClose={() => setDialog(null)}
            onSave={(body) =>
              dialog === 'edit'
                ? m.update.mutate({ id: license.id, body }, { onSuccess: () => setDialog(null) })
                : m.renew.mutate({ id: license.id, body }, { onSuccess: onClose })
            }
          />
        )}
        <ReasonConfirmDialog
          open={dialog === 'deactivate'}
          onOpenChange={(open) => !open && setDialog(null)}
          title="Ngưng dùng giấy phép"
          description="Giấy ngưng dùng không còn được nhắc hạn và không tính khi kiểm nơi gia công. Lý do ghi vào ghi chú của giấy."
          confirmText="Ngưng dùng"
          optional
          maxLength={500}
          pending={m.deactivate.isPending}
          onConfirm={(reason) => m.deactivate.mutate({ id: license.id, reason }, { onSuccess: () => setDialog(null) })}
        />
      </SheetContent>
    </Sheet>
  )
}
