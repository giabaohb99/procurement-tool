import { useEffect, useRef, useState, type ReactNode } from 'react'
import { useLocation } from 'react-router-dom'

import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { scrollToElement } from '@/shared/utils/scroll-to-element'
import { readSectionOpen, writeSectionOpen } from '@/shared/utils/section-open-storage'
import { CrudSectionCard } from './crud-section-card'
import { TAB_INFO } from './resolve-tab-key'

/** Khoảng chừa cho thanh nút dính ở đầu trang khi cuộn tới một thẻ; đo thật vì ở điện thoại thanh đó xuống hai hàng. */
function getStickyOffset(): number {
  return (document.querySelector<HTMLElement>('[data-crud-sticky-bar]')?.offsetHeight ?? 0) + 12
}

export interface CrudDetailSection {
  key: string
  label: string
  summary?: ReactNode
  defaultOpen?: boolean
  render: () => ReactNode
}

interface CrudDetailSectionsProps {
  /** Tiền tố khóa nhớ trạng thái gập, vd `crud.product`. */
  storagePrefix: string
  sections: CrudDetailSection[]
  /** Khóa của tab chứa: đóng thẻ đang ghi trên URL thì trả `?tab=` về đây. */
  host: string
  /** Tab chứa đang mở. Tab Thông tin luôn dựng để giữ biểu mẫu, nên lúc bị che thì thân các thẻ không được nạp. */
  active?: boolean
  /** Biểu mẫu của bản ghi, thành thẻ đầu tiên; luôn dựng, đóng thẻ chỉ giấu để không mất chữ đang gõ và nút Lưu vẫn gửi được. */
  info?: ReactNode
  /** Cụm ô của biểu mẫu tách thành thẻ riêng (`CrudFormField.ownCard`), đứng ngay sau thẻ Thông tin chung; mở sẵn, đóng chỉ giấu. */
  formCards?: { key: string; label: string; content: ReactNode }[]
  /** Tăng một mỗi lần bấm Lưu mà có ô sai: mở thẻ Thông tin và đưa con trỏ tới ô sai đầu tiên. */
  invalidCount?: number
}

/**
 * Các thẻ gập trong một tab của trang chi tiết (`CrudTab.sectionOf`, duoc-CR-897), cho màn có quá nhiều tab. Mở nhiều thẻ cùng lúc được,
 * mỗi người tự nhớ thẻ nào đang mở. `?tab=<khóa>` vẫn dùng như cũ: link cũ mở đúng thẻ và cuộn tới, không phải sửa đường dẫn đã lưu.
 */
export function CrudDetailSections({ storagePrefix, sections, host, active = true, info, formCards = [], invalidCount = 0 }: CrudDetailSectionsProps) {
  const location = useLocation()
  const setUrl = useSetUrlParams()

  const requested = new URLSearchParams(location.search).get('tab')
  const target = sections.some((s) => s.key === requested) ? requested : null
  const anchorOf = (key: string) => `crud-section-${key}`

  const [open, setOpen] = useState<Record<string, boolean>>(() => ({
    [TAB_INFO]: readSectionOpen(`${storagePrefix}.${TAB_INFO}`) ?? true,
    ...Object.fromEntries(formCards.map((c) => [c.key, readSectionOpen(`${storagePrefix}.${c.key}`) ?? true])),
    ...Object.fromEntries(sections.map((s) => [s.key, readSectionOpen(`${storagePrefix}.${s.key}`) ?? s.defaultOpen ?? false])),
    ...(target ? { [target]: true } : {}),
  }))

  //  URL vừa trỏ sang thẻ khác, hoặc bấm lại đúng link cũ: mở thẻ đó. Đổi tham số khác (`wu`, `bom`…) thì không đụng tới.
  const [seen, setSeen] = useState({ key: location.key, search: location.search, target })
  const [scrollTick, setScrollTick] = useState(target ? 1 : 0)
  if (seen.key !== location.key) {
    setSeen({ key: location.key, search: location.search, target })
    if (target && (target !== seen.target || location.search === seen.search)) {
      setOpen((prev) => ({ ...prev, [target]: true }))
      setScrollTick((n) => n + 1)
    }
  }

  const [seenInvalid, setSeenInvalid] = useState(invalidCount)
  if (seenInvalid !== invalidCount) {
    setSeenInvalid(invalidCount)
    setOpen((prev) => ({ ...prev, [TAB_INFO]: true, ...Object.fromEntries(formCards.map((c) => [c.key, true])) }))
  }

  //  Thẻ vừa được chính người dùng bấm mở: họ đang nhìn đúng chỗ rồi, không cuộn.
  const ownToggle = useRef(false)
  useEffect(() => {
    if (scrollTick === 0) return
    if (ownToggle.current) {
      ownToggle.current = false
      return
    }
    const el = target ? document.getElementById(anchorOf(target)) : null
    return el ? scrollToElement(el, getStickyOffset()) : undefined
    //  Chỉ cuộn theo nhịp `scrollTick`; `target` đọc lúc đó là đủ.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scrollTick])

  useEffect(() => {
    if (invalidCount === 0) return
    const field = document.getElementById(anchorOf(TAB_INFO))?.querySelector<HTMLElement>('[aria-invalid="true"]')
    if (!field) return
    field.focus({ preventScroll: true })
    return scrollToElement(field, getStickyOffset() + 40)
  }, [invalidCount])

  const toggle = (key: string) => {
    const next = !open[key]
    setOpen((prev) => ({ ...prev, [key]: next }))
    writeSectionOpen(`${storagePrefix}.${key}`, next)
    //  Thẻ của biểu mẫu không có `?tab=` riêng.
    if (!sections.some((s) => s.key === key)) return
    if (next && requested !== key) {
      ownToggle.current = true
      setUrl({ tab: key })
    } else if (!next && requested === key) {
      setUrl({ tab: host === TAB_INFO ? null : host })
    }
  }

  return (
    <div className="space-y-3">
      {info && (
        <CrudSectionCard id={anchorOf(TAB_INFO)} label="Thông tin chung" open={open[TAB_INFO]} onToggle={() => toggle(TAB_INFO)} keepMounted>
          {info}
        </CrudSectionCard>
      )}
      {formCards.map((c) => (
        <CrudSectionCard key={c.key} id={anchorOf(c.key)} label={c.label} open={open[c.key] ?? true} onToggle={() => toggle(c.key)} keepMounted>
          {c.content}
        </CrudSectionCard>
      ))}
      {sections.map((s) => (
        <CrudSectionCard
          key={s.key}
          id={anchorOf(s.key)}
          label={s.label}
          summary={s.summary}
          open={active && (open[s.key] ?? false)}
          onToggle={() => toggle(s.key)}
        >
          {s.render()}
        </CrudSectionCard>
      ))}
    </div>
  )
}
