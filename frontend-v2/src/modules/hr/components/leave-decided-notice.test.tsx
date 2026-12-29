import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import { appRoutes } from '@/shared/constants/app-routes'
import { LeaveDecidedNotice } from './leave-decided-notice'

describe('LeaveDecidedNotice: màn sau khi người duyệt ký xong mà hết quyền xem', () => {
  it('hiện câu đã xử lý, không có nút duyệt, có đường về Việc cần làm và danh sách', () => {
    render(
      <MemoryRouter>
        <LeaveDecidedNotice
          outcome={{ title: 'Bạn đã duyệt phiếu này', detail: 'Hệ thống đã ghi nhận, bạn không cần làm gì thêm' }}
          listPath={appRoutes.hr.leaveCompRequests} listLabel="Về danh sách phiếu nghỉ bù" />
      </MemoryRouter>,
    )
    expect(screen.getByRole('status')).toHaveTextContent('Bạn đã duyệt phiếu này')
    expect(screen.getByRole('status')).toHaveTextContent('Hệ thống đã ghi nhận, bạn không cần làm gì thêm.')
    expect(screen.getByRole('status')).not.toHaveTextContent('bước sau')
    expect(screen.getByRole('link', { name: 'Về Việc cần làm' })).toHaveAttribute('href', `${appRoutes.me}?tab=tasks`)
    expect(screen.getByRole('link', { name: 'Về danh sách phiếu nghỉ bù' })).toHaveAttribute('href', appRoutes.hr.leaveCompRequests)
    expect(screen.queryByRole('button', { name: /Duyệt|Trả về|Từ chối/ })).toBeNull()
  })
})
