import { useEffect, useRef } from 'react'
import { useLocation, useSearchParams } from 'react-router-dom'

import { productionRequestApi } from '../api/production-request-api'
import type { useRequestDraft } from '../hooks/use-request-draft'
import { applyProduct, setBottleQty, setPackSize } from '../utils/request-line-draft'
import { chooseBom } from './line-bom'
import { saveExtras } from './line-extras'
import type { ExtraItem } from './store'

/** Mở trang tạo yêu cầu từ màn so định mức: điền sẵn mã hàng, số lượng và định mức vừa chọn vào dòng đầu. */
export function useSeedFromBom(draft: ReturnType<typeof useRequestDraft>) {
  const [params] = useSearchParams()
  const { state } = useLocation() as { state: { extras?: ExtraItem[] } | null }
  const done = useRef(false)
  const code = params.get('product')
  const first = draft.values.lines[0]
  useEffect(() => {
    if (!code || done.current || !first) return
    done.current = true
    void productionRequestApi.products(code).then((products) => {
      const product = products.find((item) => item.code === code)
      if (!product) return
      const picked = applyProduct(first, product)
      //  Mã chưa khai quy cách thì lấy số chai mỗi thùng của chính định mức đã chọn.
      const pack = picked.pack_size > 0 ? picked.pack_size : Number(params.get('pack')) || 0
      draft.changeLine(0, setBottleQty(setPackSize(picked, pack), Number(params.get('qty')) || 0))
      const bom = Number(params.get('bom'))
      const line = { kind: 'request' as const, id: null, key: first.key }
      if (bom) chooseBom(line, bom)
      if (state?.extras?.length) saveExtras(line, state.extras)
    })
  }, [code, draft, first, params, state])
}
