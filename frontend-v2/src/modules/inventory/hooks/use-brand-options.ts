import { useMemo, useState } from 'react'

type BrandRow = { brand_id?: number | null; brand_name?: string | null }

/** Ô lọc thương hiệu ở màn chi tiết mã: danh mục Sản phẩm (cần quyền xem Sản phẩm) cộng tên đi kèm các dòng tồn, để thủ kho chỉ
 *  có quyền Kho vẫn thấy tên (rà N2). Máy chủ lọc dòng tồn theo thương hiệu đang chọn, nên nhớ mọi tên đã gặp của mã này (rà gộp
 *  25/12 n13); không thì chọn A xong ô chỉ còn A, muốn sang B phải về *Mọi thương hiệu*. Đổi mã thì quên. */
export function useBrandOptions(
  productCode: string,
  catalog: { id: number; name: string }[] | undefined,
  rows: BrandRow[] | undefined,
): { id: number; name: string }[] {
  const [seen, setSeen] = useState<{ code: string; names: Record<number, string> }>({
    code: productCode,
    names: {},
  })
  const sameCode = seen.code === productCode
  const fresh = (rows ?? []).filter(
    (r) => r.brand_id && r.brand_name && (!sameCode || seen.names[r.brand_id] !== r.brand_name),
  )
  if (!sameCode || fresh.length > 0) {
    const names = Object.fromEntries(
      fresh.map((r) => [r.brand_id as number, r.brand_name as string]),
    )
    setSeen({ code: productCode, names: { ...(sameCode ? seen.names : {}), ...names } })
  }
  return useMemo(() => {
    const byId = new Map<number, string>()
    for (const b of catalog ?? []) byId.set(b.id, b.name)
    for (const [id, name] of Object.entries(seen.names))
      if (!byId.has(Number(id))) byId.set(Number(id), name)
    return [...byId].map(([id, name]) => ({ id, name }))
  }, [catalog, seen])
}
