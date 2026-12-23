import type { CrudTab } from '@/shared/crud'
import { ProductBomTab } from '../components/product-bom-tab'
import { BomWhereUsedTab } from '../components/bom-where-used-tab'
import { prefetchProductBoms } from '../hooks/use-boms'
import { ProductLegalTab } from '../components/product-legal-tab'
import { ProductSupplierCodeTab } from '../components/product-supplier-code-tab'
import { ProductFilesTab } from '../components/product-files-tab'
import { ProductHistoryTimeline } from '../components/product-history-timeline'
import type { Product } from '../types/product'

/**
 * Tab của trang chi tiết mã thuộc đợt giao diện sớm P4 đến P6 (duoc-CR-817): Lịch sử thay đổi, Định mức, Mã nhà cung cấp.
 * Khai ở tệp riêng để `product-crud.tsx` chỉ chạm hai dòng (chống xung đột khi gộp với tab của Kho); mỗi phase thêm tab của mình vào đây.
 *
 * Tab Lịch sử không gác thêm: ai mở được trang chi tiết (`product.read`) thì xem được lịch sử của mã; phần giá trị công thức và cặp mã
 * do backend che / bỏ theo quyền người xem.
 */
export const PRODUCT_P4_P6_TABS: CrudTab<Product>[] = [
  {
    key: 'bom',
    label: 'Định mức',
    permission: { entity: 'bom', action: 'read' },
    //  Rê lên tab thì nạp trước danh sách bản (không nạp chi tiết bản: nó ghi dấu xem công thức).
    prefetch: (product, queryClient) => prefetchProductBoms(queryClient, product.id),
    render: (product) => <ProductBomTab productId={product.id} productLabel={`${product.code} · ${product.name}`} unitName={product.unit} />,
  },
  {
    //  Tab Dùng trong sản phẩm (duoc-CR-824, đợt 2, B06): thiếu `bom.read` thì KHÔNG có tab; không nạp trước khi rê chuột (mỗi lượt gọi ghi dấu xem công thức).
    key: 'where-used',
    label: 'Dùng trong sản phẩm',
    permission: { entity: 'bom', action: 'read' },
    render: (product) => <BomWhereUsedTab productId={product.id} productCode={product.code} />,
  },
  {
    key: 'supplier-codes',
    label: 'Mã nhà cung cấp',
    // Đọc cặp mã gác `bom.read` HOẶC `supplier.read` (một trong hai); `permission` chỉ nhận một khóa nên dùng `showWhen`.
    showWhen: (_product, can) => can('bom', 'read') || can('supplier', 'read'),
    render: (product) => <ProductSupplierCodeTab productId={product.id} productCode={product.code} stockUnitName={product.unit ?? ''} />,
  },
  {
    //  Tab Pháp lý (duoc-CR-824, đợt 1c): thiếu `legal_name.read` thì KHÔNG có tab (không để mở ra rồi ăn câu *chưa được cấp quyền*).
    key: 'legal',
    label: 'Pháp lý',
    permission: { entity: 'legal_name', action: 'read' },
    render: (product) => <ProductLegalTab product={product} />,
  },
  {
    //  Tab Tệp đính kèm (duoc-CR-824, đợt 3b): ai mở được trang mã đều xem; tải lên, xóa gác `product.write` ở trong tab.
    key: 'files',
    label: 'Tệp đính kèm',
    render: (product) => <ProductFilesTab productId={product.id} />,
  },
  {
    key: 'change-history',
    label: 'Lịch sử thay đổi',
    render: (product) => <ProductHistoryTimeline object="product" id={product.id} />,
  },
]
