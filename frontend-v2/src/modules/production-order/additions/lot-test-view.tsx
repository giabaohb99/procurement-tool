import { FlaskConical } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import { formatDate } from '@/shared/utils/format-date'
import { PlainField } from '../components/detail-fields'
import type { ProductionOrderDetail } from '../types/production-order'
import type { OrderReceipt } from '../types/production-receipt'
import { todayIso } from '../utils/parse-typed-date'
import { lotPeers, lotTestReceipt } from './lot-test'
import { emptyTest, TestBadge, testPath, useLabSave } from './sample-test'
import { nowIso, testCode, updateAdditions, useAdditions } from './store'

/** Test của một lô: chưa có thì nút tạo, có rồi thì mã yêu cầu để mở kèm kết quả. Mỗi lô chỉ một yêu cầu. */
export function LotTest({ order, lineId, lot, items }: { order: ProductionOrderDetail; lineId: number; lot: string; items: OrderReceipt[] }) {
  const { tests } = useAdditions()
  const save = useLabSave()
  const [busy, setBusy] = useState(false)
  const peers = lotPeers(items, lot, lineId)
  const owner = lotTestReceipt(peers, (id) => Boolean(tests[id]))
  if (owner) {
    return (
      <span className="flex flex-col items-start gap-1">
        <Link className="font-medium text-primary hover:underline" to={testPath({ receiptId: owner.id, orderId: order.id, lineId })}>{tests[owner.id]?.code ?? testCode(owner.id)}</Link>
        <TestBadge result={owner.lab_result} sent={owner.lab_sent_date} test={tests[owner.id]} />
      </span>
    )
  }
  if (!order.actions.can_edit_dates) return <span className="text-sm text-muted-foreground">Chưa test</span>
  if (!peers.length) return <span className="text-xs text-muted-foreground">{lot.trim() ? 'Chưa có hàng làm xong' : 'Ghi số lô mới test được'}</span>
  const create = async () => {
    if (busy) return
    setBusy(true)
    const first = [...peers].sort((a, b) => a.id - b.id)[0]
    const code = testCode(first.id)
    try {
      await save(order.id, lineId, peers.map((row) => row.id), { lab_request_code: code, lab_sent_date: todayIso() })
      updateAdditions((draft) => {
        draft.tests[first.id] = { ...emptyTest({ receiptId: first.id, orderId: order.id, lineId, code, orderCode: order.code, processor: order.processor_name, product: first.product_code, lot, qty: String(peers.reduce((sum, row) => sum + Number(row.qty), 0)), sentAt: todayIso() }, 'Chờ nhận mẫu'), history: [{ at: nowIso(), text: `Tạo yêu cầu test cho lô ${lot}, ${peers.length} phiếu` }] }
      })
      toast.success(`Đã tạo yêu cầu test ${code} cho lô ${lot}`)
    } catch { /* lỗi máy chủ đã được báo */ } finally { setBusy(false) }
  }
  return <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => void create()}><FlaskConical className="size-4" />Tạo yêu cầu test</Button>
}

const RESULT_TEXT = ['Chưa có', 'Đạt', 'Không đạt']
/** Phần *Test của lô* trong popup một phiếu: lấy theo lô nên phiếu nào của lô cũng thấy như nhau; sửa thì mở yêu cầu test. */
export function LotTestFields({ order, lineId, lot, items, reply, resolved }: { order: ProductionOrderDetail; lineId: number; lot: string; items: OrderReceipt[]; reply?: string | null; resolved?: boolean }) {
  const { tests } = useAdditions()
  const owner = lotTestReceipt(lotPeers(items, lot, lineId), (id) => Boolean(tests[id]))
  const test = owner && tests[owner.id]
  const failed = owner?.lab_result === 2
  return (
    <>
      <PlainField label="Yêu cầu test"><LotTest order={order} lineId={lineId} lot={lot} items={items} /></PlainField>
      <PlainField label="Ngày gửi mẫu" emptyText="Chưa gửi">{formatDate(owner?.lab_sent_date)}</PlainField>
      <PlainField label="Ngày Lab phản hồi" emptyText="Chưa có">{formatDate(reply)}</PlainField>
      <PlainField label="Kết quả">{failed && test?.deliverAnyway ? 'Không đạt, vẫn giao khách' : RESULT_TEXT[owner?.lab_result ?? 0]}</PlainField>
      {failed && <PlainField label="Phương án khi không đạt">{resolved ? 'Đã có phương án' : 'Chưa có'}</PlainField>}
      {failed && <PlainField label="Khách hàng phản hồi khi không đạt">{test?.customer}</PlainField>}
    </>
  )
}
