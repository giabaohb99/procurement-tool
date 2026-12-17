import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useParams } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { SubStockRow, WarehouseSite } from '../types/warehouse-site'
import type { ScrapPick } from '../utils/scrap-selection'
import { getSubStockRowId } from '../utils/sub-stock-row'
import { DEGO_CT, makeSub } from '../utils/warehouse-site-fixture'
import { ScrapDraftDialog } from './scrap-draft-dialog'

const apiPost = vi.fn()
const onClose = vi.fn()
const onCreated = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(() => Promise.resolve({ items: [], total: 0 })),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'Mất kết nối',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

/** Hai dòng theo ví dụ mục 11.1: 4.000 vỏ chai (giá 2.000) và 120 nhãn (giá 120). */
const BOTTLE: SubStockRow = {
  product_id: 151,
  product_code: 'CHT0151',
  product_name: 'Vỏ chai 500 ml',
  brand_id: 3,
  brand_name: 'DEGO',
  unit_name: 'Cái',
  group_name: '',
  condition: 1,
  company_id: 4,
  lot_id: 31,
  lot_code: 'L2611',
  owner_type: 1,
  owner_id: 0,
  owner_name: 'Dego Organic',
  qty: 4000,
  avg_cost: 2000,
  value: 8_000_000,
  last_in_date: null,
  last_out_date: null,
}
const LABEL: SubStockRow = {
  ...BOTTLE,
  product_id: 210,
  product_code: 'NHN0210',
  product_name: 'Nhãn chai',
  brand_id: null,
  lot_id: null,
  lot_code: '',
  qty: 120,
  avg_cost: 120,
  value: 14_400,
}

const BAO_BI = DEGO_CT.subs.find((sub) => sub.id === 12) ?? DEGO_CT.subs[0]

function pick(row: SubStockRow): ScrapPick {
  return { key: getSubStockRowId(row), subId: 12, companyId: row.company_id ?? 0, row }
}

function DocProbe() {
  return <p>Phiếu {useParams().id}</p>
}

function renderDialog({
  rows = [BOTTLE, LABEL],
  showValue = true,
  site = DEGO_CT,
}: { rows?: SubStockRow[]; showValue?: boolean; site?: WarehouseSite } = {}) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={['/inventory/warehouses/10']}>
        <Routes>
          <Route
            path="/inventory/warehouses/:id"
            element={
              <ScrapDraftDialog
                site={site}
                fromSub={BAO_BI}
                companyName="Dego Organic"
                picks={rows.map(pick)}
                showValue={showValue}
                onClose={onClose}
                onCreated={onCreated}
              />
            }
          />
          <Route path="/inventory/docs/:id" element={<DocProbe />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

function totalLine(): HTMLElement {
  return screen.getByText(/^Tổng:/)
}

async function setQty(user: ReturnType<typeof userEvent.setup>, code: string, text: string) {
  const input = screen.getByLabelText(`Số chuyển hủy ${code}`)
  await user.clear(input)
  await user.type(input, text)
  await user.tab()
}

beforeEach(() => {
  apiPost.mockReset()
  onClose.mockReset()
  onCreated.mockReset()
  apiPost.mockResolvedValue({ id: 170, code: 'PC20170', doc_no: null })
})

describe('ScrapDraftDialog (phase-02 11.1)', () => {
  it('names the from sub, the first scrap sub as read-only destination, and prefills every line with its full stock', () => {
    renderDialog()
    const dialog = screen.getByRole('dialog', { name: 'Lập phiếu chuyển hủy' })
    expect(within(dialog).getByText('Dego Cần Thơ › Bao bì')).toBeInTheDocument()
    expect(within(dialog).getByText('Dego Cần Thơ › Hủy')).toBeInTheDocument()
    expect(screen.getByLabelText('Số chuyển hủy CHT0151')).toHaveValue('4.000')
    expect(screen.getByLabelText('Số chuyển hủy NHN0210')).toHaveValue('120')
    expect(screen.getAllByText('Hủy hết tồn của dòng')).toHaveLength(2)
    expect(screen.getByText(/Hàng đã vào ngăn Chờ hủy chỉ ra bằng phiếu xuất hủy kèm biên bản/)).toBeInTheDocument()
  })

  it('moves the total quantity and value with every number typed', async () => {
    const user = renderDialog()
    expect(totalLine()).toHaveTextContent('Tổng: 4.120 Cái, giá trị 8.014.400 đ')
    await setQty(user, 'CHT0151', '35')
    expect(totalLine()).toHaveTextContent('Tổng: 155 Cái, giá trị 84.400 đ')
    await setQty(user, 'NHN0210', '100')
    expect(totalLine()).toHaveTextContent('Tổng: 135 Cái, giá trị 82.000 đ')
  })

  it('drops the full-stock tag from a line once its number is below the stock', async () => {
    const user = renderDialog({ rows: [BOTTLE] })
    expect(screen.getByText('Hủy hết tồn của dòng')).toBeInTheDocument()
    await setQty(user, 'CHT0151', '35')
    expect(screen.queryByText('Hủy hết tồn của dòng')).toBeNull()
  })

  it('flags a number above the stock right on its line and sends nothing', async () => {
    const user = renderDialog()
    //  1.000 là một nghìn (dấu chấm ngăn nghìn), không phải 1.
    await setQty(user, 'NHN0210', '1.000')
    expect(screen.getByText('Vượt tồn hiện tại (120).')).toBeInTheDocument()
    await user.type(screen.getByLabelText(/Lý do/), 'Nhãn in lệch màu')
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    expect(apiPost).not.toHaveBeenCalled()
  })

  it.each([
    ['0', 'Nhập số lớn hơn 0.'],
    ['', 'Nhập số lớn hơn 0.'],
  ])('refuses %j as a scrap quantity', async (text, message) => {
    const user = renderDialog({ rows: [BOTTLE] })
    const input = screen.getByLabelText('Số chuyển hủy CHT0151')
    await user.clear(input)
    if (text) await user.type(input, text)
    expect(screen.getByText(message)).toBeInTheDocument()
    await user.type(screen.getByLabelText(/Lý do/), 'Chai móp')
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    expect(apiPost).not.toHaveBeenCalled()
  })

  it.each(['', '   '])('sends nothing without a reason (%j)', async (reason) => {
    const user = renderDialog()
    if (reason) await user.type(screen.getByLabelText(/Lý do/), reason)
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    expect(screen.getByText('Ghi lý do chuyển hủy.')).toBeInTheDocument()
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('hides every value for a viewer who cannot see prices', () => {
    renderDialog({ showValue: false })
    expect(screen.queryByRole('columnheader', { name: 'Giá trị' })).toBeNull()
    expect(totalLine()).toHaveTextContent('Tổng: 4.120 Cái')
    expect(totalLine()).not.toHaveTextContent('giá trị')
    expect(screen.queryByText(/8\.000\.000/)).toBeNull()
  })

  it('shows no value when the server sent none for any line, even to a price viewer', () => {
    renderDialog({ rows: [{ ...BOTTLE, avg_cost: null, value: null }] })
    expect(screen.queryByRole('columnheader', { name: 'Giá trị' })).toBeNull()
    expect(totalLine()).not.toHaveTextContent('giá trị')
  })

  it('writes no unit in the total when lines mix units', () => {
    renderDialog({ rows: [BOTTLE, { ...LABEL, unit_name: 'Cuộn' }] })
    expect(totalLine()).toHaveTextContent('Tổng: 4.120 (nhiều đơn vị tính)')
  })

  it('sends one draft with the exact stock-line keys, then opens the new document', async () => {
    const user = renderDialog()
    await setQty(user, 'CHT0151', '35')
    await user.type(screen.getByLabelText(/Lý do/), '  Chai móp khi bốc xếp  ')
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    const [url, payload] = apiPost.mock.calls[0]
    expect(url).toBe('/api/stock/docs/scrap-draft')
    expect(payload).toEqual({
      company_id: 4,
      from_sub_id: 12,
      to_sub_id: 16,
      doc_date: expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/),
      note: 'Chai móp khi bốc xếp',
      lines: [
        { product_id: 151, brand_id: 3, condition: 1, lot_id: 31, owner_type: 1, owner_id: 0, qty: 35 },
        { product_id: 210, brand_id: null, condition: 1, lot_id: null, owner_type: 1, owner_id: 0, qty: 120 },
      ],
    })
    expect(await screen.findByText('Phiếu 170')).toBeInTheDocument()
    expect(onCreated).toHaveBeenCalledTimes(1)
    expect(onClose).toHaveBeenCalled()
  })

  it('leaves a removed line out of the payload and the total', async () => {
    const user = renderDialog()
    await user.click(screen.getByRole('button', { name: 'Bỏ dòng NHN0210' }))
    expect(totalLine()).toHaveTextContent('Tổng: 4.000 Cái, giá trị 8.000.000 đ')
    await user.type(screen.getByLabelText(/Lý do/), 'Chai móp')
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect((apiPost.mock.calls[0][1] as { lines: unknown[] }).lines).toHaveLength(1)
  })

  it('cannot send once every line is removed', async () => {
    const user = renderDialog({ rows: [BOTTLE] })
    await user.click(screen.getByRole('button', { name: 'Bỏ dòng CHT0151' }))
    expect(screen.getByRole('button', { name: 'Lập phiếu' })).toBeDisabled()
  })

  //  Bẫy biểu mẫu thứ tư: `disabled={isPending}` chỉ đúng ở lượt vẽ sau, bấm đúp ra hai phiếu.
  it('sends a single request on a double click', async () => {
    let resolve: (value: unknown) => void = () => {}
    apiPost.mockImplementation(() => new Promise((r) => (resolve = r)))
    const user = renderDialog()
    await user.type(screen.getByLabelText(/Lý do/), 'Chai móp')
    await user.dblClick(screen.getByRole('button', { name: 'Lập phiếu' }))
    expect(apiPost).toHaveBeenCalledTimes(1)
    resolve({ id: 170, code: 'PC20170', doc_no: null })
    expect(await screen.findByText('Phiếu 170')).toBeInTheDocument()
  })

  it('does nothing when Enter is pressed in a quantity box', async () => {
    const user = renderDialog()
    await user.type(screen.getByLabelText(/Lý do/), 'Chai móp')
    await user.click(screen.getByLabelText('Số chuyển hủy CHT0151'))
    await user.keyboard('{Enter}')
    expect(apiPost).not.toHaveBeenCalled()
    expect(screen.getByRole('dialog', { name: 'Lập phiếu chuyển hủy' })).toBeInTheDocument()
  })

  it('pins a blocked-rule error to the line the server names and keeps the rest general', async () => {
    apiPost.mockRejectedValue({
      response: {
        data: {
          error: {
            code: 'stock_doc_blocked',
            details: {
              errors: [
                { rule: 7, level: 'error', message: 'Tồn đã đổi, còn 80.', line_no: 2 },
                { rule: 35, level: 'error', message: 'Kho con đi không hợp lệ.', line_no: 0 },
              ],
            },
          },
        },
      },
    })
    const user = renderDialog()
    await user.type(screen.getByLabelText(/Lý do/), 'Chai móp')
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    const labelRow = (await screen.findByText('Tồn đã đổi, còn 80.')).closest('tr')
    expect(labelRow).not.toBeNull()
    expect(within(labelRow as HTMLElement).getByText('NHN0210')).toBeInTheDocument()
    expect(screen.getByRole('alert')).toHaveTextContent('Kho con đi không hợp lệ.')
    expect(screen.queryByText('Phiếu 170')).toBeNull()
  })

  it('shows any other server error inside the dialog', async () => {
    apiPost.mockRejectedValue(new Error('network'))
    const user = renderDialog()
    await user.type(screen.getByLabelText(/Lý do/), 'Chai móp')
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Mất kết nối')
  })

  it('lets the user pick among several scrap subs, the first one by default', async () => {
    const site = { ...DEGO_CT, subs: [...DEGO_CT.subs, makeSub({ id: 17, code: 'DEGOCTH2', name: 'Hủy 2', sub_kind: 5 })] }
    const user = renderDialog({ site })
    const select = screen.getByRole('combobox', { name: 'Kho con đến' })
    expect(select).toHaveTextContent('Dego Cần Thơ › Hủy')
    await user.click(select)
    await user.click(await screen.findByRole('option', { name: 'Dego Cần Thơ › Hủy 2' }))
    await user.type(screen.getByLabelText(/Lý do/), 'Chai móp')
    await user.click(screen.getByRole('button', { name: 'Lập phiếu' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({ to_sub_id: 17 })
  })
})
