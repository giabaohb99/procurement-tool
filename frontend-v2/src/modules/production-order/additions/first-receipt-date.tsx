import { formatDate } from '@/shared/utils/format-date'
import { useOrderReceipts } from '../hooks/use-production-receipts'

/** Ngày xa nhất của các lần nhập (hay nhận về), đặt dưới ngày gần nhất; mới có một ngày thì không hiện thêm. */
export function FirstReceiptDate({ orderId, last, kinds }: { orderId: number; last: string; kinds: number[] }) {
  const { data } = useOrderReceipts(orderId)
  const first = (data?.items ?? []).filter((row) => !row.is_cancelled && kinds.includes(row.kind)).map((row) => row.doc_date).sort()[0]
  if (!first || first === last) return null
  return <span className="block text-xs text-muted-foreground">Xa nhất {formatDate(first)}</span>
}
