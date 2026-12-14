import { Fragment } from 'react'
import { Link } from 'react-router-dom'

import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/shared/ui/breadcrumb'

export interface StockCrumb {
  label: string
  /** Bỏ trống = mục cuối (trang đang xem) hoặc mục chưa mở được. */
  to?: string
}

/** Đường mảnh đầu màn của phần Kho (tài liệu 05 mục 4.3, 4.5): vd *Danh mục kho / KHOTONG*, *Kho tổng / CHA0012*. */
export function StockBreadcrumb({ items }: { items: StockCrumb[] }) {
  return (
    <Breadcrumb>
      <BreadcrumbList className="text-xs">
        {items.map((crumb, i) => (
          <Fragment key={`${i}-${crumb.label}`}>
            {i > 0 && <BreadcrumbSeparator>/</BreadcrumbSeparator>}
            <BreadcrumbItem>
              {crumb.to ? (
                <BreadcrumbLink asChild>
                  <Link to={crumb.to}>{crumb.label}</Link>
                </BreadcrumbLink>
              ) : (
                <BreadcrumbPage>{crumb.label}</BreadcrumbPage>
              )}
            </BreadcrumbItem>
          </Fragment>
        ))}
      </BreadcrumbList>
    </Breadcrumb>
  )
}
