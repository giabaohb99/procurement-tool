import { Trash2 } from 'lucide-react'
import type { ReactNode } from 'react'

import { useContainerMinWidth } from '@/shared/hooks/use-container-min-width'
import { Label } from '@/shared/ui/label'
import { RequiredMark } from '@/shared/ui/required-mark'
import { cn } from '@/shared/utils/cn'
import type { ProductAttributeField } from '../hooks/use-product-attribute-fields'
import { groupBySection, splitIntoBalancedColumns } from '../utils/attribute-section'

/** Hàng một dòng của khối Thuộc tính (duoc-CR-894): tên bên trái, ô bên phải; chỗ hẹp thì tên nằm trên. Nơi chứa phải là `@container`. */
export function AttributeFormRow({ title, children }: { title: ReactNode; children: ReactNode }) {
  return (
    <div className="grid gap-2 @2xl:grid-cols-[5.5rem_minmax(0,1fr)] @2xl:items-center">
      <div className="text-sm font-medium text-muted-foreground">{title}</div>
      <div className="min-w-0">{children}</div>
    </div>
  )
}

/** Khối rộng từ ngần này px thì ba cột thẻ; hẹp hơn (laptop nhỏ) mà chia ba thì ô số bị bóp cụt. */
const THREE_COLUMN_WIDTH = 1024

interface AttributeFieldCardsProps {
  fields: ProductAttributeField[]
  renderField: (field: ProductAttributeField) => ReactNode
  /** Có thì đầu thẻ ghi số ô đã điền; thẻ điền đủ đổi sang màu chính. */
  isFilled?: (field: ProductAttributeField) => boolean
}

/**
 * Mỗi nhóm đã khai ở màn Thuộc tính sản phẩm (duoc-CR-895) một thẻ nhỏ, mỗi ô một hàng (duoc-CR-898). Chỗ rộng thì hai hoặc ba cột cân chiều cao,
 * thẻ cuối mỗi cột kéo bằng đáy các cột kia; chỗ hẹp thì một cột, đúng thứ tự nhóm. Ít nhóm nên thẻ rộng ra thì các ô TRONG thẻ chia hai, ba cột,
 * để nhãn không cách ô nhập cả màn hình.
 */
export function AttributeFieldCards({ fields, renderField, isFilled }: AttributeFieldCardsProps) {
  const [ref, fitsThree] = useContainerMinWidth<HTMLDivElement>(THREE_COLUMN_WIDTH)
  const cards = groupBySection(fields, (f) => f.attribute.section).map((card, order) => ({ ...card, order }))
  const columns = splitIntoBalancedColumns(cards, (card) => card.items.length, fitsThree ? 3 : 2)
  return (
    <div ref={ref} className="flex flex-col gap-3 @2xl:flex-row">
      {columns.map((column, index) => (
        <div key={index} className="contents min-w-0 flex-1 flex-col gap-3 @2xl:flex">
          {column.map((card) => {
            const filled = isFilled ? card.items.filter(isFilled).length : 0
            return (
              <div key={card.key} role="group" aria-label={card.title} style={{ order: card.order }} className="@container/card min-w-0 overflow-hidden rounded-lg border bg-card shadow-xs @2xl:last:flex-1">
                <div className="flex min-h-10 items-center justify-between gap-2 border-b bg-muted/50 px-3 py-2">
                  <h4 className="min-w-0 text-sm font-semibold break-words">{card.title}</h4>
                  {isFilled && (
                    <span className={cn('shrink-0 text-xs tabular-nums', filled === card.items.length ? 'font-medium text-primary' : 'text-muted-foreground')} title={`Đã điền ${filled} trên ${card.items.length} ô`}>
                      {filled}/{card.items.length}
                    </span>
                  )}
                </div>
                <div className="grid gap-x-8 gap-y-2.5 p-3 @3xl/card:grid-cols-2 @5xl/card:grid-cols-3 has-[[data-remove]]:[--remove-col:1.75rem]">{card.items.map(renderField)}</div>
              </div>
            )
          })}
        </div>
      ))}
    </div>
  )
}

interface AttributeFieldLineProps {
  name: string
  /** Id của ô nhập; bỏ trống khi chỉ xem. */
  htmlFor?: string
  required?: boolean
  /** Bỏ ô khỏi thẻ; trống là ô bắt buộc hoặc chỉ xem. */
  onRemove?: () => void
  children: ReactNode
}

/** Một thuộc tính trong thẻ (duoc-CR-898): nhãn bên trái, ô nhập bên phải; nhãn dài thì xuống dòng trong cột của nó. Thẻ có ô bỏ được thì mọi hàng chừa
 * cùng một cột cho nút bỏ cạnh ô, để các ô nhập vẫn thẳng mép. Màn rộng thì ô nhập dừng ở 20rem và dồn về mép phải, nhãn ở mép trái. */
export function AttributeFieldLine({ name, htmlFor, required, onRemove, children }: AttributeFieldLineProps) {
  return (
    <div className="grid min-w-0 grid-cols-[5.75rem_minmax(0,1fr)_var(--remove-col,0px)] items-start @sm/card:grid-cols-[minmax(7.5rem,1fr)_minmax(0,20rem)_var(--remove-col,0px)]">
      <div className="flex min-h-9 items-center pr-2">
        <Label htmlFor={htmlFor} className="inline min-w-0 leading-tight break-words">{name}{required && <RequiredMark hint="Bắt buộc" />}</Label>
      </div>
      <div className="min-w-0">{children}</div>
      {onRemove && (
        <button type="button" data-remove="" title="Bỏ ô này" aria-label={`Bỏ ô ${name}`} onClick={onRemove}
          className="mt-1.5 flex size-6 cursor-pointer items-center justify-center justify-self-end rounded text-destructive hover:bg-destructive/10">
          <Trash2 className="size-4" aria-hidden />
        </button>
      )}
    </div>
  )
}
