import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { useForm } from 'react-hook-form'
import { describe, expect, it } from 'vitest'

import type { CrudRecord } from '@/shared/crud'
import { ContractTitleField } from './contract-title-field'

function Harness({ code = 'MIA' }: { code?: string }) {
  const { control, setValue } = useForm<CrudRecord>({ defaultValues: { title: '', party_code: code, contract_type: 'purchase' } })
  return (
    <>
      <ContractTitleField control={control} name="title" disabled={false} />
      <button onClick={() => setValue('contract_type', 'principle')}>đổi loại</button>
      <button onClick={() => setValue('contract_type', 'other')}>loại khác</button>
    </>
  )
}
const input = () => screen.getByLabelText<HTMLInputElement>(/Tên hợp đồng/)

describe('ContractTitleField', () => {
  it('fills the name from the party code and type, and follows a type change', async () => {
    render(<Harness />)
    await waitFor(() => expect(input().value).toBe('MIA - Hợp đồng mua bán'))
    fireEvent.click(screen.getByText('đổi loại'))
    await waitFor(() => expect(input().value).toBe('MIA - Hợp đồng nguyên tắc'))
    fireEvent.click(screen.getByText('loại khác'))
    await waitFor(() => expect(input().value).toBe('MIA - Hợp đồng'))
  })

  it('never overwrites a name the user typed', async () => {
    render(<Harness />)
    await waitFor(() => expect(input().value).not.toBe(''))
    fireEvent.change(input(), { target: { value: 'Hợp đồng riêng' } })
    fireEvent.click(screen.getByText('đổi loại'))
    await waitFor(() => expect(input().value).toBe('Hợp đồng riêng'))
  })

  it('stays empty while there is no party code', () => {
    render(<Harness code="  " />)
    expect(input().value).toBe('')
  })
})
