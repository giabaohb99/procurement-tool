import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { BomLabelProblem } from '../types/bom-label-check'
import { BomLabelMismatchNotice } from './bom-label-mismatch-notice'

const state = vi.hoisted(() => ({ perms: new Set<string>(), items: [] as unknown[], enabled: false, revise: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../hooks/use-revise-bom', () => ({ useReviseBom: () => ({ reviseBom: state.revise, pending: false }) }))
vi.mock('../hooks/use-bom-label-check', () => ({
  useBomLabelCheck: (_id: number, enabled: boolean) => {
    state.enabled = enabled
    return { data: enabled ? { expected_names: ['Nhãn Alpha'], expected_bom_code: 'BDM_X_01', items: state.items } : undefined }
  },
}))

const problem = (patch: Partial<BomLabelProblem> = {}): BomLabelProblem => ({
  id: 2, code: 'BDM_X_02', status: 1, status_label: 'Nháp', problem: 'different',
  labels: [{ line_no: 3, code: 'NH3', name: 'Nhãn Beta' }], ...patch,
})
const show = (props: Partial<Parameters<typeof BomLabelMismatchNotice>[0]> = {}) =>
  render(<MemoryRouter><BomLabelMismatchNotice productId={7} {...props} /></MemoryRouter>)

beforeEach(() => {
  state.perms = new Set(['bom.read', 'bom.write', 'bom.approve'])
  state.items = [problem()]
  state.revise.mockReset()
})

describe('BomLabelMismatchNotice', () => {
  it('names the bom, the line, both label names, and links straight to edit mode', () => {
    show()
    const box = screen.getByRole('alert')
    expect(box).toHaveTextContent('chưa cùng tên')
    expect(box).toHaveTextContent('BDM_X_01: Nhãn Alpha')
    expect(box).toHaveTextContent('Dòng 3: Nhãn Beta')
    expect(screen.getByRole('link', { name: 'Sửa nhãn của BDM_X_02' })).toHaveAttribute('href', '/production/boms/2?edit=1')
  })

  it('stays silent when every bom matches or the user cannot read boms', () => {
    state.items = []
    const { unmount } = show()
    expect(screen.queryByRole('alert')).toBeNull()
    unmount()
    state.items = [problem()]
    state.perms = new Set()
    show()
    expect(state.enabled).toBe(false)
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('a bom without any label line says so', () => {
    state.items = [problem({ problem: 'missing', labels: [] })]
    show()
    expect(screen.getByRole('alert')).toHaveTextContent('Có định mức chưa có nhãn')
    expect(screen.getByRole('alert')).toHaveTextContent('Chưa có dòng Nhãn')
  })

  it('an active bom is changed through a revision, even when it is the one on screen', () => {
    state.perms.add('bom.create')
    state.items = [problem({ status: 3 })]
    show({ currentBomId: 2, onEditCurrent: vi.fn() })
    fireEvent.click(screen.getByRole('button', { name: 'Lập bản sửa của BDM_X_02' }))
    expect(state.revise).toHaveBeenCalledWith(2)
  })

  it('a pending bom, or a reader without write, only gets Mở bản', () => {
    state.items = [problem({ status: 2 })]
    const { unmount } = show()
    expect(screen.getByRole('link', { name: 'Mở bản' })).toHaveAttribute('href', '/production/boms/2')
    unmount()
    state.items = [problem()]
    state.perms = new Set(['bom.read'])
    show()
    expect(screen.getByRole('link', { name: 'Mở bản' })).toBeInTheDocument()
  })

  it('on the page of that bom, Sửa opens the editor in place; while editing there is no button', () => {
    const onEditCurrent = vi.fn()
    const { unmount } = show({ currentBomId: 2, onEditCurrent })
    fireEvent.click(screen.getByRole('button', { name: 'Sửa nhãn của BDM_X_02' }))
    expect(onEditCurrent).toHaveBeenCalledTimes(1)
    unmount()
    show({ currentBomId: 2, onEditCurrent, editing: true })
    expect(screen.queryByRole('button')).toBeNull()
    expect(screen.queryByRole('link')).toBeNull()
  })
})
