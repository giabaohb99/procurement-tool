/** Tên sản phẩm kèm dòng phụ là tên pháp lý. */
export function RequestProductName({ name, legalName }: { name: string; legalName: string }) {
  if (!name) return null
  return (
    <div>
      {name}
      {legalName && <div className="text-xs text-muted-foreground">{legalName}</div>}
    </div>
  )
}
