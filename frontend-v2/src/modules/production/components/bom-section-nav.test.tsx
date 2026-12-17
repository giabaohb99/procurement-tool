import { act, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { BomSectionNav, type BomSection } from './bom-section-nav'

const SECTIONS: BomSection[] = [
  { id: 's-info', label: 'Thông tin' },
  { id: 's-lines', label: 'Dòng thành phần' },
  { id: 's-history', label: 'Lịch sử' },
]

let callback: IntersectionObserverCallback
const scrollTo = vi.fn()

beforeEach(() => {
  scrollTo.mockReset()
  window.scrollTo = scrollTo as unknown as typeof window.scrollTo
  vi.stubGlobal(
    'IntersectionObserver',
    class {
      constructor(cb: IntersectionObserverCallback) {
        callback = cb
      }
      observe() {}
      disconnect() {}
    },
  )
  window.matchMedia = vi.fn().mockReturnValue({ matches: false }) as unknown as typeof window.matchMedia
})
afterEach(() => vi.unstubAllGlobals())

const renderNav = (sections = SECTIONS) =>
  render(
    <>
      <BomSectionNav sections={sections} />
      {sections.map((s) => (
        <div key={s.id} id={s.id}>{s.label} nội dung</div>
      ))}
    </>,
  )
const see = (id: string, isIntersecting: boolean) =>
  act(() => callback([{ target: document.getElementById(id), isIntersecting } as unknown as IntersectionObserverEntry], {} as IntersectionObserver))

describe('BomSectionNav', () => {
  it('chỉ vẽ các phần được truyền vào; dưới 3 phần thì không vẽ thanh', () => {
    const { unmount } = renderNav()
    expect(screen.getAllByRole('button').map((b) => b.textContent)).toEqual(['Thông tin', 'Dòng thành phần', 'Lịch sử'])
    unmount()
    renderNav(SECTIONS.slice(0, 2))
    expect(screen.queryByRole('navigation')).toBeNull()
  })

  it('thanh chỉ hiện ở điện thoại và dính đỉnh', () => {
    renderNav()
    const cls = screen.getByRole('navigation').className
    expect(cls).toContain('md:hidden')
    expect(cls).toContain('sticky')
  })

  it('bấm một mục thì cuộn mượt tới phần đó và tô mục ấy', () => {
    renderNav()
    fireEvent.click(screen.getByRole('button', { name: 'Lịch sử' }))
    expect(scrollTo).toHaveBeenCalledWith(expect.objectContaining({ behavior: 'smooth' }))
    expect(screen.getByRole('button', { name: 'Lịch sử' }).getAttribute('aria-current')).toBe('true')
  })

  it('người chọn giảm chuyển động thì nhảy thẳng, không cuộn mượt', () => {
    window.matchMedia = vi.fn().mockReturnValue({ matches: true }) as unknown as typeof window.matchMedia
    renderNav()
    fireEvent.click(screen.getByRole('button', { name: 'Dòng thành phần' }))
    expect(scrollTo).toHaveBeenCalledWith(expect.objectContaining({ behavior: 'auto' }))
  })

  it('cuộn trang thì mục của phần đang xem được tô (phần mới vào dải thắng phần sắp ra)', () => {
    renderNav()
    expect(screen.getByRole('button', { name: 'Thông tin' }).getAttribute('aria-current')).toBe('true')
    see('s-lines', true)
    expect(screen.getByRole('button', { name: 'Dòng thành phần' }).getAttribute('aria-current')).toBe('true')
    see('s-history', true)
    expect(screen.getByRole('button', { name: 'Lịch sử' }).getAttribute('aria-current')).toBe('true')
    see('s-history', false)
    expect(screen.getByRole('button', { name: 'Dòng thành phần' }).getAttribute('aria-current')).toBe('true')
  })
})
