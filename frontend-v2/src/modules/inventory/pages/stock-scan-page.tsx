import { ScanLine } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { CameraCodeScanner } from '@/shared/scan/camera-code-scanner'
import { ScanCodeInput } from '@/shared/scan/scan-code-input'
import { Button } from '@/shared/ui/button'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Skeleton } from '@/shared/ui/skeleton'
import { ScanResultCard } from '../components/scan-result-card'
import { ScanStartButton } from '../components/scan-start-button'
import { useStockScan } from '../hooks/use-stock-scan'
import { addScanHistory, readScanHistory } from '../utils/scan-history'
import { serialItemPath } from '../utils/serial-match'

/**
 * Màn *Quét mã* (duoc-CR-906): đi kiểm kho, quét QR, mã vạch hay số seri là thấy ngay tồn của mã. Vào màn chỉ có một
 * nút lớn: bấm là bật camera, quét trúng thì camera tắt nhường chỗ cho kết quả. Điện thoại giấu ô gõ mã sau chữ *Gõ mã bằng tay*. Máy tính đứng
 * sẵn ở ô nhập cho máy quét cầm tay, quét cái sau thay kết quả cái trước.
 *
 * Chuỗi vừa quét nằm ở `?q=` nên mở trang đầy đủ rồi quay lại vẫn thấy kết quả.
 */
export function StockScanPage() {
  const { can } = usePermission()
  const isMobile = useIsMobile()
  const [value, setValue] = useUrlParamState('q', '')
  const [isCameraOn, setCameraOn] = useState(false)
  const [isTyping, setTyping] = useState(false)
  const { data, error, isPending, refetch } = useStockScan(value)

  useEffect(() => {
    if (data?.kind === 'found') addScanHistory(data.product)
  }, [data])

  const handleScan = (next: string) => {
    const text = next.trim()
    setCameraOn(false)
    setTyping(false)
    //  Quét lại đúng mã đang xem: đường dẫn không đổi nên tự lấy tồn mới.
    if (text === value) void refetch()
    else setValue(text)
  }
  const scanNext = () => {
    setValue('')
    setCameraOn(true)
  }
  const history = value ? [] : readScanHistory()

  return (
    <PageContainer className="mx-auto w-full max-w-2xl">
      <PageHeader title="Quét mã" />
      <div className="space-y-3">
        {!value && (isCameraOn ? <CameraCodeScanner onDetect={handleScan} /> : <ScanStartButton onClick={() => setCameraOn(true)} />)}
        {(!isMobile || (!value && isTyping)) && <ScanCodeInput submitLabel="Xem" onScan={handleScan} autoFocus />}
        {isMobile && !value && !isTyping && <Button type="button" variant="ghost" className="w-full text-muted-foreground" onClick={() => setTyping(true)}>Gõ mã bằng tay</Button>}

        {value && isPending && (
          <div role="status" aria-label="Đang tìm mã" className="space-y-3">
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-48 w-full" />
          </div>
        )}
        {value && error && !data && (
          <div role="alert" className="space-y-2 rounded-md border p-4 text-sm">
            <p>{extractErrorMessage(error)}</p>
            <Button type="button" size="sm" variant="outline" onClick={() => void refetch()}>Thử lại</Button>
          </div>
        )}
        {value && data?.kind === 'missing' && (
          <div role="alert" className="space-y-1 rounded-md border p-4 text-sm">
            <p>Không có mã hàng hay số seri nào là <span className="font-semibold wrap-anywhere">{value}</span>.</p>
            {can('product', 'create') && (
              <Link to={appRoutes.production.productNewWithBarcode(value)} className="font-medium text-primary hover:underline">Tạo sản phẩm với mã vạch này</Link>
            )}
          </div>
        )}
        {value && data?.kind === 'choose' && (
          <div className="rounded-md border p-4 text-sm">
            <p>Số seri <span className="font-semibold wrap-anywhere">{value}</span> có ở nhiều mã hàng, chọn đúng mã:</p>
            <ul className="mt-2 divide-y">
              {data.serials.map((row) => (
                <li key={row.id}>
                  <Link to={serialItemPath(row.product_code, row.serial_no)} className="block py-2.5 font-medium text-primary hover:underline">{row.product_code} · {row.product_name}</Link>
                </li>
              ))}
            </ul>
          </div>
        )}
        {value && data?.kind === 'found' && <ScanResultCard result={data} onScanNext={scanNext} />}

        {value && data?.kind !== 'found' && (
          <Button type="button" size="lg" className="w-full md:hidden" onClick={scanNext}><ScanLine />Quét tiếp</Button>
        )}

        {history.length > 0 && (
          <section aria-labelledby="scan-history">
            <h2 id="scan-history" className="text-sm font-semibold">Vừa quét</h2>
            <ul className="mt-1 divide-y rounded-md border">
              {history.map((item) => (
                <li key={item.code}>
                  <button type="button" className="w-full px-3 py-2.5 text-left text-sm hover:bg-muted/50" onClick={() => setValue(item.code)}>
                    <span className="font-medium">{item.code}</span>
                    <span className="block truncate text-xs text-muted-foreground">{item.name}</span>
                  </button>
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
    </PageContainer>
  )
}
