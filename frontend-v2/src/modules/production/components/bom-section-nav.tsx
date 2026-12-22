import { useCallback, useEffect, useRef, useState } from 'react'

import { cn } from '@/shared/utils/cn'

export interface BomSection {
  /** Mã neo của phần (id của khối trên trang). */
  id: string
  label: string
}

/** Chiều cao thanh phân đoạn (px): khối của phần dùng `scroll-mt` đúng bằng số này để tiêu đề không bị thanh che. */
export const BOM_SECTION_NAV_HEIGHT = 40

/** Thanh trên cùng của khung (h-14 = 56px) nằm NGOÀI khung cuộn, trên đầu nó; thanh phân đoạn dính sát đỉnh khung cuộn, tức ngay dưới thanh đó. */
export const APP_TOPBAR_HEIGHT = 56

/** Tìm khung cuộn gần nhất của một phần tử (khung `<main>` của bố cục); không có thì cửa sổ. */
/** Khung cuộn có phải cửa sổ không (so bằng `===` chứ không `instanceof Window`, vì `Window` của jsdom khác `window`). */
function isWindow(target: HTMLElement | Window): target is Window {
  return target === window
}

function getScrollParent(el: HTMLElement | null): HTMLElement | Window {
  for (let node = el?.parentElement ?? null; node; node = node.parentElement) {
    const overflowY = getComputedStyle(node).overflowY
    if (overflowY === 'auto' || overflowY === 'scroll') return node
  }
  return window
}

/**
 * Thanh phân đoạn DÍNH của trang bản định mức ở điện thoại (duoc-CR-839): bấm một mục thì cuộn mượt tới phần đó, mục của phần đang xem
 * tự được tô (IntersectionObserver). Chỉ hiện dưới `md`; từ `md` trở lên không vẽ gì (màn rộng giữ nguyên). Cuộn ngang được khi hẹp.
 * Mục là chữ gạch chân, KHÔNG phải nút viên thuốc tô đặc (duoc-CR-860): tô đặc thì tranh chỗ với nút việc chính ngay bên dưới.
 * Tôn trọng `prefers-reduced-motion`: bật thì nhảy thẳng, không cuộn mượt. Dưới 3 phần thì không đáng để có thanh, nên không vẽ.
 */
export function BomSectionNav({ sections }: { sections: BomSection[] }) {
  const [active, setActive] = useState(sections[0]?.id ?? '')
  const listRef = useRef<HTMLDivElement>(null)
  const navRef = useRef<HTMLElement>(null)
  //  Sau khi bấm: bỏ qua quan sát tới khi cuộn xong, để mục vừa bấm không nhấp nháy qua các mục trên đường đi.
  const lockUntil = useRef(0)
  const ids = sections.map((s) => s.id).join('|')

  useEffect(() => {
    const targets = ids.split('|').map((id) => document.getElementById(id)).filter((el): el is HTMLElement => el !== null)
    if (typeof IntersectionObserver === 'undefined' || targets.length === 0) return
    const visible = new Set<string>()
    //  Khung cuộn của trang (khung `<main>` của bố cục; không có thì cửa sổ).
    const scroller = getScrollParent(navRef.current)
    const atBottom = () => {
      const box = isWindow(scroller) ? document.documentElement : scroller
      return box.scrollHeight > box.clientHeight + 8 && box.scrollTop + box.clientHeight >= box.scrollHeight - 4
    }
    //  Hết đường cuộn thì phần cuối quá thấp để chạm dải vẫn được tô; còn lại lấy phần CUỐI trong các phần đang chạm dải (phần mới vào dải thắng phần sắp ra).
    const pick = () => {
      if (Date.now() < lockUntil.current) return
      if (atBottom()) return setActive(targets[targets.length - 1].id)
      const current = targets.filter((el) => visible.has(el.id)).pop()
      if (current) setActive(current.id)
    }
    //  Dải quan sát: từ ngay dưới hai thanh dính (thanh trên cùng + thanh phân đoạn) tới 55% chiều cao khung.
    const observer = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) visible.add(e.target.id)
          else visible.delete(e.target.id)
        }
        pick()
      },
      { rootMargin: `-${APP_TOPBAR_HEIGHT + BOM_SECTION_NAV_HEIGHT + 4}px 0px -55% 0px` },
    )
    targets.forEach((el) => observer.observe(el))
    const onScroll = () => {
      if (atBottom()) pick()
    }
    scroller.addEventListener('scroll', onScroll, { passive: true })
    return () => {
      observer.disconnect()
      scroller.removeEventListener('scroll', onScroll)
    }
  }, [ids])

  //  Mục đang tô nằm ngoài tầm nhìn của dải cuộn ngang thì kéo vào. Chỉ cuộn NGANG dải này: `scrollIntoView` sẽ cuộn cả trang và cắt cuộn mượt của lần bấm.
  useEffect(() => {
    const list = listRef.current
    const btn = list?.querySelector<HTMLElement>('[aria-current="true"]')
    if (!list || !btn || typeof list.scrollTo !== 'function') return
    list.scrollTo({ left: btn.offsetLeft - (list.clientWidth - btn.offsetWidth) / 2, behavior: 'auto' })
  }, [active])

  const jump = useCallback((id: string) => {
    const el = document.getElementById(id)
    if (!el) return
    setActive(id)
    lockUntil.current = Date.now() + 1200
    const reduce = typeof window.matchMedia === 'function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
    //  Cuộn đúng khung cuộn của trang, KHÔNG dùng `scrollIntoView`: khi khung trong hết đường cuộn, trình duyệt chuyển phần dư sang khung `overflow-hidden` bên ngoài
    //  làm cả ứng dụng trượt lên (hở trắng dưới đáy, thanh dính văng khỏi màn).
    const scroller = getScrollParent(navRef.current)
    const top = isWindow(scroller) ? 0 : scroller.getBoundingClientRect().top
    const current = isWindow(scroller) ? window.scrollY : scroller.scrollTop
    scroller.scrollTo({ top: Math.max(0, current + el.getBoundingClientRect().top - top - (BOM_SECTION_NAV_HEIGHT + 4)), behavior: reduce ? 'auto' : 'smooth' })
  }, [])

  if (sections.length < 3) return null
  return (
    <nav
      ref={navRef}
      aria-label="Các phần của bản định mức"
      className="sticky top-0 z-[9] -mx-4 -mt-3 mb-3 border-b bg-canvas/95 backdrop-blur md:hidden"
      style={{ height: BOM_SECTION_NAV_HEIGHT }}
    >
      <div ref={listRef} className="flex h-full items-stretch gap-5 overflow-x-auto px-4 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
        {sections.map((s) => {
          const on = s.id === active
          return (
            <button
              key={s.id}
              type="button"
              aria-current={on ? 'true' : undefined}
              onClick={() => jump(s.id)}
              className={cn(
                'shrink-0 whitespace-nowrap border-b-2 text-[13px] font-medium transition-colors',
                on ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-foreground',
              )}
            >
              {s.label}
            </button>
          )
        })}
      </div>
    </nav>
  )
}
