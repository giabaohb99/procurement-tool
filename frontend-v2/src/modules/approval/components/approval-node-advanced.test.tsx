import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ApprovalNodeAdvanced } from './approval-node-advanced'

const { mockUseBranchCodes } = vi.hoisted(() => ({ mockUseBranchCodes: vi.fn() }))

vi.mock('../hooks/use-approvals', () => ({
  useApprovalBranchCodes: mockUseBranchCodes,
}))

vi.mock('./node-condition-builder', () => ({ NodeConditionBuilder: () => null }))

const options = {
  node_kinds: [],
  flow_roles: [],
  approver_kinds: [],
  multi_modes: [],
  skip_modes: [],
  on_no_approver: [],
  branch_modes: [
    { value: 0, label: 'Chọn một nhánh theo điều kiện' },
    { value: 1, label: 'Chạy mọi nhánh cùng lúc' },
  ],
}

describe('ApprovalNodeAdvanced — G1 nhánh chạy cùng lúc', () => {
  beforeEach(() => mockUseBranchCodes.mockReset())

  it('lets the designer type a branch code when the document type registers none', () => {
    mockUseBranchCodes.mockReturnValue({ data: [] })
    const onChange = vi.fn()
    render(
      <ApprovalNodeAdvanced
        form={{ branch_code: '' }}
        options={options}
        employees={[]}
        entity="g1"
        onChange={onChange}
      />,
    )
    expect(mockUseBranchCodes).toHaveBeenCalledWith('g1')
    fireEvent.change(screen.getByPlaceholderText('VD: GIA_VON'), { target: { value: ' NVL ' } })
    expect(onChange).toHaveBeenCalledWith('branch_code', 'NVL')
    expect(screen.getByText('Cách chạy các nhánh của chặng này')).toBeInTheDocument()
  })

  it('shows a picker instead of free text when the document type registers codes', () => {
    mockUseBranchCodes.mockReturnValue({ data: [{ code: 'GIA_VON', label: 'Giá vốn' }] })
    render(
      <ApprovalNodeAdvanced
        form={{ branch_code: 'GIA_VON' }}
        options={options}
        employees={[]}
        entity="production_order"
        onChange={vi.fn()}
      />,
    )
    expect(screen.queryByPlaceholderText('VD: GIA_VON')).not.toBeInTheDocument()
    expect(screen.getByText('Giá vốn (GIA_VON)')).toBeInTheDocument()
  })

  it('hides the default-branch box when the stage runs every branch at once', () => {
    mockUseBranchCodes.mockReturnValue({ data: [] })
    const { rerender } = render(
      <ApprovalNodeAdvanced
        form={{ branch_mode: 0 }}
        options={options}
        employees={[]}
        entity="g1"
        onChange={vi.fn()}
      />,
    )
    expect(screen.getByText('Là nhánh mặc định của chặng này')).toBeInTheDocument()
    rerender(
      <ApprovalNodeAdvanced
        form={{ branch_mode: 1 }}
        options={options}
        employees={[]}
        entity="g1"
        onChange={vi.fn()}
      />,
    )
    expect(screen.queryByText('Là nhánh mặc định của chặng này')).not.toBeInTheDocument()
  })
})
