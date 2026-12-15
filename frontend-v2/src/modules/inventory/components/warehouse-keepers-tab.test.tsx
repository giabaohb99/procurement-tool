import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as Api from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'

import type { WarehouseKeeper } from '../types/warehouse-site'
import { WarehouseKeepersTab } from './warehouse-keepers-tab'

/**
 * Bảng thủ kho theo kho vật lý (bao-CR-810 cụm b): đường `/api/stock/sites/{id}/keepers`, dòng gán cũ ở kho con ghi rõ kho con,
 * câu lỗi 400 của máy chủ hiện nguyên văn, nút theo `role.write`. Mock ở `@/core/api`, giữ `extractErrorMessage` thật.
 */
const apiGet = vi.fn()
const apiPost = vi.fn()
const apiDelete = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', async (importOriginal) => ({
  ...(await importOriginal<typeof Api>()),
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiDelete: (...args: unknown[]) => apiDelete(...args),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
  }),
}))
vi.mock('../hooks/use-stock-catalog', () => ({
  useUserSearch: () => ({
    data: { items: [{ id: 7, full_name: 'Thủ kho Giả', username: 'tk', code: 'TK01' }] },
  }),
  useStockCompanies: () => ({ data: { items: [{ id: 3, name: 'Công ty C' }] } }),
}))
vi.mock('@/shared/ui/search-select', () => ({
  SearchSelect: ({
    id,
    value,
    onChange,
    options,
  }: {
    id?: string
    value: string
    onChange: (v: string) => void
    options: { value: string; label: string }[]
  }) => (
    <select id={id} aria-label={id} value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="">--</option>
      {options.map((o) => (
        <option key={o.value} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>
  ),
}))

const ROWS: WarehouseKeeper[] = [
  {
    id: 5,
    warehouse_id: 10,
    warehouse_name: 'Dego Cần Thơ',
    user_id: 7,
    user_name: 'Thủ kho Giả',
    company_id: null,
    company_name: 'Mọi công ty',
    note: '',
  },
  {
    id: 6,
    warehouse_id: 12,
    warehouse_name: 'Chờ kiểm',
    user_id: 8,
    user_name: 'Thủ kho Cũ',
    company_id: 1,
    company_name: 'Công ty A',
    note: 'gán từ trước',
  },
]

function renderTab() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  })
  const view = render(
    <QueryClientProvider client={client}>
      <WarehouseKeepersTab warehouse={{ id: 10, code: 'DEGOCT' }} />
      <ConfirmDialogHost />
    </QueryClientProvider>,
  )
  return { ...view, client }
}

beforeEach(() => {
  apiGet.mockReset().mockResolvedValue(ROWS)
  apiPost.mockReset().mockResolvedValue(ROWS)
  apiDelete.mockReset().mockResolvedValue(ROWS.slice(0, 1))
  granted = new Set(['role.read', 'role.write', 'user.read', 'company.read'])
})

describe('WarehouseKeepersTab (keepers by physical site)', () => {
  it('reads the site route and names the sub-warehouse of an old row', async () => {
    renderTab()
    expect(await screen.findByText('Kho con Chờ kiểm (dòng gán cũ)')).toBeInTheDocument()
    expect(screen.getByText('Cả kho (mọi kho con)')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith('/api/stock/sites/10/keepers')
    expect(apiGet.mock.calls.some(([url]) => String(url).startsWith('/api/warehouses/'))).toBe(
      false,
    )
  })

  it('assigns on the site route, silently, and shows the server 400 sentence word for word', async () => {
    const user = userEvent.setup()
    apiPost.mockRejectedValueOnce({
      response: {
        status: 400,
        data: {
          success: false,
          error: { code: '400', message: 'Kho tổng không gán thủ kho được' },
        },
      },
    })
    renderTab()
    await screen.findByText('Thủ kho Cũ')
    await user.selectOptions(screen.getByLabelText('keeper-user'), '7')
    await user.click(screen.getByRole('button', { name: 'Gán thủ kho' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Kho tổng không gán thủ kho được')
    expect(apiPost).toHaveBeenCalledWith(
      '/api/stock/sites/10/keepers',
      { user_id: 7, company_id: null, note: '' },
      expect.objectContaining({ _silent: true }),
    )

    await user.click(screen.getByRole('button', { name: 'Gán thủ kho' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(2))
    await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument())
  })

  it('shows the 409 sentence (still assigned at a sub-warehouse) word for word and clears it once the user changes a select', async () => {
    const user = userEvent.setup()
    apiPost.mockRejectedValueOnce({
      response: {
        status: 409,
        data: {
          success: false,
          error: { code: '409', message: 'Người này đã được gán ở kho con Chờ kiểm (DEGOCT-CK): gỡ ở đó trước hoặc chạy script dời dòng gán lên kho vật lý' },
        },
      },
    })
    renderTab()
    await screen.findByText('Thủ kho Cũ')
    await user.selectOptions(screen.getByLabelText('keeper-user'), '7')
    await user.click(screen.getByRole('button', { name: 'Gán thủ kho' }))
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Người này đã được gán ở kho con Chờ kiểm (DEGOCT-CK): gỡ ở đó trước hoặc chạy script dời dòng gán lên kho vật lý',
    )

    await user.selectOptions(screen.getByLabelText('keeper-user'), '')
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('clears the error sentence when the company select changes too', async () => {
    const user = userEvent.setup()
    apiPost.mockRejectedValueOnce({
      response: { status: 400, data: { success: false, error: { code: '400', message: 'Kho tổng không gán thủ kho được' } } },
    })
    renderTab()
    await screen.findByText('Thủ kho Cũ')
    await user.selectOptions(screen.getByLabelText('keeper-user'), '7')
    await user.click(screen.getByRole('button', { name: 'Gán thủ kho' }))
    expect(await screen.findByRole('alert')).toBeInTheDocument()

    await user.selectOptions(screen.getByLabelText('keeper-company'), '3')
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('redraws the table from the list the assign call returns, without a second read', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValueOnce([
      ...ROWS,
      {
        id: 9,
        warehouse_id: 10,
        warehouse_name: 'Dego Cần Thơ',
        user_id: 7,
        user_name: 'Thủ kho Giả',
        company_id: 2,
        company_name: 'Công ty B',
        note: 'ca đêm',
      },
    ])
    const { client } = renderTab()
    const invalidate = vi.spyOn(client, 'invalidateQueries')
    await screen.findByText('Thủ kho Cũ')
    expect(screen.queryByText('Công ty B')).not.toBeInTheDocument()
    await user.selectOptions(screen.getByLabelText('keeper-user'), '7')
    await user.click(screen.getByRole('button', { name: 'Gán thủ kho' }))
    expect(await screen.findByText('Công ty B')).toBeInTheDocument()
    expect(screen.getByText('ca đêm')).toBeInTheDocument()
    expect(apiGet.mock.calls.filter(([url]) => url === '/api/stock/sites/10/keepers')).toHaveLength(1)
    //  Màn nhận hàng theo ĐMH lọc theo kho của thủ kho: gán xong phải làm mới cả nhóm đó.
    expect(invalidate).toHaveBeenCalledWith({ queryKey: queryKeys.inventory.receivingAll() })
  })

  it('has no per-row action column (D16): no Thao tác header, no button inside the rows', async () => {
    renderTab()
    await screen.findByText('Thủ kho Cũ')
    expect(screen.queryByRole('columnheader', { name: /Thao tác/ })).not.toBeInTheDocument()
    for (const row of screen.getAllByRole('row').slice(1)) {
      expect(within(row).queryByRole('button')).not.toBeInTheDocument()
    }
  })

  it('removes an old sub-warehouse row: click the row, then the header button, then confirm', async () => {
    const user = userEvent.setup()
    renderTab()
    expect(await screen.findByText('Bấm vào một dòng để chọn thủ kho cần gỡ khỏi kho.')).toBeInTheDocument()
    await user.click(screen.getByText('Thủ kho Cũ'))
    await user.click(screen.getByRole('button', { name: 'Gỡ Thủ kho Cũ khỏi kho' }))
    const dialog = await screen.findByRole('alertdialog')
    expect(within(dialog).getByText('Gỡ Thủ kho Cũ khỏi kho DEGOCT?')).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Gỡ' }))
    await waitFor(() => expect(apiDelete).toHaveBeenCalledWith('/api/stock/sites/10/keepers/6'))
    //  Dòng đã gỡ biến khỏi bảng nên thanh chọn quay về câu gợi ý, không treo nút Gỡ cho một dòng không còn.
    expect(await screen.findByText('Bấm vào một dòng để chọn thủ kho cần gỡ khỏi kho.')).toBeInTheDocument()
  })

  it('selects a row with the keyboard (Enter) and a second click unselects it', async () => {
    const user = userEvent.setup()
    renderTab()
    await screen.findByText('Thủ kho Cũ')
    //  Tên này cũng nằm trong ô chọn tài khoản của biểu mẫu gán: tìm đúng DÒNG của bảng.
    const row = screen.getAllByRole('row').find((r) => r.textContent?.includes('Thủ kho Giả'))
    expect(row).toHaveAttribute('tabindex', '0')
    row?.focus()
    await user.keyboard('{Enter}')
    expect(screen.getByRole('button', { name: 'Gỡ Thủ kho Giả khỏi kho' })).toBeInTheDocument()
    if (row) await user.click(within(row).getByText('Thủ kho Giả'))
    expect(screen.queryByRole('button', { name: /^Gỡ .* khỏi kho$/ })).not.toBeInTheDocument()
  })

  it('cancelling the confirm sends nothing; a double click on Gỡ opens one dialog and sends one request', async () => {
    const user = userEvent.setup()
    renderTab()
    await user.click(await screen.findByText('Thủ kho Cũ'))
    await user.click(screen.getByRole('button', { name: 'Gỡ Thủ kho Cũ khỏi kho' }))
    await user.click(within(await screen.findByRole('alertdialog')).getByRole('button', { name: 'Hủy' }))
    await waitFor(() => expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument())
    expect(apiDelete).not.toHaveBeenCalled()

    //  Hai cú bấm trong cùng một tick (trước khi hộp xác nhận kịp phủ màn): chỉ một hộp, một request.
    const removeButton = screen.getByRole('button', { name: 'Gỡ Thủ kho Cũ khỏi kho' })
    fireEvent.click(removeButton)
    fireEvent.click(removeButton)
    await user.click(within(await screen.findByRole('alertdialog')).getByRole('button', { name: 'Gỡ' }))
    await waitFor(() => expect(apiDelete).toHaveBeenCalledTimes(1))
  })

  it('role.read only: lists keepers, rows are not selectable, no assign form or remove button', async () => {
    const user = userEvent.setup()
    granted = new Set(['role.read'])
    renderTab()
    await user.click(await screen.findByText('Thủ kho Cũ'))
    expect(screen.queryByRole('button', { name: 'Gán thủ kho' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Gỡ / })).not.toBeInTheDocument()
    expect(screen.queryByText('Bấm vào một dòng để chọn thủ kho cần gỡ khỏi kho.')).not.toBeInTheDocument()
    expect(screen.getByText('Thủ kho Cũ').closest('tr')).not.toHaveAttribute('tabindex')
  })

  it('does not call the keepers route without role.read', () => {
    granted = new Set()
    renderTab()
    expect(apiGet).not.toHaveBeenCalled()
  })
})
