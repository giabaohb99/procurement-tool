import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Contract } from '../types/contract'
import type { Supplier } from '../types/supplier'
import { ContractProcessingActions } from './contract-processing-actions'
import { ProcessorFlagButton } from './processor-flag-button'

const state = vi.hoisted(() => ({ perms: new Set<string>(), mutate: vi.fn(), enable: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/shared/ui/date-picker', () => ({
  DatePicker: ({ id, value, onChange }: { id?: string; value: string; onChange: (v: string) => void }) => (
    <input id={id} aria-label="Ngày hết hạn mới" value={value} onChange={(e) => onChange(e.target.value)} />
  ),
}))
vi.mock('../hooks/use-processor-docs', () => ({
  useContractFlags: () => ({
    get mutate() {
      return state.mutate
    },
    isPending: false,
  }),
  useEnableProcessorFlag: () => ({
    get mutate() {
      return state.enable
    },
    isPending: false,
  }),
}))

const contract = (patch: Partial<Contract> = {}) =>
  ({ id: 4, code: 'HD00041', end_date: '2026-03-01', is_processing: true, is_renewing: false, ...patch }) as Contract

describe('ContractProcessingActions', () => {
  beforeEach(() => {
    state.perms = new Set(['supplier_license.write'])
    state.mutate = vi.fn()
  })

  it('shows nothing without supplier_license.write, even with contract.write', () => {
    state.perms = new Set(['contract.write'])
    const { container } = render(<ContractProcessingActions contract={contract()} />)
    expect(container).toBeEmptyDOMElement()
  })

  it('renew sends only the new end date and the note', () => {
    render(<ContractProcessingActions contract={contract()} />)
    fireEvent.click(screen.getByRole('button', { name: 'Gia hạn hợp đồng' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu ngày mới' }))
    expect(screen.getByText('Chọn ngày hết hạn mới')).toBeInTheDocument()
    expect(state.mutate).not.toHaveBeenCalled()

    fireEvent.change(screen.getByLabelText('Ngày hết hạn mới'), { target: { value: '2026-03-01' } })   // R1: đúng ngày cũ
    fireEvent.click(screen.getByRole('button', { name: 'Lưu ngày mới' }))
    expect(screen.getByText('Ngày mới trùng ngày hết hạn hiện tại')).toBeInTheDocument()
    expect(state.mutate).not.toHaveBeenCalled()

    fireEvent.change(screen.getByLabelText('Ngày hết hạn mới'), { target: { value: '2027-03-01' } })
    fireEvent.change(screen.getByLabelText('Ghi chú'), { target: { value: 'ký phụ lục' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu ngày mới' }))
    expect(state.mutate).toHaveBeenCalledWith({ end_date: '2027-03-01', renewal_note: 'ký phụ lục' }, expect.anything())
  })

  it('hides renewing and renew buttons on an ordinary contract; toggles the processing mark', () => {
    render(<ContractProcessingActions contract={contract({ is_processing: false })} />)
    expect(screen.queryByRole('button', { name: 'Gia hạn hợp đồng' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Đánh dấu đang gia hạn' })).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: 'Đánh dấu hợp đồng gia công' }))
    expect(state.mutate).toHaveBeenCalledWith({ is_processing: true })
  })

  it('a renewing contract offers to remove the mark in one click', () => {
    render(<ContractProcessingActions contract={contract({ is_renewing: true })} />)
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ đánh dấu đang gia hạn' }))
    expect(state.mutate).toHaveBeenCalledWith({ is_renewing: false })
  })

  it('drops the two mark buttons for someone who can edit the form, which has the same switches', () => {
    state.perms = new Set(['supplier_license.write', 'contract.write'])
    const { rerender } = render(<ContractProcessingActions contract={contract({ can_edit: true })} />)
    expect(screen.getAllByRole('button').map((b) => b.textContent)).toEqual(['Gia hạn hợp đồng'])
    //  Có quyền ghi nhưng hợp đồng nằm ngoài phạm vi ghi: biểu mẫu chỉ xem nên vẫn cần đủ ba nút.
    rerender(<ContractProcessingActions contract={contract({ can_edit: false })} />)
    expect(screen.getAllByRole('button')).toHaveLength(3)
  })

  it('no renewing button when the contract has no end date', () => {
    render(<ContractProcessingActions contract={contract({ end_date: '' })} />)
    expect(screen.queryByRole('button', { name: 'Đánh dấu đang gia hạn' })).toBeNull()
  })

  it('G6: all three buttons are disabled while the form has unsaved edits', () => {
    render(<ContractProcessingActions contract={contract()} formDirty />)
    for (const name of ['Bỏ đánh dấu hợp đồng gia công', 'Đánh dấu đang gia hạn', 'Gia hạn hợp đồng']) {
      expect(screen.getByRole('button', { name })).toBeDisabled()
    }
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ đánh dấu hợp đồng gia công' }))
    expect(state.mutate).not.toHaveBeenCalled()
  })

  it('G7: the renewing dialog talks about the contract, not a license', () => {
    render(<ContractProcessingActions contract={contract()} />)
    fireEvent.click(screen.getByRole('button', { name: 'Đánh dấu đang gia hạn' }))
    expect(screen.getByText(/^Hợp đồng đã quá hạn/)).toBeInTheDocument()
    expect(screen.queryByText(/^Giấy đã quá hạn/)).toBeNull()
  })
})

describe('ProcessorFlagButton', () => {
  const supplier = (patch: Partial<Supplier> = {}) => ({ id: 3, code: 'NGC', is_processor: false, ...patch }) as Supplier

  beforeEach(() => {
    state.enable = vi.fn()
  })

  it('shows for supplier_license.write without supplier.write on a non-processor, and only turns the flag on', () => {
    state.perms = new Set(['supplier_license.write'])
    render(<ProcessorFlagButton supplier={supplier()} />)
    fireEvent.click(screen.getByRole('button', { name: 'Đánh dấu là nơi gia công' }))
    expect(state.enable).toHaveBeenCalled()
    expect(screen.queryByText(/Bỏ đánh dấu/)).toBeNull()
  })

  it('hides when the supplier is already a processor, when the user can edit suppliers, or lacks the write key', () => {
    state.perms = new Set(['supplier_license.write'])
    const { rerender, container } = render(<ProcessorFlagButton supplier={supplier({ is_processor: true })} />)
    expect(container).toBeEmptyDOMElement()
    state.perms = new Set(['supplier_license.write', 'supplier.write'])
    rerender(<ProcessorFlagButton supplier={supplier()} />)
    expect(container).toBeEmptyDOMElement()
    state.perms = new Set()
    rerender(<ProcessorFlagButton supplier={supplier()} />)
    expect(container).toBeEmptyDOMElement()
  })
})
