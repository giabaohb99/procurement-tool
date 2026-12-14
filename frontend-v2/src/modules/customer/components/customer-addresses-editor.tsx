import { useMemo } from 'react'
import { Plus, Trash2 } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Input } from '@/shared/ui/input'
import type { CustomerAddress } from '../types/customer'
import { markOnly } from '../utils/customer-form-rules'

const EMPTY_ADDRESS: CustomerAddress = { label: '', receiver: '', phone: '', address: '', is_default: false }

interface CustomerAddressesEditorProps {
  rows: CustomerAddress[]
  /** Không có = chỉ xem. */
  onChange?: (rows: CustomerAddress[]) => void
}

/** Bảng địa chỉ giao của khách — một địa chỉ mặc định (đơn hàng tự điền người nhận / điện thoại / địa chỉ này). */
export function CustomerAddressesEditor({ rows, onChange }: CustomerAddressesEditorProps) {
  const editable = !!onChange
  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'no', header: 'STT', width: 56, sortable: false },
      { key: 'label', header: 'Tên gợi nhớ', width: 160 },
      { key: 'receiver', header: 'Người nhận', width: 200 },
      { key: 'phone', header: 'Điện thoại', width: 150 },
      { key: 'address', header: editable ? 'Địa chỉ *' : 'Địa chỉ', width: 360, wrap: true },
      { key: 'is_default', header: 'Mặc định', width: 100, align: 'center' },
      ...(editable ? [{ key: 'remove', header: 'Xóa dòng', width: 80, sortable: false }] : []),
    ],
    [editable],
  )
  const patch = (index: number, value: Partial<CustomerAddress>) =>
    onChange?.(rows.map((row, i) => (i === index ? { ...row, ...value } : row)))
  const text = (index: number, row: CustomerAddress, key: 'label' | 'receiver' | 'phone' | 'address', max: number, label: string) =>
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

  const renderCell = (key: string, row: CustomerAddress, index: number) => {
    switch (key) {
      case 'no':
        return index + 1
      case 'label':
        return text(index, row, 'label', 100, 'Tên gợi nhớ')
      case 'receiver':
        return text(index, row, 'receiver', 255, 'Người nhận')
      case 'phone':
        return text(index, row, 'phone', 30, 'Điện thoại')
      case 'address':
        return text(index, row, 'address', 500, 'Địa chỉ')
      case 'is_default':
        return (
          <span className="flex justify-center">
            <Checkbox
              checked={row.is_default}
              disabled={!editable}
              aria-label={`Địa chỉ mặc định dòng ${index + 1}`}
              onCheckedChange={(v) => onChange?.(markOnly(rows, index, 'is_default', v === true))}
            />
          </span>
        )
      case 'remove':
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            aria-label={`Xóa địa chỉ dòng ${index + 1}`}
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
      storageKey={`customer.addresses.${editable ? 'edit' : 'view'}`}
      rowKey={(row, index) => row.id ?? `new-${index}`}
      renderCell={renderCell}
      title={`Địa chỉ giao hàng (${rows.length})`}
      emptyMessage="Chưa có địa chỉ giao hàng."
      actions={
        editable ? (
          <Button
            type="button"
            size="sm"
            variant="outline"
            onClick={() => onChange?.([...rows, { ...EMPTY_ADDRESS, is_default: rows.length === 0 }])}
          >
            <Plus />
            Thêm địa chỉ
          </Button>
        ) : undefined
      }
    />
  )
}
