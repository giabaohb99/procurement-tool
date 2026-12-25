import type { QueryClient } from '@tanstack/react-query'
import type { ComponentType, ReactNode } from 'react'
import type { Control } from 'react-hook-form'

import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import type { FilterFieldDefinition } from '@/shared/conditional-filter'
import type { DataTableColumn } from '@/shared/data-table'
import type { IdentityChip } from '@/shared/ui/record-identity-card'

/**
 * Ràng buộc chung cho bản ghi mà lớp CRUD thao tác: khóa chuỗi, giá trị CHƯA
 * biết kiểu. Cố ý dùng `unknown` chứ không `any` — `typescript.md` cấm để `any`
 * lọt vào chữ ký export; truy cập vào phải tự thu hẹp (String/Number/ép kiểu).
 */
export type CrudRecord = Record<string, unknown>

/** Đích dọn cache phụ sau khi ghi: `apiPath` của bảng CRUD khác, hoặc một khóa query thô. */
export type CrudInvalidateTarget = string | readonly unknown[]

export interface CrudOption {
  value: string | number | boolean
  label: string
}

export interface CrudFormField {
  /** Tên trường trong payload JSON / record object. */
  name: string
  /** Nhãn tiếng Việt hiển thị trên form. */
  label: string
  /**
   * Loại trường form.
   *
   * `percent`: người dùng nhập PHẦN TRĂM (8) còn backend lưu TỈ LỆ (0.08) —
   * quy đổi do `field-values.ts` lo, config chỉ khai kiểu.
   */
  type?:
    | 'text'
    | 'number'
    | 'textarea'
    | 'select'
    | 'switch'
    | 'date'
    | 'percent'
    /**
     * Ô TỰ VẼ — config đưa hẳn một component vào lưới, xem `render`.
     *
     * Dành cho thứ không diễn đạt nổi bằng một ô nhập: bảng con, trình khai
     * động… Đổi lại thì nó nằm ngoài mọi tiện ích của lớp CRUD (nhãn, dấu sao,
     * câu báo lỗi, chế độ chỉ xem) — component tự lo hết.
     */
    | 'custom'
  /** Bắt buộc nhập. */
  required?: boolean
  /** Chỉ đọc khi sửa (vd `code` không cho đổi sau khi tạo). */
  readonlyOnEdit?: boolean
  /** Không dựng ô ở trang chi tiết của bản ghi đã có: ô khóa mà đầu trang đã bày giá trị rồi (duoc-CR-869). Giá trị vẫn nằm trong biểu mẫu. */
  hiddenOnEdit?: boolean
  /** Khổ điện thoại vẫn đứng nửa hàng, cạnh ô liền sau cũng khai nó: dành cho ô ngắn như ngày (duoc-CR-870). Chỗ chứa dưới 320px thì xếp dọc. */
  mobileHalf?: boolean
  /** Chiếm trọn 1 dòng (2 cột) trên form. Dành cho textarea / địa chỉ / ghi chú dài. */
  fullWidth?: boolean
  /** Giữ ô nhập vừa đúng một cột, kể cả ô số và địa chỉ; ô `custom` khai nó thì không chiếm trọn hàng (bao-CR-810). */
  fitColumn?: boolean
  /** Chú thích gợi ý mờ phía dưới ô nhập. */
  hint?: string
  /**
   * Khuôn chữ của ô `text` (vd `PLAIN_CODE_RULE` cho ô mã danh mục, bao-CR-810). Ô trống không bị kiểm — bắt buộc
   * nhập là việc của `required`. Ô đang chỉ xem (`readonlyOnEdit` lúc sửa) không kiểm nên dữ liệu cũ không chặn Lưu.
   */
  pattern?: { value: RegExp; message: string }
  /**
   * Tên NHÓM ô. Các ô cùng nhóm được gom lại dưới một tiêu đề nhỏ, theo thứ tự
   * nhóm xuất hiện lần đầu trong `formFields`.
   *
   * Form quá 8–10 ô mà bày phẳng thì người khai không biết ô nào ăn với ô nào —
   * và ở màn danh mục, đoán sai quan hệ giữa hai ô là khai sai luật cho cả công
   * ty. Bỏ trống = ô đứng ở nhóm đầu, không tiêu đề (giữ nguyên khuôn cũ cho
   * các màn chưa chia nhóm).
   */
  section?: string
  /**
   * Ô `custom` đứng thành một THẺ RIÊNG dưới thẻ Thông tin chung ở trang thêm / trang chi tiết, tên thẻ là `label` (duoc-CR-898). Dành cho
   * cụm ô đủ lớn để cắt đôi biểu mẫu nếu nằm trong lưới. Thẻ nằm ngoài `<form>` nên ô bên trong phải gắn bằng `control`. Hộp thoại và
   * bố cục phẳng vẫn dựng nó tại chỗ. Chỉ áp cho `formFields` khai bằng mảng.
   */
  ownCard?: boolean
  /**
   * Chỉ hiện ô này khi giá trị đang nhập thỏa điều kiện.
   *
   * Dùng cho những ô CHỈ CÓ NGHĨA ở một nhánh cấu hình (vd tỷ lệ quy đổi khi
   * chưa chọn "quy đổi" thì không nói lên gì). Ẩn hẳn thay vì làm mờ: ô mờ vẫn
   * chiếm chỗ và vẫn khiến người đọc dừng lại đọc chú thích của nó.
   *
   * ⚠️ Ẩn chỉ là chuyện HIỂN THỊ — giá trị vẫn nằm trong form và vẫn gửi lên.
   * Luật thật phải nằm ở backend, xem `catalog_controller._check_year_end_config`.
   */
  showWhen?: (values: CrudRecord) => boolean
  placeholder?: string
  /** Tùy chọn tĩnh cho trường `select`. */
  options?: CrudOption[]
  /**
   * Ô `select` có ô TÌM KIẾM gõ lọc (không dấu cũng khớp), dùng `SearchSelect`. Mặc định tắt: ô chọn của mọi danh mục
   * cũ giữ nguyên. Ô không bắt buộc thì có nút xóa lựa chọn (về rỗng).
   */
  searchable?: boolean
  /** Nạp tùy chọn động từ API (vd `/api/departments`). */
  source?: {
    url: string
    valueKey?: string
    labelKey?: string
  }
  /**
   * Giá trị mặc định khi tạo mới, khai theo DẠNG LƯU của backend (vd VAT 8% thì
   * khai `0.08`, không khai `8`).
   */
  defaultValue?: unknown
  /**
   * Ô để trống thì gửi `null` thay vì chuỗi rỗng.
   *
   * Khai nó khi backend khai trường đó là **kiểu thật** (`date | None`,
   * `int | None`) chứ không phải `str = ""`. `DatePicker` không có cách nào khác
   * để nói "chưa chọn" — nó luôn giữ `''` — mà `''` thì không phải một ngày, nên
   * schema chặt sẽ trả 422 "input is too short" cho một ô người dùng CỐ Ý bỏ
   * trống, và họ chỉ thấy bấm Lưu mà không có gì xảy ra.
   *
   * ⚠️ **Phải khai từng ô, cố ý không làm mặc định cho `type: 'date'`.** Các
   * danh mục cũ khai ngày là `str = ""` ở backend và chúng trả 422 khi nhận
   * `null` — bật đại trà là làm vỡ *Hợp đồng* với *Phân loại VTBB* đang chạy
   * thật (thử được ngày 17/09/2026).
   */
  nullWhenEmpty?: boolean
  /**
   * Nội dung của ô `type: 'custom'`.
   *
   * Nhận `control` của react-hook-form để component tự nối vào ĐÚNG form đang
   * mở — quan trọng ở màn THÊM MỚI, nơi chưa có bản ghi nên không thể tách ra
   * một khối lưu riêng (`renderExtra` chỉ dựng khi đã có bản ghi).
   *
   * ⚠️ Component phải tự đăng ký giá trị qua `useController`/`Controller` với
   * chính `field.name`. Đừng giữ state riêng rồi đồng bộ lại — hai nguồn sự
   * thật cho một ô là cách chắc chắn nhất để chúng lệch nhau.
   */
  render?: (ctx: {
    control: Control<CrudRecord>
    name: string
    /** Người dùng không sửa được (thiếu quyền, hoặc `readonlyOnEdit`). */
    disabled: boolean
  }) => ReactNode
}

/**
 * Khai báo bộ ô của biểu mẫu: một MẢNG tĩnh, hoặc một HÀM của giá trị đang nhập.
 *
 * Hàm dành cho biểu mẫu mà bộ ô chưa biết trước lúc viết config — xem
 * `resolveFormFields`. Ô lồng nhau khai bằng đường dẫn có dấu chấm
 * (`'extra_fields.so_giay_phep'`), react-hook-form hiểu sẵn.
 */
export type CrudFormFieldsSpec = CrudFormField[] | ((values: CrudRecord) => CrudFormField[])

export interface CrudTab<T> {
  key: string
  label: string
  render: (row: T, ctx: { formDirty: boolean }) => ReactNode
  /** Số tóm tắt: cạnh tên tab (viết thật ngắn), hoặc bên phải tiêu đề thẻ gập khi có `sectionOf`. */
  summary?: (row: T) => ReactNode
  /**
   * Khóa của tab CHỨA phần này (`'info'` là tab Thông tin): phần không thành tab riêng mà là một thẻ gập trong tab đó (duoc-CR-897, cho
   * màn có quá nhiều tab). `?tab=<key>` của phần vẫn dùng được: mở đúng tab chứa, bung thẻ và cuộn tới. Không áp ở bố cục `flat`.
   */
  sectionOf?: string
  /** Thẻ gập mở sẵn ở lần đầu; sau đó theo lựa chọn người dùng đã nhớ. Chỉ có nghĩa cùng `sectionOf`. */
  defaultOpen?: boolean
  /**
   * Quyền cần có để THẤY tab (duoc-CR-813): thiếu thì tab KHÔNG hiện, và link `?tab=<key>` rơi về tab Thông tin.
   * Dùng cho tab lấy dữ liệu của phân hệ KHÁC (vd Tồn kho của Sản phẩm đọc sổ kho) — mở ra chỉ để ăn 403 là vô nghĩa.
   */
  permission?: { entity: PermissionEntity; action: PermissionAction }
  /**
   * Chỉ hiện tab khi trả `true`. Nhận bản ghi và hàm `can` của người đang xem — dùng cho tab cần quyền đọc của entity
   * KHÁC (vd tab Phiếu kho của màn chi tiết kho cần `stock_doc.read`) hoặc chỉ có nghĩa ở một loại bản ghi (tab Kho con
   * chỉ ở kho tổng). Ẩn hẳn chứ không dựng tab rồi báo thiếu quyền; bỏ trống = luôn hiện.
   */
  showWhen?: (row: T, can: (entity: PermissionEntity, action: PermissionAction) => boolean) => boolean
  /**
   * Nạp trước dữ liệu của tab khi con trỏ rê / bàn phím dừng trên tiêu đề tab (duoc-CR-823), để lúc bấm khỏi chờ vòng gọi đầu.
   * ⚠️ CHỈ nạp thứ KHÔNG ghi dấu / nhật ký khi đọc (danh sách, danh mục); đừng nạp chi tiết có ghi "đã xem".
   * `prefetchQuery` tự bỏ qua khi dữ liệu còn tươi nên rê qua lại không sinh thêm lượt gọi.
   */
  prefetch?: (row: T, queryClient: QueryClient) => void
}

export interface QuickFilterConfig {
  key: string
  label: string
  type: 'select' | 'date-range' | 'chip'
  /** Chữ của lựa chọn không lọc; mặc định *Tất cả* + nhãn. Khai khi câu ghép dài quá ô (duoc-CR-870). */
  allLabel?: string
  options?: CrudOption[]
  sourceUrl?: string
  /**
   * Ô lọc CHÍNH của màn: ở khổ điện thoại (màn khai `mobileToolbar`) là ô chọn luôn hiện ở hàng dưới ô tìm, thay
   * vì giấu trong tờ *Bộ lọc* (duoc-CR-867). Khổ rộng không đổi.
   */
  mobilePinned?: boolean
  /**
   * Quyền cần có mới hiện ô lọc (bao-CR-818): ô nạp lựa chọn từ `sourceUrl` của danh mục KHÁC thì người thiếu quyền
   * đọc danh mục đó sẽ nhận 403 và thấy ô rỗng. Ẩn hẳn ô thay vì dựng ô hỏng; bỏ trống = luôn hiện.
   */
  permission?: { entity: PermissionEntity; action: PermissionAction }
}

/** Ngữ cảnh thanh công cụ của danh sách: bộ tham số API danh sách bỏ `page`, `page_size`. */
export interface CrudToolbarContext {
  listParams: Record<string, unknown>
}

/** Các dòng đang tick ở danh sách: giữ nguyên khi sang trang khác hay đổi bộ lọc, chỉ mất khi bỏ chọn hoặc rời màn. */
export interface CrudSelectionContext extends CrudToolbarContext {
  selectedIds: number[]
  /** Đặt lại các dòng đang tick, vd xóa xong chỉ giữ những dòng không xóa được. */
  replace: (ids: number[]) => void
}

export interface CrudConfig<T> {
  /** Khóa phân quyền — khớp ENTITIES trong backend (vd 'warehouse', 'unit'). */
  entity: PermissionEntity
  /**
   * Tên ghi NHẬT KÝ khi khác khóa phân quyền (duoc-CR-717): danh mục mượn quyền của danh mục khác — Chính sách nghỉ phép,
   * Ngày cấm nghỉ gác bằng `leave_type` — ghi nhật ký dưới tên riêng, khớp `audit_entity` của `make_crud_router`.
   */
  auditEntity?: string
  /** Tiêu đề danh mục tiếng Việt (vd 'Kho', 'Đơn vị tính'). */
  title: string
  /**
   * Câu dưới tiêu đề — nói màn này để làm gì.
   *
   * Bỏ trống thì `PageHeader` chỉ có mỗi dòng tiêu đề, và màn CRUD đứng cạnh
   * những màn viết tay (vốn luôn có mô tả) sẽ trông cụt lủn — khách chỉ đúng
   * chỗ đó ngày 04/09/2026 ở tab "Danh mục phòng".
   */
  description?: string
  /** Tên đơn vị danh từ (vd 'kho', 'đơn vị tính', dùng cho nút "Thêm kho"). */
  unitLabel: string
  /** Đường dẫn API (vd '/api/warehouses'). */
  apiPath: string
  /** Khóa lưu cấu hình bảng trong localStorage (vd 'inventory.warehouses'). */
  storageKey: string
  /**
   * Ô lọc nhanh ở khổ rộng co theo chữ và chưa lọc thì chỉ ghi tên ô (*Loại mã* thay vì *Tất cả loại mã*), để màn có nhiều
   * ô lọc vẫn gọn một hàng ở laptop 13 inch (duoc-CR-882). Khổ điện thoại không đổi.
   */
  compactQuickFilters?: boolean
  /** Truyền `false` để bỏ cột *ID* tự thêm ở bìa trái bảng (xem `idColumn` của `DataTable`). */
  idColumn?: boolean
  /** Trường định danh duy nhất (mặc định 'id'). */
  idKey?: keyof T
  /** Trường tìm kiếm nhanh trên thanh công cụ (mặc định 'name', hoặc 'q'). */
  searchParam?: string
  /**
   * Thứ tự sắp xếp khi người dùng CHƯA bấm tiêu đề cột nào. Bỏ trống = để
   * backend sắp theo mặc định của nó (`id desc` — bản ghi mới lên đầu), đúng
   * như mọi danh mục vẫn chạy từ trước; đây là thêm mới thuần túy.
   *
   * Khai nó khi thứ tự của danh mục **mang nghĩa nghiệp vụ** chứ không phải
   * "mới nhất trước". Sinh ra cho *Loại hồ sơ* (16/09/2026): năm dòng của nó là
   * năm GIAI ĐOẠN của một lô nhập hàng (Pháp lý → Đặt hàng → Sản xuất → Kiểm
   * tra → Nhận hàng), bày ngược lại là đọc sai cả quy trình.
   *
   * ⚠️ `by` phải là tên CỘT THẬT của model — `apply_sort` ở backend lọc theo
   * whitelist cột, tên lạ bị bỏ qua trong im lặng và danh sách về lại `id desc`
   * mà không có gì báo.
   */
  defaultSort?: { by: string; dir: 'asc' | 'desc' }
  searchPlaceholder?: string
  /**
   * Bỏ ô tìm nhanh — cho danh mục mà API danh sách KHÔNG có trường chữ nào để lọc (vd Kế hoạch
   * nhân sự, duoc-CR-689: chỉ lọc năm / pháp nhân / phòng). Để ô tìm đó thì người dùng gõ, bảng
   * không đổi, và họ tin là "không có kết quả" trong khi backend đã lặng lẽ bỏ qua tham số.
   */
  hideSearch?: boolean
  /** Thời gian (ms) danh sách coi là còn tươi — xem `useCrudList`. Bỏ trống = mặc định của ứng dụng. */
  listStaleTime?: number
  /** Cấu hình thanh lọc nhanh ngoài bảng. */
  quickFilters?: QuickFilterConfig[]
  /** Cấu hình các cột hiển thị trên DataTable. */
  columns: DataTableColumn<T>[]
  /**
   * Nội dung MỘT THẺ ở khổ điện thoại (< 768px) — khai nó là bật chế độ thẻ,
   * xem `DataTableProps.mobileCard`.
   *
   * ⚠️ **Tự nguyện, không mặc định.** Khung CRUD này chạy cho hơn hai chục danh
   * mục; bật thẻ cho tất cả bằng một dòng ở đây là hai chục màn đồng loạt đổi
   * hình dạng mà không ai xem lại từng cái. Danh mục hai ba cột thì bảng cuộn
   * ngang vẫn đọc được — chỉ những màn nhiều cột mới cần dời.
   *
   * ⚠️ Thẻ KHÔNG suy ra từ `columns`: cột khai bề rộng, thứ tự, ghim — toàn thứ
   * chỉ có nghĩa trong lưới. Ở thẻ, người dựng tự chọn bày trường nào theo thứ
   * bậc nào.
   */
  mobileCard?: (row: T) => ReactNode
  /** Ở chế độ thẻ bày ô "Xếp theo" thay cho tiêu đề cột — xem `DataTableProps.mobileSort`. */
  mobileSort?: boolean
  /**
   * Bố cục thanh công cụ GỌN cho khổ điện thoại (duoc-CR-833), chỉ có tác dụng khi khai cả `mobileCard`: hàng 1 ô tìm kiếm +
   * nút Thêm; hàng 2 ba nút Bộ lọc (huy hiệu số bộ lọc) · Sắp xếp (tên khóa đang xếp) · Làm mới cùng cỡ; rồi dải chip các
   * bộ lọc đang bật (cuộn ngang, xóa từng chip, Xóa lọc) và dòng "N {unitLabel}". Tự nguyện, mặc định tắt: khổ rộng và các
   * danh mục khác không đổi.
   */
  mobileToolbar?: boolean
  /**
   * Ghim chân hộp Thêm / Sửa (Hủy · Tạo mới) dính đáy màn ở khổ điện thoại, hai nút cùng một hàng (duoc-CR-833), rộng bằng nhau và dồn bên phải (duoc-CR-867). Hộp form
   * dài hơn màn thì không có nó phải cuộn hết form mới thấy nút. Tự nguyện, mặc định tắt.
   */
  mobileStickyFooter?: boolean
  /**
   * Tham số LUÔN gửi kèm lượt gọi danh sách (duoc-CR-824), vd `{ item_role: '0,1,2,3,4,5' }` để mở rộng mặc định của máy chủ.
   * Lọc nhanh và bộ lọc nâng cao gộp SAU nên cùng khóa thì giá trị người dùng thay giá trị cố định.
   *
   * ⚠️ Chỉ dùng khóa TRẦN, không dùng khóa toán tử (`item_role__in`): điều kiện toán tử bị máy chủ nối OR khi bộ lọc nâng cao chọn
   * *hoặc*, một điều kiện cố định luôn đúng sẽ làm bảng trả về toàn bộ dòng. Không khai thì hành vi như cũ.
   */
  fixedListParams?: Record<string, string>
  /** Cấu hình bộ lọc nâng cao (ConditionalFilter). */
  filterConfig?: {
    fields: FilterFieldDefinition[]
    preserveParams?: string[]
    allowConjunctionToggle?: boolean
  }
  /**
   * Cấu hình các trường trong Form thêm / sửa.
   *
   * Khai bằng HÀM khi bộ ô phụ thuộc vào giá trị đang nhập — xem
   * `CrudFormFieldsSpec` và `resolveFormFields`.
   */
  formFields: CrudFormFieldsSpec
  /**
   * Câu mô tả của từng NHÓM ô (khóa = `field.section`). Tùy chọn — nhóm nào
   * không khai thì chỉ hiện tiêu đề. Dùng để nói bằng tiếng người cái mà tên
   * nhóm nói bằng từ chuyên môn.
   */
  formSections?: Record<string, string>
  /** Tên các nhóm GẬP SẴN (ô ít dùng), bấm mới mở; tiêu đề nói còn bao nhiêu ô đã nhập (duoc-CR-887). */
  collapsedSections?: string[]
  /** Phân nhóm bằng đường kẻ trong thẻ chung của trang thay vì bọc từng nhóm. */
  divideFormSections?: boolean
  /** Đường dẫn trang danh sách (vd '/inventory/warehouses'). */
  listRoute?: string
  /** Chữ của nút quay lại khi `listRoute` không dẫn về danh sách (vd về trang nhà cung cấp); mặc định *Danh sách* + `unitLabel`. */
  backLabel?: string
  /** Đường dẫn tới trang chi tiết (vd (id) => `/inventory/warehouses/${id}`). */
  detailRoute?: (id: number | string) => string
  /**
   * Đường dẫn trang THÊM MỚI (vd '/hr/leave-types/new'). Khai nó thì nút "Thêm"
   * **điều hướng sang trang đó** thay vì bật hộp thoại; bỏ trống = giữ hộp thoại
   * như cũ.
   *
   * Dùng cho danh mục mà form thêm mới dài hoặc nhiều ô cần đọc kỹ (Loại nghỉ có
   * 10 ô, kèm bậc thâm niên) — nhồi vào hộp thoại thì người dùng phải cuộn TRONG
   * một khung nổi, bấm ra ngoài là mất sạch, và không dán được link cho người
   * khác. Danh mục hai ba ô thì hộp thoại vẫn nhanh hơn, đừng dời hết sang trang.
   *
   * Trang đó dựng bằng chính `CrudDetailPage`: đăng ký route TĨNH (không có
   * `:id`) trỏ vào cùng component chi tiết, nó tự nhận ra chế độ tạo mới.
   */
  createRoute?: string
  /**
   * `apiPath` của các bảng KHÁC cần làm mới cache sau khi tạo/sửa/xóa ở bảng này
   * (vd Gán lịch khai `['/api/work-schedules']` vì số "đang gán n nơi" và tên mẫu
   * hiện ở màn kia đổi theo). Mặc định chỉ dọn chính `apiPath`.
   *
   * Phần tử là MẢNG thì hiểu là một khóa TanStack Query thô (lấy từ `queryKeys`) — cho bảng
   * kéo theo dữ liệu KHÔNG đi cache CRUD (vd Chính sách nghỉ phép đổi tên / ngừng dùng thì
   * danh sách phân bổ `queryKeys.hr.leavePolicyAssignmentsRoot` phải nạp lại, duoc-CR-717).
   */
  alsoInvalidate?: CrudInvalidateTarget[]
  /** Thẻ danh tính hiển thị trên đầu trang chi tiết. */
  chips?: (row: T) => IdentityChip[]
  /**
   * Nội dung đặt NGAY SAU các chip ở đầu trang chi tiết, cho chip phải tự nạp dữ liệu (vd tồn kho của sản phẩm, duoc-CR-854).
   * `chips` là chữ tĩnh tính từ bản ghi; cần gọi API hay tô màu riêng thì dùng chỗ này.
   * `formDirty`: biểu mẫu đang sửa dở (chip có nút ghi riêng thì phải nhắc lưu trước, kẻo nạp lại bản ghi là mất chữ đang gõ).
   */
  chipsSuffix?: (row: T, ctx: { formDirty: boolean }) => ReactNode
  /** Cảnh báo khi xóa bản ghi (vd 'Dữ liệu tồn kho liên quan có thể bị ảnh hưởng'). */
  deleteWarning?: string
  /** Tab mở rộng ở trang chi tiết (vd Lịch sử mua hàng, Đơn hàng về kho). */
  tabs?: CrudTab<T>[]
  /** Nội dung đầu thẻ thông tin của bản ghi đã lưu. */
  renderFormHeader?: (row: T) => ReactNode
  renderCreateHeader?: (pending: boolean) => ReactNode
  /**
   * Hỏi lại NGAY TRƯỚC khi gửi lệnh tạo ở trang Thêm mới (bao-CR-810): nhận payload cuối (đã qua `buildPayload`), trả `false` là
   * dừng, biểu mẫu giữ nguyên. Dùng khi thứ vừa gõ không sửa được sau khi tạo (vd mã hàng). Bỏ trống = tạo ngay như cũ.
   */
  confirmBeforeCreate?: (payload: CrudRecord) => Promise<boolean>
  afterCreate?: (id: string | number | undefined) => Promise<void>
  /** Giá trị mở sẵn của trang Thêm mới (vd nhân bản từ bản ghi khác, duoc-CR-887). Phải có đủ TRƯỚC lượt vẽ đầu. */
  createDefaults?: CrudRecord
  /** Khai thì trang Thêm có nút *Tạo và thêm tiếp*: tạo xong gọi hàm này thay vì sang trang chi tiết. Nơi gọi tự mở biểu mẫu mới. */
  onCreateAnother?: (values: CrudRecord) => void
  /**
   * Lưu phần dữ liệu nằm trong biểu mẫu nhưng thuộc ĐƯỜNG API KHÁC (vd ô thuộc tính của mã hàng, duoc-CR-886). Trả các ô cần đặt lại
   * sau khi lưu xong. Lúc SỬA chạy TRƯỚC khi lưu bản ghi: hỏng thì dừng, biểu mẫu giữ nguyên để sửa rồi lưu lại. Lúc THÊM chạy sau khi có
   * id: hỏng thì bản ghi đã tạo vẫn còn, người dùng được báo và sang trang chi tiết. `buildPayload` phải tự bỏ các ô này khỏi thân gửi.
   */
  saveLinked?: (ctx: { id: string | number; values: CrudRecord; queryClient: QueryClient }) => Promise<CrudRecord>
  /** Khối bổ sung hiển thị dưới form ở trang chi tiết. */
  renderExtra?: (row: T, ctx: { formDirty: boolean }) => ReactNode
  /** Hàm lấy tên bản ghi để hiển thị trong câu hỏi xác nhận Xóa. */
  getItemName?: (row: T) => string
  /**
   * Chỉnh payload LẦN CUỐI trước khi gửi backend. Nhận cả bản ghi đang sửa
   * (`undefined` khi tạo mới).
   *
   * Sinh ra cho ô JSON tùy biến của phân hệ Hồ sơ (16/09/2026), và lý do là một
   * bài học đáng nhớ: biểu mẫu chỉ dựng ô cho những trường LOẠI ĐANG KHAI, nên
   * `extra_fields` gửi lên chỉ chứa chúng. Người quản trị bỏ một ô khỏi loại
   * thì giá trị cũ của ô đó vẫn nằm dưới DB — và lần bấm Lưu kế tiếp của bất kỳ
   * ai sẽ **xóa sạch nó mà không báo gì**. Backend cố ý giữ lại khóa không còn
   * khai (`field_values.py`), nhưng nó chỉ giữ được thứ nó nhận được.
   *
   * ⚠️ Chỉ dùng cho việc GHÉP / GIỮ dữ liệu. Đừng đặt luật nghiệp vụ ở đây —
   * người gọi thẳng API đi đường khác, luật phải nằm ở backend.
   */
  buildPayload?: (payload: CrudRecord, item?: T | null) => CrudRecord
  /** Chiều rộng tối đa của hộp thoại thêm mới (mặc định 'sm:max-w-lg'). */
  dialogMaxWidth?: string
  /**
   * Bề ngang tối đa của TRANG CHI TIẾT (mặc định `'max-w-5xl'`).
   *
   * Danh mục thường chỉ có một biểu mẫu, mà lưới ô nhập nhiều nhất 2 cột: thả
   * cho giãn hết màn 24" thì mỗi cột rộng ~800px — ô nhập một con số dài bằng
   * nửa màn hình, hàng công tắc thì nhãn dính mép trái nút dính mép phải. Chặn
   * ở TRANG (không chặn riêng biểu mẫu) để thẻ danh tính, tab và dấu vết cùng
   * một cột — chặn mỗi biểu mẫu thì nó ngắn cụt dưới một cái thẻ rộng gấp rưỡi.
   *
   * Đặt `'max-w-none'` cho màn có tab chứa BẢNG rộng (Sản phẩm, Nhà cung cấp,
   * Phòng họp) — bảng bị bóp còn 1024px là cụt cột.
   */
  detailMaxWidth?: string
  /**
   * Bố cục trang chi tiết. `'card'` (mặc định) = khuôn thẻ cũ. `'flat'` = mặt phẳng kiểu ERPNext (duoc-CR-716): hàng
   * tiêu đề dính, tab gạch chân, nhóm ngăn bằng đường kẻ gập / mở được, công tắc dòng gọn, chú thích (i), khối
   * "Hoạt động" dạng dòng thời gian. `detailMaxWidth` không áp ở bố cục `flat` (luôn tràn khung).
   */
  detailLayout?: 'card' | 'flat'
  /**
   * Render thêm nội dung ở đầu thanh công cụ. `ctx.listParams` là đúng bộ tham số đang gọi API danh sách (tham số cố định, ô tìm,
   * lọc nhanh, bộ lọc nâng cao, thứ tự) TRỪ phân trang: nút Xuất Excel dùng nó để xuất đúng thứ người dùng đang xem (duoc-CR-824).
   */
  renderToolbarExtra?: (ctx: CrudToolbarContext) => ReactNode
  /**
   * Nút thêm ở hàng công cụ GỌN của khổ điện thoại (chỉ khi khai `mobileToolbar`): ở đó cụm nút đầu trang bị ẩn nên
   * `renderToolbarExtra` không tới được tay người dùng. Nhận cùng `ctx` như `renderToolbarExtra`. Dựng nút cỡ 32px (duoc-CR-824).
   */
  renderMobileToolbarExtra?: (ctx: CrudToolbarContext) => ReactNode
  /**
   * Khai thì danh sách có cột ô tick (khóa bản ghi phải là SỐ) và, khi đã tick ít nhất một dòng, thanh thao tác ở đáy bảng
   * (duoc-CR-909). Khung tự lo số đếm và nút bỏ chọn, hàm này chỉ dựng các nút hành động. Khổ thẻ điện thoại không có ô tick.
   */
  renderSelectionActions?: (ctx: CrudSelectionContext) => ReactNode
  /**
   * Ẩn khối "Hoạt động" (dòng thời gian nhật ký) ở trang chi tiết khi màn đã có tab riêng cho lịch sử thay đổi (duoc-CR-824).
   * Mặc định false = vẫn hiện như mọi danh mục khác.
   */
  hideActivity?: boolean
  /** Bỏ thẻ danh tính ở trang chi tiết (bố cục `card`) khi `renderFormHeader` đã bày tên và trạng thái (duoc-CR-868). */
  hideIdentityCard?: boolean
  /** Từ `lg`, đặt `renderExtra` và nhật ký thành cột phải cạnh biểu mẫu (bố cục `card`) thay vì xếp chồng bên dưới (duoc-CR-868). */
  extraBeside?: boolean
  /**
   * Dưới `lg`, `renderExtra` không còn đứng cạnh nên bị đẩy xuống cuối biểu mẫu dài. Khai nhãn này thì đầu trang có hai nút
   * chuyển *Thông tin* / nhãn này, mỗi lúc hiện một phần (cả hai vẫn được dựng nên không mất chữ đang gõ). Dùng cùng
   * `extraBeside`, ở màn không khai `tabs` (duoc-CR-870).
   */
  extraTabLabel?: string
  /**
   * Bản ghi này người đang xem có SỬA được không, ngoài quyền `write` của entity (bao-CR-818). Dùng khi máy chủ tính quyền
   * theo PHẠM VI GHI của từng bản ghi (vd trường `can_edit` của chi tiết hợp đồng): có `contract.write` mà hợp đồng nằm
   * ngoài phạm vi ghi thì biểu mẫu chỉ xem, không để người dùng sửa xong mới ăn 404. Bỏ trống = theo quyền `write` như cũ.
   */
  canEditItem?: (row: T) => boolean
  /**
   * Nút thao tác riêng của bản ghi, đặt cạnh nút Lưu / Xóa ở trang chi tiết (vd *Gia hạn hợp đồng*). Tự gác quyền.
   * `formDirty`: biểu mẫu đang có sửa chưa lưu. Nút gọi đường riêng làm chi tiết nạp lại và biểu mẫu `reset`, nên nên tắt khi
   * `formDirty` để sửa dở không mất mà không hỏi (bao-CR-818, rà cụm 2 G6).
   */
  renderDetailActions?: (row: T, ctx: { formDirty: boolean }) => ReactNode
  /**
   * Ghi đè hộp thoại Thêm/Sửa bằng component RIÊNG khi biểu mẫu quá đặc thù cho khung
   * generic (vd form Tài xế có nút Nội bộ/Thuê ngoài + tìm nhân sự theo SĐT). Nhận đúng
   * props như `CrudFormDialog`; bỏ trống thì dùng form dựng từ `formFields`.
   */
  FormDialog?: ComponentType<CrudFormDialogProps<T>>
  /**
   * Bấm một dòng MỞ POPUP Thêm/Sửa (với bản ghi đó) thay vì điều hướng sang trang chi
   * tiết. Dùng khi danh mục xem/sửa gọn trong popup (vd Tài xế). Bỏ trống = giữ hành vi
   * cũ: điều hướng theo `detailRoute`.
   */
  openFormOnRowClick?: boolean
  /**
   * Hiện nút "Xóa" (gác quyền `delete`) ngay trong popup Sửa. Cần cho danh mục mở
   * popup khi bấm dòng — chúng không có trang chi tiết nên không còn chỗ nào khác để
   * xóa. Tự nguyện bật để các popup sẵn có không tự nhiên mọc thêm nút.
   */
  deleteInForm?: boolean
}

/** Props chuẩn của hộp thoại Thêm/Sửa — dùng cho cả `CrudFormDialog` lẫn bản ghi đè. */
export interface CrudFormDialogProps<T> {
  open: boolean
  onOpenChange: (open: boolean) => void
  config: CrudConfig<T>
  /** Có = SỬA bản ghi này; bỏ trống = THÊM mới. */
  item?: T | null
}
