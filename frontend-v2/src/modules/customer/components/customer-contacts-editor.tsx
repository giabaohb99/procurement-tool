import { useMemo } from 'react'
import { Plus, Trash2 } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import type { CustomerContact } from '../types/customer'
import { markOnly } from '../utils/customer-form-rules'

const EMPTY_CONTACT: CustomerContact = { name: '', position: '', phone: '', email: '', is_primary: false, note: '' }

interface CustomerContactsEditorProps {
  rows: CustomerContact[]
  /** Không có = chỉ xem. */
  onChange?: (rows: CustomerContact[]) => void
}

/** Bảng người liên hệ của khách — một liên hệ chính (đơn hàng tự điền người này). */
export function CustomerContactsEditor({ rows, onChange }: CustomerContactsEditorProps) {
  const editable = !!onChange
  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'no', header: 'STT', width: 56, sortable: false },
      { key: 'name', header: editable ? 'Họ tên *' : 'Họ tên', width: 220 },
      { key: 'position', header: 'Chức vụ', width: 160 },
      { key: 'phone', header: 'Điện thoại', width: 150 },
      { key: 'email', header: 'Email', width: 220 },
      { key: 'is_primary', header: 'Liên hệ chính', width: 120, align: 'center' },
      { key: 'note', header: 'Ghi chú', width: 220 },
      ...(editable ? [{ key: 'remove', header: 'Xóa dòng', width: 80, sortable: false }] : []),
    ],
    [editable],
  )
  const patch = (index: number, value: Partial<CustomerContact>) =>
    onChange?.(rows.map((row, i) => (i === index ? { ...row, ...value } : row)))
  const text = (index: number, row: CustomerContact, key: 'name' | 'position' | 'phone' | 'email' | 'note', max: number, label: string) =>
    editable ? (
      <Input
        aria-label={`${label} dòng ${index + 1}`}
        maxLength={max}
        value={row[key]}
        onChange={(e) => patch(index, { [key]: e.target.value })}
      />
    ) : (
      row[key]
    )

  const renderCell = (key: string, row: CustomerContact, index: number) => {
    switch (key) {
      case 'no':
        return index + 1
      case 'name':
        return text(index, row, 'name', 255, 'Họ tên')
      case 'position':
        return text(index, row, 'position', 100, 'Chức vụ')
      case 'phone':
        return text(index, row, 'phone', 30, 'Điện thoại')
      case 'email':
        return text(index, row, 'email', 255, 'Email')
      case 'note':
        return text(index, row, 'note', 500, 'Ghi chú')
      case 'is_primary':
        return (
          <span className="flex justify-center">
            <Checkbox
              checked={row.is_primary}
              disabled={!editable}
              aria-label={`Liên hệ chính dòng ${index + 1}`}
              onCheckedChange={(v) => onChange?.(markOnly(rows, index, 'is_primary', v === true))}
            />
          </span>
        )
      case 'remove':
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            aria-label={`Xóa liên hệ dòng ${index + 1}`}
            onClick={() => onChange?.(rows.filter((_, i) => i !== index))}
          >
            <Trash2 />
          </Button>
        )
      default:
        return null
    }
  }

  return (
    <LinesTable
      columns={columns}
      rows={rows}
      storageKey={`customer.contacts.${editable ? 'edit' : 'view'}`}
      rowKey={(row, index) => row.id ?? `new-${index}`}
      renderCell={renderCell}
      title={`Người liên hệ (${rows.length})`}
      emptyMessage="Chưa có người liên hệ."
      actions={
        editable ? (
          <Button
            type="button"
            size="sm"
            variant="outline"
            onClick={() => onChange?.([...rows, { ...EMPTY_CONTACT, is_primary: rows.length === 0 }])}
          >
            <Plus />
            Thêm liên hệ
          </Button>
        ) : undefined
      }
    />
  )
}
