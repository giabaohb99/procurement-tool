import { afterEach, describe, expect, it, vi } from 'vitest'

import { getScrollParent, scrollToElement } from './scroll-to-element'

const setup = (overflowY: string) => {
  document.body.innerHTML = `<main style="overflow-y:${overflowY}"><div><section></section></div></main>`
  const main = document.querySelector('main') as HTMLElement
  const section = document.querySelector('section') as HTMLElement
  main.scrollTo = vi.fn() as unknown as typeof main.scrollTo
  main.scrollTop = 100
  main.getBoundingClientRect = () => ({ top: 56 }) as DOMRect
  return { main, section, place: (top: number) => { section.getBoundingClientRect = () => ({ top }) as DOMRect } }
}

describe('scrollToElement', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    document.body.innerHTML = ''
  })

  it('finds the nearest scrolling ancestor and falls back to the window', () => {
    const { main, section } = setup('auto')
    expect(getScrollParent(section)).toBe(main)
    expect(getScrollParent(setup('visible').section)).toBe(window)
    expect(getScrollParent(null)).toBe(window)
  })

  it('leaves room for the sticky bar and never scrolls above the top', () => {
    const { main, section, place } = setup('auto')
    place(456)
    scrollToElement(section, 60)()
    expect(main.scrollTo).toHaveBeenLastCalledWith({ top: 440 })
    place(-500)
    scrollToElement(section, 60)()
    expect(main.scrollTo).toHaveBeenLastCalledWith({ top: 0 })
  })

  it('realigns while content loads but lets go as soon as the user acts', () => {
    const disconnect = vi.fn()
    let resize = () => {}
    vi.stubGlobal('ResizeObserver', class {
      constructor(callback: () => void) { resize = callback }
      observe() {}
      disconnect = disconnect
    })
    const { main, section, place } = setup('auto')
    place(456)
    scrollToElement(section)
    place(656)
    resize()
    expect(main.scrollTo).toHaveBeenLastCalledWith({ top: 700 })
    expect(disconnect).not.toHaveBeenCalled()
    window.dispatchEvent(new Event('wheel'))
    expect(disconnect).toHaveBeenCalledTimes(1)
  })
})
