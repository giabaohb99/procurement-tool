import { code128, drawingSVG, qrcode } from 'bwip-js/generic'
import { useMemo } from 'react'

import { cn } from '@/shared/utils/cn'
import type { Product } from '../types/product'
import { canUseLinearBarcode, type LabelKind, type LabelSize } from '../utils/product-label'

function buildCodeImage(code: string, kind: LabelKind): string {
  const svg = kind === 'qr'
    ? qrcode({ bcid: 'qrcode', text: code }, drawingSVG())
    : code128({ bcid: 'code128', text: code, height: 12 }, drawingSVG())
  return `data:image/svg+xml,${encodeURIComponent(String(svg))}`
}

/** Mã dài hơn mức này không đứng vừa một dòng cạnh ô QR ở cỡ chữ thường. */
const LONG_CODE_LENGTH = 9

/** Một con tem (duoc-CR-889). Mã trên tem là chính MÃ HÀNG, không phải đường dẫn, để đổi tên miền thì tem đã dán vẫn quét được. */
export function ProductLabel({ product, kind, size }: { product: Pick<Product, 'code' | 'name'>; kind: LabelKind; size: LabelSize }) {
  const isLinear = kind === 'barcode' && canUseLinearBarcode(product.code)
  const src = useMemo(() => buildCodeImage(product.code, isLinear ? 'barcode' : 'qr'), [product.code, isLinear])
  const image = <img src={src} alt={`${isLinear ? 'Mã vạch' : 'Mã QR'} ${product.code}`} className={isLinear ? 'h-[12mm] w-full' : 'size-[22mm] shrink-0'} />
  const box = { width: `${size.width}mm`, height: `${size.height}mm` }

  if (isLinear) {
    return (
      <div className="flex flex-col items-center justify-center gap-[1mm] overflow-hidden bg-white p-[3mm] text-center text-black" style={box}>
        <p className="line-clamp-2 text-[7pt] leading-tight">{product.name}</p>
        {image}
        <p className="text-[9pt] leading-none font-bold">{product.code}</p>
      </div>
    )
  }
  return (
    <div className="flex items-center gap-[2mm] overflow-hidden bg-white p-[3mm] text-black" style={box}>
      {image}
      <div className="min-w-0 flex-1">
        <p className={cn('leading-tight font-bold break-all', product.code.length > LONG_CODE_LENGTH ? 'text-[7pt]' : 'text-[9pt]')}>{product.code}</p>
        <p className="mt-[1mm] line-clamp-5 text-[7pt] leading-tight break-words">{product.name}</p>
      </div>
    </div>
  )
}
