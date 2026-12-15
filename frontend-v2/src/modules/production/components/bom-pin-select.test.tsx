import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomPinSelect } from './bom-pin-select'

const list = vi.hoisted(() => vi.fn())
vi.mock('../api/bom-api', () => ({ bomApi: { list: (...a: unknown[]) => list(...a) } }))

const renderPin = (props: Partial<React.ComponentProps<typeof BomPinSelect>> = {}) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <BomPinSelect componentId={9} pinnedId={null} pinnedCode="" onChange={vi.fn()} {...props} />
    </QueryClientProvider>,
  )

beforeEach(() => list.mockReset().mockResolvedValue({ items: [{ id: 5, code: 'BDM_BTP_01', version_no: 1 }], total: 1 }))

describe('BomPinSelect', () => {
  it('shows the pinned bom even when it is no longer in the active list (Radix trigger never empty)', () => {
    renderPin({ pinnedId: 77, pinnedCode: 'BDM_CU_09' })
    expect(screen.getByRole('combobox', { name: 'Ghim bản' })).toHaveTextContent('BDM_CU_09')
  })

  it('falls back to "bản #id" when the server did not send the code', () => {
    renderPin({ pinnedId: 77 })
    expect(screen.getByRole('combobox', { name: 'Ghim bản' })).toHaveTextContent('bản #77')
  })

  it('does not hit the API on mount (200-row table), only after hover, and asks for active boms of that component', async () => {
    const { container } = renderPin()
    expect(list).not.toHaveBeenCalled()
    fireEvent.pointerEnter(container.firstElementChild as Element)
    await waitFor(() => expect(list).toHaveBeenCalledTimes(1))
    expect(list.mock.calls[0][0]).toMatchObject({ product_id: 9, status: [3] })
  })

  it('a line without a component cannot be pinned', () => {
    renderPin({ componentId: null })
    expect(screen.queryByRole('combobox')).toBeNull()
    expect(list).not.toHaveBeenCalled()
  })
})
