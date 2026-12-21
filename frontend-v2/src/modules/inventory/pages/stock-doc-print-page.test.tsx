import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import {
  makeCell,
  makeLine,
  makePrint,
  makeSheet,
  makeTransitPair,
} from '../components/print/stock-print-fixture'
import type { StockDocPrint } from '../components/print/stock-print-types'
import { StockDocPrintPage } from './stock-doc-print-page'

const api = vi.hoisted(() => ({ apiGet: vi.fn() }))
vi.mock('@/core/api', () => ({ apiGet: api.apiGet }))

let payload: StockDocPrint

function renderAt(url: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const user = userEvent.setup()
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[url]}>
        <Routes>
          <Route path="/print/stock-doc/:id" element={<StockDocPrintPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return user
}

function sheetOf(key: string) {
  return document.querySelector(`[data-sheet="${key}"]`) as HTMLElement
}

function headersOf(sheet: HTMLElement) {
  return within(sheet)
    .getAllByRole('columnheader')
    .map((th) => th.textContent)
}

beforeEach(() => {
  api.apiGet.mockReset()
  api.apiGet.mockImplementation((_url: string, config?: { params?: Record<string, unknown> }) => {
    const showValue = config?.params?.show_value
    if (showValue === undefined) return Promise.resolve(payload)
    return Promise.resolve({ ...payload, show_value: showValue })
  })
})

describe('StockDocPrintPage, đầu trang và bộ hai tờ (mẫu 6)', () => {
  beforeEach(() => {
    payload = makeTransitPair()
  })

  it('prints the company header like the PO print, without any Đơn vị line', async () => {
    renderAt('/print/stock-doc/5')
    const issue = await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    expect(within(issue).getByText('CÔNG TY TNHH DEGO MẪU')).toBeInTheDocument()
    expect(within(issue).getByText('Địa chỉ: Khu công nghiệp A, Cần Thơ')).toBeInTheDocument()
    expect(within(issue).getByText('Mã số thuế: 1800000000')).toBeInTheDocument()
    expect(document.body.textContent).not.toMatch(/Đơn vị:/)
    expect(api.apiGet).toHaveBeenCalledWith('/api/stock/docs/5/print', { params: {} })
  })

  it('drops the tax code line when the company has none', async () => {
    payload = makeTransitPair({ company: { name: 'CÔNG TY B', address: 'Hà Nội', tax_code: '' } })
    renderAt('/print/stock-doc/5')
    await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    expect(screen.queryByText(/Mã số thuế/)).toBeNull()
  })

  it('renders two sheets with a page break after the first one only, and the brand column', async () => {
    renderAt('/print/stock-doc/5')
    await screen.findByRole('article', { name: 'PHIẾU NHẬP KHO' })
    expect(sheetOf('issue')).toHaveClass('stock-print-sheet--break')
    expect(sheetOf('receipt')).not.toHaveClass('stock-print-sheet--break')
    expect(headersOf(sheetOf('issue'))).toContain('Thương hiệu')
    expect(within(sheetOf('receipt')).getAllByText('DEGO → IDA')).toHaveLength(1)
    expect(headersOf(sheetOf('receipt'))).toEqual(
      expect.arrayContaining(['SL thực xuất', 'Nhận dùng được', 'Nhận lỗi', 'Chênh lệch', 'Xử lý phần thiếu']),
    )
  })

  it('prints five signature cells without a time under any name', async () => {
    renderAt('/print/stock-doc/5')
    const issue = await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    const cells = issue.querySelectorAll('[data-cell]')
    expect(Array.from(cells, (cell) => cell.querySelector('b')?.textContent)).toEqual([
      'Người lập',
      'Thủ kho xuất',
      'Thủ kho nhập',
      'Kế toán',
      'Trưởng bộ phận',
    ])
    //  Chủ dự án chốt 16/12/2026: dưới chữ ký chỉ có họ tên, không in giờ xác nhận.
    Array.from(cells).forEach((cell) => expect(cell.textContent).not.toMatch(/\d{2}:\d{2}/))
    expect(within(issue).getByAltText('Chữ ký Thủ kho xuất')).toBeInTheDocument()
  })

  it('prints the travel-copy line at the foot of each sheet', async () => {
    payload = makeTransitPair({
      doc: { ...makeTransitPair().doc, copy_kind: 2 },
      sheets: makeTransitPair().sheets.map((sheet) => ({
        ...sheet,
        footer_line: 'Bản đi đường, in lúc xuất kho; bản lưu là bản in sau khi nhận hàng',
      })),
    })
    renderAt('/print/stock-doc/5?mau=tax')
    await screen.findByRole('article', { name: 'PHIẾU NHẬP KHO' })
    expect(screen.getAllByText(/^Bản đi đường/)).toHaveLength(2)
    expect(within(sheetOf('receipt')).getByText('Ngày ..... tháng ..... năm 20.....')).toBeInTheDocument()
  })

  it('price switch defaults off for the pair; turning it on asks the server with show_value', async () => {
    const user = renderAt('/print/stock-doc/5')
    await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    const toggle = screen.getByRole('checkbox', { name: 'In giá' })
    expect(toggle).not.toBeChecked()
    expect(headersOf(sheetOf('issue'))).not.toContain('Thành tiền')
    await user.click(toggle)
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/stock/docs/5/print', { params: { show_value: true } })
    expect(await screen.findAllByRole('columnheader', { name: 'Thành tiền' })).toHaveLength(2)
  })

  it('has no price switch and no money columns for a reader without stock value rights', async () => {
    payload = makePrint({ value_toggle: { allowed: false, default_on: true }, show_value: false })
    renderAt('/print/stock-doc/5')
    await screen.findByRole('article', { name: 'PHIẾU KHO' })
    expect(screen.queryByRole('checkbox', { name: 'In giá' })).toBeNull()
    expect(screen.queryByRole('columnheader', { name: 'Đơn giá' })).toBeNull()
    expect(screen.queryByText(/viết bằng chữ/)).toBeNull()
  })
})

describe('StockDocPrintPage, ba chế độ (mục 13.3)', () => {
  beforeEach(() => {
    payload = makeTransitPair()
  })

  it('signed: names and signature images printed', async () => {
    renderAt('/print/stock-doc/5')
    const issue = await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    expect(within(issue).getByText('Nguyễn Văn An')).toBeInTheDocument()
    expect(within(issue).getAllByText('Phạm Thu Hà').length).toBeGreaterThan(1)
  })

  it('unsigned: cells empty, people lines and line notes still printed', async () => {
    renderAt('/print/stock-doc/5?mau=normal-unsigned')
    const issue = await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    expect(within(issue).queryByText('Nguyễn Văn An')).toBeNull()
    expect(within(issue).queryByRole('img')).toBeNull()
    expect(within(issue).getByText('Phạm Thu Hà')).toBeInTheDocument()
    expect(within(issue).getByText('Dư 5% hao nhãn')).toBeInTheDocument()
    expect(within(sheetOf('receipt')).getByText(/nhận: PC20151/)).toBeInTheDocument()
  })

  it('tax: people lines, notes, sub-doc numbers and the shortage column removed', async () => {
    renderAt('/print/stock-doc/5?mau=tax')
    const receipt = await screen.findByRole('article', { name: 'PHIẾU NHẬP KHO' })
    expect(within(receipt).queryByText('Phạm Thu Hà')).toBeNull()
    expect(within(receipt).getByText('Người lập:')).toBeInTheDocument()
    expect(within(receipt).queryByText('20 vỏ vỡ khi dỡ hàng')).toBeNull()
    expect(within(receipt).queryByText(/Lúc nhận/)).toBeNull()
    expect(within(receipt).getByText('PC20140')).toBeInTheDocument()
    expect(within(receipt).queryByText(/nhận: PC20151/)).toBeNull()
    expect(within(receipt).queryByText(/chuyến PC20140/)).toBeNull()
    expect(headersOf(receipt)).not.toContain('Xử lý phần thiếu')
    expect(within(receipt).getByText('Lê Văn Sáu')).toBeInTheDocument()
  })

  it('switching the template choice writes template and mau to the URL and refetches', async () => {
    const user = renderAt('/print/stock-doc/5')
    await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    await user.click(screen.getByRole('combobox', { name: 'Mẫu in' }))
    await user.click(await screen.findByRole('option', { name: 'Phiếu đề nghị chuyển kho · Mẫu thuế' }))
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/stock/docs/5/print', { params: { template: 3 } })
  })

  it('changing only the mode of the same template keeps the price switch the user turned on', async () => {
    const user = renderAt('/print/stock-doc/5')
    await screen.findByRole('article', { name: 'PHIẾU XUẤT KHO' })
    await user.click(screen.getByRole('checkbox', { name: 'In giá' }))
    expect(screen.getByRole('checkbox', { name: 'In giá' })).toBeChecked()
    await user.click(screen.getByRole('combobox', { name: 'Mẫu in' }))
    await user.click(await screen.findByRole('option', { name: /^Bộ phiếu.*không chữ ký$/ }))
    expect(screen.getByRole('checkbox', { name: 'In giá' })).toBeChecked()
    expect(api.apiGet).toHaveBeenLastCalledWith('/api/stock/docs/5/print', { params: { show_value: true } })
  })
})

describe('StockDocPrintPage, từng mẫu (mục 13.7)', () => {
  it('template 1 draft: NHÁP mark, receiver block, blank actual quantity', async () => {
    payload = makePrint({
      template: 1,
      templates: [1, 4, 5, 8],
      doc: {
        ...makePrint().doc,
        code: 'PX20160',
        is_draft: true,
        reason_name: 'Xuất mẫu thử',
        note: 'Mẫu chào khách hội chợ',
        receiver_name: 'Đỗ Thị Mai',
        delivery_address: 'Văn phòng Hồ Chí Minh',
      },
      from_label: 'DEGOCT › Thành phẩm',
      sheets: [
        makeSheet({
          title: 'PHIẾU ĐỀ NGHỊ XUẤT KHO',
          columns: ['no', 'product_name', 'product_code', 'unit_name', 'qty_requested', 'qty', 'unit_cost', 'amount', 'note'],
          lines: [makeLine({ qty: null, qty_requested: '12' })],
          total_qty: null,
          signature_cells: [
            makeCell('creator', 'Người lập phiếu', { name: 'Phạm Thu Hà' }),
            makeCell('receiver', 'Người nhận hàng', { name: 'Đỗ Thị Mai' }),
            makeCell('keeper', 'Thủ kho'),
            makeCell('head', 'Trưởng bộ phận'),
          ],
        }),
      ],
    })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ XUẤT KHO' })
    expect(within(sheet).getByText('NHÁP')).toBeInTheDocument()
    expect(within(sheet).getByText('PX20160 (nháp)')).toBeInTheDocument()
    expect(within(sheet).getByText('Phiếu chưa xác nhận, số lượng và giá là tạm tính')).toBeInTheDocument()
    expect(within(sheet).getByText('Họ tên người nhận hàng:')).toBeInTheDocument()
    expect(within(sheet).getByText('Xuất mẫu thử · Mẫu chào khách hội chợ')).toBeInTheDocument()
    expect(within(sheet).getByText('DEGOCT › Thành phẩm')).toBeInTheDocument()
    expect(headersOf(sheet)).toEqual(expect.arrayContaining(['Mã số', 'SL yêu cầu', 'SL thực xuất']))
  })

  it('template 2: deliverer falls back to driver and vehicle, source document printed', async () => {
    payload = makePrint({
      template: 2,
      doc: { ...makePrint().doc, reason_name: 'Nhập mua', note: '', driver_name: 'Võ Văn Tài', vehicle_no: '65C-123.45', source_code: 'DMH00530' },
      to_label: 'DEGOCT › Bao bì',
      sheets: [makeSheet({ title: 'PHIẾU ĐỀ NGHỊ NHẬP KHO' })],
    })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ NHẬP KHO' })
    expect(within(sheet).getByText('Võ Văn Tài · xe 65C-123.45')).toBeInTheDocument()
    expect(within(sheet).getByText('Số chứng từ gốc kèm theo: DMH00530')).toBeInTheDocument()
    expect(headersOf(sheet)).toContain('SL thực nhập')
    //  `templates` của dữ liệu giả là [8], thiếu mẫu đang in: ô chọn vẫn phải ghi mẫu 2, không trống.
    expect(screen.getByRole('combobox', { name: 'Mẫu in' })).toHaveTextContent('Phiếu đề nghị nhập kho')
    expect(within(sheet).getByText(/Hai triệu đồng/i)).toBeInTheDocument()
  })

  it('template 3: requester block and both warehouses', async () => {
    payload = makePrint({ template: 3, sheets: [makeSheet({ title: 'PHIẾU ĐỀ NGHỊ CHUYỂN KHO' })] })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ CHUYỂN KHO' })
    expect(within(sheet).getByText('Họ tên người đề nghị:')).toBeInTheDocument()
    expect(within(sheet).getByText('Phạm Thu Hà')).toBeInTheDocument()
    expect(within(sheet).getByText('DEGOCT › Bao bì')).toBeInTheDocument()
    expect(within(sheet).getByText('AGRI')).toBeInTheDocument()
  })

  it('template 4: version line, two info sections and the approval heading', async () => {
    payload = makePrint({
      template: 4,
      doc: { ...makePrint().doc, note: 'Hao hụt khi vận chuyển', cost_note: 'Chuyến PC20140, từ DEGOCT tới AGRI' },
      sheets: [makeSheet({ title: 'PHIẾU ĐỀ NGHỊ ĐƯA VÀO CHI PHÍ' })],
    })
    renderAt('/print/stock-doc/9?mau=tax')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ ĐƯA VÀO CHI PHÍ' })
    expect(within(sheet).getByText('Phiên bản: 01')).toBeInTheDocument()
    expect(within(sheet).getByText('I. Thông tin chung')).toBeInTheDocument()
    expect(within(sheet).getByText('Trưởng phòng ban:')).toBeInTheDocument()
    expect(within(sheet).queryByText('Hồ Văn Phúc')).toBeNull()
    expect(within(sheet).getByText('II. Mục đích và nội dung')).toBeInTheDocument()
    expect(within(sheet).queryByText('Phạm Thu Hà')).toBeNull()
    expect(within(sheet).getByText('Chuyến PC20140, từ DEGOCT tới AGRI')).toBeInTheDocument()
    expect(within(sheet).getByText('XÉT DUYỆT')).toBeInTheDocument()
  })

  it('template 4 signed prints the requester manager', async () => {
    payload = makePrint({ template: 4, sheets: [makeSheet({ title: 'PHIẾU ĐỀ NGHỊ ĐƯA VÀO CHI PHÍ' })] })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ ĐƯA VÀO CHI PHÍ' })
    expect(within(sheet).getByText('Trưởng phòng ban:').nextSibling?.textContent).toBe('Hồ Văn Phúc')
  })

  it('template 5: buyer company, request date and sale price columns', async () => {
    payload = makePrint({
      template: 5,
      doc: { ...makePrint().doc, counter_company_name: 'Công ty IDA' },
      sheets: [
        makeSheet({
          title: 'PHIẾU ĐỀ NGHỊ XUẤT BÁN HÀNG NỘI BỘ',
          columns: ['no', 'request_date', 'product_code', 'product_name', 'unit_name', 'qty', 'sale_price', 'sale_amount'],
          lines: [makeLine({ request_date: '2026-12-14', sale_price: '2500', sale_amount: '2500000' })],
        }),
      ],
    })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ XUẤT BÁN HÀNG NỘI BỘ' })
    expect(within(sheet).getByText('Công ty IDA')).toBeInTheDocument()
    expect(headersOf(sheet)).toEqual(expect.arrayContaining(['Ngày yêu cầu', 'Đơn giá bán', 'Thành tiền bán']))
    expect(within(sheet).getByText('14/12/2026')).toBeInTheDocument()
    expect(within(sheet).getAllByText('2.500.000').length).toBeGreaterThan(0)
  })

  it('template 7: physical warehouse and the two sub-warehouses', async () => {
    payload = makePrint({
      template: 7,
      to_label: 'DEGOCT › Hủy',
      sheets: [
        makeSheet({
          title: 'PHIẾU CHUYỂN HÀNG CHỜ HỦY',
          columns: ['no', 'product_code', 'product_name', 'unit_name', 'qty', 'condition_label', 'to_condition_label'],
          lines: [makeLine({ condition_label: 'Dùng được', to_condition_label: 'Lỗi' })],
        }),
      ],
    })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU CHUYỂN HÀNG CHỜ HỦY' })
    expect(within(sheet).getByText('Kho vật lý:').nextSibling?.textContent).toBe('DEGOCT')
    expect(within(sheet).getByText('Sang ngăn:').nextSibling?.textContent).toBe('DEGOCT › Hủy')
    expect(headersOf(sheet)).toContain('Tình trạng hàng trước → sau')
    expect(within(sheet).getByText('Dùng được → Lỗi')).toBeInTheDocument()
  })

  it('template 8: generic sheet with three signature cells', async () => {
    payload = makePrint({
      doc: { ...makePrint().doc, reverses_doc_no: 'PX20100', source_code: 'DMH1', print_note: 'Giao trước 9 giờ' },
      sheets: [makeSheet({ title: 'PHIẾU HỦY', total_amount: '-24000' })],
    })
    renderAt('/print/stock-doc/9?mau=tax')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU HỦY' })
    expect(within(sheet).getByText('Phiếu gốc:').nextSibling?.textContent).toBe('PX20100')
    //  Mục 13.7: mẫu 8 chân là *Tổng cộng*, không có dòng tiền bằng chữ.
    expect(within(sheet).queryByText(/viết bằng chữ/)).toBeNull()
    expect(within(sheet).getByText('Giao trước 9 giờ')).toBeInTheDocument()
    expect(sheet.querySelectorAll('[data-cell]')).toHaveLength(3)
    expect(within(sheet).getByText('Loại nhập xuất:')).toBeInTheDocument()
  })

  //  PN20187 hủy PN20186: dòng BAO0014 số lượng -2, đơn giá 0 từng in Thành tiền và Tổng cộng là "-0".
  it('template 8: a zero amount on a negative line prints 0, not -0, in the line and the total', async () => {
    payload = makePrint({
      doc: { ...makePrint().doc, reverses_doc_no: 'PN20186' },
      sheets: [
        makeSheet({
          title: 'PHIẾU HỦY',
          lines: [makeLine({ product_code: 'BAO0014', qty: '-2', unit_cost: '0', amount: '-0.00' })],
          total_qty: '-2',
          total_amount: '-0.00',
        }),
      ],
    })
    renderAt('/print/stock-doc/9?mau=tax')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU HỦY' })
    expect(within(sheet).queryByText('-0')).toBeNull()
    expect(within(sheet).getAllByText('0').length).toBeGreaterThanOrEqual(3)
    expect(within(sheet).getAllByText('-2')).toHaveLength(2)
  })

  it('amount in words: negative reads Âm, a negative under half a đồng reads Không đồng (template 2)', async () => {
    payload = makePrint({ template: 2, sheets: [makeSheet({ title: 'PHIẾU ĐỀ NGHỊ NHẬP KHO', total_amount: '-24000' })] })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ NHẬP KHO' })
    expect(within(sheet).getByText(/^Âm hai mươi bốn nghìn đồng/)).toBeInTheDocument()
  })

  it('a negative total under half a đồng is not printed as Âm không đồng', async () => {
    payload = makePrint({ template: 2, sheets: [makeSheet({ title: 'PHIẾU ĐỀ NGHỊ NHẬP KHO', total_amount: '-0.4' })] })
    renderAt('/print/stock-doc/9')
    const sheet = await screen.findByRole('article', { name: 'PHIẾU ĐỀ NGHỊ NHẬP KHO' })
    expect(within(sheet).getByText(/^Không đồng/)).toBeInTheDocument()
    expect(within(sheet).queryByText(/^Âm/)).toBeNull()
  })

  it('a cancelled doc prints ĐÃ HỦY at the top of every sheet',async () => {
    payload = makeTransitPair({ doc: { ...makeTransitPair().doc, is_cancelled: true } })
    renderAt('/print/stock-doc/5')
    await screen.findByRole('article', { name: 'PHIẾU NHẬP KHO' })
    expect(screen.getAllByText('ĐÃ HỦY')).toHaveLength(2)
  })

  it('a doc without the cancel flag prints no ĐÃ HỦY line', async () => {
    payload = makePrint()
    renderAt('/print/stock-doc/9')
    await screen.findByRole('article', { name: 'PHIẾU KHO' })
    expect(screen.queryByText('ĐÃ HỦY')).toBeNull()
  })

  it('a receipt doc links to the print of its send doc for the full pair', async () => {
    payload = makeTransitPair({
      templates: [6],
      doc: { ...makeTransitPair().doc, send_doc_id: 40, send_doc_no: 'PC20140' },
      sheets: [makeTransitPair().sheets[1]],
    })
    renderAt('/print/stock-doc/51')
    const link = await screen.findByRole('link', { name: 'In cả bộ của chuyến PC20140' })
    expect(link).toHaveAttribute('href', '/print/stock-doc/40')
  })

  it('shows an error state when the print data is not ready (501)', async () => {
    api.apiGet.mockRejectedValue(new Error('501'))
    renderAt('/print/stock-doc/9')
    expect(await screen.findByText('Không mở được bản in')).toBeInTheDocument()
  })
})
