import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { FileText } from 'lucide-react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudDetailPage } from './crud-detail-page'
import type { CrudConfig, CrudRecord } from './types'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiPatch = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
  apiDelete: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))

//  Dấu vết là màn con tự gọi API riêng — không phải thứ bài này chịu trách nhiệm.
vi.mock('@/shared/audit', () => ({
  AuditTimeline: () => <div>dấu vết</div>,
  AuditActivityFeed: () => <div>hoạt động</div>,
}))

interface LeaveType extends CrudRecord {
  id: number
  code: string
  name: string
}

const CONFIG: CrudConfig<LeaveType> = {
  entity: 'leave_type',
  title: 'Loại nghỉ',
  unitLabel: 'loại nghỉ',
  apiPath: '/api/leave-types',
  storageKey: 'test.leave-types',
  columns: [],
  listRoute: '/hr/leave-types',
  detailRoute: (id) => `/hr/leave-types/${id}`,
  createRoute: '/hr/leave-types/new',
  formFields: [
    //  Ô mã: khóa khi SỬA, mở khi TẠO — đúng chỗ dễ làm hỏng nhất.
    { name: 'code', label: 'Mã loại nghỉ', readonlyOnEdit: true },
    { name: 'name', label: 'Tên loại nghỉ' },
  ],
}

function build(path: string, config: CrudConfig<LeaveType> = CONFIG) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/hr/leave-types/new" element={<CrudDetailPage config={config} />} />
          <Route path="/hr/leave-types/:id" element={<CrudDetailPage config={config} />} />
          <Route path="/hr/leave-types" element={<div>trang danh sách</div>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

/** Điền hai ô bắt buộc rồi bấm tạo. */
async function fillAndSubmit() {
  await userEvent.type(await screen.findByLabelText(/Mã loại nghỉ/), 'moi')
  await userEvent.type(screen.getByLabelText(/Tên loại nghỉ/), 'Loại mới')
  await userEvent.click(screen.getByRole('button', { name: 'Tạo loại nghỉ' }))
}

beforeEach(() => {
  vi.clearAllMocks()
  apiGet.mockResolvedValue({ id: 5, code: 'annual', name: 'Phép năm' })
  apiPost.mockResolvedValue({ id: 9, code: 'moi', name: 'Loại mới' })
})

/**
 * Chế độ THÊM MỚI của trang chi tiết CRUD — route tĩnh không có `:id`.
 * Xem docstring của `CrudDetailPage` và `CrudConfig.createRoute`.
 */
describe('CrudDetailPage — thêm mới', () => {
  it('KHÔNG gọi API chi tiết khi chưa có bản ghi', async () => {
    //  Gọi thì đó là `GET /api/leave-types/undefined` — 404 rồi màn hình rơi
    //  vào nhánh "không tìm thấy", đúng lúc người dùng vừa bấm Thêm.
    build('/hr/leave-types/new')
    expect(await screen.findByRole('heading', { name: 'Thêm loại nghỉ' })).toBeInTheDocument()
    expect(apiGet).not.toHaveBeenCalled()
  })

  it('mở ô `readonlyOnEdit` ra cho nhập — mã chỉ nhập được đúng lần này', async () => {
    build('/hr/leave-types/new')
    expect(await screen.findByLabelText(/Mã loại nghỉ/)).toBeInTheDocument()
  })

  it('khóa ô đó lại khi SỬA', async () => {
    build('/hr/leave-types/5')
    await screen.findByRole('heading', { name: /Phép năm|annual/ })
    expect(screen.queryByLabelText(/Mã loại nghỉ/)).toBeNull()
  })

  it('không có nút Xóa và không có dấu vết khi chưa tạo', async () => {
    build('/hr/leave-types/new')
    await screen.findByRole('heading', { name: 'Thêm loại nghỉ' })
    expect(screen.queryByRole('button', { name: 'Xóa' })).toBeNull()
    expect(screen.queryByText('dấu vết')).toBeNull()
  })

  it('lưu bằng POST rồi ĐI TIẾP sang bản ghi vừa tạo', async () => {
    //  Đứng lại ở form rỗng thì bấm Lưu lần nữa là tạo thêm một bản trùng.
    build('/hr/leave-types/new')
    await userEvent.type(await screen.findByLabelText(/Mã loại nghỉ/), 'moi')
    await userEvent.type(screen.getByLabelText(/Tên loại nghỉ/), 'Loại mới')
    await userEvent.click(screen.getByRole('button', { name: 'Tạo loại nghỉ' }))

    await waitFor(() => expect(apiPost).toHaveBeenCalled())
    expect(apiPost.mock.calls[0][0]).toBe('/api/leave-types')
    expect(apiPatch).not.toHaveBeenCalled()
    //  Đã sang trang chi tiết của id 9 — tiêu đề "Thêm" biến mất.
    await waitFor(() => expect(screen.queryByText('Thêm loại nghỉ')).toBeNull())
  })

  it('bấm Tạo BA LẦN liên tiếp chỉ gửi MỘT lệnh', async () => {
    //  LỖI ĐÃ XẢY RA (04/09/2026): ba cú bấm ra ba POST — bản ghi chỉ tạo một
    //  (ràng buộc duy nhất ở DB đỡ hộ) nhưng người dùng nhận một toast xanh rồi
    //  hai toast đỏ "Hệ thống gặp lỗi không lường trước". Danh mục không có cột
    //  duy nhất thì đó là ba bản ghi trùng.
    build('/hr/leave-types/new')
    await userEvent.type(await screen.findByLabelText(/Mã loại nghỉ/), 'moi')
    await userEvent.type(screen.getByLabelText(/Tên loại nghỉ/), 'Loại mới')

    const nut = screen.getByRole('button', { name: 'Tạo loại nghỉ' })
    nut.click()
    nut.click()
    nut.click()

    await waitFor(() => expect(apiPost).toHaveBeenCalled())
    expect(apiPost).toHaveBeenCalledTimes(1)
  })

  it('backend trả về THIẾU id thì rơi về danh sách, không đi tới `/undefined`', async () => {
    //  Đường dẫn ghép từ id trả về; id rỗng mà vẫn điều hướng là người dùng tạo
    //  xong bị ném vào một trang 404 và tưởng mình vừa làm hỏng.
    apiPost.mockResolvedValue({ code: 'moi', name: 'Loại mới' })
    build('/hr/leave-types/new')
    await fillAndSubmit()
    expect(await screen.findByText('trang danh sách')).toBeInTheDocument()
  })

  it('config KHÔNG khai `detailRoute` thì cũng rơi về danh sách', async () => {
    const { detailRoute: _bo, ...khongCoTrangChiTiet } = CONFIG
    build('/hr/leave-types/new', khongCoTrangChiTiet)
    await fillAndSubmit()
    expect(await screen.findByText('trang danh sách')).toBeInTheDocument()
  })

  it('sửa bản ghi cũ thì vẫn PATCH, không POST', async () => {
    build('/hr/leave-types/5')
    await userEvent.click(await screen.findByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalled())
    expect(apiPost).not.toHaveBeenCalled()
  })
})

/**
 * ─── D5: id NGOÀI PHẠM VI dữ liệu ───
 *
 * Backend không phân biệt "không tồn tại" với "ngoài phạm vi": `get_scoped(...)`
 * lọc trước rồi trả **404** cho cả hai — cố ý, vì trả 403 là xác nhận bản ghi đó
 * có thật (rò rỉ thông tin qua mã lỗi). Nghĩa là gõ thẳng một id vào URL để dò
 * dữ liệu ngoài phạm vi thì màn hình phải nói được điều gì đó, chứ không được
 * treo ở khung trắng hay ở skeleton vĩnh viễn.
 */
describe('CrudDetailPage — id ngoài phạm vi (D5)', () => {
  it('404 -> hiện "Không tìm thấy", KHÔNG phải trang trắng', async () => {
    apiGet.mockRejectedValue(Object.assign(new Error('404'), { response: { status: 404 } }))
    build('/hr/leave-types/999999')

    expect(await screen.findByText('Không tìm thấy loại nghỉ')).toBeInTheDocument()
    //  Câu mô tả phải nêu CẢ HAI khả năng: người dùng không có cách nào tự phân
    //  biệt, nói thiếu một vế là họ đi báo lỗi nhầm chỗ.
    expect(screen.getByText(/đã bị xóa hoặc bạn không có quyền xem/)).toBeInTheDocument()
  })

  it('có lối quay về danh sách, không bắt bấm nút Back của trình duyệt', async () => {
    apiGet.mockRejectedValue(new Error('404'))
    build('/hr/leave-types/999999')

    await userEvent.click(await screen.findByRole('button', { name: /Về danh sách/ }))
    expect(await screen.findByText('trang danh sách')).toBeInTheDocument()
  })

  it('API trả `null` (bản ghi bị lọc mất) cũng vào nhánh không tìm thấy', async () => {
    //  Không phải mọi đường đọc đều ném lỗi: có endpoint trả `data: null` trong
    //  phong bì thành công. Thiếu nhánh `!item` thì trang render với dữ liệu
    //  rỗng — form trắng trơn trông y như một bản ghi mới.
    apiGet.mockResolvedValue(null)
    build('/hr/leave-types/999999')

    expect(await screen.findByText('Không tìm thấy loại nghỉ')).toBeInTheDocument()
  })
})

/**
 * ─── Bố cục PHẲNG (duoc-CR-716): nút Lưu / Xóa ở hàng tiêu đề chỉ sống ở tab "Thông tin" ───
 *
 * LỖI REVIEW M4 (duoc-CR-717): nút Lưu là `type=submit form="crud-detail-form"`, mà biểu mẫu chỉ có
 * trong tab "Thông tin" (Radix hủy mount tab ẩn). Đứng ở tab khác bấm Lưu thì không có gì xảy ra —
 * và tab đó lại có nút Lưu riêng của bảng con, hai nút Lưu cạnh nhau một cái chết.
 */
describe('CrudDetailPage — bố cục phẳng', () => {
  const FLAT: CrudConfig<LeaveType> = {
    ...CONFIG,
    detailLayout: 'flat',
    tabs: [{ key: 'lines', label: 'Dòng con', render: () => <div>nội dung dòng con</div> }],
  }

  it('shows the header Lưu / Xóa on the info tab and hides both on another tab', async () => {
    build('/hr/leave-types/5', FLAT)
    expect(await screen.findByRole('button', { name: 'Lưu' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Xóa/ })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('tab', { name: 'Dòng con' }))
    expect(await screen.findByText('nội dung dòng con')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Lưu' })).toBeNull()
    expect(screen.queryByRole('button', { name: /Xóa/ })).toBeNull()

    await userEvent.click(screen.getByRole('tab', { name: 'Thông tin' }))
    expect(await screen.findByRole('button', { name: 'Lưu' })).toBeInTheDocument()
  })

  it('opening a deep link straight into a sub-tab (?tab=) also hides the dead header Lưu', async () => {
    build('/hr/leave-types/5?tab=lines', FLAT)
    expect(await screen.findByText('nội dung dòng con')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Lưu' })).toBeNull()
  })
})

/** Bố cục KHỐI (07/12/2026, mẫu trang Duyệt dấu): mỗi tab thành một thẻ có tiêu đề, không còn dải tab. */
describe('CrudDetailPage — bố cục khối', () => {
  const BLOCKS: CrudConfig<LeaveType> = {
    ...CONFIG,
    detailLayout: 'blocks',
    infoBlock: { title: 'Thông tin loại nghỉ', icon: FileText },
    tabs: [
      { key: 'rules', label: 'Quy tắc', render: () => <div>nội dung quy tắc</div> },
      { key: 'history', label: 'Lịch sử', blockTitle: 'Lịch sử áp dụng', render: () => <div>nội dung lịch sử</div> },
    ],
  }

  it('dựng mọi khối cùng lúc, có tiêu đề, không có dải tab', async () => {
    build('/hr/leave-types/5', BLOCKS)
    expect(await screen.findByText('Thông tin loại nghỉ')).toBeInTheDocument()
    expect(screen.getByText('Quy tắc')).toBeInTheDocument()
    expect(screen.getByText('Lịch sử áp dụng')).toBeInTheDocument()
    expect(screen.getByText('nội dung quy tắc')).toBeInTheDocument()
    expect(screen.getByText('nội dung lịch sử')).toBeInTheDocument()
    expect(screen.queryByRole('tablist')).not.toBeInTheDocument()
  })

  it('trang thêm mới chỉ có khối biểu mẫu (tab cần bản ghi đã lưu)', async () => {
    build('/hr/leave-types/new', BLOCKS)
    expect(await screen.findByText('Thông tin loại nghỉ')).toBeInTheDocument()
    expect(screen.queryByText('nội dung quy tắc')).not.toBeInTheDocument()
  })
})

/** Nhân bản (09/12/2026): trang Thêm mở kèm `?copyFrom=<id>` thì điền sẵn bản gốc, trừ các ô khai bỏ qua. */
describe('CrudDetailPage — nhân bản', () => {
  const CLONE_CONFIG: CrudConfig<LeaveType> = { ...CONFIG, clone: { omitFields: ['code'] } }

  it('điền sẵn tên từ bản gốc, để trống mã, và lưu thành bản MỚI bằng POST', async () => {
    build('/hr/leave-types/new?copyFrom=5', CLONE_CONFIG)
    expect(await screen.findByText(/Đang nhân bản từ/)).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith('/api/leave-types/5')
    await waitFor(() => expect(screen.getByLabelText(/Tên loại nghỉ/)).toHaveValue('Phép năm'))
    expect(screen.getByLabelText(/Mã loại nghỉ/)).toHaveValue('')
    await userEvent.type(screen.getByLabelText(/Mã loại nghỉ/), 'moi')
    await userEvent.click(screen.getByRole('button', { name: 'Tạo loại nghỉ' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({ code: 'moi', name: 'Phép năm' })
    expect(apiPatch).not.toHaveBeenCalled()
  })

  it('bỏ qua copyFrom khi màn không bật nhân bản hoặc id lạ', async () => {
    build('/hr/leave-types/new?copyFrom=5')
    await screen.findByRole('heading', { name: 'Thêm loại nghỉ' })
    build('/hr/leave-types/new?copyFrom=abc', CLONE_CONFIG)
    expect(apiGet).not.toHaveBeenCalled()
    expect(screen.queryByText(/Đang nhân bản từ/)).toBeNull()
  })
})
