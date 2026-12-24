import type { BarcodeDetector } from 'barcode-detector/ponyfill'
import wasmUrl from 'zxing-wasm/reader/zxing_reader.wasm?url'

/** Loại mã in trên hàng và tem: QR, Data Matrix, và các mã vạch bán lẻ / kho thường gặp. */
const FORMATS = ['qr_code', 'data_matrix', 'code_128', 'code_39', 'ean_13', 'ean_8', 'upc_a', 'upc_e', 'itf'] as const

let pending: Promise<BarcodeDetector> | null = null

/**
 * Bộ đọc mã, chỉ tải khi mở camera lần đầu (khoảng 1 MB). Dùng thư viện cho mọi trình duyệt vì Safari và Firefox không có sẵn
 * `BarcodeDetector`. Tệp wasm lấy từ chính máy chủ ERP, không gọi CDN ngoài như mặc định của thư viện.
 */
export function loadCodeDetector(): Promise<BarcodeDetector> {
  pending ??= import('barcode-detector/ponyfill')
    .then(({ BarcodeDetector: Detector, prepareZXingModule }) => {
      prepareZXingModule({ overrides: { locateFile: (path: string, prefix: string) => (path.endsWith('.wasm') ? wasmUrl : prefix + path) } })
      return new Detector({ formats: [...FORMATS] })
    })
    .catch((error: unknown) => {
      //  Mất mạng giữa chừng thì lần mở sau được tải lại.
      pending = null
      throw error
    })
  return pending
}
