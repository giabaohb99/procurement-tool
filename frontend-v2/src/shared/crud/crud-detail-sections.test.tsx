import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, Link, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { scrollToElement } from '@/shared/utils/scroll-to-element'
import { CrudDetailPage } from './crud-detail-page'
import type { CrudConfig, CrudRecord } from './types'

const state = vi.hoisted(() => ({ confirm: vi.fn(), stockMounted: vi.fn() }))

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(async () => ({ id: 5, code: 'A', name: 'Mã thử' })),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true, canAny: () => true }) }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: state.confirm }))
vi.mock('@/shared/utils/scroll-to-element', () => ({ scrollToElement: vi.fn(() => () => undefined) }))

interface Row extends CrudRecord {
  id: number
  code: string
  name: string
}

function Stock() {
  state.stockMounted()
  return <div>nội dung tồn</div>
}

const CONFIG: CrudConfig<Row> = {
  entity: 'product',
  title: 'Sản phẩm',
  unitLabel: 'sản phẩm',
  apiPath: '/api/products',
  storageKey: 'test.sections',
  columns: [],
  listRoute: '/p',
  detailRoute: (id) => `/p/${id}`,
  hideActivity: true,
  formFields: [{ name: 'name', label: 'Tên', required: true }],
  chipsSuffix: () => <Link to="?tab=stock">Tới tồn</Link>,
  tabs: [
    { key: 'bom', label: 'Định mức', render: () => <div>nội dung định mức</div> },
    { key: 'history', label: 'Lịch sử', render: () => null },
    { key: 'buy', label: 'Mua hàng', sectionOf: 'history', defaultOpen: true, render: () => <div>nội dung mua</div> },
    { key: 'stock', label: 'Tồn kho', sectionOf: 'info', summary: () => '12 cái', render: () => <Stock /> },
    { key: 'log', label: 'Nơi dùng', sectionOf: 'info', render: (_r, { formDirty }) => <div>{formDirty ? 'đang sửa' : 'sạch'}</div> },
  ],
}

function renderPage(url = '/p/5') {
  const router = createMemoryRouter(
    [{ path: '/p/:id', element: <CrudDetailPage config={CONFIG} /> }, { path: '/p', element: <div>danh sách</div> }],
    { initialEntries: [url] },
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const view = render(<QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>)
  return { router, ...view }
}
const head = (name: RegExp) => screen.findByRole('button', { name })

describe('CrudDetailPage with collapsible sections inside tabs', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('starts with the info section open; a closed one shows its summary and does not load', async () => {
    renderPage()
    expect(await head(/^Thông tin/)).toHaveAttribute('aria-expanded', 'true')
    expect(await head(/Tồn kho.*12 cái/)).toHaveAttribute('aria-expanded', 'false')
    expect(state.stockMounted).not.toHaveBeenCalled()
    expect(screen.getAllByRole('tab').map((t) => t.textContent)).toEqual(['Thông tin', 'Định mức', 'Lịch sử'])
  })

  it('opens several sections at once, records the last one in the address and does not scroll on the user', async () => {
    const { router } = renderPage()
    await userEvent.click(await head(/Tồn kho/))
    expect(router.state.location.search).toBe('?tab=stock')
    await userEvent.click(await head(/Nơi dùng/))
    expect(screen.getByText('nội dung tồn')).toBeInTheDocument()
    expect(screen.getByText('sạch')).toBeInTheDocument()
    await userEvent.click(await head(/Nơi dùng/))
    expect(router.state.location.search).toBe('')
    expect(scrollToElement).not.toHaveBeenCalled()
  })

  it('opens and scrolls to the section named in an old ?tab= link, again when the same link is clicked twice', async () => {
    renderPage('/p/5?tab=stock')
    expect(await screen.findByText('nội dung tồn')).toBeInTheDocument()
    expect(scrollToElement).toHaveBeenCalledTimes(1)
    await userEvent.click(screen.getByRole('link', { name: 'Tới tồn' }))
    await waitFor(() => expect(scrollToElement).toHaveBeenCalledTimes(2))
  })

  it('still scrolls on a link after the user opened a section by hand', async () => {
    renderPage()
    await userEvent.click(await head(/Nơi dùng/))
    await userEvent.click(screen.getByRole('link', { name: 'Tới tồn' }))
    await waitFor(() => expect(scrollToElement).toHaveBeenCalledTimes(1))
  })

  it('does not scroll when only another parameter changes', async () => {
    const { router } = renderPage('/p/5?tab=stock')
    await screen.findByText('nội dung tồn')
    await router.navigate('/p/5?tab=stock&wu=9')
    expect(scrollToElement).toHaveBeenCalledTimes(1)
  })

  it('ignores an unknown section in the address', async () => {
    renderPage('/p/5?tab=khong-co')
    expect(await head(/^Thông tin/)).toHaveAttribute('aria-expanded', 'true')
    expect(scrollToElement).not.toHaveBeenCalled()
  })

  it('remembers which sections were open', async () => {
    const first = renderPage()
    await userEvent.click(await head(/Tồn kho/))
    first.unmount()
    renderPage()
    expect(await head(/Tồn kho/)).toHaveAttribute('aria-expanded', 'true')
    expect(await head(/Nơi dùng/)).toHaveAttribute('aria-expanded', 'false')
  })

  it('opens the hosting tab for a link into one of its sections', async () => {
    renderPage('/p/5?tab=buy')
    expect(await screen.findByText('nội dung mua')).toBeInTheDocument()
    expect(screen.getByRole('tab', { name: 'Lịch sử' })).toHaveAttribute('aria-selected', 'true')
    expect(scrollToElement).toHaveBeenCalledTimes(1)
  })

  it('returns the address to the hosting tab when its section is folded', async () => {
    const { router } = renderPage('/p/5?tab=buy')
    await userEvent.click(await head(/Mua hàng/))
    expect(router.state.location.search).toBe('?tab=history')
    expect(screen.getByRole('tab', { name: 'Lịch sử' })).toHaveAttribute('aria-selected', 'true')
  })

  it('does not load remembered sections of the info tab while another tab is showing', async () => {
    localStorage.setItem('erp.section.crud.product.stock', '1')
    renderPage('/p/5?tab=bom')
    expect(await screen.findByText('nội dung định mức')).toBeInTheDocument()
    expect(state.stockMounted).not.toHaveBeenCalled()
  })

  it('keeps typed text across tabs and saving from another tab jumps back to the wrong field', async () => {
    const { router } = renderPage()
    await userEvent.clear(await screen.findByRole('textbox', { name: /Tên/ }))
    await userEvent.click(screen.getByRole('tab', { name: 'Định mức' }))
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(screen.getByRole('tab', { name: 'Thông tin' })).toHaveAttribute('aria-selected', 'true'))
    expect(router.state.location.search).toBe('')
    expect(screen.getByRole('textbox', { name: /Tên/ })).toHaveValue('')
  })

  it('keeps typed text when the info section is folded, and reopens it when saving finds a wrong field', async () => {
    renderPage()
    const input = await screen.findByRole('textbox', { name: /Tên/ })
    await userEvent.clear(input)
    await userEvent.click(await head(/^Thông tin/))
    expect(await head(/^Thông tin/)).toHaveAttribute('aria-expanded', 'false')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(async () => expect(await head(/^Thông tin/)).toHaveAttribute('aria-expanded', 'true'))
    expect(screen.getByRole('textbox', { name: /Tên/ })).toHaveValue('')
  })

  it('asks before leaving with unsaved text, but not when opening another section', async () => {
    state.confirm.mockResolvedValue(false)
    const { router } = renderPage()
    await userEvent.type(await screen.findByRole('textbox', { name: /Tên/ }), 'x')
    await userEvent.click(await head(/Nơi dùng/))
    expect(screen.getByText('đang sửa')).toBeInTheDocument()
    expect(state.confirm).not.toHaveBeenCalled()
    await userEvent.click(screen.getByRole('link', { name: /Danh sách/ }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalledTimes(1))
    expect(router.state.location.pathname).toBe('/p/5')
  })
})
