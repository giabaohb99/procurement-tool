import { Pencil } from 'lucide-react'
import { useState } from 'react'
import { useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SiteFormDialog } from '../components/site-form-dialog'
import { SiteInfoCards } from '../components/site-info-cards'
import { SiteKeepersField } from '../components/site-keepers-field'
import { SiteStockPanel } from '../components/site-stock-panel'
import { StockBreadcrumb } from '../components/stock-breadcrumb'
import { StockDocCreateMenu } from '../components/stock-doc-create-menu'
import { SubKindBadge } from '../components/sub-kind-badge'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import { useWarehouseTree } from '../hooks/use-warehouse-sites'
import { getFirstUsableSub, sortSubColumns } from '../utils/site-stock'
import { findSite } from '../utils/warehouse-tree-rows'

/** Tham số đường dẫn giữ kho con đang xem riêng (cùng tên với khối tồn). */
const SUB_PARAM = 'sub'

/**
 * Màn 2 Chi tiết kho vật lý (bao-CR-810, tệp 05 mục 4.2, bản phác 9): đường mảnh *Danh mục kho / mã kho*, ba thẻ (thông tin
 * chung kèm thủ kho, địa chỉ và liên hệ, kho con), năm ô số và bảng tồn mỗi kho con một cột.
 *
 * Kho đọc từ cây kho (`warehouse-tree`, đã nạp sẵn ở màn Danh mục kho) nên vào màn không phải chờ thêm một lượt.
 * Kho hệ thống (Đang vận chuyển, Kho cảng) mở được nhưng CHỈ XEM (D3): không *Sửa kho*, không *Lập phiếu*.
 * Nút *Lập phiếu* điền sẵn kho con đang xem riêng, không thì kho con Dùng được đầu tiên, kèm công ty của kho.
 * Mọi việc sửa (kho, ngừng dùng, kho con, thủ kho) làm ở màn này, màn 1 không có cột Thao tác (D16).
 */
export function WarehouseSiteDetailPage() {
  const { id } = useParams()
  const siteId = Number(id)
  const { can } = usePermission()
  const { data: tree, isLoading, isError } = useWarehouseTree()
  const site = Number.isInteger(siteId) && siteId > 0 ? findSite(tree, siteId) : undefined
  const [subParam, setSubParam] = useUrlParamState(SUB_PARAM, '')
  const [editing, setEditing] = useState(false)

  const breadcrumb = (code: string) => (
    <StockBreadcrumb items={[{ label: 'Danh mục kho', to: appRoutes.inventory.warehouses }, { label: code }]} />
  )

  if (!site) {
    return (
      <PageContainer>
        {breadcrumb(id ?? '')}
        <PageHeader title="Chi tiết kho" />
        <Card className="p-6 text-sm text-muted-foreground">
          {isLoading ? 'Đang tải kho…' : isError ? 'Không tải được danh mục kho.' : 'Không tìm thấy kho này, hoặc bạn không được xem.'}
        </Card>
      </PageContainer>
    )
  }

  const readOnly = site.is_system
  const canEdit = can('warehouse', 'write') && !readOnly
  const selectedSub = sortSubColumns(site.subs).find((sub) => String(sub.id) === subParam)
  //  Đang chọn một kho con thì điền kho con đó; không thì kho con Dùng được đầu tiên (rà vai thủ kho G8).
  const docSub = selectedSub ?? getFirstUsableSub(site.subs)
  const canCreateDoc = !readOnly && site.is_active && Boolean(docSub)

  return (
    <PageContainer>
      {breadcrumb(site.code)}
      <PageHeader
        title={
          <span className="flex flex-wrap items-center gap-2">
            {site.name}
            {site.is_system ? (
              <SubKindBadge kind="system">Kho hệ thống, chỉ xem</SubKindBadge>
            ) : (
              <span className="rounded-full border px-2 py-0.5 text-xs font-normal">{site.warehouse_type_label}</span>
            )}
            {site.is_active ? (
              <SubKindBadge kind={SUB_KIND.USABLE}>Đang dùng</SubKindBadge>
            ) : (
              <SubKindBadge kind={SUB_KIND.SCRAP}>Ngừng dùng</SubKindBadge>
            )}
          </span>
        }
        actions={
          <>
            <HelpArticleButton article="warehouse" />
            {canEdit && (
              <Button type="button" variant="outline" onClick={() => setEditing(true)}>
                <Pencil className="size-4" />
                Sửa kho
              </Button>
            )}
            {canCreateDoc && docSub && (
              <StockDocCreateMenu label="Lập phiếu" warehouse={{ id: docSub.id, company_id: site.company_id }} />
            )}
          </>
        }
      />

      <SiteInfoCards
        site={site}
        selectedSubId={selectedSub?.id ?? null}
        onSelectSub={(subId) => setSubParam(String(subId))}
        onEditSubs={canEdit ? () => setEditing(true) : undefined}
        //  D9: thủ kho chỉ đọc ở thẻ Thông tin chung; `role.write` có nút *Gán thủ kho*. Kho hệ thống không giao thủ kho.
        keepers={can('role', 'read') && !readOnly ? <SiteKeepersField site={site} /> : undefined}
      />

      {can('stock', 'read') ? (
        <div className="mt-4">
          <SiteStockPanel site={site} readOnly={readOnly} />
        </div>
      ) : (
        <Card className="mt-4 p-4 text-sm text-muted-foreground">Bạn chưa được xem tồn kho.</Card>
      )}

      {canEdit && <SiteFormDialog open={editing} site={site} onOpenChange={setEditing} />}
    </PageContainer>
  )
}
