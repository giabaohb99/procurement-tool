import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import { ApprovalActionDialog } from './approval-action-dialog'
import type { MyTask } from '../types/approval'

//  Hộp thoại gọi mutation qua TanStack Query — thay bằng hàm giả để bài kiểm chỉ
//  nói về HÀNH VI của hộp thoại, không nói về mạng.
const mutate = vi.fn()
vi.mock('../hooks/use-approvals', () => ({
  useApprovalAction: () => ({ mutate, isPending: false }),
}))

const VIEC: MyTask = {
  id: 1,
  instance_id: 7,
  node_seq: 1,
  node_name: 'Trưởng bộ phận duyệt',
  order_no: 1,
  assignee_employee_id: 4,
  assignee_name: 'Trưởng bộ phận (Demo)',
  status: 2,
  status_label: 'Đang chờ',
  due_at: null,
  decided_at: null,
  entity: 'document',
  entity_id: 196,
  entity_code: '',
  entity_title: 'Tờ trình phê duyệt kế hoạch số hóa',
  started_by_name: 'Quản trị viên',
  instance_status: 1,
  on_behalf_of_id: null,
  on_behalf_of_name: '',
  delegation_id: null,
  is_overdue: false,
}

function mo(task: MyTask = VIEC) {
  return render(
    <MemoryRouter>
      <ApprovalActionDialog task={task} open onOpenChange={vi.fn()} />
    </MemoryRouter>,
  )
}

const STOCK_DOC_TASK: MyTask = {
  ...VIEC,
  entity: 'stock_doc',
  entity_id: 45,
  entity_code: 'PX20140',
  entity_title: 'Phiếu xuất PX20140',
}

describe('ApprovalActionDialog', () => {
  it('chỉ có MỘT nút xác nhận, và nhãn của nó đổi theo việc đang chọn', async () => {
    //  Bản cũ bày bốn việc thành bốn cái NÚT, nên thẻ "Duyệt" đang chọn trông y
    //  hệt nút "Duyệt" ở chân hộp thoại: một hộp thoại có hai nút xanh cùng tên,
    //  người dùng không biết cái nào mới thật sự ký.
    const user = userEvent.setup()
    mo()

    expect(screen.getByRole('button', { name: 'Duyệt phiếu' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Duyệt' })).not.toBeInTheDocument()

    await user.click(screen.getByRole('radio', { name: /Trả lại/ }))

    expect(screen.getByRole('button', { name: 'Trả lại người nộp' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Duyệt phiếu' })).not.toBeInTheDocument()
  })

  it('mỗi việc tự mang câu hậu quả của nó — từ chối khác trả lại', () => {
    //  Gộp hai việc này làm một là người duyệt bấm nhầm và người nộp mất cả phiếu.
    mo()

    expect(screen.getByText('Phiếu dừng hẳn — phải làm phiếu mới.')).toBeInTheDocument()
    expect(
      screen.getByText('Phiếu còn sống — người nộp sửa rồi gửi lại.'),
    ).toBeInTheDocument()
  })

  it('từ chối mà chưa nêu lý do thì khóa nút và nói rõ vì sao', async () => {
    const user = userEvent.setup()
    mo()

    await user.click(screen.getByRole('radio', { name: /Từ chối/ }))
    const nut = screen.getByRole('button', { name: 'Từ chối phiếu' })

    expect(nut).toBeDisabled()
    expect(screen.getByText(/Phải nêu lý do/)).toBeInTheDocument()

    await user.type(screen.getByLabelText(/Lý do/), 'Thiếu căn cứ pháp lý')

    expect(nut).toBeEnabled()
  })

  it('duyệt thì không bắt nhập ý kiến', () => {
    mo()

    expect(screen.getByRole('button', { name: 'Duyệt phiếu' })).toBeEnabled()
    expect(screen.getByText(/không bắt buộc/)).toBeInTheDocument()
  })

  describe('stock doc (bao-CR-810)', () => {
    it('offers only approve, reject and comment, never return', () => {
      //  Phiếu kho đã xác nhận không có đường gửi lại; máy chủ chặn Trả lại bằng HookVeto,
      //  bày thẻ đó ra là người duyệt bấm và nhận lỗi.
      mo(STOCK_DOC_TASK)

      const radios = screen.getAllByRole('radio')
      expect(radios).toHaveLength(3)
      expect(screen.getByRole('radio', { name: /Duyệt/ })).toBeInTheDocument()
      expect(screen.getByRole('radio', { name: /Từ chối/ })).toBeInTheDocument()
      expect(screen.getByRole('radio', { name: /Ghi ý kiến/ })).toBeInTheDocument()
      expect(screen.queryByRole('radio', { name: /Trả lại/ })).not.toBeInTheDocument()
      expect(screen.queryByText(/người nộp sửa rồi gửi lại/)).not.toBeInTheDocument()
    })

    it('says rejecting keeps the stock doc as is, not that a new one must be made', () => {
      mo(STOCK_DOC_TASK)

      expect(
        screen.getByText('Phiếu kho giữ nguyên; người lập và quản lý kho được báo.'),
      ).toBeInTheDocument()
      expect(screen.queryByText(/phải làm phiếu mới/)).not.toBeInTheDocument()
    })

    it('labels the entity and links to the stock doc detail screen', () => {
      mo(STOCK_DOC_TASK)

      expect(screen.getByText(/Phiếu kho ·/)).toBeInTheDocument()
      expect(screen.getByRole('link', { name: /PX20140/ })).toHaveAttribute('href', '/inventory/docs/45')
    })

    it('still requires a reason when rejecting a stock doc', async () => {
      const user = userEvent.setup()
      mo(STOCK_DOC_TASK)

      await user.click(screen.getByRole('radio', { name: /Từ chối/ }))

      expect(screen.getByRole('button', { name: 'Từ chối phiếu' })).toBeDisabled()
    })
  })

  it.each(['document', 'leave_request', 'vehicle_booking', 'unknown_entity', ''])(
    'keeps the four default cards including return for entity "%s"',
    (entity) => {
      //  Bảng thẻ theo loại chứng từ chỉ được ĐÈ cho loại khai riêng; loại lạ hay rỗng rơi về bộ chung.
      mo({ ...VIEC, entity })

      expect(screen.getAllByRole('radio')).toHaveLength(4)
      expect(screen.getByRole('radio', { name: /Trả lại/ })).toBeInTheDocument()
      expect(screen.getByText('Phiếu dừng hẳn — phải làm phiếu mới.')).toBeInTheDocument()
    },
  )
})
