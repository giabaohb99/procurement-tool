import type { CrudTab } from '@/shared/crud'
import { ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import { TAB_INFO } from '@/shared/crud/resolve-tab-key'
import { BomWhereUsedTab } from '../components/bom-where-used-tab'
import { ProductBomTab } from '../components/product-bom-tab'
import { ProductFilesTab } from '../components/product-files-tab'
import { ProductHistoryTimeline } from '../components/product-history-timeline'
import { ProductLegalTab } from '../components/product-legal-tab'
import { getLegalSummary, ProductSectionSummaryText, ProductTabCount } from '../components/product-section-summary'
import { ProductStockTab } from '../components/product-stock-tab'
import { ProductSupplierCodeTab } from '../components/product-supplier-code-tab'
import { PurchaseHistoryTable } from '../components/purchase-history-table'
import type { Product } from '../types/product'
import { hasLegalSection } from '../utils/product-legal-usage'
import { isStockTracked } from '../utils/product-stock'

/** Mã mà định mức của nó chính là công thức (khớp `FORMULA_PRODUCT_ROLES` ở máy chủ). */
function isFormulaProduct(product: Product): boolean {
  return product.item_role === ITEM_ROLE_CODE.MATERIAL || product.item_role === ITEM_ROLE_CODE.SEMI_FINISHED
}

/**
 * Mỗi tab, thẻ gác bằng MỘT khóa quyền riêng (duoc-CR-927).
 *
 * Tab và thẻ gập của trang mã (duoc-CR-897, anh Được: nhiều tab quá thì gom lại, chừa các phần lớn làm tab riêng). Sáu tab: *Thông tin*,
 * *Định mức*, *Dùng trong sản phẩm*, *Tồn kho*, *Lịch sử mua hàng*, *Lịch sử thay đổi*; phần nhỏ khai `sectionOf` thì là thẻ gập trong tab đó.
 * `key` là giá trị của `?tab=` nên KHÔNG đổi: link cũ và link từ màn khác vẫn mở đúng phần.
 */
export const PRODUCT_TABS: CrudTab<Product>[] = [
  {
    key: 'bom',
    label: 'Định mức',
    permission: { entity: 'bom', action: 'read' },
    //  Định mức của nguyên liệu, bán thành phẩm là công thức: thiếu `bom_formula.read` thì ẩn cả tab (duoc-CR-927).
    showWhen: (product, can) => !isFormulaProduct(product) || can('bom_formula', 'read'),
    summary: (product) => <ProductTabCount productId={product.id} tab="boms" />,
    render: (product) => <ProductBomTab productId={product.id} productLabel={`${product.code} · ${product.name}`} unitName={product.unit} />,
  },
  {
    //  Không nạp trước khi rê chuột: mỗi lượt gọi ghi dấu xem công thức (duoc-CR-824).
    key: 'where-used',
    label: 'Dùng trong sản phẩm',
    permission: { entity: 'bom_where_used', action: 'read' },
    summary: (product) => <ProductTabCount productId={product.id} tab="where_used" />,
    render: (product) => <BomWhereUsedTab productId={product.id} productCode={product.code} />,
  },
  {
    //  Tồn kho đọc từ API Kho sản xuất (duoc-CR-813), không lưu trên sản phẩm. Số tồn đã có ở chip đầu trang.
    key: 'stock',
    label: 'Tồn kho',
    permission: { entity: 'stock', action: 'read' },
    render: (product) => <ProductStockTab productId={product.id} productCode={product.code} tracksStock={isStockTracked(product)} />,
  },
  {
    key: 'purchase-history',
    label: 'Lịch sử mua hàng',
    permission: { entity: 'product_purchase_history', action: 'read' },
    summary: (product) => <ProductTabCount productId={product.id} tab="purchases" />,
    render: (product) => <PurchaseHistoryTable productCode={product.code} />,
  },
  {
    //  Phần giá trị công thức và cặp mã do máy chủ che thêm theo quyền người xem.
    key: 'change-history',
    label: 'Lịch sử thay đổi',
    permission: { entity: 'product_history', action: 'read' },
    render: (product) => <ProductHistoryTimeline object="product" id={product.id} />,
  },
  {
    key: 'supplier-codes',
    label: 'Mã nhà cung cấp',
    sectionOf: TAB_INFO,
    permission: { entity: 'product_supplier_code', action: 'read' },
    summary: (product) => <ProductSectionSummaryText productId={product.id} section="supplier-codes" />,
    render: (product) => <ProductSupplierCodeTab productId={product.id} stockUnitName={product.unit ?? ''} />,
  },
  {
    key: 'legal',
    label: 'Pháp lý',
    sectionOf: TAB_INFO,
    permission: { entity: 'legal_name', action: 'read' },
    //  Nắp, chai trơn, nguyên liệu không cần tên pháp lý nên ẩn thẻ (duoc-CR-913).
    showWhen: hasLegalSection,
    summary: getLegalSummary,
    render: (product, { formDirty }) => <ProductLegalTab product={product} formDirty={formDirty} />,
  },
  {
    key: 'files',
    label: 'Tệp đính kèm',
    sectionOf: TAB_INFO,
    permission: { entity: 'product_file', action: 'read' },
    summary: (product) => <ProductSectionSummaryText productId={product.id} section="files" />,
    render: (product) => <ProductFilesTab productId={product.id} />,
  },
]
