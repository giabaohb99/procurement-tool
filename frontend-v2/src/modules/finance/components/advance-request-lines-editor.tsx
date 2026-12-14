import { Plus, Trash2 } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Table, TableBody, TableCell, TableFooter, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatMoney } from '@/shared/utils/format-money'
import type { AdvanceLineInput, AdvanceOrderLines } from '../types/advance-request'
import { emptyAdvanceLine } from '../utils/advance-line'

/** Giá trị ô chọn cho "cả đơn" — dòng chi phí không gắn dòng hàng nào. */
const WHOLE_ORDER = '0'

interface AdvanceRequestLinesEditorProps {
  lines: AdvanceLineInput[]
  orderItems: AdvanceOrderLines['items']
  editable: boolean
  onChange: (lines: AdvanceLineInput[]) => void
}

/**
 * Bảng các khoản chi phí tạm ứng. Mỗi khoản chọn MỘT dòng hàng của đơn hoặc *Cả đơn*; nháp thì sửa tại chỗ, còn lại chỉ xem.
 */
export function AdvanceRequestLinesEditor({ lines, orderItems, editable, onChange }: AdvanceRequestLinesEditorProps) {
  const options: SearchSelectOption[] = [
    { value: WHOLE_ORDER, label: 'Cả đơn hàng' },
    ...orderItems.map((item) => ({
      value: String(item.id),
      label: item.product_name || item.product_code,
      hint: item.product_code,
    })),
  ]
  const labelOf = (poItemId: number) =>
    options.find((option) => option.value === String(poItemId))?.label ?? 'Cả đơn hàng'
  const total = lines.reduce((sum, line) => sum + (Number(line.amount) || 0), 0)

  function patch(index: number, change: Partial<AdvanceLineInput>) {
    onChange(lines.map((line, i) => (i === index ? { ...line, ...change } : line)))
  }

  return (
    <div className="space-y-3">
      <div className="overflow-x-auto rounded-lg border">
        <Table>
          <TableHeader className="bg-muted">
            <TableRow>
              <TableHead className="w-12 text-center">STT</TableHead>
              <TableHead className="min-w-44">Dòng hàng của đơn</TableHead>
              <TableHead className="min-w-40">Diễn giải khoản chi</TableHead>
              <TableHead className="w-36 text-right">Số tiền tạm ứng</TableHead>
              <TableHead className="min-w-28">Ghi chú</TableHead>
              {editable && <TableHead className="w-12" />}
            </TableRow>
          </TableHeader>
          <TableBody>
            {lines.length === 0 && (
              <TableRow>
                <TableCell colSpan={editable ? 6 : 5} className="h-16 text-center text-muted-foreground">
                  Chưa có khoản chi phí nào.
                </TableCell>
              </TableRow>
            )}
            {lines.map((line, index) => (
              //  Dòng nháp chưa có id: thứ tự trong bảng chính là danh tính của dòng.
              <TableRow key={index}>
                <TableCell className="text-center tabular-nums">{index + 1}</TableCell>
                <TableCell className="whitespace-normal">
                  {editable ? (
                    <SearchSelect
                      value={String(line.po_item_id)}
                      onChange={(value) => patch(index, { po_item_id: Number(value) || 0 })}
                      options={options}
                      placeholder="Chọn dòng hàng"
                      searchPlaceholder="Tìm theo tên hoặc mã hàng"
                      ariaLabel={`Dòng hàng của khoản chi ${index + 1}`}
                    />
                  ) : (
                    labelOf(line.po_item_id)
                  )}
                </TableCell>
                <TableCell className="whitespace-normal">
                  {editable ? (
                    <Input
                      value={line.description}
                      maxLength={355}
                      placeholder="Ví dụ: đặt cọc 30%, phí vận chuyển"
                      onChange={(event) => patch(index, { description: event.target.value })}
                    />
                  ) : (
                    line.description
                  )}
                </TableCell>
                <TableCell className="text-right tabular-nums">
                  {editable ? (
                    <NumberInput
                      value={line.amount}
                      decimals={false}
                      className="text-right"
                      onChange={(amount) => patch(index, { amount })}
                    />
                  ) : (
                    formatMoney(line.amount)
                  )}
                </TableCell>
                <TableCell className="whitespace-normal">
                  {editable ? (
                    <Input
                      value={line.note}
                      maxLength={355}
                      onChange={(event) => patch(index, { note: event.target.value })}
                    />
                  ) : (
                    line.note
                  )}
                </TableCell>
                {editable && (
                  <TableCell>
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      aria-label={`Xóa khoản chi ${index + 1}`}
                      onClick={() => onChange(lines.filter((_, i) => i !== index))}
                    >
                      <Trash2 className="text-destructive" />
                    </Button>
                  </TableCell>
                )}
              </TableRow>
            ))}
          </TableBody>
          <TableFooter>
            <TableRow>
              <TableCell colSpan={3} className="text-right font-semibold">
                Tổng tạm ứng
              </TableCell>
              <TableCell className="text-right font-semibold tabular-nums">{formatMoney(total)}</TableCell>
              <TableCell colSpan={editable ? 2 : 1} />
            </TableRow>
          </TableFooter>
        </Table>
      </div>
      {editable && (
        <Button type="button" variant="outline" size="sm" onClick={() => onChange([...lines, emptyAdvanceLine()])}>
          <Plus />
          Thêm khoản chi
        </Button>
      )}
    </div>
  )
}
