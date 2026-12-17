import { useRef, useState, type FocusEvent, type MouseEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { labelOf, STOCK_DOC_TYPE_CODE, STOCK_OWNER, STOCK_OWNER_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { formatQuantity } from '@/shared/utils/format-money'
import { readBlockedResult } from '../api/stock-api'
import { useStockBalances } from '../hooks/use-stock-balances'
import { useInternalMove } from '../hooks/use-warehouse-sites'
import type { StockBalance } from '../types/stock-doc'
import type { WarehouseSite } from '../types/warehouse-site'
import { needsDefectTransfer, pickDefectReasonCode, sortSubColumns } from '../utils/site-stock'
import { siteSubLabelIn } from '../utils/warehouse-label'
import { formatBrandName } from '../utils/stock-brand'
import { buildDocForWarehouseUrl, buildTransferPrefillUrl } from '../utils/stock-doc-prefill'

interface InternalMoveDialogProps {
  site: WarehouseSite
  /** Kho con đi chọn sẵn; `null` là hộp đóng. */
  fromSubId: number | null
  onClose: () => void
}

/** Ô chọn dòng tồn tải tối đa bấy nhiêu dòng; nhiều hơn thì gõ tìm (máy chủ lọc theo mã, tên). */
const BALANCE_PAGE_SIZE = 100

/**
 * Hộp *Chuyển giữa kho con* (tệp 05 D15): chuyển một dòng tồn sang kho con khác của CÙNG kho vật lý, một bước, sổ ghi ngay
 * (`POST /api/stock/docs/internal-move`, không nháp, không duyệt).
 *
 * Kho con đi HOẶC kho con đến là Lỗi / Hủy (N4-1) thì KHÔNG gọi đường đó (máy chặn theo luật 32): nút đổi thành *Mở phiếu
 * chuyển lỗi / hủy*, mở phiếu chuyển điền sẵn, ô Ghi chú bắt buộc, qua bước xác nhận; máy xếp phiếu vào kiểu chuyển lỗi / hủy.
 * Chuyển sang kho vật lý khác cũng đi bằng phiếu chuyển thường (liên kết cuối hộp).
 */
export function InternalMoveDialog({ site, fromSubId, onClose }: InternalMoveDialogProps) {
  return (
    <Dialog open={fromSubId !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-xl">
        {fromSubId !== null && <InternalMoveBody key={fromSubId} site={site} initialFromId={fromSubId} onClose={onClose} />}
      </DialogContent>
    </Dialog>
  )
}

/**
 * Dòng phụ của một dòng tồn trong ô chọn mã. `withCompany`: danh sách có từ hai công ty trở lên thì ghi tên công ty lên đầu,
 * kẻo hai dòng cùng mã khác công ty hiện giống hệt nhau (A1, 15/12). Một công ty thì bỏ cho gọn.
 */
function describeBalance(balance: StockBalance, withCompany: boolean): string {
  const parts = withCompany ? [balance.company_name || `Công ty ${balance.company_id}`] : []
  parts.push(formatBrandName(balance.brand_name))
  if (balance.lot_no) parts.push(`Lô ${balance.lot_no}`)
  if (balance.owner_type && balance.owner_type !== STOCK_OWNER_CODE.OWN) {
    parts.push(balance.owner_type_label || labelOf(STOCK_OWNER, String(balance.owner_type)))
  }
  parts.push(`tồn ${formatQuantity(Number(balance.qty))} ${balance.unit_name ?? ''}`.trim())
  return parts.join(' · ')
}

/**
 * L1 (chạy thử 14/12): bấm vào ô số lượng đang có số thì BÔI ĐEN hết, gõ là thay số cũ; không thì gõ *1.000* vào ô đang ghi
 * *100* thành *1001.000*. Gắn ở khung bọc để không đổi ô số chung. Vào ô bằng chuột thì trình duyệt đặt con trỏ SAU sự kiện
 * focus (lúc nhấn, lúc nhả chuột), làm mất chỗ bôi đen: lần nhả chuột đầu tiên bôi đen lại và chặn mặc định.
 */
function useSelectAllOnFocus() {
  const justFocused = useRef(false)
  return {
    onFocus: (event: FocusEvent<HTMLDivElement>) => {
      if (event.target instanceof HTMLInputElement) {
        event.target.select()
        justFocused.current = true
      }
    },
    onMouseUp: (event: MouseEvent<HTMLDivElement>) => {
      if (justFocused.current && event.target instanceof HTMLInputElement) {
        event.preventDefault()
        event.target.select()
      }
      justFocused.current = false
    },
  }
}

function InternalMoveBody({ site, initialFromId, onClose }: { site: WarehouseSite; initialFromId: number; onClose: () => void }) {
  const navigate = useNavigate()
  const subs = sortSubColumns(site.subs).filter((sub) => sub.is_active && sub.uses_stock_ledger)
  const [fromId, setFromId] = useState(String(initialFromId))
  const [toId, setToId] = useState('')
  const [balance, setBalance] = useState<StockBalance | null>(null)
  const [keyword, setKeyword] = useState('')
  const debouncedKeyword = useDebouncedValue(keyword.trim())
  //  Số lượng đọc bằng ô số chung (dấu chấm ngăn nghìn, dấu phẩy thập phân) — C1: tự đọc thì 1.000 thành 1.
  const [qty, setQty] = useState(0)
  const [note, setNote] = useState('')
  const [errors, setErrors] = useState<string[]>([])
  const sending = useRef(false)
  const move = useInternalMove(site.id)
  const selectAllOnFocus = useSelectAllOnFocus()
  //  Ngăn Dùng được ghi tên kho vật lý (bao-CR-810 rút gọn kho con), ngăn khác *Kho › Ngăn*.
  const subLabel = (sub: { name: string; sub_kind: number } | null | undefined) => siteSubLabelIn(site, sub)

  const balances = useStockBalances(
    { warehouse_id: Number(fromId), has_stock: 1, page: 1, page_size: BALANCE_PAGE_SIZE, q: debouncedKeyword || undefined },
    { enabled: Number(fromId) > 0 },
  )
  //  N3: hook giữ dữ liệu cũ trong lúc tải; chỉ bày dòng của ĐÚNG kho con đi, kẻo chọn trúng dòng của kho con vừa bỏ.
  const balanceItems = (balances.data?.items ?? []).filter((item) => item.warehouse_id === Number(fromId))
  const companyIds = new Set(balanceItems.map((item) => item.company_id))
  if (balance) companyIds.add(balance.company_id)
  const withCompany = companyIds.size > 1
  const lineOptions: SearchSelectOption[] = balanceItems.map((item) => ({
    value: String(item.id),
    label: `${item.product_code} · ${item.product_name ?? ''}`,
    hint: describeBalance(item, withCompany),
  }))
  //  Dòng đã chọn vẫn hiện tên khi ô tìm đổi danh sách (ô chọn chỉ cầm các dòng của lần tìm cuối).
  if (balance && !lineOptions.some((option) => option.value === String(balance.id))) {
    lineOptions.unshift({
      value: String(balance.id),
      label: `${balance.product_code} · ${balance.product_name ?? ''}`,
      hint: describeBalance(balance, withCompany),
    })
  }

  const fromSub = subs.find((sub) => String(sub.id) === fromId)
  const toSub = subs.find((sub) => String(sub.id) === toId)
  //  N4-1: đầu đi HOẶC đầu đến là Lỗi / Hủy thì rẽ sang phiếu chuyển trước khi gọi gì, không thử internal-move rồi bắt lỗi.
  const viaDoc = needsDefectTransfer(fromSub?.sub_kind, toSub?.sub_kind)
  const defectEnd = needsDefectTransfer(toSub?.sub_kind, null) ? toSub : fromSub
  //  L6: phiếu mở ra đã có Loại nhập xuất (*Phát hiện lỗi* khi vào Lỗi / Hủy, *Xử lý xong* khi ra), người dùng chỉ ghi lý do.
  const reasonCode = pickDefectReasonCode(fromSub?.sub_kind, toSub?.sub_kind)

  const changeFrom = (value: string) => {
    setFromId(value)
    setBalance(null)
    setQty(0)
    if (value === toId) setToId('')
  }

  const pickLine = (value: string) => {
    const picked = balanceItems.find((item) => String(item.id) === value) ?? null
    setBalance(picked)
    //  L1: không điền sẵn số tồn; muốn chuyển hết thì bấm *Chuyển hết*.
    setQty(0)
  }

  const openDocForm = () => {
    const url = balance
      ? buildTransferPrefillUrl(balance, { toWarehouseId: Number(toId), qty, reasonCode })
      : buildDocForWarehouseUrl(
          STOCK_DOC_TYPE_CODE.TRANSFER,
          { id: Number(fromId), company_id: site.company_id },
          Number(toId),
          reasonCode,
        )
    onClose()
    navigate(url)
  }

  const submit = async () => {
    if (sending.current) return
    if (!toSub) {
      setErrors(['Chọn kho con đến.'])
      return
    }
    if (viaDoc) {
      openDocForm()
      return
    }
    const problem = !balance
      ? 'Chọn mã cần chuyển.'
      : qty <= 0
        ? 'Nhập số lượng lớn hơn 0.'
        : qty > Number(balance.qty)
          ? `Số lượng vượt tồn của dòng này (${formatQuantity(Number(balance.qty))}).`
          : ''
    if (problem || !balance) {
      setErrors([problem])
      return
    }
    sending.current = true
    setErrors([])
    try {
      const result = await move.mutateAsync({
        company_id: balance.company_id,
        from_sub_id: Number(fromId),
        to_sub_id: toSub.id,
        note: note.trim(),
        lines: [
          {
            product_id: balance.product_id,
            brand_id: balance.brand_id,
            condition: balance.condition,
            lot_id: balance.lot_id,
            owner_type: balance.owner_type ?? STOCK_OWNER_CODE.OWN,
            owner_id: balance.owner_id ?? 0,
            qty,
          },
        ],
      })
      const warnings = (result.warnings ?? []).map((issue) => issue.message)
      const head = `Đã chuyển ${formatQuantity(qty)} ${balance.product_code} sang ${subLabel(toSub)}`
      if (warnings.length) toast.warning(`${head}. ${warnings.join('. ')}`)
      else toast.success(head)
      onClose()
    } catch (error) {
      const blocked = readBlockedResult(error)
      setErrors(blocked?.errors.length ? blocked.errors.map((issue) => issue.message) : [extractErrorMessage(error)])
    } finally {
      sending.current = false
    }
  }

  return (
    <form
      className="space-y-4"
      onSubmit={(event) => {
        event.preventDefault()
        void submit()
      }}
    >
      <DialogHeader>
        <DialogTitle>Chuyển giữa kho con</DialogTitle>
        <DialogDescription>
          Chuyển hàng giữa hai kho con của {site.name}. Lưu là sổ ghi ngay, không qua bước duyệt. Hàng ra hoặc vào ngăn Lỗi,
          Chờ hủy thì lập phiếu chuyển có ghi lý do.
        </DialogDescription>
      </DialogHeader>
      <div className="grid gap-3 sm:grid-cols-2">
        <div className="space-y-1.5">
          <Label htmlFor="move-from">Kho con đi</Label>
          <Select value={fromId} onValueChange={changeFrom}>
            <SelectTrigger id="move-from" className="w-full">
              <SelectValue placeholder="Chọn kho con" />
            </SelectTrigger>
            <SelectContent>
              {subs.map((sub) => (
                <SelectItem key={sub.id} value={String(sub.id)}>
                  {subLabel(sub)}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="move-to">Kho con đến</Label>
          <Select value={toId} onValueChange={setToId}>
            <SelectTrigger id="move-to" className="w-full">
              <SelectValue placeholder="Chọn kho con" />
            </SelectTrigger>
            <SelectContent>
              {subs
                .filter((sub) => String(sub.id) !== fromId)
                .map((sub) => (
                  <SelectItem key={sub.id} value={String(sub.id)}>
                    {subLabel(sub)}
                  </SelectItem>
                ))}
            </SelectContent>
          </Select>
        </div>
      </div>
      <div className="space-y-1.5">
        <Label htmlFor="move-line">Mã hàng</Label>
        <SearchSelect
          id="move-line"
          value={balance ? String(balance.id) : ''}
          onChange={pickLine}
          options={lineOptions}
          onSearchChange={setKeyword}
          placeholder={balances.isLoading ? 'Đang tải tồn của kho con...' : 'Chọn mã đang có hàng ở kho con đi'}
          searchPlaceholder="Gõ mã hoặc tên"
          emptyMessage="Kho con đi không có mã nào khớp"
          wrap
        />
        {balance && <p className="text-xs text-muted-foreground">{describeBalance(balance, withCompany)}</p>}
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <div className="space-y-1.5" {...selectAllOnFocus}>
          <Label htmlFor="move-qty">Số lượng</Label>
          <NumberInput id="move-qty" value={qty} onChange={setQty} />
          {balance && qty > 0 && (
            <p className="text-xs text-muted-foreground">
              Sẽ chuyển {formatQuantity(qty)} {balance.unit_name ?? ''}
            </p>
          )}
        </div>
        {balance && Number(balance.qty) > 0 && (
          <div className="flex items-end">
            <Button type="button" variant="link" className="h-auto px-0" onClick={() => setQty(Number(balance.qty))}>
              Chuyển hết {formatQuantity(Number(balance.qty))} {balance.unit_name ?? ''}
            </Button>
          </div>
        )}
      </div>
      {viaDoc ? (
        <p className="rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm dark:border-amber-800 dark:bg-amber-950">
          Hàng vào hoặc ra kho con {subLabel(defectEnd)} cần phiếu chuyển có ghi lý do. Bấm nút dưới để mở phiếu điền sẵn, ghi lý do
          ở ô Ghi chú, lưu rồi xác nhận.
        </p>
      ) : (
        <div className="space-y-1.5">
          <Label htmlFor="move-note">Ghi chú</Label>
          <Textarea id="move-note" rows={2} maxLength={500} value={note} onChange={(event) => setNote(event.target.value)} />
        </div>
      )}
      {errors.length > 0 && (
        <ul className="space-y-1 text-sm text-destructive" role="alert">
          {errors.map((message) => (
            <li key={message}>{message}</li>
          ))}
        </ul>
      )}
      <DialogFooter className="flex-wrap items-center gap-2 sm:justify-between">
        <Button
          type="button"
          variant="link"
          className="h-auto px-0"
          onClick={() => {
            onClose()
            navigate(buildDocForWarehouseUrl(STOCK_DOC_TYPE_CODE.TRANSFER, { id: Number(fromId), company_id: site.company_id }))
          }}
        >
          Chuyển sang kho khác: lập phiếu chuyển
        </Button>
        <div className="flex flex-wrap justify-end gap-2">
          <Button type="button" variant="outline" onClick={onClose}>
            Đóng
          </Button>
          <Button type="submit" disabled={move.isPending}>
            {viaDoc ? 'Mở phiếu chuyển lỗi / hủy' : 'Ghi nhận'}
          </Button>
        </div>
      </DialogFooter>
    </form>
  )
}
