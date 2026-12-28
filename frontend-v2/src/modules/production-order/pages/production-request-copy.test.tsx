import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as RequestMock from '../api/production-request-mock'

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
const confirmMock = vi.hoisted(() => vi.fn(async (_options: { title: string; message: string }) => true))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: confirmMock }))
vi.mock('../api/data-source', () => ({ isMock: () => true }))
const flags = vi.hoisted(() => ({ noCopy: false }))
vi.mock('../api/production-request-mock', async (importOriginal) => {
  const original = await importOriginal<typeof RequestMock>()
  return {
    ...original,
    getRequest: async (id: number) => {
      const detail = await original.getRequest(id)
      return flags.noCopy ? { ...detail, actions: { ...detail.actions, can_copy: false } } : detail
    },
  }
})
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionRequestDetailPage } from './production-request-detail-page'
import { ProductionRequestFormPage } from './production-request-form-page'
import { ProductionRequestListPage } from './production-request-list-page'

const routes = appRoutes.production

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: routes.requests, element: <ProductionRequestListPage /> },
      { path: `${routes.requests}/:id/edit`, element: <ProductionRequestFormPage /> },
      { path: `${routes.requests}/:id`, element: <ProductionRequestDetailPage /> },
      { path: '*', element: <p>trang khác</p> },
    ],
    { initialEntries: [url] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, user: userEvent.setup() }
}

const stored = (id: number) => getMockDb().requests.find((row) => row.id === id)!

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  confirmMock.mockClear()
  flags.noCopy = false
})

describe('Nhân bản Yêu cầu sản xuất (plan điều 58)', () => {
  it('trang chi tiết: hỏi lại, lập yêu cầu nháp mới, mở luôn; dòng mới trống ngày thì hiện Chưa nhập', async () => {
    const before = getMockDb().requests.length
    const { router, user } = openPage(routes.requestDetail(24))
    await user.click(await screen.findByRole('button', { name: 'Nhân bản' }))
    await waitFor(() => expect(getMockDb().requests).toHaveLength(before + 1))
    const created = getMockDb().requests.at(-1)!
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.requestDetail(created.id)))
    expect(confirmMock.mock.calls[0][0]).toMatchObject({ title: 'Nhân bản yêu cầu' })
    expect(confirmMock.mock.calls[0][0].message).toContain('YCSX00024')
    expect(toasts.success).toHaveBeenCalledWith(`Đã nhân bản thành yêu cầu nháp ${created.code}`)
    expect(created.base_status).toBe(10)
    expect(created.lines).toHaveLength(stored(24).lines.length)
    expect(created.lines.every((line) => !line.need_date)).toBe(true)
    expect(await screen.findAllByText('Chưa nhập')).toHaveLength(created.lines.length)
  })

  it('trang sửa yêu cầu nhân bản: dòng trống ngày được nhắc ngay, không đợi bấm Gửi duyệt', async () => {
    stored(24).lines[1].need_date = ''
    openPage(routes.requestEdit(24))
    expect(await screen.findByText('Chưa nhập ngày')).toBeInTheDocument()
  })

  it('máy chủ không cho nhân bản (can_copy false) thì không có nút', async () => {
    flags.noCopy = true
    openPage(routes.requestDetail(24))
    await screen.findByRole('heading', { name: 'YCSX00024' })
    expect(screen.queryByRole('button', { name: 'Nhân bản' })).not.toBeInTheDocument()
  })

  it('danh sách: công tắc Nhân bản mới hiện cột Thao tác; nút của dòng lập bản nháp và mở bản đó', async () => {
    const { router, user } = openPage(routes.requests)
    await screen.findByText('YCSX00023')
    expect(screen.queryByRole('button', { name: 'Nhân bản YCSX00023' })).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Nhân bản' }))
    expect(screen.getByRole('button', { name: 'Xong' })).toHaveAttribute('aria-pressed', 'true')
    await user.click(screen.getByRole('button', { name: 'Nhân bản YCSX00023' }))
    const created = getMockDb().requests.at(-1)!
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.requestDetail(created.id)))
    expect(confirmMock.mock.calls[0][0]).toMatchObject({ title: 'Nhân bản yêu cầu' })
    expect(confirmMock.mock.calls[0][0].message).toContain('yêu cầu "YCSX00023"')
    expect(toasts.success).toHaveBeenCalledWith(`Đã nhân bản thành yêu cầu nháp ${created.code}`)
  })

  it('trang sửa: Nhân bản dòng chép dòng ngay dưới dòng gốc, lưu thành dòng mới', async () => {
    const { router, user } = openPage(routes.requestEdit(24))
    const before = stored(24).lines.length
    await user.click(await screen.findByRole('button', { name: 'Nhân bản dòng 1' }))
    const rows = screen.getAllByRole('button', { name: /^Nhân bản dòng/ })
    expect(rows).toHaveLength(before + 1)
    const firstCode = stored(24).lines[0].product_id
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.requestDetail(24)))
    const lines = stored(24).lines
    expect(lines).toHaveLength(before + 1)
    expect(lines[1].product_id).toBe(firstCode)
    expect(new Set(lines.map((line) => line.id)).size).toBe(lines.length)
    expect(within(document.body).queryByText('trang khác')).not.toBeInTheDocument()
  })
})
