import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { useForm } from 'react-hook-form'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { resolveFormFields, type CrudRecord } from '@/shared/crud'
import { CrudFormFields } from '@/shared/crud/crud-form-fields'
import { UNIT_CRUD_CONFIG } from '../config/unit-crud'

const state = vi.hoisted(() => ({ items: [] as unknown[] }))
vi.mock('@/shared/crud/use-crud', async (load) => ({
  ...(await load<object>()),
  useCrudList: () => ({ data: { items: state.items, total: state.items.length }, isPlaceholderData: false }),
  useCrudSourceOptions: () => ({ data: undefined, isLoading: false }),
}))

const submit = vi.fn()
function Form({ values }: { values: CrudRecord }) {
  const form = useForm<CrudRecord>({ defaultValues: { code: 'KG', name: 'Kg', factor_to_base: null, is_base: false, must_be_whole: false, is_active: true, ...values } })
  return (
    <form onSubmit={(e) => void form.handleSubmit((v) => submit(v))(e)}>
      <CrudFormFields fields={resolveFormFields(UNIT_CRUD_CONFIG.formFields, {})} register={form.register} control={form.control}
        errors={form.formState.errors} watch={form.watch} isReadonly={() => false} />
      <button type="submit">Lưu</button>
    </form>
  )
}
const factorBox = () => screen.getByLabelText('Hệ số quy đổi')

describe('unit conversion fields', () => {
  beforeEach(() => {
    submit.mockReset()
    state.items = [{ id: 9, name: 'Gram', category: 2, is_base: true }]
  })

  it('shows factor and base only for a physical group', () => {
    const { unmount } = render(<Form values={{ category: 6 }} />)
    expect(screen.queryByLabelText('Hệ số quy đổi')).toBeNull()
    expect(screen.queryByText('Là đơn vị gốc')).toBeNull()
    expect(screen.getByLabelText('Chỉ nhập số nguyên')).toBeInTheDocument()
    unmount()
    render(<Form values={{ category: 2 }} />)
    expect(factorBox()).toBeInTheDocument()
  })

  it('reads 1.000 as one thousand and spells the conversion out', async () => {
    render(<Form values={{ category: 2 }} />)
    expect(screen.getByText(/1 Kg bằng bao nhiêu Gram/)).toBeInTheDocument()
    fireEvent.change(factorBox(), { target: { value: '1.000' } })
    expect(screen.getByText('1 Kg = 1.000 Gram')).toBeInTheDocument()
    fireEvent.click(screen.getByText('Lưu'))
    await waitFor(() => expect(submit).toHaveBeenCalledWith(expect.objectContaining({ factor_to_base: '1000' })))
  })

  it('blocks saving a malformed or zero factor', async () => {
    render(<Form values={{ category: 2, factor_to_base: '1000.0000000000' }} />)
    expect(factorBox()).toHaveValue('1000')
    fireEvent.change(factorBox(), { target: { value: '0' } })
    fireEvent.click(screen.getByText('Lưu'))
    expect(await screen.findByText('Hệ số phải lớn hơn 0')).toBeInTheDocument()
    fireEvent.change(factorBox(), { target: { value: '12a' } })
    fireEvent.click(screen.getByText('Lưu'))
    await waitFor(() => expect(screen.getByText(/dùng dấu phẩy/)).toBeInTheDocument())
    expect(submit).not.toHaveBeenCalled()
  })

  it('locks the base switch when the group already has one, and hides the factor of a base unit', () => {
    const { unmount } = render(<Form values={{ category: 2 }} />)
    expect(screen.getByText('Gốc của nhóm này là Gram.')).toBeInTheDocument()
    expect(screen.queryByRole('switch', { name: 'Là đơn vị gốc' })).toBeNull()
    unmount()
    render(<Form values={{ name: 'Gram', category: 2, is_base: true, factor_to_base: '1' }} />)
    expect(screen.queryByLabelText('Hệ số quy đổi')).toBeNull()
    fireEvent.click(screen.getByRole('switch', { name: 'Là đơn vị gốc' }))
    expect(screen.getByRole('switch', { name: 'Là đơn vị gốc' })).toBeInTheDocument()
    expect(factorBox()).toBeInTheDocument()
  })
})
