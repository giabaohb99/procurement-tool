import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { specialSummary } from '../additions/special-items-card'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import type { OrderRequestInfo } from '../types/production-order'
import { FieldGroup, PlainField } from './detail-fields'

interface CatalogFields {
  legal_name: string
  category_name: string
  unit_name: string
  brand_name?: string
  request_info?: OrderRequestInfo | null
}

/** Nhóm *Sản phẩm* của popup dòng đơn, chỉ xem; mã và tên đã ở tiêu đề hộp. Trường trống vẫn hiện và ghi rõ chưa có. */
export function CatalogSection({ line }: { line: CatalogFields }) {
  return (
    <FieldGroup title="Sản phẩm" className="lg:grid-cols-3">
      <PlainField label="Thương hiệu">{line.request_info?.brand_name || line.brand_name}</PlainField>
      <PlainField label="Tên pháp lý">{line.legal_name}</PlainField>
      <PlainField label="Phân loại">{line.category_name}</PlainField>
      <PlainField label="Đơn vị tính">{line.unit_name}</PlainField>
    </FieldGroup>
  )
}

/**
 * Nhóm *Kinh doanh ghi ở yêu cầu* (plan điều 66): chỉ xem, nói rõ lấy từ yêu cầu nào. Dòng không từ yêu cầu thì ghi rõ là
 * không có, không ẩn cả nhóm.
 */
export function RequestInfoSection({
  line,
}: {
  line: {
    request_code: string
    wish_processor_name: string
    request_note?: string
    request_info?: OrderRequestInfo | null
  }
}) {
  const { can } = usePermission()
  const info = line.request_info
  const code = info?.request_code ?? line.request_code
  if (!code) {
    return (
      <FieldGroup title="Kinh doanh ghi ở yêu cầu" className="sm:grid-cols-1">
        <p className="text-sm text-muted-foreground">Sản phẩm này lên đơn trực tiếp, không từ yêu cầu nào.</p>
      </FieldGroup>
    )
  }
  return (
    <FieldGroup
      title="Kinh doanh ghi ở yêu cầu"
      aside={
        <>
          Lấy từ{' '}
          {info && can(PRODUCTION_ENTITY.request, 'read') ? (
            //  Mở thẻ mới để không mất phần đang nhập trên trang.
            <Link className="text-primary hover:underline" to={appRoutes.production.requestDetail(info.request_id)} target="_blank">
              {code}
            </Link>
          ) : (
            code
          )}
          {info?.requester_name && `, ${info.requester_name} lập`}
        </>
      }
      className="lg:grid-cols-3"
    >
      <PlainField label="NCC đề xuất">{line.wish_processor_name}</PlainField>
      {info && (
        <>
          <PlainField label="Loại yêu cầu">{info.request_kind_label}</PlainField>
          <PlainField label="Mã BDM BTP">{info.bdm_btp_code}</PlainField>
          <PlainField label="Vật tư khác">{specialSummary(info.other_material_note)}</PlainField>
          <PlainField label="NVL khách mang qua">{specialSummary(info.customer_material_note)}</PlainField>
        </>
      )}
      {(info || line.request_note !== undefined) && (
        <PlainField label="Yêu cầu khác" multiline>
          {info?.note ?? line.request_note}
        </PlainField>
      )}
    </FieldGroup>
  )
}
