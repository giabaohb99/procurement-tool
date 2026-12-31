import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true, canAccess: () => true }) }))
vi.mock('../api/data-source', () => ({ isMock: () => true, DATA_SOURCE: {} }))

import { appRoutes } from '@/shared/constants/app-routes'
import * as mockApi from '../api/production-request-mock'
import { resetMockDb } from '../mock/mock-db'
import type { ProductionRequestDetail } from '../types/production-request'
import { ProductionRequestDetailPage } from './production-request-detail-page'
import { ProductionRequestFormPage } from './production-request-form-page'

const routes = appRoutes.production
const BASE_ID = 12

/** Dòng chưa lên đơn nào: số là 0, ngày trống, như máy chủ trả trước khi duyệt. */
const NOT_ORDERED = {
  qty_ordered: '0', qty_produced: '0', qty_received: '0', qty_skipped: '0', order_count: 0, expected_date_count: 0, orders: [],
  sent_date: null, material_ready_date: null, expected_date: null, last_received_date: null,
  label_approval_text: '', packaging_survey_text: '', label_plan_text: '', semi_plan_text: '',
}
type Line = ProductionRequestDetail['lines'][number]
const STATES: Record<string, { head: Partial<ProductionRequestDetail>; editable?: boolean; line?: Partial<Line> }> = {
  nháp: { head: { status: 10, approved_at: null }, editable: true, line: NOT_ORDERED },
  'chờ duyệt': { head: { status: 20, approved_at: null }, line: NOT_ORDERED },
  'bị trả lại': { head: { status: 60, approved_at: null }, editable: true, line: NOT_ORDERED },
  'đã duyệt': { head: { status: 30, approved_at: '2026-12-20T03:00:00' }, line: NOT_ORDERED },
  'đang thực hiện': { head: { status: 40, approved_at: '2026-12-20T03:00:00' } },
  'hoàn thành': { head: { status: 50, approved_at: '2026-12-20T03:00:00' } },
  'đã hủy': { head: { status: 70, approved_at: null }, line: NOT_ORDERED },
}

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: routes.requestNew, element: <ProductionRequestFormPage /> },
      { path: `${routes.requests}/:id`, element: <ProductionRequestDetailPage /> },
    ],
    { initialEntries: [url] },
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return client
}

async function openLine() {
  fireEvent.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
  const dialog = await screen.findByRole('dialog')
  await within(dialog).findByText('Từ danh mục sản phẩm')
  return dialog
}

/** Nhóm và nhãn của chi tiết dòng. Sắp theo chữ: lúc sửa thì ô nhập đứng trước, mốc ngày xếp theo ngày. */
async function lineLabels(): Promise<string[]> {
  const dialog = await openLine()
  const texts = [
    ...[...dialog.querySelectorAll('[data-slot="label"], h3')].map((node) => node.textContent!),
    ...[...dialog.querySelectorAll('ol li')].map((node) => node.querySelector('p')!.textContent!),
    ...[...dialog.querySelectorAll('[role="progressbar"]')].map((node) => node.getAttribute('aria-label')!),
  ]
  //  *Theo từng đơn* cố ý chỉ hiện khi dòng lên từ hai đơn (plan điều 62). Đơn vị tính đổi theo mã hàng.
  return texts
    .filter((text) => text !== 'Theo từng đơn')
    .map((text) => text.replace(/ \*$/, '').replace(/^Quy cách .*/, 'Quy cách').replace(/^(Gói|Chai|Hộp|Túi|Chai, gói)$/, 'Số chai, gói').trim())
    .sort()
}

let state = STATES['nháp']
let base: ProductionRequestDetail
beforeEach(async () => {
  vi.restoreAllMocks()
  resetMockDb()
  localStorage.clear()
  base = await mockApi.getRequest(BASE_ID)
  vi.spyOn(mockApi, 'getRequest').mockImplementation(async () => ({
    ...base,
    ...state.head,
    actions: { ...base.actions, can_edit: Boolean(state.editable) },
    lines: base.lines.map((line) => ({ ...line, ...state.line })),
  }))
})

describe('Chi tiết dòng của Yêu cầu sản xuất (plan điều 74)', () => {
  it('trang tạo và mọi trạng thái: cùng nhóm, cùng nhãn', async () => {
    openPage(routes.requestNew)
    const seen: Record<string, string[]> = { 'trang tạo': await lineLabels() }
    for (const [name, next] of Object.entries(STATES)) {
      cleanup()
      state = next
      openPage(routes.requestDetail(BASE_ID))
      seen[name] = await lineLabels()
    }
    for (const [name, labels] of Object.entries(seen)) expect(labels, name).toEqual(seen['đang thực hiện'])
    for (const label of ['Thời gian', 'Tiến độ', 'NCC duyệt nhãn', 'Đã dự trù BTP', 'Còn chờ lên đơn', 'Đã bỏ, không lên đơn', 'Số ngày sản xuất']) {
      expect(seen['nháp']).toContain(label)
    }
    //  Mở lần lượt nhiều trang nên cần lâu hơn giờ mặc định khi máy đang nặng.
  }, 30_000)

  it('nháp: ngày ghi Chưa lên đơn, số là 0', async () => {
    state = STATES['nháp']
    openPage(routes.requestDetail(BASE_ID))
    const dialog = await openLine()
    const timeline = within(dialog).getByRole('region', { name: 'Thời gian' })
    expect(within(timeline).getAllByText('Chưa lên đơn')).toHaveLength(4)
    expect(within(dialog).getByRole('progressbar', { name: 'Đã lên đơn' })).toHaveAttribute('aria-valuenow', '0')
    expect(within(dialog).getByText('Còn chờ lên đơn').parentElement).toHaveTextContent('Chưa duyệt')
  })

  it('câu khóa trong hộp đúng bằng câu đầu trang: chờ duyệt, đã duyệt chưa lên đơn, đã lên đơn', async () => {
    for (const [name, text] of [
      ['chờ duyệt', /Đang chờ duyệt nên khóa/],
      ['đã duyệt', /Chưa lên đơn nên Trưởng phòng Kinh doanh trả lại được để sửa/],
      ['đang thực hiện', /Đã lên đơn nên khóa.*Trao đổi, Sản xuất sửa trên đơn hàng/],
    ] as const) {
      cleanup()
      state = STATES[name]
      openPage(routes.requestDetail(BASE_ID))
      const dialog = await openLine()
      expect(within(dialog).getByText(text), name).toBeInTheDocument()
      expect(screen.getByRole('note', { hidden: true })).toHaveTextContent(text)
    }
  }, 30_000)

  it('đang gõ trong hộp mà trang tải lại: chữ vẫn còn', async () => {
    state = STATES['nháp']
    const client = openPage(routes.requestDetail(BASE_ID))
    const dialog = await openLine()
    fireEvent.change(within(dialog).getByLabelText('Yêu cầu khác'), { target: { value: 'dán tem phụ' } })
    const calls = vi.mocked(mockApi.getRequest).mock.calls.length
    base = { ...base, content_version: 99, lines: base.lines.map((line) => ({ ...line, note: 'chữ của máy chủ' })) }
    await act(() => client.invalidateQueries())
    await waitFor(() => expect(vi.mocked(mockApi.getRequest).mock.calls.length).toBeGreaterThan(calls))
    expect(within(dialog).getByLabelText('Yêu cầu khác')).toHaveValue('dán tem phụ')
  })
})
