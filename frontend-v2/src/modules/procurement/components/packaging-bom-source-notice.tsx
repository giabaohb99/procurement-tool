/**
 * duoc-CR-825 — dải thông báo nguồn định mức của cụm Giá nguyên vật liệu.
 *
 * Công tắc TẮT (hoặc chưa tải xong, hoặc lỗi): không hiện gì. BẬT: năm màn tính báo định mức đang đọc từ bảng định mức
 * chung ở phần Sản phẩm, kèm số mã bảng cũ chưa phủ (các mã đó không được tính). Màn Định mức bao bì cũ (`variant="legacy"`)
 * nói rõ sửa ở đây không làm đổi giá; bản gọn đặt cạnh nút nhập Excel vì `shared/crud` chưa có chỗ dải đầu bảng.
 */
import { Info } from 'lucide-react'

import { cn } from '@/shared/utils/cn'

import { usePackagingBomSource } from '../hooks/use-packaging-bom-source'

export const BOM_SOURCE_SHARED_TEXT = 'Định mức đang đọc từ bảng định mức chung ở phần Sản phẩm.'
export const BOM_SOURCE_LEGACY_TEXT =
  'Giá nguyên vật liệu đang đọc định mức ở phần Sản phẩm. Sửa ở màn này không làm đổi giá.'

export function bomSourceUncoveredText(count: number): string {
  return `${count.toLocaleString('vi-VN')} mã ở định mức bao bì cũ chưa có bản ở phần Sản phẩm nên không được tính.`
}

interface Props {
  /** `screens`: năm màn tính (dải đầu trang); `legacy`: màn Định mức bao bì cũ (chữ nhỏ cạnh nút nhập). */
  variant?: 'screens' | 'legacy'
  className?: string
}

export function PackagingBomSourceNotice({ variant = 'screens', className }: Props) {
  const { data } = usePackagingBomSource()
  if (!data?.shared) return null

  const base = variant === 'legacy' ? BOM_SOURCE_LEGACY_TEXT : BOM_SOURCE_SHARED_TEXT
  return (
    <div
      role="status"
      data-testid="packaging-bom-source-notice"
      className={cn(
        'flex shrink-0 items-start gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-xs text-amber-900 dark:border-amber-700 dark:bg-amber-950 dark:text-amber-100',
        variant === 'legacy' && 'max-w-md',
        className,
      )}
    >
      <Info className="mt-0.5 size-3.5 shrink-0" aria-hidden />
      <div>
        <p>{base}</p>
        {data.uncovered > 0 && (
          <p className="font-medium" data-testid="packaging-bom-source-uncovered">
            {bomSourceUncoveredText(data.uncovered)}
          </p>
        )}
      </div>
    </div>
  )
}
