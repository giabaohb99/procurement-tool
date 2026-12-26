import { apiDelete, apiGet, apiPatch, apiPost } from '@/core/api'
import type { Contract } from '../types/contract'
import type {
  DueResult,
  LegalExpiringResult,
  ProcessorCheckResult,
  SupplierLicense,
  SupplierLicenseInput,
} from '../types/processor'

/** Thân `PATCH /api/contracts/{cid}/processing-flags`: CHỈ bốn trường, trường khác máy chủ trả 422. */
export type ProcessingFlagsInput = {
  is_processing?: boolean
  is_renewing?: boolean
  renewal_note?: string
  end_date?: string
}

/** Tham số giấy pháp lý trên màn hạn (`GET /api/legal-documents/expiring`). */
export type LegalDueParams = {
  within_days?: number
  state?: string[]
  doc_type?: number
  exclude_doc_type?: number
  processor_id?: number
  brand_id?: number
  q?: string
  with_counts?: boolean
  page?: number
  size?: number
}

/** Tham số màn hạn (`GET /api/processor-documents/due`). */
export type DueParams = {
  q?: string
  state?: string
  kind?: string
  supplier_id?: number
  company_id?: number
  within_days?: number
  page?: number
  size?: number
}

/**
 * Hợp đồng và giấy phép nơi gia công (bao-CR-818). Quyền: đọc giấy `supplier_license.read`; ghi `supplier_license.write`
 * (cả ba đường riêng của phòng Sản xuất); thêm `supplier_license.create`; xóa giấy lẻ `supplier_license.delete`.
 */
export const processorApi = {
  updateContractFlags: (cid: number, body: ProcessingFlagsInput) =>
    apiPatch<Contract>(`/api/contracts/${cid}/processing-flags`, body),

  markSupplierContracts: (sid: number) =>
    apiPost<{ marked: number }>(`/api/suppliers/${sid}/processing-contracts/mark`, {}),

  enableProcessorFlag: (sid: number) =>
    apiPatch<{ id: number; code: string; is_processor: boolean }>(`/api/suppliers/${sid}/processor-flag`, {
      is_processor: true,
    }),

  listLicenses: (sid: number, includeInactive: boolean) =>
    apiGet<SupplierLicense[]>(`/api/suppliers/${sid}/licenses`, {
      params: includeInactive ? { include_inactive: true } : {},
    }),

  createLicense: (sid: number, body: SupplierLicenseInput) =>
    apiPost<SupplierLicense>(`/api/suppliers/${sid}/licenses`, body),

  updateLicense: (lid: number, body: Partial<SupplierLicenseInput> & { is_renewing?: boolean; renewal_note?: string }) =>
    apiPatch<SupplierLicense>(`/api/supplier-licenses/${lid}`, body),

  renewLicense: (lid: number, body: SupplierLicenseInput) =>
    apiPost<SupplierLicense>(`/api/supplier-licenses/${lid}/renew`, body),

  deactivateLicense: (lid: number, reason: string) =>
    apiPost<SupplierLicense>(`/api/supplier-licenses/${lid}/deactivate`, { reason }),

  deleteLicense: (lid: number) => apiDelete<void>(`/api/supplier-licenses/${lid}`),

  check: (supplierId: number) =>
    apiPost<ProcessorCheckResult>('/api/processor-checks', { supplier_id: supplierId }),

  listDue: (params: DueParams) => apiGet<DueResult>('/api/processor-documents/due', { params }),

  listLegalExpiring: (params: LegalDueParams) =>
    apiGet<LegalExpiringResult>('/api/legal-documents/expiring', { params }),
}
