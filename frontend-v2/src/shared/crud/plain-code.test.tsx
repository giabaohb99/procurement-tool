import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useForm } from 'react-hook-form'
import { describe, expect, it, vi } from 'vitest'

import { CrudField } from './crud-field'
import { isPlainCode, PLAIN_CODE_MESSAGE, PLAIN_CODE_RULE } from './plain-code'
import type { CrudFormField } from './types'

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))

const CODE_FIELD: CrudFormField = {
  name: 'code',
  label: 'Mã kho',
  type: 'text',
  required: true,
  readonlyOnEdit: true,
  pattern: PLAIN_CODE_RULE,
}

function Harness({ isReadonly, onSubmit }: { isReadonly?: boolean; onSubmit: (v: Record<string, unknown>) => void }) {
  const {
    register,
    control,
    handleSubmit,
    formState: { errors },
  } = useForm<Record<string, unknown>>({ defaultValues: { code: isReadonly ? 'NL_DEGO' : '' } })
  return (
    <QueryClientProvider client={new QueryClient()}>
      <form onSubmit={handleSubmit(onSubmit)}>
        <CrudField field={CODE_FIELD} register={register} control={control} errors={errors} isReadonly={isReadonly} />
        <button type="submit">Lưu</button>
      </form>
    </QueryClientProvider>
  )
}

describe('plain catalog code rule (bao-CR-810)', () => {
  it('accepts letters and digits written together, rejects separators, spaces, accents and empty', () => {
    for (const ok of ['NLDEGO', 'kho1', 'K2']) expect(isPlainCode(ok)).toBe(true)
    for (const bad of ['NL_DEGO', 'NL-DEGO', 'NL DEGO', ' NLDEGO', 'NLDEGO ', 'KHÔ1', 'NL.DEGO', '']) {
      expect(isPlainCode(bad)).toBe(false)
    }
  })

  it('uses the exact message the backend returns, so the form and the 422 say the same thing', () => {
    expect(PLAIN_CODE_MESSAGE).toBe('Mã chỉ gồm chữ không dấu và số viết liền, không dùng dấu gạch, khoảng trắng')
  })

  it('blocks saving a new code with an underscore and shows the Vietnamese message', async () => {
    const onSubmit = vi.fn()
    render(<Harness onSubmit={onSubmit} />)
    await userEvent.type(screen.getByLabelText(/Mã kho/), 'NL_DEGO')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText(PLAIN_CODE_MESSAGE)).toBeInTheDocument()
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('saves a code written together', async () => {
    const onSubmit = vi.fn()
    render(<Harness onSubmit={onSubmit} />)
    await userEvent.type(screen.getByLabelText(/Mã kho/), 'NLDEGO')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(onSubmit).toHaveBeenCalled())
    expect(screen.queryByText(PLAIN_CODE_MESSAGE)).not.toBeInTheDocument()
  })

  it('does not block editing an old record whose code still has an underscore', async () => {
    const onSubmit = vi.fn()
    render(<Harness isReadonly onSubmit={onSubmit} />)
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(onSubmit).toHaveBeenCalled())
  })
})
