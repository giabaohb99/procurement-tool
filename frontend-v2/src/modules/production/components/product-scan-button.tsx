import { ScanLine } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { ScanCodeDialog } from '@/shared/scan/scan-code-dialog'
import { Button } from '@/shared/ui/button'
import { scanProduct } from '../api/product-scan-api'

/** Nút *Quét mã* ở danh sách sản phẩm (duoc-CR-889): quét tem hoặc mã vạch trên hàng là mở đúng trang mã. */
export function ProductScanButton({ compact }: { compact?: boolean }) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const once = useSingleFlight()
  const [isOpen, setOpen] = useState(false)
  const [missing, setMissing] = useState('')

  const close = () => {
    setOpen(false)
    setMissing('')
  }
  const lookup = (value: string) =>
    void once(async () => {
      try {
        const product = await scanProduct(value)
        if (!product) return setMissing(value)
        close()
        void navigate(appRoutes.production.productDetail(product.id))
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung; hộp vẫn mở để quét lại.
      }
    })

  return (
    <>
      {compact ? (
        <Button type="button" variant="outline" size="icon-sm" className="shrink-0" title="Quét mã" aria-label="Quét mã" onClick={() => setOpen(true)}>
          <ScanLine className="size-3.5" aria-hidden />
        </Button>
      ) : (
        <Button type="button" variant="outline" onClick={() => setOpen(true)}><ScanLine aria-hidden />Quét mã</Button>
      )}
      {isOpen && (
        <ScanCodeDialog title="Quét mã sản phẩm" description="Quét tem QR hoặc mã vạch trên hàng để mở sản phẩm." submitLabel="Tìm" onScan={lookup} onClose={close}>
          {missing && (
            <div role="alert" className="rounded-md bg-muted px-3 py-2 text-sm">
              <p>Chưa có sản phẩm nào mang mã <span className="font-semibold break-all">{missing}</span>.</p>
              {can('product', 'create') && (
                <Link to={appRoutes.production.productNewWithBarcode(missing)} className="font-medium text-primary hover:underline">Tạo sản phẩm với mã vạch này</Link>
              )}
            </div>
          )}
        </ScanCodeDialog>
      )}
    </>
  )
}
