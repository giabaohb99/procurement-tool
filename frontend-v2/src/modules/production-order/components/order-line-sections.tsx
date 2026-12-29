import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { formatDate } from '@/shared/utils/format-date'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import type { OrderRequestInfo } from '../types/production-order'
import { FieldGroup, PlainField } from './detail-fields'

interface CatalogFields {
  product_code: string
  product_name: string
  legal_name: string
  category_name: string
  unit_name: string
}

/** Nhóm *Từ danh mục sản phẩm* của popup dòng đơn, chỉ xem. */
export function CatalogSection({ line }: { line: CatalogFields }) {
  return (
    <FieldGroup title="Từ danh mục sản phẩm" aside="Chỉ xem, sửa ở danh mục Sản phẩm" className="grid-cols-2 lg:grid-cols-5">
      <PlainField label="Mã hàng">{line.product_code}</PlainField>
      <PlainField label="Tên hàng">{line.product_name}</PlainField>
      <PlainField label="Tên pháp lý">{line.legal_name}</PlainField>
      <PlainField label="Phân loại">{line.category_name}</PlainField>
      <PlainField label="ĐVT">{line.unit_name}</PlainField>
    </FieldGroup>
  )
}

/**
 * Nhóm *Kinh doanh ghi ở yêu cầu* (plan điều 66): chỉ xem, nói rõ lấy từ yêu cầu nào. Dòng không từ yêu cầu thì không có
 * nhóm này.
 */
export function RequestInfoSection({
  line,
}: {
  line: {
    request_code: string
    wish_processor_name: string
    need_date?: string | null
    request_note?: string
    request_info?: OrderRequestInfo | null
  }
}) {
  const { can } = usePermission()
  const info = line.request_info
  const code = info?.request_code ?? line.request_code
  if (!code) return null
  return (
    <FieldGroup
      title="Kinh doanh ghi ở yêu cầu"
      aside={
        <>
          Chỉ xem, lấy từ{' '}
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
      className="grid-cols-2 lg:grid-cols-4"
    >
      {/*  Máy chủ cũ chưa trả phần này thì ẩn ô, không ghi Chưa ghi cho thứ Kinh doanh có thể đã ghi. */}
      {(info || line.need_date) && (
        <PlainField label="Yêu cầu sẵn kho">{formatDate(info?.need_date ?? line.need_date)}</PlainField>
      )}
      <PlainField label="NCC đề xuất">{line.wish_processor_name}</PlainField>
      {info && (
        <>
          <PlainField label="Loại yêu cầu">{info.request_kind_label}</PlainField>
          <PlainField label="Mã BDM BTP">{info.bdm_btp_code}</PlainField>
          <PlainField label="Vật tư khác" multiline>
            {info.other_material_note}
          </PlainField>
          <PlainField label="NVL khách mang qua" multiline>
            {info.customer_material_note}
          </PlainField>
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
