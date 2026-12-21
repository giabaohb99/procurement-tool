import { ChevronsUpDown, Loader2 } from 'lucide-react'
import { useState } from 'react'

import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import type { StockProductOption } from '../api/stock-catalog-api'
import { useStockProductSearch } from '../hooks/use-stock-catalog'

interface StockProductPickerProps {
  code: string
  name: string
  onPick: (product: StockProductOption) => void
  ariaLabel?: string
}

/**
 * Ô chọn mã hàng trên dòng phiếu kho. Tìm tại máy chủ (hàng nghìn mã), chỉ gọi khi ô đang mở.
 *
 * Mã chưa khai đơn vị hiện mờ, không chọn được, ghi rõ *chưa có đơn vị* (mục 5 tệp 05: chỉ chọn được mã có đơn vị) — bày ra
 * để người lập biết vì sao, không giấu đi rồi để họ tưởng mã không tồn tại.
 *
 * Máy chủ lỗi (vd 502 lúc dev khởi động lại, demo 21/12): bộ thử lại chung của React Query đã gọi lại hai lần; vẫn hỏng thì ô báo
 * lỗi kèm nút *Thử lại*. Gõ vào ô tìm lúc đang lỗi cũng gọi lại ngay, kể cả gõ lại đúng chữ cũ (khóa tìm không đổi nên không tự
 * gọi) — trước đây phải xóa một ký tự mới gọi lại.
 */
export function StockProductPicker({ code, name, onPick, ariaLabel }: StockProductPickerProps) {
  const [open, setOpen] = useState(false)
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword, 250)
  const products = useStockProductSearch(debounced, { enabled: open })

  return (
    <Popover
      open={open}
      onOpenChange={(next) => {
        setOpen(next)
        if (!next) setKeyword('')
      }}
    >
      <PopoverTrigger asChild>
        <Button
          type="button"
          variant="outline"
          aria-label={ariaLabel}
          className={cn('h-auto min-h-8 w-full min-w-0 justify-between px-2 py-1 text-left font-normal', !code && 'text-muted-foreground')}
          title={code ? `${code} - ${name}` : undefined}
        >
          <span className="min-w-0">
            {code ? (
              <>
                <span className="block truncate text-sm font-semibold">{code}</span>
                <span className="block truncate text-xs text-muted-foreground">{name}</span>
              </>
            ) : (
              'Gõ mã hoặc tên…'
            )}
          </span>
          <ChevronsUpDown className="shrink-0 opacity-50" />
        </Button>
      </PopoverTrigger>
      <PopoverContent
        align="start"
        className="w-[min(30rem,calc(100vw-2rem))] p-2"
        onOpenAutoFocus={(event) => event.preventDefault()}
      >
        <Input
          autoFocus
          value={keyword}
          placeholder="Gõ mã hoặc tên hàng…"
          onChange={(event) => {
            setKeyword(event.target.value)
            if (products.isError && !products.isFetching) void products.refetch()
          }}
          //  Enter trong ô tìm không được đi đâu cả (bẫy biểu mẫu thứ hai).
          onKeyDown={(event) => {
            if (event.key === 'Enter') event.preventDefault()
          }}
        />
        <div className="mt-2 max-h-64 overflow-y-auto">
          {products.isLoading && (
            <p className="flex items-center justify-center gap-2 p-4 text-sm text-muted-foreground">
              <Loader2 className="size-4 animate-spin" />
              Đang tìm…
            </p>
          )}
          {products.isError && !products.isFetching && (
            <div role="alert" className="flex flex-col items-center gap-2 p-4 text-center text-sm text-destructive">
              Không tải được danh mục hàng.
              <Button type="button" variant="outline" size="sm" onClick={() => void products.refetch()}>
                Thử lại
              </Button>
            </div>
          )}
          {products.isError && products.isFetching && (
            <p className="flex items-center justify-center gap-2 p-4 text-sm text-muted-foreground">
              <Loader2 className="size-4 animate-spin" />
              Đang thử lại…
            </p>
          )}
          {!products.isLoading && !products.isError && products.data?.items.length === 0 && (
            <p className="p-4 text-center text-sm text-muted-foreground">Không tìm thấy mã nào.</p>
          )}
          {/*  Đang lỗi thì không bày danh sách cũ của lần tìm trước (keepPreviousData), kẻo tưởng là kết quả của chữ đang gõ. */}
          {!products.isError && products.data?.items.map((product) => {
            const hasUnit = Boolean(product.unit || product.stock_unit_id)
            return (
            <button
              key={product.id}
              type="button"
              //  Mã chưa có đơn vị không chọn được (máy chủ chặn lưu dòng đó); vẫn hiện mờ kèm lý do để người lập biết vì sao.
              disabled={!hasUnit}
              title={hasUnit ? undefined : 'Mã chưa khai đơn vị tính, khai ở danh mục Sản phẩm trước khi lập phiếu'}
              className={cn(
                'block w-full rounded-sm px-3 py-2 text-left transition-colors hover:bg-accent disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:bg-transparent',
                product.code === code && 'bg-accent',
              )}
              onClick={() => {
                onPick(product)
                setOpen(false)
              }}
            >
              <span className="flex items-center justify-between gap-2">
                <span className="text-sm font-semibold text-foreground">{product.code}</span>
                {hasUnit ? (
                  <span className="text-xs text-muted-foreground">{product.unit}</span>
                ) : (
                  <span className="text-xs text-destructive">Chưa có đơn vị</span>
                )}
              </span>
              <span className="block truncate text-xs text-muted-foreground">{product.name}</span>
            </button>
            )
          })}
        </div>
      </PopoverContent>
    </Popover>
  )
}
