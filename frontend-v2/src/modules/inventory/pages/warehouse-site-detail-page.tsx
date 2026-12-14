import { ArrowLeft, Pencil } from 'lucide-react'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageHeader } from '@/shared/ui/page-header'
import { SiteFormDialog } from '../components/site-form-dialog'
import { SiteInfoCards } from '../components/site-info-cards'
import { SiteStockPanel } from '../components/site-stock-panel'
import { StockDocCreateMenu } from '../components/stock-doc-create-menu'
import { SubKindBadge } from '../components/sub-kind-badge'
import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import { useWarehouseTree } from '../hooks/use-warehouse-sites'
import { getFirstUsableSub } from '../utils/site-stock'
import { findSite } from '../utils/warehouse-tree-rows'

/**
 * Màn 2 Chi tiết kho vật lý (bao-CR-810, bản phác 9): ba thẻ (thông tin chung, địa chỉ và liên hệ, kho con), sáu ô số, bảng
 * tồn mỗi kho con một cột. Bỏ các tab cũ (Thông tin, Tồn, Sổ giao dịch, Thủ kho): sổ giao dịch mở từ nút trong bảng tồn.
 *
 * Kho đọc từ cây kho (`warehouse-tree`, vài chục dòng đã nạp sẵn ở màn Danh mục kho) nên vào màn không phải chờ thêm một lượt.
 * Nút *Lập phiếu* điền sẵn kho con Dùng được đầu tiên và công ty của kho.
 */
export function WarehouseSiteDetailPage() {
  const { id } = useParams()
  const siteId = Number(id)
  const { can } = usePermission()
  const { data: tree, isLoading, isError } = useWarehouseTree()
  const site = Number.isInteger(siteId) && siteId > 0 ? findSite(tree, siteId) : undefined
  const [subParam, setSubParam] = useUrlParamState('sub', '')
  const [editing, setEditing] = useState(false)

  const backLink = (
    <Button asChild variant="ghost" size="icon" aria-label="Về Danh mục kho">
      <Link to={appRoutes.inventory.warehouses}>
        <ArrowLeft className="size-4" />
      </Link>
    </Button>
  )

  if (!site) {
    return (
      <div className="space-y-4">
        <PageHeader leading={backLink} title="Chi tiết kho" />
        <Card className="p-6 text-sm text-muted-foreground">
          {isLoading ? 'Đang tải kho…' : isError ? 'Không tải được danh mục kho.' : 'Không tìm thấy kho này, hoặc bạn không được xem.'}
        </Card>
      </div>
    )
  }

  const canEdit = can('warehouse', 'write') && !site.is_system
  const firstUsable = getFirstUsableSub(site.subs)

  return (
    <div className="space-y-4">
      <PageHeader
        leading={backLink}
        title={
          <span className="flex flex-wrap items-center gap-2">
            {site.name}
            <span className="font-mono text-sm font-normal text-muted-foreground">{site.code}</span>
            {site.is_system ? (
              <SubKindBadge kind="system">Kho hệ thống</SubKindBadge>
            ) : (
              <Badge variant="outline" className="font-normal">
                {site.warehouse_type_label}
              </Badge>
            )}
            {!site.is_active && <SubKindBadge kind={SUB_KIND.SCRAP}>Ngừng dùng</SubKindBadge>}
          </span>
        }
        actions={
          <>
            {canEdit && (
              <Button type="button" variant="outline" onClick={() => setEditing(true)}>
                <Pencil className="size-4" />
                Sửa kho
              </Button>
            )}
            {firstUsable && (
              <StockDocCreateMenu
                label="Lập phiếu"
                warehouse={{ id: firstUsable.id, company_id: site.company_id }}
              />
            )}
          </>
        }
      />

      <SiteInfoCards
        site={site}
        selectedSubId={subParam ? Number(subParam) : null}
        onSelectSub={(subId) => setSubParam(String(subId))}
        onEditSubs={canEdit ? () => setEditing(true) : undefined}
      />

      {can('stock', 'read') ? (
        <SiteStockPanel site={site} />
      ) : (
        <Card className="p-4 text-sm text-muted-foreground">Bạn chưa có quyền xem tồn kho.</Card>
      )}

      <SiteFormDialog open={editing} site={site} onOpenChange={setEditing} />
    </div>
  )
}
