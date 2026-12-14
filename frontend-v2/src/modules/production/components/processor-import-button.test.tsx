import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ProcessorImportButton, type ProcessorImportKind } from './processor-import-button'

type Grants = Partial<Record<string, Partial<Record<string, boolean>>>>
let grants: Grants = {}

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => !!grants[entity]?.[action],
    canAccess: () => true,
  }),
}))

//  Hộp thoại thật cần TanStack Query + API tải tệp; ở đây chỉ kiểm nút khóa đúng đối tượng và sang trang lô.
vi.mock('@/modules/system/components/import-upload-dialog', () => ({
  ImportUploadDialog: (props: { open: boolean; lockedModule?: number; onCreated?: (id: number) => void }) =>
    props.open ? (
      <div data-testid="dialog" data-locked={props.lockedModule}>
        <button onClick={() => props.onCreated?.(42)}>tao-lo</button>
      </div>
    ) : null,
}))

function build(kind: ProcessorImportKind) {
  return render(
    <MemoryRouter initialEntries={['/production/x']}>
      <Routes>
        <Route path="/production/x" element={<ProcessorImportButton kind={kind} />} />
        <Route path="/system/imports/:id" element={<div>chi-tiet-lo</div>} />
      </Routes>
    </MemoryRouter>,
  )
}

const IMPORT = { import: { create: true, read: true } }

beforeEach(() => {
  grants = {}
})

describe('ProcessorImportButton', () => {
  it.each([
    ['contract', { ...IMPORT, contract: { create: true, read: true } }, true],
    ['contract', { ...IMPORT, contract: { read: true }, supplier_license: { write: true } }, true],      // chỉ đánh dấu dòng đã có
    ['contract', { ...IMPORT, contract: { write: true, read: true } }, false],
    ['contract', { import: { create: true }, contract: { create: true, read: true } }, false],   // thiếu import.read: trang lô 403
    ['contract', { ...IMPORT, contract: { create: true } }, false],   // rà cụm 3 N5: thiếu contract.read, trang lô 403
    ['license', { ...IMPORT, supplier_license: { create: true, read: true } }, true],
    ['license', { ...IMPORT, supplier_license: { write: true, read: true } }, false],
    ['license', { import: { read: true }, supplier_license: { create: true, read: true } }, false],
    ['license', { ...IMPORT, supplier_license: { create: true } }, false],   // rà cụm 3 N5: thiếu supplier_license.read
  ] as [ProcessorImportKind, Grants, boolean][])('%s với quyền %j → hiện %s', (kind, given, shown) => {
    grants = given
    build(kind)
    expect(!!screen.queryByRole('button', { name: /Nhập Excel/ })).toBe(shown)
  })

  it.each([
    ['contract', 7],
    ['license', 8],
  ] as [ProcessorImportKind, number][])('%s khóa đúng đối tượng %i rồi sang trang lô', (kind, module) => {
    grants = { ...IMPORT, contract: { create: true, read: true }, supplier_license: { create: true, read: true } }
    build(kind)
    fireEvent.click(screen.getByRole('button', { name: /Nhập Excel/ }))
    expect(screen.getByTestId('dialog').getAttribute('data-locked')).toBe(String(module))
    fireEvent.click(screen.getByText('tao-lo'))
    expect(screen.getByText('chi-tiet-lo')).toBeTruthy()
  })
})
