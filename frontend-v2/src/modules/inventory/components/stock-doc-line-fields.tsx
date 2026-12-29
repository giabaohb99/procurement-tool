import { Repeat, RotateCcw, Undo2, X } from 'lucide-react'
import type { ReactNode } from 'react'

import type { LinesTableColumn } from '@/shared/data-table/types'
import { STOCK_CONDITION, STOCK_DOC_TYPE_CODE, labelOf, type StatusOption } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { NumberInput, PRICE_MAX_DECIMALS } from '@/shared/ui/number-input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import type { ProductBrandOption, UnitOption } from '../api/stock-catalog-api'
import { allowsNegativeQty, isTransferDoc, typesUnitCost } from '../config/stock-doc-fields'
import type { ReceiptRouteLine, StockDocLineDraft } from '../types/stock-doc'
import { receiptConditionOptions } from '../utils/receipt-route'
import { ItemRoleBadge } from './item-role-badge'
import {
  countDiff,
  effectiveQty,
  formatStockQty,
  HIDDEN_STOCK_HINT,
  hidesBookQty,
  isPoLinkedLine,
  packComputedQty,
  typesStockQty,
  usesEntryUnit,
  type LineStockView,
} from '../utils/stock-doc-form'
import { overrideNote } from '../utils/pack-entry'
import { LinePackFactorCell } from './line-pack-factor-cell'
import {
  deletedBrandLabel,
  findDefaultBrandId,
  KEEP_SOURCE_BRAND_LABEL,
  NO_BRAND_LABEL,
  RECEIPT_BRAND_HINT,
} from '../utils/stock-brand'
import { LOT_SOURCE } from '../types/stock-lot'
import { CountedQtyInput } from './counted-qty-input'
import { SignedNumberInput } from './signed-number-input'
import { SERIAL_OFF_LEDGER_NOTE, StockDocSerialCell, StockDocSerialValue } from './stock-doc-serial-cell'
import { StockLotInput } from './stock-lot-input'
import { LotNote, LotValue, StockLotPicker } from './stock-lot-picker'
import { StockProductPicker } from './stock-product-picker'
import { SubKindBadge } from './sub-kind-badge'

/**
 * Ô của MỘT dòng phiếu kho, dùng chung cho bảng dòng (`StockDocLinesTable`) và hộp chi tiết dòng (`StockDocLineDialog`).
 *
 * Một chỗ khai cột và một hàm vẽ ô: bảng và hộp luôn bày cùng bộ ô, cùng luật ẩn theo loại phiếu / theo giá máy chủ trả, cùng
 * ô nhập. Tách đôi thì sửa một bên là bên kia lệch, đúng loại lỗi người dùng không thấy cho tới khi số trên hai chỗ khác nhau.
 */

/** Giá trị mục `brand_id = null` của ô thương hiệu. Radix không nhận chuỗi rỗng làm giá trị mục. */
const NO_BRAND = 'none'

/**
 * Lời giải thích (dấu ?) của những ô mà tên gọi không tự nói lên nghĩa, kèm ví dụ số. Dùng ở tiêu đề cột bảng dòng và nhãn ô
 * trong hộp chi tiết dòng (bao-CR-810, soát dev 19/12/2026: người dùng không hiểu *Đơn vị giao dịch*, *Quy cách thùng*).
 */
export const LINE_FIELD_HINTS: Readonly<Record<string, string>> = {
  entry_unit:
    'Đơn vị ghi trên chứng từ giao nhận khi khác đơn vị kho (thùng, bao, hộp...). Ví dụ nhận 2 thùng, mỗi thùng 24 chai: chọn Thùng, số theo đơn vị giao dịch 2, quy cách 1 Thùng = 24 Chai, kho ghi 48 chai. Không cần thì bỏ qua, gõ thẳng số theo đơn vị kho.',
  entry_qty: 'Số đếm theo đơn vị giao dịch. Ví dụ nhận 2 thùng thì gõ 2; máy nhân với quy cách ra số kho ghi.',
  entry_factor:
    'Một đơn vị giao dịch bằng bao nhiêu đơn vị kho. Gõ số để tìm, chưa có thì chọn dòng Dùng 1 Thùng = 36 Chai. Kiện mỗi kiện một số khác nhau thì chọn Không có quy cách rồi gõ tổng vào Số thực.',
  pack_qty: 'Số thùng in lên phiếu cho người bốc xếp đếm. Máy điền khi nhập theo Thùng, không gõ tay.',
  pack_size: 'Mỗi thùng chứa bao nhiêu đơn vị kho. Máy điền khi nhập theo Thùng, không gõ tay.',
}

export interface StockDocLineLayout {
  /** Phiếu nhập: thương hiệu để trống là *theo mã, chưa có thì DEGO* (máy chủ điền khi lưu). */
  receipt: boolean
  transfer: boolean
  /** Có các ô giá theo đơn vị tồn, VAT, giá theo đơn vị giao dịch. */
  withCost: boolean
  /** Có ô thành tiền. */
  showMoney: boolean
  /** Có ô *Vào chi phí*: phiếu điều chỉnh giá trị máy lập khi sửa giá ĐMH, máy chủ trả phần đưa vào chi phí. */
  showExpense?: boolean
  /** Phiếu điều chỉnh: số âm được (số chênh). */
  signed: boolean
  saleLine: boolean
  /** Phiếu điều chỉnh có dòng đếm (kiểm kê bản nhẹ): thêm cột tồn sổ, số đếm. */
  countMode: boolean
  /**
   * Đếm mù: giấu mọi số để lộ tồn sổ (cột tồn sổ, số chênh của dòng đếm, tồn trước, tồn sau) cho người đếm chỉ gõ số đếm.
   * Chỉ là cách bày trên màn; máy chủ vẫn trả đủ.
   */
  hideBook: boolean
  /**
   * Phiếu nhập nháp đặt ở kho vật lý (bao-CR-810, plan 261216 mục 2.1): ô *Tình trạng* chỉ ba mục của bản phác, thêm cột chỉ
   * xem *Vào kho con* (máy xếp). Phiếu khác, phiếu nhập ở kho cũ chưa xếp ba cấp: như cũ.
   */
  routeBySite?: boolean
  /**
   * Dòng còn sửa được (phiếu nháp, có quyền). `false`: bỏ dấu sao *Bắt buộc* ở tiêu đề cột (soát dev 21/12 lỗi 4-1: phiếu đã xác
   * nhận vẫn hiện *Bắt buộc trước khi gửi duyệt*). Bỏ trống coi như sửa được.
   */
  editable?: boolean
  /**
   * Phiếu xuất / chuyển chỉ xem có đơn giá máy ghi lúc xác nhận (giá bình quân lúc xuất): thêm cột *Đơn giá* chỉ xem cạnh
   * *Thành tiền* (soát dev 21/12 gợi ý e). Máy chủ trả `null` khi người xem không được xem giá.
   */
  postedCost?: boolean
  /**
   * Có cột *Số seri* (thiết kế 08 mục 3.6): phiếu đang sửa không có dòng đếm, hoặc phiếu chỉ xem có dòng mang seri. Phiếu kiểm
   * kê không ghi seri (hợp đồng seri mục 1).
   */
  serials?: boolean
}

/**
 * Bố cục ô theo loại phiếu và dữ liệu đang có.
 *
 * Tiền không che theo quyền ở giao diện: máy chủ trả `null` cho người không được xem giá. Phiếu đang sửa luôn có ô giá (người
 * lập gõ); phiếu chỉ xem chỉ có ô giá / thành tiền khi máy chủ trả ít nhất một số, nên người thiếu `stock_value.read` không
 * thấy cột giá trống trơn, cả ở bảng lẫn ở hộp chi tiết.
 *
 * `hideMoney` (D18, 14/12/2026): người thiếu quyền xem giá của phiếu không thấy, không gõ ô tiền nào (đơn giá, VAT, thành
 * tiền, giá bán), kể cả ở phiếu nháp đang sửa và phiếu nhập thường.
 */
export function getStockDocLineLayout(
  docType: number,
  lines: readonly StockDocLineDraft[],
  editable: boolean,
  saleLine: boolean,
  hideBook = false,
  hideMoney = false,
  routeBySite = false,
  /** Phiếu không ghi seri (chuyển hai bước, T1): bỏ cột *Số seri*. */
  serialsOff = false,
): StockDocLineLayout {
  const withCost =
    !hideMoney && typesUnitCost(docType) && (editable || lines.some((line) => line.unit_cost !== null))
  const signed = allowsNegativeQty(docType)
  const countMode = signed && lines.some((line) => line.is_count_line)
  return {
    receipt: docType === STOCK_DOC_TYPE_CODE.RECEIPT,
    transfer: isTransferDoc(docType),
    withCost,
    showMoney: !hideMoney && (withCost || lines.some((line) => line.amount !== null)),
    showExpense: !hideMoney && lines.some((line) => !!line.expense_amount),
    signed,
    saleLine: saleLine && !hideMoney,
    countMode,
    hideBook: countMode && hideBook,
    routeBySite: routeBySite && docType === STOCK_DOC_TYPE_CODE.RECEIPT,
    editable,
    postedCost: !hideMoney && !withCost && !editable && lines.some((line) => line.unit_cost !== null),
    serials: !serialsOff && !countMode && (editable || lines.some((line) => line.serial_nos.length > 0)),
  }
}

/** Danh sách ô (cột) của dòng theo bố cục; không gồm cột số thứ tự và cột thao tác của bảng. */
export function buildStockDocLineColumns(layout: StockDocLineLayout): LinesTableColumn[] {
  const req = layout.editable === false ? '' : ' *'
  const cols: LinesTableColumn[] = [
    { key: 'product', header: `Mã hàng${req}`, width: 240, minWidth: 160, hideable: false, defaultPinned: true },
    //  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 4): Loại mã chỉ xem, máy chủ trả kèm kết quả xếp.
    ...(layout.routeBySite ? [{ key: 'item_role', header: 'Loại mã', width: 130 }] : []),
    { key: 'unit', header: 'Đơn vị', width: 80 },
    { key: 'brand', header: 'Thương hiệu', width: 160 },
    //  Bề rộng nhỏ nhất đủ cho tiêu đề, cả với người đã kéo hẹp từ trước (A1 soát dev 22/12/2026: tiêu đề bị cắt).
    { key: 'condition', header: 'Tình trạng hàng', width: 148, minWidth: 144 },
    ...(layout.routeBySite ? [{ key: 'target_sub', header: 'Vào ngăn', width: 170 }] : []),
    //  Thiết kế lô 08 mục 3.2, 3.3: ô Lô sửa được ở mọi dòng (trừ dòng lô do máy chủ giữ), hộp chọn lô xếp theo hạn dùng.
    //  Đủ chỗ cho số lô 15 ký tự; người đã kéo hẹp từ trước cũng còn thấy khoảng 12 ký tự.
    { key: 'lot', header: 'Lô', width: 176, minWidth: 156, compactHidden: true },
    ...(layout.serials ? [{ key: 'serials', header: 'Số seri', width: 120, compactHidden: true }] : []),
  ]
  if (layout.transfer) {
    cols.push({ key: 'to_brand', header: 'Thương hiệu nhận', width: 160 }, { key: 'to_condition', header: 'Ngăn nhận', width: 130 })
  }
  if (layout.countMode) {
    if (!layout.hideBook) cols.push({ key: 'book_qty', header: 'Tồn sổ', width: 110, align: 'right' })
    cols.push({ key: 'counted_qty', header: 'Số đếm', width: 120, align: 'right' })
  }
  //  N7 (demo 21/12): phiếu kiểm kê không có số đề nghị, bỏ cột *Số yêu cầu* khi phiếu có dòng đếm.
  if (!layout.countMode) cols.push({ key: 'qty_requested', header: 'Số yêu cầu', width: 110, align: 'right', compactHidden: true })
  cols.push(
    { key: 'qty', header: `${layout.signed ? 'Số chênh' : 'Số thực'}${req}`, width: 130, align: 'right' },
    { key: 'entry_unit', header: 'Đơn vị giao dịch', width: 170, compactHidden: true },
    //  L8-1 (kiểm lượt 8, 1440): tiêu đề kèm nút giải thích cần 177px, 130 bị cắt đầu chữ.
    { key: 'entry_qty', header: 'Số theo đơn vị giao dịch', width: 184, minWidth: 180, align: 'right', compactHidden: true },
    { key: 'entry_factor', header: 'Quy cách', width: 170, align: 'right', compactHidden: true },
  )
  if (layout.withCost) {
    cols.push(
      { key: 'entry_unit_cost', header: 'Giá một đơn vị giao dịch', width: 200, minWidth: 196, align: 'right', compactHidden: true },
      { key: 'unit_cost', header: 'Đơn giá', width: 140, align: 'right' },
      { key: 'vat_rate', header: 'VAT %', width: 80, align: 'right', compactHidden: true },
    )
  }
  if (layout.postedCost) cols.push({ key: 'unit_cost', header: 'Đơn giá', width: 140, align: 'right' })
  if (layout.showMoney) cols.push({ key: 'amount', header: layout.showExpense ? 'Vào tồn' : 'Thành tiền', width: 130, align: 'right' })
  if (layout.showExpense) cols.push({ key: 'expense_amount', header: 'Vào chi phí', width: 130, align: 'right' })
  if (layout.saleLine) {
    cols.push(
      { key: 'sale_price', header: 'Đơn giá bán', width: 130, align: 'right' },
      { key: 'sale_amount', header: 'Thành tiền bán', width: 130, align: 'right' },
    )
  }
  cols.push(
    { key: 'pack_qty', header: 'Số thùng', width: 100, align: 'right', compactHidden: true },
    //  L8-1: tiêu đề kèm nút giải thích cần 124px.
    { key: 'pack_size', header: 'Quy cách thùng', width: 132, minWidth: 128, align: 'right', compactHidden: true },
  )
  //  Đếm mù: tồn trước, tồn sau cũng để lộ số sổ nên giấu theo.
  if (!layout.hideBook) {
    cols.push(
      { key: 'qty_before', header: 'Tồn trước', width: 110, align: 'right' },
      { key: 'qty_after', header: 'Tồn sau', width: 130, align: 'right' },
    )
  }
  cols.push({ key: 'note', header: 'Ghi chú', width: 200, compactHidden: true })
  return cols
}

export interface StockDocLineFieldContext {
  layout: StockDocLineLayout
  editable: boolean
  brands: readonly ProductBrandOption[]
  units: readonly UnitOption[]
  /** Tồn trước / tồn sau của dòng từ lần kiểm tồn gần nhất; trống = chưa kiểm. */
  stock?: LineStockView
  /** Nhãn gắn vào tên ô cho trình đọc màn hình, vd `dòng 3`. */
  rowLabel: string
  /** Phần *nhập theo đơn vị khác* đang mở (đã có đơn vị giao dịch thì luôn mở). */
  entryOpen: boolean
  onOpenEntry: () => void
  onCloseEntry: () => void
  update: (patch: Partial<StockDocLineDraft>) => void
  /** Kho con máy xếp cho dòng (`receipt-route`), chỉ khi `layout.routeBySite`; vắng là chưa có kết quả. */
  route?: ReceiptRouteLine
  /**
   * Vẽ cho hộp chi tiết dòng: chữ to hơn một bậc (ô bảng chật nên dùng chữ nhỏ, hộp thì rộng), nút quay lại nhập theo đơn vị
   * kho ghi rõ bằng chữ thay vì chỉ một dấu X.
   */
  inDialog?: boolean
  /** Kho bên giao của phiếu: hộp chọn lô đọc tồn theo hạn ở kho này. Vắng hoặc trống: hộp chỉ gợi ý lô đã có của mã. */
  lotWarehouseId?: number | null
  /** Công ty của phiếu: hộp chọn seri chỉ bày seri của pháp nhân này (kho dùng chung nhiều pháp nhân). */
  stockCompanyId?: number | null
  /** Người xem có `stock.read`: hộp chọn lô hiện số còn của từng lô. */
  canSeeStock?: boolean
  /** Đối tác (nhà cung cấp) của phiếu: lô tạo ở dòng nhập lấy làm nơi làm ra, gợi ý lô chỉ lấy lô của nhà cung cấp này (08 mục 3.2). */
  lotSupplierId?: number | null
  /**
   * Màn có hỏi `receipt-route` không. `false` (người xem thiếu `stock_doc.create`, máy chủ từ chối) thì ô hiện gạch ngang thay
   * vì treo *Đang xếp*. Vắng: có hỏi.
   */
  routing?: boolean
  /** Mọi dòng của phiếu: hộp chọn lô trừ số các dòng khác đã lấy cùng lô khỏi số còn (rà Kho N22). */
  docLines?: readonly StockDocLineDraft[]
}

/**
 * Số các dòng lấy ra KHÁC của cùng phiếu đã chọn theo từng lô (khóa `lot_id`, chuỗi rỗng là *Không lô*) của cùng mã: phiếu Nháp
 * chưa trừ tồn nên số còn máy chủ trả chưa tính các dòng này (rà Kho N22). Số tính theo đơn vị tồn (dòng nhập 2 Thùng × 24 là
 * 48). Dòng chưa chọn lô không trừ vào đâu: máy chủ tự lấy lô hạn gần nhất lúc xác nhận; chỉ dòng người chọn hẳn *Không lô* mới
 * trừ vào *Không lô* (rà gộp 25/12, T6).
 */
export function lotQtyTakenElsewhere(
  lines: readonly StockDocLineDraft[] | undefined,
  line: StockDocLineDraft,
  layout: StockDocLineLayout,
): Map<string, number> {
  const taken = new Map<string, number>()
  for (const other of lines ?? []) {
    if (other.key === line.key || other.product_id !== line.product_id || !isOutboundLine(layout, other)) continue
    if (other.lot_id === null && other.lot_source !== LOT_SOURCE.USER) continue
    const key = String(other.lot_id ?? '')
    taken.set(key, (taken.get(key) ?? 0) + Math.abs(effectiveQty(other) || 0))
  }
  return taken
}

/** Phần nhập theo đơn vị khác có đang mở với dòng này không. */
export function isLineEntryOpen(line: StockDocLineDraft, openedByUser: boolean): boolean {
  return usesEntryUnit(line) || line.entry_unit_id !== null || openedByUser
}

/** Giá hiện tại (máy cập nhật theo ĐMH) khác giá lúc nhập. Lệch dưới một phần nghìn đồng coi như bằng (sai số làm tròn). */
function priceChanged(atReceipt: number | null, current: number | null | undefined): boolean {
  return atReceipt !== null && current !== null && current !== undefined && Math.abs(current - atReceipt) >= 0.001
}

/**
 * Chữ thương hiệu của dòng phiếu. `brand_id` null ghi `emptyLabel`: mặc định *Chưa có thương hiệu* (dòng đã ghi sổ vào thương
 * hiệu trống, kể cả phiếu nhập đã xác nhận); chỉ dòng phiếu nhập đang sửa mới ghi gợi ý *Theo mã (chưa có thì DEGO)*, vì máy
 * chủ còn một lần lưu để điền. Mã không có trong `brands` (trang chi tiết đã gộp sẵn tên máy chủ trả theo dòng) là thương hiệu
 * đã xóa: ghi *Thương hiệu đã xóa (mã N)*, không bao giờ ghi `#N`.
 */
export function formatLineBrand(
  brands: readonly ProductBrandOption[],
  id: number | null,
  emptyLabel: string = NO_BRAND_LABEL,
): string {
  if (id) return brands.find((b) => b.id === id)?.name ?? deletedBrandLabel(id)
  return emptyLabel
}

/** Chữ của mục trống ở ô thương hiệu: dòng phiếu nhập đang sửa ghi gợi ý máy chủ sẽ điền, còn lại *Chưa có thương hiệu*. */
export function getEmptyBrandLabel(receipt: boolean, editable: boolean): string {
  return receipt && editable ? RECEIPT_BRAND_HINT : NO_BRAND_LABEL
}

function renderBrandSelect(
  brands: readonly ProductBrandOption[],
  value: number | null,
  onPick: (id: number | null) => void,
  label: string,
  emptyLabel: string,
  highlight = false,
  textClass = 'text-xs',
) {
  return (
    <Select value={value ? String(value) : NO_BRAND} onValueChange={(v) => onPick(v === NO_BRAND ? null : Number(v))}>
      <SelectTrigger aria-label={label} className={cn('h-8 w-full', textClass, highlight && 'bg-amber-50 dark:bg-amber-950/40')}>
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={NO_BRAND}>{emptyLabel}</SelectItem>
        {brands.map((b) => (
          <SelectItem key={b.id} value={String(b.id)}>
            {b.name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

function renderConditionSelect(
  value: number,
  onPick: (v: number) => void,
  label: string,
  highlight = false,
  options: readonly StatusOption[] = STOCK_CONDITION,
  textClass = 'text-xs',
) {
  return (
    <Select value={String(value)} onValueChange={(v) => onPick(Number(v))}>
      <SelectTrigger aria-label={label} className={cn('h-8 w-full', textClass, highlight && 'bg-amber-50 dark:bg-amber-950/40')}>
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {options.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

/** Câu rê chuột của ô Tình trạng chỉ xem ở phiếu xuất / chuyển / điều chỉnh. */
const SOURCE_CONDITION_HINT = 'Theo ô Lấy từ ở đầu phiếu; máy ghi lại tình trạng hàng khi lưu phiếu'
/** Câu rê chuột của ô Tình trạng nhận (phiếu chuyển). */
const TARGET_CONDITION_HINT = 'Theo ngăn đến của phiếu; máy ghi lại ngăn nhận và tình trạng hàng khi lưu phiếu'

/**
 * Ô Tình trạng chỉ xem của phiếu không phải phiếu nhập: dòng đã lưu ghi tình trạng máy chủ đặt theo ngăn của phiếu; dòng mới
 * chưa lưu thì chưa có tình trạng thật, ghi *Theo ô Lấy từ* thay vì đoán *Dùng được*.
 */
function renderSourceCondition(line: StockDocLineDraft, editable: boolean, textClass: string): ReactNode {
  if (editable && !line.id) {
    return (
      <span className={cn(textClass, 'text-muted-foreground')} title={SOURCE_CONDITION_HINT}>
        Theo ô Lấy từ
      </span>
    )
  }
  return <span title={editable ? SOURCE_CONDITION_HINT : undefined}>{labelOf(STOCK_CONDITION, String(line.condition))}</span>
}

/**
 * Ô chỉ xem *Vào kho con*: nhãn tô màu theo loại ngăn; tên do trang đặt (ngăn Dùng được ghi *Kho Dego Cần Thơ*, ngăn Lỗi ghi
 * tên ngăn). Máy không xếp được (kho vật lý thiếu ngăn Lỗi...) thì câu lỗi đỏ ngay tại dòng; dòng chưa chọn mã để trống; màn
 * không hỏi được máy (thiếu quyền) thì gạch ngang.
 */
function renderTargetSub(
  line: StockDocLineDraft,
  route: ReceiptRouteLine | undefined,
  routing: boolean,
  textClass: string,
): ReactNode {
  if (!line.product_id) return ''
  if (!route) return <span className={cn(textClass, 'text-muted-foreground')}>{routing ? 'Đang xếp' : '—'}</span>
  if (route.error || route.warehouse_id === null) {
    return (
      <span role="alert" className={cn(textClass, 'text-destructive')}>
        {route.error || 'Máy không xếp được ngăn'}
      </span>
    )
  }
  return <SubKindBadge kind={route.sub_kind}>{route.warehouse_name}</SubKindBadge>
}

/**
 * Dòng lấy hàng ra (thiết kế lô 08 mục 3.3): phiếu xuất, chuyển, dòng giảm gõ tay của phiếu điều chỉnh. Dòng nhập, dòng tăng và
 * dòng đếm (lô lạ) chọn trong các lô đã có hoặc tạo lô mới.
 */
export function isOutboundLine(layout: StockDocLineLayout, line: StockDocLineDraft): boolean {
  if (layout.receipt) return false
  if (layout.signed) return !line.is_count_line && line.qty < 0
  return true
}

/**
 * Lô do máy chủ giữ, không cho đổi ở dòng: dòng theo ĐMH (lô ghi ở màn nhận hàng), dòng trả nhà cung cấp (lấy lô của dòng gốc),
 * dòng đếm đã có tồn sổ (lô là một phần khóa của dòng tồn đang đếm; chỉ dòng đếm lô lạ, tồn sổ 0, mới chọn lô).
 */
export function lotLockedByServer(line: StockDocLineDraft): boolean {
  if (isPoLinkedLine(line) || line.preserved.ref_line_id) return true
  return line.is_count_line && line.book_qty !== null && line.book_qty !== 0
}

/** Vẽ một ô của dòng (ô nhập khi sửa được, chữ khi chỉ xem). Khóa lạ trả `null`. */
export function renderStockDocLineField(key: string, line: StockDocLineDraft, ctx: StockDocLineFieldContext): ReactNode {
  const { layout, editable, brands, units, stock, rowLabel, update } = ctx
  //  Dòng theo ĐMH: mã hàng gắn với lần giao, giá do máy điền lúc xác nhận — không cho đổi mã, không cho gõ giá.
  const poLinked = isPoLinkedLine(line)
  //  Chữ phụ trong ô: bảng chật dùng cỡ nhỏ, hộp chi tiết lên một bậc cho dễ đọc.
  const noteText = ctx.inDialog ? 'text-sm' : 'text-xs'
  const subText = ctx.inDialog ? 'text-xs' : 'text-[11px]'
  switch (key) {
    case 'product':
      return editable && !poLinked ? (
        <StockProductPicker
          code={line.product_code}
          name={line.product_name}
          ariaLabel={`Mã hàng ${rowLabel}`}
          onPick={(product) =>
            update({
              product_id: product.id,
              product_code: product.code,
              product_name: product.name,
              unit_name: product.unit,
              //  Thương hiệu theo mã mới (mục 5 tệp 05), người lập đổi được; không giữ thương hiệu của mã cũ. Mã chưa có thương
              //  hiệu: phiếu nhập để trống cho máy chủ điền (luật L3); phiếu xuất / chuyển / điều chỉnh lấy DEGO vì mọi tồn của
              //  mã như vậy đã nằm ở dòng DEGO, để trống thì máy chủ báo thiếu tồn. Mục *Chưa có thương hiệu* vẫn chọn tay được.
              brand_id: product.brand_id ?? (layout.receipt ? null : findDefaultBrandId(brands)),
              //  Lô thuộc mã: đổi mã thì bỏ lô cũ, để máy chọn lại theo mã mới (thiết kế lô 08 mục 4.1).
              lot_id: null,
              lot_no: '',
              lot_source: LOT_SOURCE.NONE,
              exp_date: null,
              lot_mfg_date: '',
              lot_exp_date: '',
              lot_create_new: false,
            })
          }
        />
      ) : (
        <div className="min-w-0">
          <div className="truncate font-semibold">{line.product_code}</div>
          <div className="truncate text-xs text-muted-foreground">{line.product_name}</div>
        </div>
      )
    case 'unit':
      return line.unit_name
    case 'brand':
      return editable
        ? renderBrandSelect(
            brands,
            line.brand_id,
            (id) => update({ brand_id: id }),
            `Thương hiệu ${rowLabel}`,
            getEmptyBrandLabel(layout.receipt, editable),
            false,
            noteText,
          )
        : formatLineBrand(brands, line.brand_id)
    case 'condition':
      //  Plan 261219 (ô Lấy từ ở đầu phiếu): phiếu xuất / chuyển / điều chỉnh lấy hàng từ MỘT ngăn do đầu phiếu quyết, máy chủ ghi
      //  tình trạng dòng theo ngăn đó lúc lưu (`apply_sub_conditions`); dòng không chọn tình trạng nữa. Phiếu nhập giữ ô chọn.
      if (!layout.receipt) return renderSourceCondition(line, editable, noteText)
      return editable
        ? renderConditionSelect(
            line.condition,
            (v) => update({ condition: v }),
            `Tình trạng hàng ${rowLabel}`,
            false,
            layout.routeBySite ? receiptConditionOptions(line.condition) : STOCK_CONDITION,
            noteText,
          )
        : labelOf(STOCK_CONDITION, String(line.condition))
    case 'target_sub':
      return renderTargetSub(line, ctx.route, ctx.routing ?? true, noteText)
    case 'item_role':
      //  Máy chủ cũ chưa trả Loại mã, hoặc dòng chưa xếp: để trống.
      return line.product_id && typeof ctx.route?.item_role === 'number' ? (
        <ItemRoleBadge role={ctx.route.item_role} label={ctx.route.item_role_label} />
      ) : (
        ''
      )
    case 'to_brand': {
      //  Trống nghĩa là bằng bên giao — hiện đúng giá trị sẽ ghi; khác bên giao thì tô sáng ô đó.
      const effective = line.to_brand_id ?? line.brand_id
      const changed = effective !== line.brand_id
      return editable ? (
        renderBrandSelect(
          brands,
          effective,
          (id) => update({ to_brand_id: id }),
          `Thương hiệu nhận ${rowLabel}`,
          KEEP_SOURCE_BRAND_LABEL,
          changed,
          noteText,
        )
      ) : (
        <span className={cn(changed && 'font-semibold text-amber-700 dark:text-amber-400')}>{formatLineBrand(brands, effective)}</span>
      )
    }
    case 'to_condition': {
      //  Plan 261219: tình trạng bên nhận theo ngăn đến của phiếu, máy chủ ghi đè lúc lưu (`apply_sub_conditions`); để chọn ở
      //  dòng là đánh lừa người dùng. Dòng đã lưu ghi tình trạng máy chủ đặt (khác bên giao thì tô sáng), dòng mới ghi
      //  *Theo ngăn đến*.
      if (editable && !line.id) {
        return (
          <span className={cn(noteText, 'text-muted-foreground')} title={TARGET_CONDITION_HINT}>
            Theo ngăn đến
          </span>
        )
      }
      const effective = line.to_condition ?? line.condition
      const changed = effective !== line.condition
      return (
        <span
          className={cn(changed && 'font-semibold text-amber-700 dark:text-amber-400')}
          title={editable ? TARGET_CONDITION_HINT : undefined}
        >
          {labelOf(STOCK_CONDITION, String(effective))}
        </span>
      )
    }
    case 'lot': {
      const choice = { lot_id: line.lot_id, lot_no: line.lot_no, lot_source: line.lot_source, exp_date: line.exp_date }
      if (!editable || !line.product_id || lotLockedByServer(line)) {
        if (!line.lot_id && !line.lot_no) return ''
        return (
          <div className="min-w-0">
            <LotValue value={choice} />
            <LotNote value={choice} className={subText} />
          </div>
        )
      }
      if (!isOutboundLine(layout, line)) {
        return (
          <div className="min-w-0 space-y-0.5">
            <StockLotInput
              //  Đổi mã hàng thì bỏ kết quả so lô của mã cũ.
              key={line.product_id}
              line={line}
              productId={line.product_id}
              warehouseId={ctx.lotWarehouseId ?? null}
              supplierId={ctx.lotSupplierId ?? null}
              update={update}
              ariaLabel={`Lô ${rowLabel}`}
              className={noteText}
            />
            <LotNote value={choice} className={subText} />
          </div>
        )
      }
      return (
        <div className="min-w-0 space-y-0.5">
          <StockLotPicker
            productId={line.product_id}
            warehouseId={ctx.lotWarehouseId ?? null}
            outbound
            canSeeStock={Boolean(ctx.canSeeStock)}
            supplierId={ctx.lotSupplierId ?? null}
            takenElsewhere={lotQtyTakenElsewhere(ctx.docLines, line, layout)}
            value={choice}
            onPick={(picked) => update(picked)}
            ariaLabel={`Lô ${rowLabel}`}
            className={noteText}
          />
          <LotNote value={choice} className={subText} />
        </div>
      )
    }
    case 'serials': {
      const serials = line.serial_nos
      if (!editable || line.is_count_line) {
        return serials.length ? <StockDocSerialValue serials={serials} inDialog={ctx.inDialog} /> : ''
      }
      if (!line.product_id) return ''
      //  N4 hợp đồng seri: dòng nhập máy xếp vào kho con chưa dùng sổ kho thì máy chủ bỏ seri; không cho gõ để khỏi mất chữ.
      if (ctx.route && ctx.route.warehouse_id !== null && !ctx.route.uses_stock_ledger) {
        return <span className={cn(noteText, 'text-muted-foreground')}>{SERIAL_OFF_LEDGER_NOTE}</span>
      }
      const outbound = isOutboundLine(layout, line)
      return (
        <StockDocSerialCell
          serials={serials}
          productId={line.product_id}
          productCode={line.product_code}
          rowLabel={rowLabel}
          outbound={outbound}
          noLot={!line.lot_id}
          stock={
            outbound && ctx.canSeeStock && ctx.lotWarehouseId
              ? {
                  company_id: ctx.stockCompanyId ?? undefined,
                  product_id: line.product_id,
                  warehouse_id: ctx.lotWarehouseId,
                  //  0 = hàng chưa có thương hiệu / không lô. Chỉ lọc theo lô người đã chọn: lô máy chọn thì đổi theo seri (T3),
                  //  nên bày seri của mọi lô.
                  brand_id: line.brand_id ?? 0,
                  lot_id: line.lot_source === LOT_SOURCE.USER ? (line.lot_id ?? 0) : undefined,
                  owner_type: line.owner_type,
                  owner_id: line.owner_id,
                }
              : null
          }
          inDialog={ctx.inDialog}
          //  Rà N23: Số thực còn trống (0) thì điền bằng số seri vừa chọn; đã gõ số rồi thì giữ, lệch để luật xác nhận báo.
          onSave={(next) =>
            update({
              serial_nos: next,
              serials_changed: true,
              ...(!line.qty && next.length && !usesEntryUnit(line) && !layout.signed ? { qty: next.length } : {}),
            })
          }
        />
      )
    }
    case 'book_qty':
      if (!line.is_count_line || layout.hideBook) return ''
      return hidesBookQty(line) ? (
        <span className="tabular-nums text-muted-foreground" title={HIDDEN_STOCK_HINT}>
          —
        </span>
      ) : (
        <span className="tabular-nums">{formatQuantity(line.book_qty)}</span>
      )
    case 'counted_qty':
      if (!line.is_count_line) return ''
      return editable ? (
        <CountedQtyInput
          value={line.counted_qty}
          onChange={(counted) => update({ counted_qty: counted })}
          ariaLabel={`Số đếm ${rowLabel}`}
          className="h-8 text-right"
        />
      ) : (
        <span className="tabular-nums">{formatQuantity(line.counted_qty)}</span>
      )
    case 'qty_requested':
      //  N8 (demo 21/12): ô không bắt buộc. Để trống là số yêu cầu bằng số thực (máy chủ điền khi xác nhận, bản in cũng lấy
      //  số thực), nên ô trống hiện chữ mờ thay vì số 0 khiến người dùng tưởng phải gõ.
      return editable ? (
        <CountedQtyInput
          value={line.qty_requested}
          onChange={(v) => update({ qty_requested: v || null })}
          ariaLabel={`Số yêu cầu ${rowLabel}`}
          placeholder="Bằng số thực"
          className="h-8 text-right"
        />
      ) : line.qty_requested !== null ? (
        <span className="tabular-nums">{formatQuantity(line.qty_requested)}</span>
      ) : (
        //  Soát dev 21/12 lỗi 2-1: trả chuỗi rỗng (không bọc thẻ) để hộp chi tiết dòng ghi gạch ngang thay vì ô rỗng.
        ''
      )
    case 'entry_unit': {
      if (!ctx.entryOpen) {
        return editable ? (
          <Button type="button" variant="link" size="sm" className={cn('h-auto px-0 text-left whitespace-normal', noteText)} onClick={ctx.onOpenEntry}>
            <Repeat className="size-3.5" />
            Nhập theo đơn vị khác
          </Button>
        ) : null
      }
      if (!editable) return line.entry_unit_name
      //  Quay về gõ thẳng theo đơn vị kho: giữ lại số đã quy đổi làm số thực để người dùng không mất số vừa gõ.
      const closeEntry = () => {
        ctx.onCloseEntry()
        update({
          qty: effectiveQty(line),
          entry_unit_id: null,
          entry_unit_name: '',
          entry_qty: null,
          entry_factor: 1,
          qty_overridden: false,
          entry_unit_cost: null,
        })
      }
      const unitSelect = (
        <Select
          value={line.entry_unit_id ? String(line.entry_unit_id) : undefined}
          onValueChange={(v) => {
            const unit = units.find((u) => u.id === Number(v))
            //  Đổi đơn vị: quy cách về chưa chọn để ô Quy cách chọn lại quy cách lần trước của đơn vị mới; số vào kho tính lại.
            update({ entry_unit_id: Number(v), entry_unit_name: unit?.name ?? '', entry_factor: 0, qty_overridden: false })
          }}
        >
          <SelectTrigger aria-label={`Đơn vị giao dịch ${rowLabel}`} className={cn('h-8 w-full', noteText)}>
            <SelectValue placeholder="Chọn đơn vị" />
          </SelectTrigger>
          <SelectContent>
            {units.map((u) => (
              <SelectItem key={u.id} value={String(u.id)}>
                {u.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )
      //  Hộp chi tiết: nút quay lại ghi rõ bằng chữ (soát dev 19/12/2026: bấm *Nhập theo đơn vị khác* rồi không biết đường về).
      if (ctx.inDialog) {
        return (
          <div className="space-y-1.5">
            {unitSelect}
            <Button type="button" variant="link" size="sm" className="h-auto px-0 text-sm" onClick={closeEntry}>
              <Undo2 className="size-3.5" />
              {line.unit_name ? `Quay lại nhập theo đơn vị kho (${line.unit_name})` : 'Quay lại nhập theo đơn vị kho'}
            </Button>
          </div>
        )
      }
      return (
        <div className="flex items-center gap-1">
          {unitSelect}
          <Button
            type="button"
            variant="ghost"
            size="icon"
            className="size-7 shrink-0"
            aria-label={`Bỏ nhập theo đơn vị khác ${rowLabel}`}
            title="Quay lại nhập theo đơn vị kho"
            onClick={closeEntry}
          >
            <X className="size-3.5" />
          </Button>
        </div>
      )
    }
    case 'entry_qty':
      if (!ctx.entryOpen) return ''
      return editable ? (
        <NumberInput
          value={line.entry_qty ?? 0}
          //  Đổi số kiện: máy tính lại số vào kho, số sửa tay không giữ; không quy cách thì tổng người gõ vẫn giữ.
          onChange={(v) => update({ entry_qty: v, ...(line.entry_factor === null ? {} : { qty_overridden: false }) })}
          aria-label={`Số theo đơn vị giao dịch ${rowLabel}`}
          className="h-8 text-right"
        />
      ) : (
        <span className="tabular-nums">{line.entry_qty !== null ? formatQuantity(line.entry_qty) : ''}</span>
      )
    case 'entry_factor':
      if (!ctx.entryOpen) return ''
      return editable ? (
        <LinePackFactorCell
          productId={line.product_id}
          unitId={line.entry_unit_id}
          unitName={line.entry_unit_name}
          stockUnit={line.unit_name}
          factor={line.entry_factor}
          //  Chọn *Không có quy cách*: số đang hiện thành tổng gõ tay; chọn quy cách: máy tính lại.
          onChange={(factor) =>
            update(
              factor === null
                ? { entry_factor: null, qty: effectiveQty(line), qty_overridden: true }
                : { entry_factor: factor, qty_overridden: false },
            )
          }
          ariaLabel={`Quy cách ${rowLabel}`}
          className={cn('h-8 text-left', noteText)}
        />
      ) : line.entry_factor === null ? (
        <span className={noteText}>Không có quy cách</span>
      ) : line.entry_unit_id ? (
        <span className="tabular-nums">
          1 {line.entry_unit_name} = {formatQuantity(line.entry_factor)} {line.unit_name}
        </span>
      ) : (
        <span className="tabular-nums">{formatQuantity(line.entry_factor)}</span>
      )
    //  D19 (14/12/2026): trên phiếu kho không ai sửa giá, kể cả người có `stock_value.read`. Giá theo ĐMH hoặc máy điền;
    //  ba ô giá (giá một đơn vị giao dịch, VAT, đơn giá) chỉ để xem.
    case 'entry_unit_cost':
      if (!ctx.entryOpen) return ''
      return <span className="tabular-nums">{line.entry_unit_cost !== null ? formatUnitPrice(line.entry_unit_cost) : ''}</span>
    case 'vat_rate':
      return <span className="tabular-nums">{line.vat_rate !== null ? `${line.vat_rate}%` : ''}</span>
    case 'sale_price':
      return editable ? (
        <NumberInput
          value={line.sale_price ?? 0}
          onChange={(v) => update({ sale_price: v || null })}
          maxDecimals={PRICE_MAX_DECIMALS}
          aria-label={`Đơn giá bán ${rowLabel}`}
          className="h-8 text-right"
        />
      ) : (
        <span className="tabular-nums">{line.sale_price !== null ? formatUnitPrice(line.sale_price) : ''}</span>
      )
    case 'sale_amount': {
      const value = line.sale_amount ?? (line.sale_price ? effectiveQty(line) * line.sale_price : null)
      return value !== null ? <span className="tabular-nums">{formatMoney(value)}</span> : ''
    }
    //  Quy đổi đơn vị đợt 2: hai ô này máy điền từ đơn vị giao dịch Thùng (hợp đồng mục 2.4, 4), không còn ô gõ.
    case 'pack_qty':
      return <span className="tabular-nums">{line.pack_qty !== null ? formatQuantity(line.pack_qty) : ''}</span>
    case 'pack_size':
      return <span className="tabular-nums">{line.pack_size ?? ''}</span>
    case 'qty': {
      //  Dòng đếm: số chênh do máy tính (số đếm trừ tồn sổ), không gõ tay; đếm mù thì giấu vì lộ tồn sổ.
      if (line.is_count_line) {
        //  Tồn sổ bị giấu: số chênh sẽ lộ tồn sổ, để trống (máy chủ tính lại khi xác nhận).
        if (layout.hideBook || hidesBookQty(line)) return ''
        const diff = countDiff(line)
        if (diff === null) {
          //  Có số đếm mà chưa có tồn sổ: dòng đếm mới thêm tay, máy chủ tính tồn sổ khi lưu.
          return (
            <span className={cn(noteText, 'text-muted-foreground')}>{line.counted_qty === null ? 'Chưa đếm' : 'Lưu để tính'}</span>
          )
        }
        return (
          <span
            className={cn('tabular-nums', diff < 0 && 'text-destructive', diff > 0 && 'text-emerald-700 dark:text-emerald-400')}
            title="Số đếm trừ tồn sổ; máy tính lại theo sổ lúc xác nhận"
          >
            {diff > 0 ? '+' : ''}
            {formatQuantity(diff)}
          </span>
        )
      }
      //  Đang nhập theo đơn vị khác: máy tính số theo đơn vị giao dịch × quy cách; sửa tay được khi đếm thực tế lệch (quy đổi đơn
      //  vị đợt 2), sửa thì hiện câu lệch và nút Tính lại. Phiếu điều chỉnh (số âm) giữ như cũ: chỉ hiện kết quả.
      if (usesEntryUnit(line) && editable && !layout.signed) {
        const computed = packComputedQty(line)
        const note = overrideNote(
          { factor: line.entry_factor, computed, stockQty: line.qty, overridden: typesStockQty(line) && computed !== null },
          line.entry_qty ?? 0,
          line.entry_unit_name,
          line.unit_name,
        )
        return (
          <div className="min-w-0 space-y-0.5">
            <div className="flex items-center gap-1">
              <NumberInput
                value={effectiveQty(line)}
                onChange={(qty) =>
                  update({ qty, qty_overridden: computed === null ? line.qty_overridden : Math.abs(qty - computed) > 1e-6 })
                }
                aria-label={`Số thực ${rowLabel}`}
                className="h-8 text-right"
              />
              {note && (
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  className="size-7 shrink-0"
                  aria-label={`Tính lại ${rowLabel}`}
                  title="Tính lại bằng số theo đơn vị giao dịch × quy cách"
                  onClick={() => update({ qty_overridden: false })}
                >
                  <RotateCcw className="size-3.5" />
                </Button>
              )}
            </div>
            {note && <div className={cn(subText, 'text-warning')}>{note}</div>}
            {line.entry_factor === null && (
              <div className={cn(subText, 'text-muted-foreground')}>Không có quy cách: gõ tổng số vào kho</div>
            )}
          </div>
        )
      }
      if (usesEntryUnit(line) || !editable) {
        return (
          <div className="min-w-0">
            <span className="tabular-nums" title={usesEntryUnit(line) ? 'Quy đổi từ số theo đơn vị giao dịch' : undefined}>
              {formatQuantity(usesEntryUnit(line) ? effectiveQty(line) : line.qty)}
            </span>
            {/*  Plan mục 10: câu thiếu, thừa máy chủ ghép, hiện thẳng. */}
            {line.pack_diff_text && (
              <div className={cn(subText, 'text-amber-700 dark:text-amber-400')}>{line.pack_diff_text}</div>
            )}
          </div>
        )
      }
      return layout.signed ? (
        <SignedNumberInput value={line.qty} onChange={(qty) => update({ qty })} ariaLabel={`Số chênh ${rowLabel}`} className="h-8 text-right" />
      ) : (
        <NumberInput value={line.qty} onChange={(qty) => update({ qty })} aria-label={`Số thực ${rowLabel}`} className="h-8 text-right" />
      )
    }
    case 'unit_cost': {
      //  Nhập theo đơn vị khác có giá một đơn vị giao dịch: đơn giá theo đơn vị tồn = giá đó chia hệ số (máy chủ tính).
      const derived = usesEntryUnit(line) && line.entry_unit_cost !== null ? line.entry_unit_cost / (line.entry_factor || 1) : null
      const receiptCost = derived ?? line.unit_cost
      //  Phiếu nhập đã xác nhận mà máy đã cập nhật giá theo ĐMH: hiện giá hiện tại, giá lúc nhập ghi nhỏ bên dưới.
      const updated = priceChanged(receiptCost, line.current_unit_cost)
      const cost = updated ? (line.current_unit_cost ?? null) : receiptCost
      const withVat = cost && line.vat_rate ? cost * (1 + line.vat_rate / 100) : null
      if (poLinked && editable) {
        return <span className={cn(noteText, 'text-muted-foreground')}>Giá ĐMH, máy điền lúc xác nhận</span>
      }
      return (
        <div className="min-w-0">
          <span className="tabular-nums">{cost !== null ? formatUnitPrice(cost) : ''}</span>
          {updated && receiptCost !== null && (
            <div className={cn(subText, 'text-muted-foreground tabular-nums')}>lúc nhập {formatUnitPrice(receiptCost)}</div>
          )}
          {withVat !== null && (
            <div className={cn(subText, 'text-muted-foreground tabular-nums')}>giá gồm VAT {formatUnitPrice(withVat)}</div>
          )}
        </div>
      )
    }
    case 'expense_amount':
      return line.expense_amount ? <span className="tabular-nums">{formatMoney(line.expense_amount)}</span> : null
    case 'amount': {
      if (line.amount !== null && priceChanged(line.amount, line.current_amount)) {
        return (
          <div className="min-w-0">
            <span className="tabular-nums">{formatMoney(line.current_amount)}</span>
            <div className={cn(subText, 'text-muted-foreground tabular-nums')}>lúc nhập {formatMoney(line.amount)}</div>
          </div>
        )
      }
      if (line.amount !== null) return <span className="tabular-nums">{formatMoney(line.amount)}</span>
      //  Phiếu nhập chưa xác nhận: thành tiền tạm tính từ số và giá người lập gõ.
      if (layout.withCost && usesEntryUnit(line) && line.entry_unit_cost) {
        return (
          <span className="text-muted-foreground tabular-nums" title="Tạm tính, chốt lúc xác nhận">
            {formatMoney((line.entry_qty ?? 0) * line.entry_unit_cost)}
          </span>
        )
      }
      if (layout.withCost && line.unit_cost) {
        return (
          <span className="text-muted-foreground tabular-nums" title="Tạm tính, chốt lúc xác nhận">
            {formatMoney(effectiveQty(line) * line.unit_cost)}
          </span>
        )
      }
      return ''
    }
    case 'qty_before':
      return stock ? (
        <span className="tabular-nums" title={stock.before === null ? HIDDEN_STOCK_HINT : undefined}>
          {formatStockQty(stock.before)}
        </span>
      ) : (
        ''
      )
    case 'qty_after':
      if (!stock) return ''
      return stock.shortage > 0 ? (
        <span className="font-semibold text-destructive tabular-nums" title={`Thiếu ${formatQuantity(stock.shortage)}`}>
          {formatStockQty(stock.after)} (thiếu {formatQuantity(stock.shortage)})
        </span>
      ) : (
        <span className="tabular-nums" title={stock.after === null ? HIDDEN_STOCK_HINT : undefined}>
          {formatStockQty(stock.after)}
        </span>
      )
    case 'note':
      return editable ? (
        <Input
          value={line.note}
          maxLength={255}
          aria-label={`Ghi chú ${rowLabel}`}
          className="h-8"
          onChange={(event) => update({ note: event.target.value })}
        />
      ) : (
        line.note
      )
    default:
      return null
  }
}
