/** `lines=1201,1202` thành danh sách mã dòng; chữ lạ bị bỏ qua, mã trùng chỉ giữ một. */
export function parseLineIds(raw: string | null): number[] {
  const ids = (raw ?? '')
    .split(',')
    .map((part) => Number(part.trim()))
    .filter((n) => Number.isInteger(n) && n > 0)
  return [...new Set(ids)]
}
