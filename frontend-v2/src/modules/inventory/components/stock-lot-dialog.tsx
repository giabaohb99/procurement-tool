import { CircleAlert, ExternalLink, ListOrdered, Loader2 } from 'lucide-react'
import { useId, useRef, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Switch } from '@/shared/ui/switch'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { useSupplierSearch } from '../hooks/use-stock-catalog'
import { useStockLot, useUpdateStockLot } from '../hooks/use-stock-lots'
import { useStockReports } from '../hooks/use-stock-reports'
import type { StockLot, StockLotPatch } from '../types/stock-lot'
import { daysLeftLabel, describeExpiry, expiryClass } from '../utils/lot-expiry'
import { LOT_NO_MAX } from '../utils/receipt-lots'
import { buildLotLedgerUrl } from '../utils/site-stock'
import { LEDGER_REPORT_CODE } from '../utils/stock-report-params'

interface StockLotDialogProps {
  /** Lô đang mở; `null` là đóng. */
  lotId: number | null
  onClose: () => void
  /** Nút *Mở trang lô* (màn Lô hàng, plan 261229). Tắt khi hộp mở ngay trên trang lô. */
  showPageLink?: boolean
}

/**
 * Chi tiết một lô, mở khi bấm dòng của KB05 (bao-CR-810, thiết kế 08 mục 3.5; luật D16: bấm dòng mở chi tiết, sửa trong chi
 * tiết). Người có `stock.write` sửa số lô, ngày sản xuất, hạn dùng, nơi làm ra, số CAS, ghi chú Lab, *Dùng được*, ghi chú; người
 * khác chỉ xem. Đổi số lô trùng lô đã có thì máy chủ báo hướng gộp bằng phiếu *Đổi lô, gộp lô*, câu bày ngay trong hộp.
 */
export function StockLotDialog({ lotId, onClose, showPageLink = true }: StockLotDialogProps) {
  const { data: lot, isLoading, isError, error } = useStockLot(lotId)
  return (
    <Dialog open={lotId !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent closeLabel="Đóng" className="sm:max-w-2xl">
        {lot && lot.id === lotId ? (
          //  Khóa theo lô: mở lô khác thì ô nhập dựng lại từ đầu, không mang số đang gõ của lô trước.
          <LotForm key={lot.id} lot={lot} onClose={onClose} showPageLink={showPageLink} />
        ) : (
          <>
            <DialogHeader>
              <DialogTitle>Chi tiết lô</DialogTitle>
              <DialogDescription>Số lô, hạn dùng và nơi làm ra của lô.</DialogDescription>
            </DialogHeader>
            <div className="flex min-h-24 items-center justify-center text-sm text-muted-foreground">
              {isLoading ? <Loader2 className="size-5 animate-spin" /> : isError ? extractErrorMessage(error) : null}
            </div>
          </>
        )}
      </DialogContent>
    </Dialog>
  )
}

/** Ô đổi so với lô đang lưu; chuỗi rỗng gửi `null` cho ô ngày, nơi làm ra. */
function buildLotPatch(lot: StockLot, form: LotFormState): StockLotPatch {
  const patch: StockLotPatch = {}
  const lotNo = form.lot_no.trim()
  if (lotNo !== lot.lot_no) patch.lot_no = lotNo
  if ((form.mfg_date || null) !== (lot.mfg_date ?? null)) patch.mfg_date = form.mfg_date || null
  if ((form.exp_date || null) !== (lot.exp_date ?? null)) patch.exp_date = form.exp_date || null
  if (form.supplier_id !== (lot.supplier_id ?? null)) patch.supplier_id = form.supplier_id
  for (const key of ['cas_no', 'lab_note', 'note'] as const) {
    if (form[key].trim() !== (lot[key] ?? '')) patch[key] = form[key].trim()
  }
  if (form.is_usable !== lot.is_usable) patch.is_usable = form.is_usable
  return patch
}

interface LotFormState {
  lot_no: string
  mfg_date: string
  exp_date: string
  supplier_id: number | null
  cas_no: string
  lab_note: string
  is_usable: boolean
  note: string
}

function initialForm(lot: StockLot): LotFormState {
  return {
    lot_no: lot.lot_no,
    mfg_date: lot.mfg_date ?? '',
    exp_date: lot.exp_date ?? '',
    supplier_id: lot.supplier_id ?? null,
    cas_no: lot.cas_no ?? '',
    lab_note: lot.lab_note ?? '',
    is_usable: lot.is_usable,
    note: lot.note ?? '',
  }
}

function LotForm({ lot, onClose, showPageLink }: { lot: StockLot; onClose: () => void; showPageLink: boolean }) {
  const ids = useId()
  const { can } = usePermission()
  const editable = can('stock', 'write')
  const update = useUpdateStockLot()
  const { data: reports } = useStockReports()
  //  Nút *Xem mọi phiếu của lô* (G2): ẩn khi lô chưa có phiếu trong phạm vi xem, hoặc máy chủ chưa có ô lọc Số lô.
  const ledgerUrl = buildLotLedgerUrl(reports?.items.find((item) => item.code === LEDGER_REPORT_CODE)?.filters, lot)
  const [form, setForm] = useState<LotFormState>(() => initialForm(lot))
  const [serverError, setServerError] = useState('')
  const inFlight = useRef(false)
  const set = (patch: Partial<LotFormState>) => {
    setForm((current) => ({ ...current, ...patch }))
    setServerError('')
  }
  const patch = buildLotPatch(lot, form)
  const dirty = Object.keys(patch).length > 0
  const errors: string[] = []
  if (!form.lot_no.trim()) errors.push('Số lô không được để trống')
  if (form.lot_no.trim().length > LOT_NO_MAX) errors.push(`Số lô dài quá ${LOT_NO_MAX} ký tự`)
  const expiry = describeExpiry(form.exp_date || null)
  //  Hạn trước ngày sản xuất chỉ nhắc, không chặn (G2 của bản rà lô, như hộp nhận hàng).
  const expBeforeMfg = Boolean(form.mfg_date && form.exp_date && form.exp_date < form.mfg_date)

  const save = async () => {
    if (inFlight.current || errors.length > 0 || !dirty) return
    inFlight.current = true
    try {
      await update.mutateAsync({ id: lot.id, patch })
      toast.success('Đã lưu lô')
      onClose()
    } catch (err) {
      setServerError(extractErrorMessage(err))
    } finally {
      inFlight.current = false
    }
  }

  return (
    <>
      <DialogHeader>
        <DialogTitle>Lô {lot.lot_no}</DialogTitle>
        <DialogDescription>
          {lot.product_code}
          {lot.product_name ? ` - ${lot.product_name}` : ''}
        </DialogDescription>
      </DialogHeader>
      <div className="grid gap-3 sm:grid-cols-2">
        <Field id={`${ids}-no`} label="Số lô">
          {editable ? (
            <Input id={`${ids}-no`} value={form.lot_no} maxLength={LOT_NO_MAX + 10} onChange={(e) => set({ lot_no: e.target.value })} />
          ) : (
            <ReadOnlyValue>{lot.lot_no}</ReadOnlyValue>
          )}
        </Field>
        <Field id={`${ids}-supplier`} label="Nơi làm ra">
          {editable ? (
            <SupplierField
              id={`${ids}-supplier`}
              value={form.supplier_id}
              currentLabel={form.supplier_id === lot.supplier_id ? lot.supplier_name : ''}
              onChange={(supplier_id) => set({ supplier_id })}
            />
          ) : (
            <ReadOnlyValue>{lot.supplier_name}</ReadOnlyValue>
          )}
        </Field>
        <Field id={`${ids}-mfg`} label="Ngày sản xuất">
          {editable ? (
            <DatePicker id={`${ids}-mfg`} value={form.mfg_date} onChange={(mfg_date) => set({ mfg_date })} clearable yearDropdown />
          ) : (
            <ReadOnlyValue>{formatDate(lot.mfg_date)}</ReadOnlyValue>
          )}
        </Field>
        <Field id={`${ids}-exp`} label="Hạn dùng">
          {editable ? (
            <DatePicker id={`${ids}-exp`} value={form.exp_date} onChange={(exp_date) => set({ exp_date })} clearable yearDropdown />
          ) : (
            <ReadOnlyValue>{formatDate(lot.exp_date)}</ReadOnlyValue>
          )}
          {expiry.date && (
            <p className={cn('text-xs text-muted-foreground', expiryClass(expiry.tone))}>{daysLeftLabel(expiry)}</p>
          )}
          {expBeforeMfg && (
            <p className="text-xs text-amber-700 dark:text-amber-400">Hạn dùng đang trước ngày sản xuất, xem lại hai ngày.</p>
          )}
        </Field>
        <Field id={`${ids}-cas`} label="Số CAS">
          {editable ? (
            <Input id={`${ids}-cas`} value={form.cas_no} maxLength={50} onChange={(e) => set({ cas_no: e.target.value })} />
          ) : (
            <ReadOnlyValue>{lot.cas_no ?? ''}</ReadOnlyValue>
          )}
        </Field>
        <div className="space-y-1.5">
          <Label htmlFor={`${ids}-usable`}>Dùng được</Label>
          <div className="flex h-9 items-center gap-2">
            <Switch
              id={`${ids}-usable`}
              checked={form.is_usable}
              disabled={!editable}
              onCheckedChange={(is_usable) => set({ is_usable })}
            />
            <span className="text-sm text-muted-foreground">
              {form.is_usable ? 'Lô dùng được' : 'Lô không dùng được (ví dụ Lab trả về)'}
            </span>
          </div>
        </div>
        <Field id={`${ids}-lab`} label="Ghi chú Lab" wide>
          {editable ? (
            <Textarea id={`${ids}-lab`} rows={2} value={form.lab_note} maxLength={255} onChange={(e) => set({ lab_note: e.target.value })} />
          ) : (
            <ReadOnlyValue multiline>{lot.lab_note ?? ''}</ReadOnlyValue>
          )}
        </Field>
        <Field id={`${ids}-note`} label="Ghi chú" wide>
          {editable ? (
            <Textarea id={`${ids}-note`} rows={2} value={form.note} maxLength={255} onChange={(e) => set({ note: e.target.value })} />
          ) : (
            <ReadOnlyValue multiline>{lot.note ?? ''}</ReadOnlyValue>
          )}
        </Field>
      </div>
      {(errors.length > 0 || serverError) && editable && (
        <div role="alert" className="flex gap-2 rounded-md border border-destructive/40 bg-destructive/5 p-2 text-sm text-destructive">
          <CircleAlert className="mt-0.5 size-4 shrink-0" />
          <div>{serverError || errors.join('; ')}</div>
        </div>
      )}
      <DialogFooter>
        {showPageLink && (
          <Button asChild variant="ghost" className={cn(!ledgerUrl && 'sm:mr-auto')}>
            <Link to={appRoutes.inventory.stockLot(lot.id)} onClick={onClose}>
              <ExternalLink className="size-4" />
              Mở trang lô
            </Link>
          </Button>
        )}
        {ledgerUrl && (
          <Button asChild variant="ghost" className="sm:mr-auto">
            <Link to={ledgerUrl} onClick={onClose}>
              <ListOrdered className="size-4" />
              Xem mọi phiếu của lô
            </Link>
          </Button>
        )}
        <Button type="button" variant="outline" onClick={onClose}>
          {editable && dirty ? 'Hủy' : 'Đóng'}
        </Button>
        {editable && (
          <Button type="button" disabled={!dirty || errors.length > 0 || update.isPending} onClick={() => void save()}>
            {update.isPending && <Loader2 className="size-4 animate-spin" />}
            Lưu
          </Button>
        )}
      </DialogFooter>
    </>
  )
}

function Field({ id, label, wide, children }: { id: string; label: string; wide?: boolean; children: ReactNode }) {
  return (
    <div className={cn('min-w-0 space-y-1.5', wide && 'sm:col-span-2')}>
      <Label htmlFor={id}>{label}</Label>
      {children}
    </div>
  )
}

/** Nơi làm ra: tìm nhà cung cấp tại máy chủ (cần `supplier.read`); không có quyền thì giữ nguyên, chỉ xem. */
function SupplierField({
  id,
  value,
  currentLabel,
  onChange,
}: {
  id: string
  value: number | null
  currentLabel: string
  onChange: (id: number | null) => void
}) {
  const { can } = usePermission()
  const canRead = can('supplier', 'read')
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const { data } = useSupplierSearch(debounced, { enabled: canRead })
  if (!canRead) return <ReadOnlyValue>{currentLabel}</ReadOnlyValue>
  const options: SearchSelectOption[] = (data?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))
  if (value && currentLabel && !options.some((o) => o.value === String(value))) {
    options.push({ value: String(value), label: currentLabel })
  }
  return (
    <SearchSelect
      id={id}
      value={value ? String(value) : ''}
      onChange={(v) => onChange(v ? Number(v) : null)}
      options={options}
      placeholder="Chưa ghi nơi làm ra"
      clearable
      onSearchChange={setKeyword}
      ariaLabel="Nơi làm ra"
    />
  )
}
