import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it } from 'vitest'

import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import { toSubDraft, type SubWarehouseDraft } from '../utils/sub-warehouse-draft'
import { DEGO_CT, SLIM_CT } from '../utils/warehouse-site-fixture'
import { SubWarehouseEditor } from './sub-warehouse-editor'

let latest: SubWarehouseDraft[] = []

function Harness({ drafts: start = SLIM_CT.subs.map(toSubDraft), canCreate = true }: { drafts?: SubWarehouseDraft[]; canCreate?: boolean }) {
  const [drafts, setDrafts] = useState(start)
  return (
    <SubWarehouseEditor
      drafts={drafts}
      onChange={(next) => {
        //  Giữ bản nháp mới nhất cho bài kiểm đọc, ghi trong sự kiện chứ không trong lượt vẽ.
        latest = next
        setDrafts(next)
      }}
      canCreate={canCreate}
    />
  )
}

describe('SubWarehouseEditor (mockup 16/12 frame 3)', () => {
  it('shows exactly three fixed switches, no usable bin, no table, no item group or accounting code fields', () => {
    render(<Harness />)
    expect(screen.getAllByRole('switch')).toHaveLength(3)
    expect(screen.getByRole('switch', { name: 'Tắt ngăn Lỗi' })).toBeChecked()
    expect(screen.getByRole('switch', { name: 'Tắt ngăn Chờ hủy' })).toBeChecked()
    expect(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' })).not.toBeChecked()
    expect(screen.queryByRole('table')).toBeNull()
    for (const gone of ['Dùng được', 'Nhận phân loại hàng', 'Mã kho kế toán', 'Thứ tự', 'Thêm kho con']) {
      expect(screen.queryByText(gone)).toBeNull()
    }
  })

  it('locks the switch of a bin that still holds goods and tells why on hover', () => {
    render(<Harness />)
    const locked = screen.getByRole('switch', { name: 'Tắt ngăn Lỗi' })
    expect(locked).toBeDisabled()
    expect(locked.parentElement).toHaveAttribute('title', 'Còn 6 mã ở ngăn Lỗi, chuyển hết ra trước khi tắt')
    expect(screen.getByText('Đang có 6 mã')).toBeInTheDocument()
  })

  it('switches an empty saved bin off as inactive and back on', async () => {
    const user = userEvent.setup()
    render(<Harness />)
    await user.click(screen.getByRole('switch', { name: 'Tắt ngăn Chờ hủy' }))
    expect(latest.find((d) => d.id === 43)?.is_active).toBe(false)
    expect(screen.getByRole('textbox', { name: 'Tên ngăn Chờ hủy' })).toBeDisabled()
    await user.click(screen.getByRole('switch', { name: 'Bật ngăn Chờ hủy' }))
    expect(latest.find((d) => d.id === 43)?.is_active).toBe(true)
  })

  it('turns on a bin the site never had with its kind as default name, and lets the name change', async () => {
    const user = userEvent.setup()
    render(<Harness />)
    await user.click(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' }))
    const box = screen.getByRole('textbox', { name: 'Tên ngăn Giữ hộ' })
    expect(box).toHaveValue('Giữ hộ')
    expect(screen.getByText('Lưu để tạo')).toBeInTheDocument()
    await user.clear(box)
    await user.type(box, 'Hàng gửi{Enter}')
    expect(latest.find((d) => d.sub_kind === SUB_KIND.HELD)?.name).toBe('Hàng gửi')
  })

  it('cannot turn on a brand-new bin without the right to add warehouses, but can turn an old one back on', () => {
    const start = SLIM_CT.subs.map(toSubDraft).map((d) => (d.id === 43 ? { ...d, is_active: false } : d))
    render(<Harness drafts={start} canCreate={false} />)
    expect(screen.getByRole('switch', { name: 'Bật ngăn Giữ hộ' })).toBeDisabled()
    expect(screen.getByRole('switch', { name: 'Bật ngăn Chờ hủy' })).toBeEnabled()
  })

  it('still shows an old pending bin so it can be switched off once empty, and leaves usable bins out', () => {
    render(<Harness drafts={DEGO_CT.subs.map(toSubDraft)} />)
    //  DEGO_CT cũ: ba ngăn Dùng được không hiện; Chờ kiểm còn 1 mã nên hiện, khóa.
    expect(screen.getByRole('switch', { name: 'Tắt ngăn Chờ kiểm' })).toBeDisabled()
    expect(screen.queryByDisplayValue('Nguyên liệu')).toBeNull()
    expect(screen.queryByDisplayValue('Bao bì')).toBeNull()
  })
})
