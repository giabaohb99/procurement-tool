import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import { ATTRIBUTE_DATA_TYPE_CODE, ITEM_CODE_REQUEST_STATUS_CODE as S } from '@/shared/constants/statuses'
import type { ItemCodeRequest } from '../types/item-code-request'
import type { TypeAttribute } from '../types/item-master'
import { ItemCodeRequestActions } from './item-code-request-actions'
import { describeAttributeValue } from '../utils/describe-attribute-value'

const base: ItemCodeRequest = {
  id: 5,
  code: 'KMM001',
  code_type_id: 1,
  proposed_code: 'CPT0001',
  name: 'Chai PET tròn cổ 35',
  invoice_name: '',
  unit: 'Cái',
  hh_code: '',
  attributes: [],
  reason_kind: 1,
  note: '',
  status: S.DRAFT,
  department_id: 0,
  company_id: 0,
  approval_instance_id: 0,
  decision_note: '',
  misa_code: '',
  misa_at: null,
  product_id: 0,
  created_by: 7,
  created_at: null,
  updated_at: null,
}

function renderAs(userId: number, perms: Record<string, boolean>, row: ItemCodeRequest) {
  useAuthStore.setState({
    user: { id: userId, permissions: { item_code_request: { read: true, ...perms } } } as unknown as AuthUser,
  })
  render(
    <QueryClientProvider client={new QueryClient()}>
      <ItemCodeRequestActions row={row} />
    </QueryClientProvider>,
  )
}

afterEach(() => useAuthStore.setState({ user: null }))

describe('ItemCodeRequestActions', () => {
  it('người khai thấy Gửi duyệt ở phiếu nháp, người khác thì không', () => {
    renderAs(7, { create: true }, base)
    expect(screen.getByRole('button', { name: /Gửi duyệt/ })).toBeInTheDocument()
  })

  it('người khai có quyền duyệt cũng không thấy nút Duyệt trên phiếu của mình', () => {
    renderAs(7, { approve: true }, { ...base, status: S.PENDING })
    expect(screen.queryByRole('button', { name: /^Duyệt$/ })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Trả lại/ })).toBeInTheDocument()
  })

  it('phiếu đang chạy luồng nhiều bước thì không duyệt thẳng ở đây', () => {
    renderAs(9, { approve: true }, { ...base, status: S.PENDING, approval_instance_id: 12 })
    expect(screen.queryByRole('button', { name: /^Duyệt$/ })).not.toBeInTheDocument()
    expect(screen.getByText(/duyệt ở màn Phê duyệt/)).toBeInTheDocument()
  })

  it('Kế toán thấy Ghi mã MISA chỉ khi phiếu đã duyệt', () => {
    renderAs(9, { write: true }, { ...base, status: S.APPROVED })
    expect(screen.getByRole('button', { name: /Ghi mã MISA/ })).toBeInTheDocument()
  })

  it('phiếu đã kích hoạt không còn nút hủy', () => {
    renderAs(7, { create: true, cancel: true }, { ...base, status: S.ACTIVATED })
    expect(screen.queryByRole('button', { name: /Hủy phiếu/ })).not.toBeInTheDocument()
  })
})

describe('describeAttributeValue', () => {
  const field = (data_type: number): TypeAttribute => ({
    attribute_id: 1,
    code: 'mau',
    name: 'Màu',
    data_type,
    unit_label: '',
    is_required: true,
    is_identity: false,
    sort_order: 1,
    is_active: true,
    options: [{ id: 3, value: 'Trắng', short_code: '', is_active: true }],
  })

  it('đổi id giá trị chọn ra nhãn, có / không ra chữ, trống ra rỗng', () => {
    expect(describeAttributeValue(field(ATTRIBUTE_DATA_TYPE_CODE.SELECT), 3)).toBe('Trắng')
    expect(describeAttributeValue(field(ATTRIBUTE_DATA_TYPE_CODE.SELECT), 99)).toBe('#99')
    expect(describeAttributeValue(field(ATTRIBUTE_DATA_TYPE_CODE.BOOL), false)).toBe('Không')
    expect(describeAttributeValue(field(ATTRIBUTE_DATA_TYPE_CODE.TEXT), null)).toBe('')
    expect(describeAttributeValue(field(ATTRIBUTE_DATA_TYPE_CODE.NUMBER), '35')).toBe('35')
  })
})
