import { useState } from 'react'

import { SUPPLIER_LICENSE_TYPE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { DatePicker } from '@/shared/ui/date-picker'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { formatDate } from '@/shared/utils/format-date'
import type { SupplierLicense, SupplierLicenseInput } from '../types/processor'
import {
  LICENSE_TYPE_BUSINESS_REGISTRATION,
  LICENSE_TYPE_OTHER,
  initialLicenseValues,
  toLicensePayload,
  validateLicense,
  type LicenseFormMode,
} from '../utils/license-form'

const TITLES: Record<LicenseFormMode, string> = {
  create: 'Thêm giấy phép',
  edit: 'Sửa giấy phép',
  renew: 'Gia hạn giấy phép',
}

/** Hộp Thêm / Sửa / Gia hạn giấy phép (phase-02 mục 3.3). */
export function LicenseFormDialog({
  mode,
  license,
  pending,
  onClose,
  onSave,
}: {
  mode: LicenseFormMode
  license?: SupplierLicense | null
  pending: boolean
  onClose: () => void
  onSave: (body: SupplierLicenseInput) => void
}) {
  const [values, setValues] = useState<SupplierLicenseInput>(() => initialLicenseValues(mode, license))
  const [errors, setErrors] = useState<ReturnType<typeof validateLicense>>({})
  const set = <K extends keyof SupplierLicenseInput>(key: K, value: SupplierLicenseInput[K]) => {
    setValues((prev) => ({ ...prev, [key]: value }))
    setErrors((prev) => ({ ...prev, [key]: undefined }))
  }

  const submit = () => {
    const found = validateLicense(values)
    setErrors(found)
    if (Object.values(found).some(Boolean)) return
    onSave(toLicensePayload(values))
  }

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>{TITLES[mode]}</DialogTitle>
          <DialogDescription>
            {mode === 'renew' && license
              ? `Giấy cũ: ${license.license_no || 'không số'}${license.valid_to ? `, hết hạn ${formatDate(license.valid_to)}` : ''}. Lưu giấy mới thì giấy cũ chuyển sang đã thay.`
              : 'Tệp quét đính kèm ở khung chi tiết giấy phép sau khi lưu.'}
          </DialogDescription>
        </DialogHeader>

        <div className="grid gap-3 sm:grid-cols-2">
          <div className="space-y-1.5 sm:col-span-2">
            <Label htmlFor="license-type">
              Loại giấy <span className="text-destructive">*</span>
            </Label>
            <Select
              value={values.license_type ? String(values.license_type) : ''}
              onValueChange={(v) => {
                const type = Number(v)
                set('license_type', type)
                if (mode === 'create') set('is_perpetual', type === LICENSE_TYPE_BUSINESS_REGISTRATION)
              }}
            >
              <SelectTrigger id="license-type" aria-label="Loại giấy">
                <SelectValue placeholder="Chọn loại giấy" />
              </SelectTrigger>
              <SelectContent>
                {SUPPLIER_LICENSE_TYPE.map((t) => (
                  <SelectItem key={t.value} value={t.value}>
                    {t.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {errors.license_type && <p className="text-xs text-destructive">{errors.license_type}</p>}
          </div>

          {values.license_type === LICENSE_TYPE_OTHER && (
            <div className="space-y-1.5 sm:col-span-2">
              <Label htmlFor="license-name">
                Tên giấy <span className="text-destructive">*</span>
              </Label>
              <Input
                id="license-name"
                value={values.license_name}
                maxLength={255}
                onChange={(e) => set('license_name', e.target.value)}
              />
              {errors.license_name && <p className="text-xs text-destructive">{errors.license_name}</p>}
            </div>
          )}

          <div className="space-y-1.5">
            <Label htmlFor="license-no">Số giấy</Label>
            <Input
              id="license-no"
              value={values.license_no}
              maxLength={100}
              onChange={(e) => set('license_no', e.target.value)}
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="license-issuer">Nơi cấp</Label>
            <Input
              id="license-issuer"
              value={values.issuer}
              maxLength={255}
              onChange={(e) => set('issuer', e.target.value)}
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="license-issued">Ngày cấp</Label>
            <DatePicker
              id="license-issued"
              clearable
              value={values.issued_date ?? ''}
              onChange={(v) => set('issued_date', v || null)}
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="license-valid-to">Ngày hết hạn</Label>
            <DatePicker
              id="license-valid-to"
              clearable
              disabled={values.is_perpetual}
              value={values.is_perpetual ? '' : (values.valid_to ?? '')}
              onChange={(v) => set('valid_to', v || null)}
            />
            {errors.valid_to && <p className="text-xs text-destructive">{errors.valid_to}</p>}
          </div>
          <div className="flex items-center gap-2 sm:col-span-2">
            <Checkbox
              id="license-perpetual"
              checked={values.is_perpetual}
              onCheckedChange={(next) => set('is_perpetual', next === true)}
            />
            <Label htmlFor="license-perpetual">Không thời hạn</Label>
          </div>
          <div className="space-y-1.5 sm:col-span-2">
            <Label htmlFor="license-note">Ghi chú</Label>
            <Textarea
              id="license-note"
              value={values.note}
              maxLength={500}
              onChange={(e) => set('note', e.target.value)}
            />
          </div>
        </div>

        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>
            Hủy
          </Button>
          <Button type="button" disabled={pending} onClick={submit}>
            {mode === 'renew' ? 'Lưu giấy mới' : 'Lưu'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
