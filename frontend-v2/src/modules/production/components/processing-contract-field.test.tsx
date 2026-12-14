import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { useEffect } from 'react'
import { useForm, type UseFormReturn } from 'react-hook-form'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { CrudRecord } from '@/shared/crud'
import { ProcessingContractField } from './processing-contract-field'

const state = vi.hoisted(() => ({ list: vi.fn() }))
const perms = vi.hoisted(() => ({ set: new Set<string>(['supplier_license.write']) }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => perms.set.has(`${e}.${a}`) }),
}))
vi.mock('../api/supplier-api', () => ({ supplierApi: { list: (...args: unknown[]) => state.list(...args) } }))

let form: UseFormReturn<CrudRecord>

function Harness({ initial, onReady }: { initial: CrudRecord; onReady: (f: UseFormReturn<CrudRecord>) => void }) {
  const methods = useForm<CrudRecord>({ defaultValues: initial })
  useEffect(() => onReady(methods), [methods, onReady])
  return <ProcessingContractField control={methods.control} name="is_processing" disabled={false} />
}

const ready = (f: UseFormReturn<CrudRecord>) => {
  form = f
}

describe('ProcessingContractField', () => {
  beforeEach(() => {
    perms.set = new Set(['supplier_license.write'])
    state.list = vi.fn().mockResolvedValue({ items: [{ code: 'NGC', is_processor: true }], total: 1 })
  })

  it('pre-ticks for a processor party code but keeps the value untouched (null, server decides)', async () => {
    render(<Harness onReady={ready} initial={{ party_type: 'supplier', party_code: '', is_processing: null }} />)
    expect(screen.getByRole('checkbox')).not.toBeChecked()
    act(() => form.setValue('party_code', 'NGC'))
    await waitFor(() => expect(screen.getByRole('checkbox')).toBeChecked(), { timeout: 2000 })
    expect(form.getValues('is_processing')).toBeNull()
  })

  it('does not tick for a code that only partly matches', async () => {
    state.list = vi.fn().mockResolvedValue({ items: [{ code: 'NGC2', is_processor: true }], total: 1 })
    render(<Harness onReady={ready} initial={{ party_type: 'supplier', party_code: 'NGC', is_processing: null }} />)
    await waitFor(() => expect(state.list).toHaveBeenCalled(), { timeout: 2000 })
    expect(screen.getByRole('checkbox')).not.toBeChecked()
  })

  it('once the user unticks, the choice is sent as false and not overwritten by the lookup', async () => {
    render(<Harness onReady={ready} initial={{ party_type: 'supplier', party_code: 'NGC', is_processing: null }} />)
    await waitFor(() => expect(screen.getByRole('checkbox')).toBeChecked(), { timeout: 2000 })
    fireEvent.click(screen.getByRole('checkbox'))
    expect(form.getValues('is_processing')).toBe(false)
    act(() => form.setValue('party_code', 'NGC'))
    expect(screen.getByRole('checkbox')).not.toBeChecked()
  })

  it('without supplier_license.write it never guesses (the server would not set the flag either)', async () => {
    perms.set = new Set()
    render(<Harness onReady={ready} initial={{ party_type: 'supplier', party_code: 'NGC', is_processing: null }} />)
    await new Promise((r) => setTimeout(r, 600))
    expect(state.list).not.toHaveBeenCalled()
    expect(screen.getByRole('checkbox')).not.toBeChecked()
  })
})
