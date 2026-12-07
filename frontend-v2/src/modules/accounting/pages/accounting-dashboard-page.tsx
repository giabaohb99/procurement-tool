import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { Card, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { VPN_NAV_GROUP, VPN_SECTIONS } from '../config/vpn-sections'

/**
 * Tổng quan phân hệ Kế toán (đợt vỏ, duoc-CR-805). Chưa có số liệu: chỉ bày lối vào
 * các mục của cụm Phân quyền kết nối mà người xem có quyền đọc. P4 thêm thẻ số
 * (máy chủ đang chạy, người có quyền, phiên đang nối).
 */
export function AccountingDashboardPage() {
  const { can } = usePermission()
  const sections = VPN_SECTIONS.filter((s) => can(s.entity, 'read'))

  return (
    <PageContainer>
      <PageHeader title="Kế toán" description="Phân quyền kết nối tới máy chủ kế toán và các nghiệp vụ kế toán." />
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-muted-foreground">{VPN_NAV_GROUP}</h2>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {sections.map(({ key, title, description, path, icon: Icon }) => (
            <Link
              key={key}
              to={path}
              className="rounded-xl focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
            >
              <Card className="h-full transition-colors hover:bg-muted/50">
                <CardHeader>
                  <Icon className="size-5 text-emerald-600 dark:text-emerald-400" aria-hidden />
                  <CardTitle>{title}</CardTitle>
                  <CardDescription>{description}</CardDescription>
                </CardHeader>
              </Card>
            </Link>
          ))}
        </div>
      </section>
    </PageContainer>
  )
}
