import { Check, ChevronsUpDown, X } from 'lucide-react'
import { Fragment, useMemo, useRef, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { OptionAvatar } from '@/shared/ui/option-avatar'
import { Popover, PopoverAnchor, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { SearchSelectCreateFooter, type SearchSelectCreateLabels } from '@/shared/ui/search-select-create-footer'
import { cn } from '@/shared/utils/cn'
//  Bỏ dấu để so — hàm dùng chung, xem `shared/utils/vn-text.ts`.
import { stripDiacritics } from '@/shared/utils/vn-text'

export interface SearchSelectOption {
  value: string
  label: string
  /** Chữ phụ mờ sau nhãn (mã nhân viên, MST…). Tìm kiếm khớp cả chữ này. */
  hint?: string
  /** Chữ chỉ để tìm, không hiện (tên cũ không nên bày ra nhưng gõ vẫn phải ra mục). */
  keywords?: string
  /**
   * URL ảnh đầu dòng (avatar người, logo công ty). KHAI khóa này — kể cả chuỗi rỗng — là bật cột ảnh
   * (rỗng thì hiện chữ cái đầu); bỏ hẳn thì dòng vẫn thuần chữ như mọi ô đang dùng.
   */
  avatar?: string
  /**
   * Tên nhóm (bao-CR-810, ô Kho của phiếu kho chia theo loại kho). Mục liền nhau cùng nhóm đứng dưới một tiêu đề nhóm; danh sách
   * phải được nơi gọi xếp sẵn theo nhóm. Bỏ trống ở mọi mục thì danh sách như cũ, không có tiêu đề.
   */
  group?: string
  /** Màu vạch đầu dòng và chấm ở tiêu đề nhóm. Chỉ có tác dụng khi khai `group`. */
  groupTone?: SearchSelectGroupTone
}

export type SearchSelectGroupTone = 'sky' | 'emerald' | 'amber' | 'violet' | 'slate'

//  Bảng màu cố định (không nhận class tự do từ dữ liệu): vạch trái của mục và chấm ở tiêu đề nhóm.
const GROUP_TONE_CLASS: Record<SearchSelectGroupTone, { bar: string; dot: string }> = {
  sky: { bar: 'border-l-sky-500', dot: 'bg-sky-500' },
  emerald: { bar: 'border-l-emerald-500', dot: 'bg-emerald-500' },
  amber: { bar: 'border-l-amber-500', dot: 'bg-amber-500' },
  violet: { bar: 'border-l-violet-500', dot: 'bg-violet-500' },
  slate: { bar: 'border-l-slate-400', dot: 'bg-slate-400' },
}

interface SearchSelectProps {
  value: string
  onChange: (value: string) => void
  options: SearchSelectOption[]
  placeholder?: string
  searchPlaceholder?: string
  emptyMessage?: string
  disabled?: boolean
  /** Hiện nút xóa lựa chọn khi đang có giá trị. */
  clearable?: boolean
  /**
   * Cho nhãn xuống dòng thay vì cắt cụt. Bật ở ô nằm trong bảng nhiều cột —
   * xem hợp đồng hiển thị CR-090 trong `CLAUDE.md`.
   */
  wrap?: boolean
  size?: 'sm' | 'default'
  /**
   * Gõ từ khóa NGAY TRÊN ô chọn (typeahead) thay vì mở ra mới có ô tìm riêng.
   * Ô lúc này là `<input>` full-width: bấm/gõ là lọc, chọn xong hiện nhãn đã chọn.
   * Mặc định tắt để giữ nguyên hành vi cũ ở mọi nơi đang dùng.
   */
  searchInTrigger?: boolean
  /**
   * Báo ra từ khóa người dùng vừa gõ.
   *
   * Khai nó khi danh sách được TRA PHÍA SERVER: component này vốn lọc trên
   * `options` đang cầm, mà có danh mục không nạp hết được (Sản phẩm 6803 dòng,
   * quá trần phân trang 5000) — nơi gọi phải tự đi hỏi rồi đổ `options` mới vào.
   *
   * ⚠️ Lọc tại chỗ VẪN chạy trên những gì đang cầm. Cố ý: nơi gọi hoãn vài trăm
   * mili giây mới gọi mạng, và trong khoảng đó danh sách cũ vẫn thu hẹp theo
   * từng phím — không có nó thì ô đứng im một nhịp rồi mới nhảy, đọc ra như treo.
   */
  onSearchChange?: (keyword: string) => void
  /** Báo danh sách vừa mở / đóng: nơi gọi chỉ hỏi máy chủ khi ô đang mở (duoc-CR-935). */
  onOpenChange?: (open: boolean) => void
  /** Cuộn gần tới đáy mà mọi mục đang cầm đã vẽ hết: nơi gọi tải lượt sau (duoc-CR-935). Có thể gọi nhiều lần, nơi gọi tự chặn trùng. */
  onReachEnd?: () => void
  /** Đang tải lượt sau: hiện dòng báo ở đáy danh sách. */
  loadingMore?: boolean
  /**
   * Cho THÊM MỤC MỚI ngay trong danh sách (duoc-CR-886, 898): chân danh sách luôn có nút thêm. Đang gõ chữ chưa có mục nào trùng tên (không
   * phân biệt hoa thường, dấu) thì bấm là thêm đúng chữ đó, chưa gõ thì mở ô nhập. Nơi gọi tự ghi rồi tự chọn mục mới. Bỏ trống = không có.
   */
  onCreate?: (keyword: string) => void
  /** Đổi chữ của nút thêm khi `onCreate` không phải là thêm vào danh mục (vd chỉ ghi tên gõ tay). Bỏ trống = chữ mặc định. */
  createLabels?: SearchSelectCreateLabels
  /**
   * Gắn lên chính ô chọn để `<Label htmlFor>` trỏ tới được.
   *
   * ⚠️ Không có nó thì nơi gọi hay với sang `aria-labelledby` — mà thuộc tính
   * CÓ GẠCH NGANG được TypeScript miễn kiểm tra thừa trên JSX, nên nó lọt
   * `tsc` sạch sẽ rồi bị component này bỏ rơi (không spread prop thừa). Kết quả:
   * `typecheck` xanh, ô chọn không có tên, nhãn bên trên trỏ vào hư không.
   */
  id?: string
  /**
   * Tên đọc cho trình đọc màn hình khi ô KHÔNG có `<Label>` đi kèm (ô lọc trên thanh công
   * cụ danh sách). duoc-CR-778: thay `SelectTrigger aria-label="Lọc theo …"` ở thanh lọc thu
   * mua — thiếu prop này thì tên ô rơi mất mà `tsc` vẫn xanh (xem cảnh báo ở `id`).
   */
  ariaLabel?: string
  className?: string
}

/** Số dòng vẽ mỗi đợt trong danh sách thả xuống: cuộn gần tới đáy thì vẽ thêm một đợt nữa (duoc-CR-900). */
const VISIBLE_STEP = 60
/** Còn cách đáy ngần này px thì vẽ thêm. */
const LOAD_MORE_DISTANCE = 80

/**
 * Chọn MỘT mục từ danh sách dài, có ô tìm.
 *
 * `Select` của shadcn không tìm được, mà danh mục NCC / nhóm hàng / ĐVT lên tới
 * hàng trăm dòng — cuộn tay là không dùng nổi. Dựng trên `Popover + Input` chứ
 * không kéo thêm `cmdk` về chỉ để có một ô tìm.
 *
 * Giá trị đang lưu mà KHÔNG có trong `options` vẫn được hiện nguyên văn: dữ liệu
 * cũ hay có mã đã bị gỡ khỏi danh mục, giấu đi là người dùng tưởng ô trống rồi
 * chọn đè mất.
 */
export function SearchSelect({
  value,
  onChange,
  options,
  placeholder = 'Chọn…',
  searchPlaceholder = 'Tìm…',
  emptyMessage = 'Không tìm thấy mục nào.',
  disabled,
  clearable,
  wrap,
  size = 'default',
  searchInTrigger,
  onSearchChange,
  onOpenChange,
  onReachEnd,
  loadingMore,
  onCreate,
  createLabels,
  id,
  ariaLabel,
  className,
}: SearchSelectProps) {
  const [open, setOpenState] = useState(false)
  const setOpen = (next: boolean) => {
    setOpenState(next)
    if (next !== open) onOpenChange?.(next)
  }
  const [keyword, setKeyword] = useState('')
  const [visibleCount, setVisibleCount] = useState(VISIBLE_STEP)

  //  Một chỗ đổi từ khóa cho cả hai kiểu ô tìm, để không phải nhớ gọi `onSearchChange`
  //  ở từng chỗ `setKeyword`.
  const changeKeyword = (next: string) => {
    setKeyword(next)
    setVisibleCount(VISIBLE_STEP)
    onSearchChange?.(next)
  }
  const inputRef = useRef<HTMLInputElement>(null)
  const anchorRef = useRef<HTMLDivElement>(null)

  const selectedOption = useMemo(() => options.find((option) => option.value === value), [options, value])
  const selectedLabel = selectedOption?.label ?? value

  const { matches, remaining } = useMemo(() => {
    const needle = stripDiacritics(keyword.trim())
    const rows = needle
      ? options.filter((option) =>
          [option.label, option.value, option.hint ?? '', option.keywords ?? ''].some((field) =>
            stripDiacritics(field).includes(needle),
          ),
        )
      : options
    return { matches: rows.slice(0, visibleCount), remaining: Math.max(rows.length - visibleCount, 0) }
  }, [options, keyword, visibleCount])

  const typed = keyword.trim()
  const hasOption = (label: string) => options.some((option) => stripDiacritics(option.label.trim()) === stripDiacritics(label))
  const canCreate = Boolean(onCreate && typed) && !hasOption(typed)

  function pick(optionValue: string) {
    onChange(optionValue)
    setOpen(false)
    changeKeyword('')
  }

  //  Danh sách kết quả — dùng chung cho cả hai kiểu (ô tìm riêng / gõ ngay trên ô).
  const optionList = (
    <>
    <div
      className="max-h-72 overflow-y-auto p-1"
      onScroll={({ currentTarget: list }) => {
        if (list.scrollHeight - list.scrollTop - list.clientHeight >= LOAD_MORE_DISTANCE) return
        if (remaining > 0) setVisibleCount(matches.length + VISIBLE_STEP)
        else onReachEnd?.()
      }}
    >
      {matches.length === 0 && !canCreate && (
        <p className="px-2 py-4 text-center text-sm text-muted-foreground">{emptyMessage}</p>
      )}
      {matches.map((option, index) => {
        const tone = option.group ? GROUP_TONE_CLASS[option.groupTone ?? 'slate'] : undefined
        //  Tiêu đề nhóm dựng SAU khi cắt theo đợt: mục đầu của mỗi nhóm trong phần đang hiện mang tiêu đề.
        const startsGroup = !!option.group && option.group !== matches[index - 1]?.group
        return (
          <Fragment key={option.value}>
            {startsGroup && tone && (
              <div
                role="presentation"
                className="mt-1 flex items-center gap-2 px-2 pt-1.5 pb-1 text-xs font-semibold text-muted-foreground first:mt-0"
              >
                <span className={cn('size-2 rounded-[2px]', tone.dot)} />
                {option.group}
              </div>
            )}
        <button
          type="button"
          onClick={() => pick(option.value)}
          className={cn(
            'flex w-full items-start gap-2 rounded-sm px-2 py-1.5 text-left text-sm hover:bg-accent',
            tone && cn('rounded-l-none border-l-2', tone.bar),
            option.value === value && 'bg-accent/50',
          )}
        >
          <Check className={cn('mt-0.5 size-4 shrink-0', option.value !== value && 'invisible')} />
          {option.avatar !== undefined && (
            <OptionAvatar src={option.avatar} label={option.label} className="size-6" />
          )}
          <span className="flex min-w-0 flex-1 flex-col">
            <span className="whitespace-pre-wrap break-words">{option.label}</span>
            {option.hint && <span className="text-xs text-muted-foreground">{option.hint}</span>}
          </span>
        </button>
          </Fragment>
        )
      })}

      {/*  NÓI RA phần bị cắt. Danh sách nhân sự lên tới cả nghìn dòng, vẽ trước 60 mà im
           lặng thì người dùng cuộn tới đáy, không thấy tên mình cần, rồi kết luận là hệ
           thống chưa có người đó. */}
      {remaining > 0 && (
        <p className="px-2 py-2 text-center text-xs text-muted-foreground">
          Còn {remaining} mục nữa, cuộn xuống hoặc gõ để tìm.
        </p>
      )}
      {loadingMore && <p className="px-2 py-2 text-center text-xs text-muted-foreground">Đang tải thêm…</p>}
    </div>
    {onCreate && (
      <SearchSelectCreateFooter
        typed={canCreate ? typed : ''}
        hasOption={hasOption}
        labels={createLabels}
        onCreate={(label) => {
          setOpen(false)
          changeKeyword('')
          onCreate(label)
        }}
      />
    )}
    </>
  )

  //  Kiểu GÕ NGAY TRÊN Ô (typeahead): ô chọn chính là ô nhập từ khóa, full-width.
  if (searchInTrigger) {
    return (
      <Popover
        open={open}
        onOpenChange={(next) => {
          setOpen(next)
          if (!next) changeKeyword('')
        }}
      >
        <PopoverAnchor asChild>
          <div ref={anchorRef} className={cn('relative w-full', className)}>
            <input
              ref={inputRef}
              id={id}
              aria-label={ariaLabel}
              type="text"
              role="combobox"
              aria-expanded={open}
              disabled={disabled}
              //  Đang mở → ô là chỗ GÕ từ khóa; đóng lại → hiện nhãn đã chọn. Mở mà chưa
              //  gõ gì thì placeholder nhắc lại lựa chọn hiện tại cho người dùng khỏi quên.
              value={open ? keyword : selectedLabel}
              placeholder={open ? selectedLabel || searchPlaceholder : placeholder}
              onFocus={() => {
                setOpen(true)
                changeKeyword('')
              }}
              onClick={() => setOpen(true)}
              onChange={(event) => {
                changeKeyword(event.target.value)
                setOpen(true)
              }}
              className={cn(
                'flex w-full truncate rounded-md border border-input bg-transparent pr-9 text-left font-normal shadow-xs outline-none',
                'focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50',
                'disabled:cursor-not-allowed disabled:opacity-50 dark:bg-input/30',
                size === 'sm' ? 'h-8 px-2 text-sm' : 'h-9 px-3 text-sm',
                !value && !open && 'text-muted-foreground',
              )}
            />
            {clearable && value && !open ? (
              <button
                type="button"
                tabIndex={-1}
                aria-label="Xóa lựa chọn"
                onClick={(event) => {
                  event.preventDefault()
                  onChange('')
                }}
                className="absolute top-1/2 right-2 -translate-y-1/2 text-muted-foreground transition-colors hover:text-foreground"
              >
                <X className="size-4" />
              </button>
            ) : (
              <ChevronsUpDown className="pointer-events-none absolute top-1/2 right-3 size-4 -translate-y-1/2 opacity-50" />
            )}
          </div>
        </PopoverAnchor>

        <PopoverContent
          align="start"
          //  Giữ con trỏ Ở LẠI ô gõ, đừng để Radix nhảy focus vào danh sách (gõ tiếp được).
          onOpenAutoFocus={(event) => event.preventDefault()}
          //  bao-CR-475 — bấm vào CHÍNH Ô GÕ (nằm ngoài khung danh sách) thì Radix coi là
          //  "bấm ra ngoài" và đóng danh sách: ô hiện lại nhãn đã chọn, gõ tiếp bị nối vào
          //  nhãn cũ ("Hợp đồng · HDb") nên không còn mục nào khớp. Bấm lại vào ô để đặt con
          //  trỏ là thao tác rất thường — cú bấm trong ô neo không được tính là ra ngoài.
          onInteractOutside={(event) => {
            if (anchorRef.current?.contains(event.target as Node)) event.preventDefault()
          }}
          className="w-(--radix-popover-trigger-width) min-w-64 p-0"
        >
          {optionList}
        </PopoverContent>
      </Popover>
    )
  }

  return (
    <Popover
      open={open}
      onOpenChange={(next) => {
        setOpen(next)
        if (!next) changeKeyword('')
      }}
    >
      <PopoverTrigger asChild>
        <Button
          type="button"
          id={id}
          aria-label={ariaLabel}
          variant="outline"
          role="combobox"
          aria-expanded={open}
          disabled={disabled}
          className={cn(
            //  `text-left` phải áp cho MỌI trường hợp: trình duyệt mặc định
            //  `button { text-align: center }`, mà chữ nằm trong `<span>` con
            //  nên `justify-between` của flex không cứu được — nó xếp vị trí
            //  cái span, còn chữ BÊN TRONG span vẫn căn giữa. Trước 25/08/2026
            //  `text-left` chỉ nằm ở nhánh `wrap`, nên ô chọn ở form dựng đứng
            //  hiện chữ giữa ô, lệch hẳn so với các ô nhập bên cạnh.
            //  `px-3` để thẳng hàng với `Input` (cũng `px-3`); cỡ `sm` dùng
            //  trong bảng thì giữ `px-2` cho đỡ chật.
            'w-full justify-between gap-1 text-left font-normal',
            size === 'sm' ? 'h-8 px-2 text-sm' : 'px-3',
            wrap ? 'h-auto min-h-8 items-start py-1.5' : 'truncate',
            !value && 'text-muted-foreground',
            className,
          )}
        >
          {value && selectedOption?.avatar !== undefined && (
            <OptionAvatar src={selectedOption.avatar} label={selectedOption.label} />
          )}
          <span className={cn('flex-1', wrap ? 'whitespace-pre-wrap break-words' : 'truncate')}>
            {value ? selectedLabel : placeholder}
          </span>
          {clearable && value ? (
            <span
              role="button"
              tabIndex={-1}
              aria-label="Xóa lựa chọn"
              className="shrink-0 transition-colors text-muted-foreground hover:text-foreground"
              onClick={(event) => {
                event.preventDefault()
                event.stopPropagation()
                onChange('')
              }}
            >
              <X className="size-4" />
            </span>
          ) : (
            <ChevronsUpDown className="size-4 shrink-0 opacity-50" />
          )}
        </Button>
      </PopoverTrigger>

      <PopoverContent align="start" className="w-(--radix-popover-trigger-width) min-w-64 p-0">
        <div className="border-b p-2">
          <Input
            autoFocus
            placeholder={searchPlaceholder}
            value={keyword}
            onChange={(event) => changeKeyword(event.target.value)}
          />
        </div>
        {optionList}
      </PopoverContent>
    </Popover>
  )
}
