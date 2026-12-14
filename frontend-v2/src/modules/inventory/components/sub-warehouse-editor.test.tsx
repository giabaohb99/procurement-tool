import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it } from 'vitest'

import type { SubWarehouse } from '../types/warehouse-site'
import { toSubDraft, type SubWarehouseDraft } from '../utils/sub-warehouse-draft'
import { DEGO_CT } from '../utils/warehouse-site-fixture'
import { SubWarehouseEditor } from './sub-warehouse-editor'

const ITEM_GROUPS = [
  { id: 7, name: 'Vật tư bao bì', code: 'VTBB' },
  { id: 8, name: 'Nguyên liệu khô', code: 'NLK' },
]

let latest: SubWarehouseDraft[] = []

function Harness({ subs = DEGO_CT.subs, isNew = false }: { subs?: SubWarehouse[]; isNew?: boolean }) {
  const [drafts, setDrafts] = useState(() => subs.map(toSubDraft))
  return (
    <SubWarehouseEditor
      siteCode="DEGOCT"
      siteMisaCode="KCT"
      siteAlias="CT"
      drafts={drafts}
      onChange={(next) => {
        //  Giữ bản nháp mới nhất cho bài kiểm đọc, ghi trong sự kiện chứ không trong lượt vẽ.
        latest = next
        setDrafts(next)
      }}
      itemGroups={ITEM_GROUPS}
      isNew={isNew}
    />
  )
}

function rowOf(name: string): HTMLElement {
  const input = screen.getAllByRole('textbox').find((box) => (box as HTMLInputElement).value === name)
  const row = input?.closest('tr')
  if (!row) throw new Error(`không thấy dòng ${name}`)
  return row
}

describe('SubWarehouseEditor (screen 4)', () => {
  it('locks the kind of a sub warehouse that already has documents, and lets the others change', () => {
    render(<Harness />)
    //  NLDEGO có phiếu: không có ô chọn loại, có dấu khóa.
    expect(screen.queryByRole('combobox', { name: 'Loại kho con dòng 1' })).toBeNull()
    expect(within(rowOf('Nguyên liệu')).getByLabelText('Loại đã khóa vì kho con đã có phiếu')).toBeInTheDocument()
    //  TPDEGO chưa có phiếu: chọn loại được.
    expect(screen.getByRole('combobox', { name: 'Loại kho con dòng 3' })).toBeInTheDocument()
  })

  it('shows Counts toward the total as plain read-only text from the server flag', () => {
    render(<Harness />)
    expect(within(rowOf('Bao bì')).getByText('Có')).toBeInTheDocument()
    expect(within(rowOf('Hủy')).getByText('Không')).toBeInTheDocument()
    //  Không có ô nhập, hộp tick hay công tắc nào cho cột này.
    expect(screen.queryByRole('checkbox')).toBeNull()
    expect(screen.queryByRole('switch')).toBeNull()
  })

  it('has no technical flag columns in the sub warehouse table', () => {
    render(<Harness />)
    const headers = screen.getAllByRole('columnheader').map((th) => th.textContent?.trim())
    expect(headers).toEqual(
      expect.arrayContaining(['Thứ tự', 'Tên cột', 'Mã kho con', 'Loại', 'Nhận phân loại hàng', 'Tính vào kho tổng']),
    )
    for (const banned of ['Thuộc kho tổng', 'Là kho tổng', 'Là kho lỗi', 'Dùng sổ kho']) {
      expect(screen.queryByText(banned)).toBeNull()
    }
  })

  it('picks several item groups by name, shows them as chips and unpicks one', async () => {
    const user = userEvent.setup()
    render(<Harness />)
    const row = rowOf('Thành phẩm')
    await user.click(within(row).getByRole('button', { name: /Chọn phân loại hàng/ }))
    //  Dòng Bao bì đã có thẻ Vật tư bao bì trong ô chọn, nên tìm lựa chọn trong khung bật lên.
    const popup = screen.getByRole('dialog')
    await user.click(within(popup).getByRole('button', { name: /Vật tư bao bì/ }))
    await user.click(within(popup).getByRole('button', { name: /Nguyên liệu khô/ }))
    expect(latest.find((d) => d.id === 13)?.item_group_ids).toEqual([7, 8])
    await user.keyboard('{Escape}')
    //  Thẻ hiện TÊN, không hiện id.
    expect(within(rowOf('Thành phẩm')).getByRole('button', { name: 'Bỏ Vật tư bao bì' })).toBeInTheDocument()
    expect(within(rowOf('Thành phẩm')).queryByText('7')).toBeNull()
    await user.click(within(rowOf('Thành phẩm')).getByRole('button', { name: 'Bỏ Vật tư bao bì' }))
    expect(latest.find((d) => d.id === 13)?.item_group_ids).toEqual([8])
  })

  it('keeps the sub accounting code and alias in an expandable row, with the site codes as hint (D8)', async () => {
    const user = userEvent.setup()
    render(<Harness />)
    expect(screen.queryByRole('columnheader', { name: 'Mã kho kế toán' })).toBeNull()
    expect(screen.queryByRole('textbox', { name: 'Mã kho kế toán dòng 1' })).toBeNull()
    const toggle = screen.getByRole('button', { name: 'Mã kế toán, mã liên kết dòng 1' })
    expect(toggle).toHaveAttribute('aria-expanded', 'false')
    await user.click(toggle)
    expect(toggle).toHaveAttribute('aria-expanded', 'true')
    expect(screen.getByRole('textbox', { name: 'Mã kho kế toán dòng 1' })).toHaveAttribute('placeholder', 'KCT')
    expect(screen.getByRole('textbox', { name: 'Mã liên kết dòng 1' })).toHaveAttribute('placeholder', 'CT')
    await user.type(screen.getByRole('textbox', { name: 'Mã kho kế toán dòng 1' }), 'K1')
    expect(latest.find((d) => d.id === 11)?.misa_code).toBe('K1')
    await user.click(toggle)
    expect(screen.queryByRole('textbox', { name: 'Mã kho kế toán dòng 1' })).toBeNull()
  })

  it('opens the expandable row already when the sub has its own codes, so they are not hidden', () => {
    render(<Harness subs={DEGO_CT.subs.map((sub) => (sub.id === 12 ? { ...sub, alias: 'BAOBI-CU' } : sub))} />)
    expect(screen.getByRole('textbox', { name: 'Mã liên kết dòng 2' })).toHaveValue('BAOBI-CU')
    expect(screen.queryByRole('textbox', { name: 'Mã liên kết dòng 1' })).toBeNull()
  })

  it('shows the item count of each sub, and nothing on an unsaved row', async () => {
    const user = userEvent.setup()
    render(<Harness />)
    expect(within(rowOf('Nguyên liệu')).getByText('40 mã')).toBeInTheDocument()
    expect(within(rowOf('Chờ kiểm')).getByText('1 mã')).toBeInTheDocument()
    //  Thành phẩm không có item_count: quay về Có hàng / Trống theo has_stock.
    expect(within(rowOf('Thành phẩm')).getByText('Có hàng')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /Thêm kho con/ }))
    expect(screen.getByRole('textbox', { name: 'Mã kho con dòng 7' })).toHaveAttribute('placeholder', 'Máy gợi ý')
  })

  it('has no stock column and no accounting code row on a new site', () => {
    render(<Harness isNew />)
    expect(screen.queryByRole('columnheader', { name: 'Đang có hàng' })).toBeNull()
    expect(screen.queryByRole('button', { name: /Mã kế toán, mã liên kết/ })).toBeNull()
  })

  it('cannot delete a documented sub warehouse, can delete one without documents', async () => {
    const user = userEvent.setup()
    render(<Harness />)
    expect(within(rowOf('Nguyên liệu')).queryByRole('button', { name: /Xóa kho con/ })).toBeNull()
    await user.click(within(rowOf('Lỗi')).getByRole('button', { name: /Xóa kho con/ }))
    expect(latest.find((d) => d.id === 15)?.removed).toBe(true)
    expect(screen.getByRole('button', { name: /Lấy lại kho con vừa xóa/ })).toBeInTheDocument()
  })

  it('adds an unsaved row that is deleted outright and has no stop-using button', async () => {
    const user = userEvent.setup()
    render(<Harness />)
    const before = screen.getAllByRole('button', { name: 'Ngừng dùng' }).length
    await user.click(screen.getByRole('button', { name: /Thêm kho con/ }))
    expect(latest.at(-1)?.id).toBeNull()
    expect(screen.getAllByRole('button', { name: 'Ngừng dùng' })).toHaveLength(before)
    await user.click(screen.getByRole('button', { name: 'Xóa kho con dòng 7' }))
    expect(latest).toHaveLength(DEGO_CT.subs.length)
  })
})
