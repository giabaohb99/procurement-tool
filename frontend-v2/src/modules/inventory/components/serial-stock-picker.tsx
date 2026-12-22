import { Loader2 } from 'lucide-react'
import { useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SERIAL_STATUS } from '../config/serial-status'
import { useStockSerials } from '../hooks/use-stock-serials'
import type { StockSerialListParams } from '../types/stock-serial'
import { serialPlace } from '../utils/serial-display'
import { SERIAL_NO_MAX, serialKey } from '../utils/serial-input'

/** Trần một trang của `GET /api/stock/serials` (hợp đồng seri mục 4). */
const PICK_PAGE_SIZE = 200

/** Khóa dòng tồn mà dòng phiếu lấy hàng ra. Không gửi tình trạng: máy chủ đặt theo ngăn của phiếu, dòng nháp chưa chắc đúng. */
export type SerialStockKey = Pick<
  StockSerialListParams,
  'company_id' | 'product_id' | 'warehouse_id' | 'brand_id' | 'lot_id' | 'owner_type' | 'owner_id'
>

interface SerialStockPickerProps {
  stock: SerialStockKey
  /** Danh sách seri đang có trong hộp: số nào có rồi thì ô đánh dấu sẵn. */
  selected: readonly string[]
  onAdd: (serials: string[]) => void
  onRemove: (serial: string) => void
}

/**
 * Chọn seri đang *Trong kho* cho dòng lấy hàng ra (bao-CR-810, thiết kế 08 mục 3.6; hợp đồng seri mục 4). Đánh dấu là thêm vào
 * danh sách của hộp, bỏ dấu là bỏ ra. Không tra được sổ seri thì vẫn dán, quét, gõ dải được.
 */
export function SerialStockPicker({ stock, selected, onAdd, onRemove }: SerialStockPickerProps) {
  const [keyword, setKeyword] = useState('')
  const q = useDebouncedValue(keyword.trim(), 300)
  const { data, isLoading, isError } = useStockSerials({
    ...stock,
    q: q || undefined,
    status: SERIAL_STATUS.IN_STOCK,
    page: 1,
    page_size: PICK_PAGE_SIZE,
  })
  const rows = data?.items ?? []
  const total = data?.total ?? 0
  const picked = new Set(selected.map(serialKey))
  const left = rows.filter((row) => !picked.has(serialKey(row.serial_no)))

  //  Mọi phần cao cố định (dòng tiêu đề, khung danh sách, dòng cuối): bấm chọn, gõ tìm ra ít dòng cũng không làm hộp nhảy.
  return (
    <div className="min-w-0 space-y-1.5">
      <div className="flex h-8 items-center justify-between gap-2">
        <Label htmlFor="serial-stock-search">Chọn seri đang trong kho</Label>
        {left.length > 0 && (
          <Button
            type="button"
            variant="ghost"
            size="sm"
            aria-label={`Chọn cả ${left.length} seri đang hiện`}
            onClick={() => onAdd(left.map((row) => row.serial_no))}
          >
            Chọn cả {left.length}
          </Button>
        )}
      </div>
      <Input
        id="serial-stock-search"
        className="h-9"
        placeholder="Gõ đầu số seri để tìm"
        autoComplete="off"
        maxLength={SERIAL_NO_MAX}
        value={keyword}
        onChange={(event) => setKeyword(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter') event.preventDefault()
        }}
      />
      <div className="h-44 overflow-y-auto rounded-md border">
        {isLoading && <Loader2 className="mx-auto mt-3 size-4 animate-spin text-muted-foreground" />}
        {isError && (
          <p className="p-2 text-xs text-muted-foreground" role="status">
            Chưa tra được sổ seri. Vẫn dán, quét hoặc gõ dải số được.
          </p>
        )}
        {!isLoading && !isError && rows.length === 0 && (
          <p className="p-2 text-xs text-muted-foreground">
            {q ? 'Không có seri nào khớp.' : `Kho này chưa có seri nào khớp mã, thương hiệu${stock.lot_id === undefined ? '' : ', lô'} của dòng.`}
          </p>
        )}
        {!isError && rows.length > 0 && (
          <ul className="text-sm" aria-label="Seri đang trong kho">
            {rows.map((row) => {
              const checked = picked.has(serialKey(row.serial_no))
              const where = [row.lot_no ? `Lô ${row.lot_no}` : '', serialPlace(row)].filter(Boolean).join(' · ')
              return (
                <li key={row.id} className="border-b">
                  <label className="flex cursor-pointer items-center gap-2 px-2 py-1 hover:bg-accent">
                    <Checkbox
                      checked={checked}
                      aria-label={`Chọn seri ${row.serial_no}`}
                      onCheckedChange={() => (checked ? onRemove(row.serial_no) : onAdd([row.serial_no]))}
                    />
                    <span className="min-w-0 flex-1 truncate font-mono" title={row.serial_no}>
                      {row.serial_no}
                    </span>
                    <span className="max-w-[55%] min-w-0 truncate text-xs text-muted-foreground" title={where}>
                      {where}
                    </span>
                  </label>
                </li>
              )
            })}
          </ul>
        )}
      </div>
      <p className="h-4 truncate text-xs text-muted-foreground">
        {!isError && rows.length > 0 && total > rows.length && `Đang hiện ${rows.length} trong ${total} seri, gõ đầu số để tìm thêm.`}
      </p>
    </div>
  )
}
