import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomDetail } from '../types/bom'
import { BomExplodePanel } from './bom-explode-panel'

const state = vi.hoisted(() => ({ mutateAsync: vi.fn(), data: undefined as unknown, isPending: false }))
vi.mock('../hooks/use-bom-explode', () => ({ useBomExplode: () => ({ mutateAsync: state.mutateAsync, data: state.data, isPending: state.isPending }) }))

const bom = { id: 5, base_unit_name: 'Chai' } as BomDetail

beforeEach(() => {
  state.mutateAsync.mockReset().mockResolvedValue({})
  state.data = undefined
  state.isPending = false
})

describe('BomExplodePanel', () => {
  it('nhãn dễ hiểu, mặc định thành phần trực tiếp, câu giải thích theo lựa chọn', async () => {
    render(<BomExplodePanel bom={bom} onScopeChange={() => {}} />)
    expect(screen.getByText('Tính vật tư cần dùng')).toBeInTheDocument()
    expect(screen.getByText('Cần làm')).toBeInTheDocument()
    expect(screen.getByText('Chai')).toBeInTheDocument()
    expect(screen.getByRole('radio', { name: /Thành phần trực tiếp/ })).toBeChecked()
    expect(screen.getByRole('radio', { name: /Tính tới nguyên liệu gốc/ })).not.toBeChecked()
    expect(screen.getByText('Chỉ các dòng của bản này.')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('radio', { name: /Tính tới nguyên liệu gốc/ }))
    expect(screen.getByText('Mở cả bán thành phẩm bên trong.')).toBeInTheDocument()
    expect(screen.queryByText('Chỉ các dòng của bản này.')).not.toBeInTheDocument()
  })

  it('bấm Tính gọi API một tầng với số lượng 1 và báo phạm vi', async () => {
    const onScope = vi.fn()
    render(<BomExplodePanel bom={bom} onScopeChange={onScope} />)
    await userEvent.click(screen.getByRole('button', { name: 'Tính' }))
    expect(state.mutateAsync).toHaveBeenCalledWith({ id: 5, body: { qty: 1, levels: 1 } })
    expect(onScope).toHaveBeenCalledWith({ levels: '1', qty: 1 })
  })

  it('chọn tính tới nguyên liệu gốc thì không gửi giới hạn tầng', async () => {
    render(<BomExplodePanel bom={bom} onScopeChange={() => {}} />)
    await userEvent.click(screen.getByRole('radio', { name: /Tính tới nguyên liệu gốc/ }))
    await userEvent.click(screen.getByRole('button', { name: 'Tính' }))
    expect(state.mutateAsync).toHaveBeenCalledWith({ id: 5, body: { qty: 1 } })
  })
})
