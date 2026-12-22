import { FileUp } from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
//  Hộp tải tệp là của "Quản lý Import"; màn Sản xuất chỉ khóa đối tượng lại (cùng khuôn nút nhập Nhân sự).
import { ImportUploadDialog } from '@/modules/system/components/import-upload-dialog'
import {
  IMPORT_MODULE_PROCESSOR_CONTRACT,
  IMPORT_MODULE_SUPPLIER_LICENSE,
} from '@/modules/system/config/import-meta'

export type ProcessorImportKind = 'contract' | 'license'

const LABELS: Record<ProcessorImportKind, string> = {
  contract: 'Nhập Excel hợp đồng gia công',
  license: 'Nhập Excel giấy phép',
}

/**
 * bao-CR-818 — nút nhập Excel của phòng Sản xuất (đối tượng 7 hợp đồng gia công, 8 giấy phép nơi gia công). Bấm → hộp tải tệp
 * khóa đúng đối tượng, mặc định *Chạy thử* → sang trang lô để xem nhật ký từng dòng, *Ghi thật* hoặc *Hoàn tác*.
 *
 * Hiện khi có `import.create` + `import.read` (trang lô gác `import.read`) + quyền của đối tượng: hợp đồng là `contract.create`
 * HOẶC `supplier_license.write` (người chỉ có quyền sau nhập được dòng trùng mã để đánh dấu gia công); giấy phép là
 * `supplier_license.create`. Cộng quyền XEM của đối tượng (`contract.read` / `supplier_license.read`): tải lên xong là mở trang lô,
 * trang đó gác bước xem (rà cụm 3, N5). Máy chủ gác lại y hệt và gác từng dòng (phase-01 mục 9.1).
 */
export function ProcessorImportButton({ kind, compact }: { kind: ProcessorImportKind; compact?: boolean }) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)

  const ownRight =
    kind === 'contract'
      ? can('contract', 'read') && (can('contract', 'create') || can('supplier_license', 'write'))
      : can('supplier_license', 'read') && can('supplier_license', 'create')
  if (!(can('import', 'create') && can('import', 'read') && ownRight)) return null

  return (
    <>
      {/*  `compact` (duoc-CR-870): nút vuông 32px cho hàng công cụ khổ điện thoại. */}
      {compact ? (
        <Button type="button" variant="outline" size="icon-sm" className="shrink-0" title={LABELS[kind]} aria-label={LABELS[kind]} onClick={() => setOpen(true)}>
          <FileUp className="size-3.5" aria-hidden />
        </Button>
      ) : (
        <Button type="button" variant="outline" className="max-md:flex-1" onClick={() => setOpen(true)}>
          <FileUp />
          {LABELS[kind]}
        </Button>
      )}
      <ImportUploadDialog
        open={open}
        onOpenChange={setOpen}
        lockedModule={kind === 'contract' ? IMPORT_MODULE_PROCESSOR_CONTRACT : IMPORT_MODULE_SUPPLIER_LICENSE}
        onCreated={(id) => navigate(appRoutes.system.importDetail(id))}
      />
    </>
  )
}
