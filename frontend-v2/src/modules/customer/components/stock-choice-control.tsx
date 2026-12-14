import { describeLot } from '@/modules/inventory/utils/finished-stock-rules'
import { STOCK_CHOICE_CODE as SC } from '@/shared/constants/statuses'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { RadioGroup, RadioGroupItem } from '@/shared/ui/radio-group'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { SalesOrderLine, StockCheckRow } from '../types/sales-order'
import { toProduceOf } from '../utils/stock-choice'

const show = (value: number) => formatQuantity(value) || '0'

interface StockChoiceControlProps {
  line: Pick<SalesOrderLine, 'product_code' | 'qty' | 'unit' | 'stock_choice' | 'stock_use_qty'>
  check: StockCheckRow | undefined
  onChange: (value: Pick<SalesOrderLine, 'stock_choice' | 'stock_use_qty'>) => void
}

/** Những con số phụ giải thích vì sao tồn trên sổ khác tồn dùng được. */
function describeExtras(check: StockCheckRow): string {
  return [
    check.held > 0 ? `đang giữ cho đơn khác ${show(check.held)}` : '',
    check.expired > 0 ? `hết hạn ${show(check.expired)}` : '',
    check.in_production > 0 ? `đang sản xuất ${show(check.in_production)}` : '',
    check.other_companies > 0 ? `công ty khác có ${show(check.other_companies)} (muốn dùng phải chuyển công ty)` : '',
  ]
    .filter(Boolean)
    .join(' · ')
}

/**
 * Chọn dùng tồn kho cho MỘT dòng hàng: số còn dùng được theo lô, hai lựa chọn *Dùng tồn kho* / *Không dùng, sản xuất toàn bộ*,
 * và số phải sản xuất sau khi trừ. Dùng chung ở hộp Chọn dùng tồn kho và popup Chi tiết dòng.
 */
export function StockChoiceControl({ line, check, onChange }: StockChoiceControlProps) {
  const name = line.product_code || 'dòng hàng'
  if (!check) return <p className="text-sm text-muted-foreground">Đang đối chiếu tồn kho…</p>
  const max = Math.min(check.available, Number(line.qty) || 0)
  const extras = describeExtras(check)
  const rest = toProduceOf(line)
  return (
    <div className="space-y-2">
      <p className="text-sm">
        Đặt <b className="tabular-nums">{show(Number(line.qty))}</b> · còn dùng được{' '}
        <b className="tabular-nums">{show(check.available)}</b> {line.unit}
        {check.shortage > 0 && <span className="font-medium text-destructive"> · thiếu {show(check.shortage)}</span>}
      </p>
      {extras && <p className="text-xs text-muted-foreground">{extras}</p>}
      {check.available <= 0 ? (
        <p className="text-sm">Không có hàng tồn dùng được, cần lập đơn sản xuất toàn bộ.</p>
      ) : (
        <>
          <RadioGroup
            aria-label={`Dùng tồn kho ${name}`}
            className="gap-x-5"
            value={line.stock_choice ? String(line.stock_choice) : ''}
            onValueChange={(v) =>
              onChange(
                Number(v) === SC.USE_STOCK
                  ? { stock_choice: SC.USE_STOCK, stock_use_qty: max }
                  : { stock_choice: SC.PRODUCE_ALL, stock_use_qty: 0 },
              )
            }
          >
            <Label className="flex items-center gap-2 font-normal">
              <RadioGroupItem value={String(SC.USE_STOCK)} />
              Dùng tồn kho
            </Label>
            <Label className="flex items-center gap-2 font-normal">
              <RadioGroupItem value={String(SC.PRODUCE_ALL)} />
              Không dùng, sản xuất toàn bộ
            </Label>
          </RadioGroup>
          {line.stock_choice === SC.USE_STOCK && (
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
              <span>Lấy từ tồn</span>
              <NumberInput
                aria-label={`SL dùng tồn ${name}`}
                className="w-32 text-right"
                max={max}
                value={line.stock_use_qty}
                onChange={(v) => onChange({ stock_choice: SC.USE_STOCK, stock_use_qty: v })}
              />
              <span>{rest > 0 ? `còn ${show(rest)} lập đơn sản xuất` : 'đủ cho dòng này, không cần sản xuất'}</span>
            </div>
          )}
          {check.lots.length > 0 && (
            <p className="text-xs text-muted-foreground">
              Lấy trước lô gần hết hạn nhất: {describeLot(check.lots[0])} · kho {check.lots[0].warehouse_code}
              {check.lots[0].expiry_date ? ` · HSD ${formatDate(check.lots[0].expiry_date)}` : ''}
            </p>
          )}
        </>
      )}
    </div>
  )
}
