import { ChevronDown, ChevronRight } from 'lucide-react'
import { Fragment, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { toast } from 'sonner'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { NumberInput } from '@/shared/ui/number-input'
import { Skeleton } from '@/shared/ui/skeleton'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { useEntityApproval } from '@/modules/approval/hooks/use-approvals'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { DeptBody } from '../components/dept-info-dialog'
import { branchState, isSigned } from '../config/branch-state'
import { AutoSaveScopeContext, useAutoSaveGuard } from '../hooks/use-auto-save'
import { useDeptInfo } from '../hooks/use-production-orders'
import type { ApprovalStage, OrderApprovalBranch, ProductionOrderDetail } from '../types/production-order'
import { waitingNames } from '../utils/approval-branches'
import type { DeptRowDraft } from '../utils/dept-info'
import { GRID_TABLE, stripe } from './grid-table'
import { DEFAULT_DUE_DAYS, SOON_HOURS, spanText, updateAdditions, useAdditions, type ApprovalLevel } from './store'
import { Notice } from '../components/notice'

const Tone = ({ tone, children }: { tone: StatusTone; children: ReactNode }) => <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[tone])}>{children}</Badge>
const toTime = (value: string) => new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(value) || value.length <= 10 ? value : `${value}Z`).getTime()

/** Phần mở dưới dòng rộng đúng bằng khung nhìn thấy, không trôi theo bảng (cùng cách với màn Nhận hàng theo ĐMH). */
export function RowPanel({ children }: { children: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null)
  const [width, setWidth] = useState<number>()
  useLayoutEffect(() => {
    const box = ref.current?.closest('table')?.parentElement
    if (!box) return
    const observer = new ResizeObserver(() => setWidth(box.clientWidth))
    observer.observe(box)
    return () => observer.disconnect()
  }, [])
  return <div ref={ref} className="sticky left-0 space-y-4 px-6 py-4 whitespace-normal" style={{ width }}>{children}</div>
}

/**
 * Bảng duyệt bảy bộ phận (thay lưới bảy ô): mỗi bộ phận một dòng, có hạn, tình hình; bấm dòng mở đúng khung ghi cũ của bộ phận
 * ngay bên dưới. Hai mức *Duyệt để xuất đơn* và *Duyệt đủ*: máy chủ mới có một mức nên mức tạm giữ ở trình duyệt.
 */
export function ApprovalTable({ order, branches, openDept, onDecide }: { openDept?: string; order: ProductionOrderDetail; branches: OrderApprovalBranch[]; onDecide: (code: string, kind: 'return' | 'reject') => void }) {
  const store = useAdditions()
  //  Mở sẵn phần đang chờ chính người xem, khỏi phải tìm chỗ ghi.
  const [open, setOpen] = useState<string | null>(() => openDept ?? branches.find((branch) => branch.can_act)?.dept_code ?? null)
  if (useHasChanged(openDept) && openDept) setOpen(openDept)
  const { data: approval } = useEntityApproval('production_order', order.id)
  const waiting = waitingNames((approval as { stages?: ApprovalStage[] } | null | undefined)?.stages)
  const [setting, setSetting] = useState(false)
  //  Hạn đếm từ lúc tới lượt: Pháp lý từ ngày đơn, sáu bộ phận sau từ lúc Pháp lý duyệt.
  const first = branches.find((branch) => branch.stage === 1)
  const startOf = (branch: OrderApprovalBranch) => (branch.stage === 1 ? toTime(order.created_at ?? order.order_date) : first?.at ? toTime(first.at) : 0)
  const levelOf = (code: string): ApprovalLevel => store.levels[`${order.id}.${code}`] ?? 'full'
  const setLevel = (code: string, level: ApprovalLevel) => updateAdditions((draft) => { draft.levels[`${order.id}.${code}`] = level })
  const signed = branches.filter((branch) => isSigned(branch.state))
  const full = signed.filter((branch) => levelOf(branch.dept_code) === 'full').length

  const status = (branch: OrderApprovalBranch) => {
    if (isSigned(branch.state)) return levelOf(branch.dept_code) === 'export' ? <Tone tone="progress">Duyệt để xuất đơn</Tone> : <Tone tone="done">Duyệt đủ</Tone>
    const state = branchState(branch.state)
    return <Tone tone={branch.can_act ? 'progress' : state.tone}>{branch.can_act ? 'Cần bạn duyệt' : state.label}</Tone>
  }
  const due = (branch: OrderApprovalBranch) => {
    const start = startOf(branch)
    if (!start || branch.state === 1) return null
    const at = start + (store.dueDays[branch.dept_code] ?? DEFAULT_DUE_DAYS) * 864e5
    const done = isSigned(branch.state) && branch.at
    return { at: new Date(at), left: (at - (done ? toTime(branch.at!) : Date.now())) / 36e5, done: Boolean(done) }
  }
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm">
        <span>Cho xuất đơn <b>{signed.length}/{branches.length}</b></span><span>Duyệt đủ <b>{full}/{branches.length}</b></span>
        <Button type="button" size="sm" variant="outline" className="ml-auto" onClick={() => setSetting(true)}>Hạn duyệt</Button>
      </div>
      <Table containerClassName={GRID_TABLE}>
        <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['', 'Bộ phận', 'Trạng thái', 'Hạn duyệt', 'Tình hình', 'Người duyệt', 'Ý kiến'].map((head, index) => <TableHead key={head || index} className={cn('h-10 text-row-head-foreground', !head && 'w-10')}>{head}</TableHead>)}</TableRow></TableHeader>
        <TableBody>{branches.map((branch, index) => {
          const on = open === branch.dept_code
          const Icon = on ? ChevronDown : ChevronRight
          const term = due(branch)
          return (
            <Fragment key={branch.dept_code}>
              <TableRow className={cn('cursor-pointer', stripe(index), on && 'bg-row-selected')} onClick={() => setOpen(on ? null : branch.dept_code)}>
                <TableCell className="w-10 px-2"><Button type="button" variant="ghost" size="icon-sm" aria-expanded={on} aria-label={`${on ? 'Gập' : 'Mở'} ${branch.dept_name}`}><Icon className="size-4" /></Button></TableCell>
                <TableCell className="font-semibold">{branch.dept_name}</TableCell>
                <TableCell>{status(branch)}</TableCell>
                <TableCell>{term && formatDateTime(term.at)}</TableCell>
                <TableCell>{term && (branch.state === 2 || term.done) && (term.done
                  ? term.left < 0 ? <Tone tone="returned">Duyệt trễ {spanText(term.left)}</Tone> : <Tone tone="done">Đúng hạn</Tone>
                  : term.left < 0 ? <Tone tone="danger">Trễ {spanText(term.left)}</Tone> : term.left <= SOON_HOURS ? <Tone tone="pending">Sắp tới hạn, còn {spanText(term.left)}</Tone> : <Tone tone="neutral">Còn {spanText(term.left)}</Tone>)}</TableCell>
                <TableCell className="whitespace-normal">{branch.at ? <>{branch.by_name}<span className="block text-xs text-muted-foreground">{formatDateTime(branch.at)}</span></> : waiting[branch.dept_code]?.length > 0 && <span className="text-muted-foreground">Chờ {waiting[branch.dept_code].join(' hoặc ')}</span>}</TableCell>
                <TableCell className="min-w-44 whitespace-normal">{branch.comment}</TableCell>
              </TableRow>
              {on && <TableRow className="bg-muted/20 hover:bg-muted/20"><TableCell colSpan={7} className="p-0"><RowPanel>
                {isSigned(branch.state) && levelOf(branch.dept_code) === 'export' && (
                  <Notice action={<Button type="button" size="sm" onClick={() => { setLevel(branch.dept_code, 'full'); toast.success(`${branch.dept_name} đã duyệt đủ`) }}>Duyệt đủ</Button>}>Bộ phận đã cho xuất đơn, còn bổ sung để duyệt đủ.</Notice>
                )}
                <DeptInline order={order} branch={branch} waiting={waiting[branch.dept_code] ?? []} onLevel={(level) => setLevel(branch.dept_code, level)} onDecide={(kind) => onDecide(branch.dept_code, kind)} onClose={() => setOpen(null)} />
              </RowPanel></TableCell></TableRow>}
            </Fragment>
          )
        })}</TableBody>
      </Table>
      <p className="text-xs text-muted-foreground">Bấm một dòng để xem, ghi thông tin và duyệt ngay bên dưới. Hạn tính cả thứ bảy, chủ nhật.</p>
      <Dialog open={setting} onOpenChange={setSetting}>
        <DialogContent>
          <DialogHeader><DialogTitle>Hạn duyệt của từng bộ phận</DialogTitle><DialogDescription>Số ngày tối đa từ lúc tới lượt, tính cả thứ bảy, chủ nhật. Dùng cho mọi đơn.</DialogDescription></DialogHeader>
          <div className="grid gap-3 sm:grid-cols-2">{branches.map((branch) => (
            <div key={branch.dept_code} className="space-y-1.5"><p className="text-sm leading-none font-semibold">{branch.dept_name}</p><NumberInput value={store.dueDays[branch.dept_code] ?? DEFAULT_DUE_DAYS} max={30} aria-label={`Hạn của ${branch.dept_name}`} onChange={(value) => updateAdditions((draft) => { draft.dueDays[branch.dept_code] = value || 1 })} /></div>
          ))}</div>
          <DialogFooter><Button type="button" onClick={() => setSetting(false)}>Xong</Button></DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}

/** Khung ghi cũ của bộ phận (`DeptBody`), đặt dưới dòng thay vì trong popup. */
function DeptInline({ order, branch, waiting, onLevel, onDecide, onClose }: { order: ProductionOrderDetail; branch: OrderApprovalBranch; waiting: string[]; onLevel: (level: ApprovalLevel) => void; onDecide: (kind: 'return' | 'reject') => void; onClose: () => void }) {
  const { data } = useDeptInfo(order.id, branch.dept_code)
  const [draft, setDraft] = useState<DeptRowDraft[]>()
  const { scope, guard } = useAutoSaveGuard()
  const info = data?.dept_code === branch.dept_code ? data : undefined
  if (!info) return <Skeleton className="h-32 w-full" />
  return (
    <AutoSaveScopeContext value={scope}>
      {!info.can_edit && !info.locked && (
        <Notice tone="warning">
          {branch.state === 1 ? <p><b>Chưa tới lượt {branch.dept_name}.</b> Pháp lý duyệt xong thì sáu bộ phận còn lại mới ghi và duyệt được.</p>
            : <p><b>Phần này do {waiting.join(' hoặc ') || `người của ${branch.dept_name}`} ghi.</b> Người đó mở đơn này thì các ô nhập và nút duyệt hiện ngay tại đây; bạn chỉ xem được.</p>}
          {info.fields.length > 0 && <p className="mt-1">Các ô phải ghi: {info.fields.map((field) => field.label).join(', ')}.</p>}
        </Notice>
      )}
      <DeptBody key={`${info.dept_code}-${info.locked}`} order={order} info={info} signing={Boolean(branch.can_act) && info.can_edit} draft={draft} onDraft={setDraft} onSaved={() => setDraft(undefined)} onLevel={onLevel} onDecide={onDecide} onCancel={() => guard(onClose)} />
    </AutoSaveScopeContext>
  )
}
