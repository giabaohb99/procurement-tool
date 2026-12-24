/** Dãy tên thuộc tính của một phân loại, theo đúng thứ tự từ điển. */
export function AttributeNameChips({ attributes }: { attributes: readonly { id: number; name: string }[] }) {
  if (attributes.length === 0) return <span className="text-sm text-muted-foreground">Chưa có ô nào</span>
  return (
    <span className="flex flex-wrap gap-1.5">
      {attributes.map((a) => <span key={a.id} className="rounded-md bg-muted px-2 py-0.5 text-[13px]">{a.name}</span>)}
    </span>
  )
}
