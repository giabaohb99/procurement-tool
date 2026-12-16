import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import { ProductTabHeader } from './product-tab-header'

describe('ProductTabHeader', () => {
  it('đủ nút: tiêu đề, làm mới, nút chính, menu ba chấm gọi đúng hành động phụ', async () => {
    const onRefresh = vi.fn()
    const onApprove = vi.fn()
    render(
      <ProductTabHeader
        title="Tổng tồn: 60 Chai"
        subtitle="gồm cả hàng chưa dùng được"
        onRefresh={onRefresh}
        actions={<button type="button">Thêm cặp mã</button>}
        moreActions={[{ key: 'approve', label: 'Duyệt 2 cặp đã chọn', onSelect: onApprove }]}
      />,
    )
    expect(screen.getByText('Tổng tồn: 60 Chai')).toBeInTheDocument()
    expect(screen.getByText('gồm cả hàng chưa dùng được')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Tải lại dữ liệu' }))
    expect(onRefresh).toHaveBeenCalledOnce()
    expect(screen.getByRole('button', { name: 'Thêm cặp mã' })).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Thêm thao tác' }))
    await userEvent.click(await screen.findByRole('menuitem', { name: 'Duyệt 2 cặp đã chọn' }))
    expect(onApprove).toHaveBeenCalledOnce()
  })

  it('tiêu đề rất dài nằm trong khối co được, nút không bị nén (shrink-0)', () => {
    const long = 'Mã nhà cung cấp của mã ' + 'A'.repeat(50)
    render(<ProductTabHeader title={long} onRefresh={() => {}} />)
    const title = screen.getByText(long)
    expect(title.parentElement).toHaveClass('min-w-0', 'flex-1')
    expect(screen.getByRole('button', { name: 'Tải lại dữ liệu' }).parentElement).toHaveClass('shrink-0')
  })

  it('không quyền (không nút nào): chỉ còn tiêu đề, không vẽ cụm nút và không vẽ ba chấm', () => {
    render(<ProductTabHeader title="Tồn kho" moreActions={[]} />)
    expect(screen.getByText('Tồn kho')).toBeInTheDocument()
    expect(screen.queryByRole('button')).toBeNull()
  })

  it('đang tải thì nút làm mới bị khóa', () => {
    render(<ProductTabHeader title="x" onRefresh={() => {}} refreshing />)
    expect(screen.getByRole('button', { name: 'Tải lại dữ liệu' })).toBeDisabled()
  })
})
