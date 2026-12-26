import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import type { ReactNode } from 'react'
import { beforeEach, describe, expect, it } from 'vitest'

import { CardCollapseScope } from '@/shared/ui/card-collapse'

import { resetMockDb } from '../mock/mock-db'
import { LazyCard } from './lazy-card'
import { SharedApprovalCard } from './shared-approval-card'
import { SharedAttachmentsCard } from './shared-attachments-card'
import { SharedAuditCard } from './shared-audit-card'
import { SharedCommentsCard } from './shared-comments-card'

import { DATA_SOURCE } from '../api/data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


function wrap(node: ReactNode) {
  return render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)
}

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
})

describe('thẻ chung (dữ liệu mẫu)', () => {
  it('Trao đổi: hiện trao đổi có sẵn, gửi thêm được', async () => {
    wrap(<SharedCommentsCard entity="production_order" entityId={31} area="order" />)
    expect(await screen.findByText('Đã gửi đơn cho nơi gia công qua thư.')).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Nội dung trao đổi'), { target: { value: 'Nhắc nơi gia công giao đúng hẹn' } })
    fireEvent.click(screen.getByRole('button', { name: 'Gửi' }))
    expect(await screen.findByText('Nhắc nơi gia công giao đúng hẹn')).toBeInTheDocument()
  })

  it('Tệp đính kèm: hiện tệp theo loại; chứng từ chưa có tệp thì báo rỗng', async () => {
    const { unmount } = wrap(<SharedAttachmentsCard entity="production_order" entityId={31} area="order" canManage />)
    expect(await screen.findByText('hoa-don-0001234.pdf')).toBeInTheDocument()
    expect(screen.getByText('Biên bản giao nhận')).toBeInTheDocument()
    unmount()
    wrap(<SharedAttachmentsCard entity="production_order" entityId={43} area="order" canManage={false} />)
    expect(await screen.findByText('Chưa có tệp nào.')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Tải lên/ })).toBeNull()
  })

  it('Lịch sử thao tác và Lịch sử phê duyệt vẽ dòng trang đưa vào', () => {
    wrap(
      <>
        <SharedAuditCard entity="production_request" entityId={12} area="order" mockEntries={[{ at: '2026-12-01', by_name: 'Nhân viên kinh doanh 1', text: 'Lập yêu cầu' }]} />
        <SharedApprovalCard entity="production_request" entityId={12} area="order" mockEvents={[{ at: '2026-12-01', by_name: 'Trưởng phòng Kinh doanh', text: 'Duyệt yêu cầu', tone: 'ok' }]} />
      </>,
    )
    expect(screen.getByText('Lập yêu cầu')).toBeInTheDocument()
    expect(screen.getByText('Duyệt yêu cầu')).toBeInTheDocument()
  })

  it('LazyCard: thẻ gập thì chưa dựng thân (chưa gọi dữ liệu), mở ra mới dựng và giữ lại', () => {
    let calls = 0
    render(
      <CardCollapseScope scope="test">
        <LazyCard title="Thẻ thử">
          {() => {
            calls += 1
            return <span>Thân thẻ</span>
          }}
        </LazyCard>
      </CardCollapseScope>,
    )
    expect(screen.getByText('Thân thẻ')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Thu gọn Thẻ thử' }))
    expect(screen.getByText('Thân thẻ')).not.toBeVisible()
    cleanup()
    calls = 0
    render(
      <CardCollapseScope scope="test">
        <LazyCard title="Thẻ thử">
          {() => {
            calls += 1
            return <span>Thân thẻ</span>
          }}
        </LazyCard>
      </CardCollapseScope>,
    )
    //  Lần mở trang sau, thẻ nhớ đang gập: thân chưa dựng.
    expect(calls).toBe(0)
    expect(screen.queryByText('Thân thẻ')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: 'Mở Thẻ thử' }))
    expect(screen.getByText('Thân thẻ')).toBeInTheDocument()
  })
})
