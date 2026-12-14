import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { FormulaViewNotice } from './formula-view-notice'

describe('FormulaViewNotice', () => {
  it('hiện một dòng ngắn, chi tiết thu gọn sẵn', () => {
    render(<FormulaViewNotice />)
    expect(screen.getByText(/Hệ thống ghi lại bạn mở công thức bản này lúc nào và trong bao lâu/)).toBeTruthy()
    expect(screen.queryByText(/500 ngày/)).toBeNull()
  })

  it('mở chi tiết nói thật: thiết bị, trình duyệt, IP, mục đích, ai xem, 500 ngày, số tham khảo', () => {
    render(<FormulaViewNotice />)
    fireEvent.click(screen.getByRole('button', { name: 'Chi tiết' }))
    const text = document.body.textContent ?? ''
    for (const phrase of ['thiết bị', 'trình duyệt', 'địa chỉ IP', 'bảo vệ bí mật công thức', 'quản trị hệ thống', 'người có quyền duyệt', '500 ngày', 'không phải bằng chứng', 'cận trên']) {
      expect(text).toContain(phrase)
    }
    expect(text).not.toMatch(/[«»]/)
    fireEvent.click(screen.getByRole('button', { name: 'Thu gọn' }))
    expect(screen.queryByText(/500 ngày/)).toBeNull()
  })
})
