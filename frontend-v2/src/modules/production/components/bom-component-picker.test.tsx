import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomComponentPicker } from './bom-component-picker'

const state = vi.hoisted(() => ({ perms: new Set(['product.read']), products: [] as unknown[], keywords: [] as string[], enabled: [] as boolean[], roles: [] as (string | undefined)[], loadMore: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../hooks/use-bom-component-search', () => ({
  useBomComponentSearch: (keyword: string, enabled: boolean, browseRoles?: string) => {
    state.roles.push(browseRoles)
    state.keywords.push(keyword)
    state.enabled.push(enabled)
    return { products: state.products, searchedFor: keyword.trim(), isFetching: false, isLoadingMore: false, isError: false, loadMore: state.loadMore }
  },
}))

const open = () => fireEvent.click(screen.getByRole('combobox', { name: 'Mã thành phần' }))
const renderPicker = (onPick = vi.fn(), value: number | null = 5) => {
  render(<BomComponentPicker ariaLabel="Mã thành phần" value={value} currentLabel={value ? 'NL-5 · Nguyên liệu năm' : ''} onPick={onPick} />)
  return onPick
}

beforeEach(() => {
  state.perms = new Set(['product.read'])
  state.products = []
  state.keywords = []
  state.enabled = []
  state.roles = []
  state.loadMore.mockReset()
})

describe('BomComponentPicker', () => {
  //  Lỗi thật (rà mã B2): bấm lại đúng mã đang chọn thì `find` trong kết quả tìm trượt (mã hiện tại không nằm trong kết quả), ra `null` và XÓA mã + ghim.
  it('clicking the CURRENT component again changes nothing (does not clear it)', () => {
    const onPick = renderPicker()
    open()
    fireEvent.click(screen.getByRole('button', { name: /NL-5 · Nguyên liệu năm/ }))
    expect(onPick).not.toHaveBeenCalled()
  })

  it('picking another component from the results hands over that product', () => {
    state.products = [{ id: 9, code: 'NL-9', name: 'Chín', unit: 'kg', item_role_label: 'Nguyên liệu' }]
    const onPick = renderPicker()
    open()
    fireEvent.click(screen.getByRole('button', { name: /NL-9 · Chín/ }))
    expect(onPick).toHaveBeenCalledWith(expect.objectContaining({ id: 9, code: 'NL-9' }))
  })

  it('the clear button (empty value) clears the component', () => {
    const onPick = renderPicker()
    fireEvent.click(screen.getByRole('button', { name: /xóa|clear/i }) ?? screen.getByLabelText(/xóa/i))
    expect(onPick).toHaveBeenCalledWith(null)
  })

  it('opening the picker lists codes right away, without typing, and only then asks the server', () => {
    state.products = [{ id: 9, code: 'NL-9', name: 'Chín', unit: 'kg', item_role_label: 'Nguyên liệu' }]
    render(<BomComponentPicker ariaLabel="Mã thành phần" value={null} currentLabel="" onPick={vi.fn()} browseRoles="2" />)
    expect(state.enabled.at(-1)).toBe(false)
    open()
    expect(state.enabled.at(-1)).toBe(true)
    expect(state.roles.at(-1)).toBe('2')
    expect(screen.getByRole('button', { name: /NL-9 · Chín/ })).toBeInTheDocument()
  })

  it('scrolling to the end of the list asks for more codes', () => {
    state.products = [{ id: 9, code: 'NL-9', name: 'Chín' }]
    renderPicker()
    open()
    fireEvent.scroll(screen.getByRole('button', { name: /NL-9/ }).parentElement as HTMLElement)
    expect(state.loadMore).toHaveBeenCalled()
  })

  //  Máy chủ khớp cả tên thương mại; ô chọn lọc lại theo nhãn thì mã đúng bị giấu mất.
  it('keeps server matches whose label does not contain the typed words', () => {
    state.products = [{ id: 9, code: 'NL-9', name: 'Chín' }]
    renderPicker()
    open()
    fireEvent.change(screen.getByPlaceholderText(/Tìm mã hoặc tên/), { target: { value: 'ten thuong mai' } })
    expect(screen.getByRole('button', { name: /NL-9 · Chín/ })).toBeInTheDocument()
  })

  it('without product.read the picker is disabled with a clear reason and never searches', () => {
    state.perms = new Set()
    renderPicker()
    expect(screen.getByRole('combobox', { name: 'Mã thành phần' })).toBeDisabled()
    expect(state.enabled.every((e) => e === false)).toBe(true)
  })
})
