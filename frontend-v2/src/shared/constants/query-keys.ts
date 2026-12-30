/**
 * Query key tập trung một chỗ. Trải rác chuỗi thô trong component là nguyên nhân
 * số 1 của lỗi "sửa xong mà danh sách không tự nạp lại" — invalidate trượt key.
 *
 * Quy ước: `[<module>, <entity>, <tham số>]` để invalidate được theo tầng
 * (`queryClient.invalidateQueries({ queryKey: queryKeys.procurement.all })`).
 */
export const queryKeys = {
  /** Hồ sơ của chính người đang đăng nhập — Trang cá nhân đọc bằng khóa này. */
  /** Phiên bản đang chạy + ghi chú phát hành (bao-CR-722) — không đổi trong một phiên. */
  release: {
    version: () => ['release', 'version'] as const,
    notes: () => ['release', 'notes'] as const,
  },
  auth: {
    all: ['auth'] as const,
    me: () => ['auth', 'me'] as const,
    /** Tuỳ chọn hiển thị cá nhân (bảng màu giao diện). */
    preferences: () => ['auth', 'preferences'] as const,
    /** Thiết bị đang đăng nhập của CHÍNH MÌNH (`/api/auth/sessions`, bao-CR-395). */
    mySessions: (activeOnly: boolean) => ['auth', 'sessions', activeOnly] as const,
    /** Lịch sử đăng nhập của CHÍNH MÌNH (`/api/auth/sessions/history`, bao-CR-400). */
    myLoginHistory: (days: number) => ['auth', 'sessions', 'history', days] as const,
  },
  procurement: {
    all: ['procurement'] as const,
    purchaseRequests: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-requests', params ?? {}] as const,
    purchaseRequest: (id: number) => ['procurement', 'purchase-requests', id] as const,
    /** Số đã đặt theo mã hàng của một phiếu YCMH. */
    purchaseRequestProgress: (id: number) =>
      ['procurement', 'purchase-requests', id, 'order-progress'] as const,
    /**
     * bao-CR-486 — NSTM chọn được cho phiếu, đi theo ô "Phòng xử lý". Nằm DƯỚI khóa
     * phiếu để chuyển phòng xử lý (invalidate `purchaseRequest(id)`) kéo danh sách này theo.
     */
    purchaseRequestAssignableStaff: (id: number) =>
      ['procurement', 'purchase-requests', id, 'assignable-staff'] as const,
    /** bao-CR-496 — bộ lọc đã lưu của màn Tra cứu giá hải quan (riêng tài khoản đang đăng nhập). */
    customsSavedFilters: () => ['procurement', 'customs', 'saved-filters'] as const,
    /** bao-CR-496 — nhật ký TỪNG DÒNG của một lô nạp hải quan; nằm dưới khóa lô để hoàn tác kéo theo. */
    customsBatchRows: (batchId: number, params?: Record<string, unknown>) =>
      ['procurement', 'customs', 'batch', batchId, 'rows', params ?? {}] as const,
    customsBatchRowSummary: (batchId: number) =>
      ['procurement', 'customs', 'batch', batchId, 'rows', 'summary'] as const,
    /**
     * bao-CR-314 — phiếu YCMH cắt theo MỘT ĐƠN MUA HÀNG. Khóa gắn với id ĐƠN chứ
     * không gắn id phiếu: cùng một phiếu mở từ hai đơn khác nhau ra hai bản khác nhau.
     */
    purchaseRequestOfPurchaseOrder: (purchaseOrderId: number) =>
      ['procurement', 'purchase-orders', purchaseOrderId, 'purchase-request'] as const,
    /** Những người được phép duyệt bước 1 của một phiếu YCMH (CR-071). */
    /** bao-CR-495 — ô tìm tên hàng hải quan sẽ khớp những cách viết nào. */
    customsSearchExplain: (q: string) => ['procurement', 'customs', 'search-explain', q] as const,
    /** Mục "Thuốc BVTV" của Tra cứu thị trường — dưới `['procurement', 'customs']` để nạp lại
        danh mục (kéo theo gắn lại hoạt chất dòng hàng) bỏ hiệu lực cả màn trong một lệnh. */
    customsPesticides: (params: Record<string, unknown>) =>
      ['procurement', 'customs', 'pesticides', 'list', params] as const,
    customsPesticide: (id: number) => ['procurement', 'customs', 'pesticides', 'detail', id] as const,
    customsPesticideOptions: () => ['procurement', 'customs', 'pesticides', 'options'] as const,
    /** "Cùng công ty" / "cùng hoạt chất" của trang chi tiết thuốc (01/10/2026). */
    customsPesticideRelated: (id: number, limit: number) =>
      ['procurement', 'customs', 'pesticides', 'related', id, limit] as const,
    purchaseRequestDeptHeads: (id: number) =>
      ['procurement', 'purchase-requests', id, 'dept-head-candidates'] as const,
    /** bao-CR-499 — người duyệt được một YCMH/YCBG/ĐMH (id = 0: đang lập, tra theo phòng ban). */
    approverCandidates: (doc: string, id: number, params: Record<string, unknown>) =>
      ['procurement', doc, id, 'approver-candidates', params] as const,
    /** bao-CR-310 — danh sách PHƯƠNG ÁN (báo giá) đã gắn vào MỘT dòng hàng của YCMH. */
    purchaseRequestItemOptions: (id: number, itemId: number) =>
      ['procurement', 'purchase-requests', id, 'items', itemId, 'options'] as const,
    /** Bảng "kho khảo sát đã duyệt" chọn được cho MỘT dòng hàng của YCMH (bao-CR-310). */
    purchaseRequestAvailableSurveyLines: (
      id: number,
      itemId: number,
      params?: Record<string, unknown>,
    ) =>
      [
        'procurement',
        'purchase-requests',
        id,
        'items',
        itemId,
        'available-survey-lines',
        params ?? {},
      ] as const,
    surveyRequests: (params?: Record<string, unknown>) =>
      ['procurement', 'survey-requests', params ?? {}] as const,
    surveyRequest: (id: number) => ['procurement', 'survey-requests', id] as const,
    /**
     * Khung KẾT QUẢ của YCBG (`/{id}/result`) — phải tách khóa khỏi khung đầu phiếu
     * ở trên, vì backend trả hai hình dạng khác nhau cho cùng một phiếu.
     */
    surveyRequestResult: (id: number) =>
      ['procurement', 'survey-requests', id, 'result'] as const,
    /**
     * Khung XỬ LÝ của YCBG (`/{id}/process`) — bản nội bộ cho NSTM, kèm đủ danh
     * tính NCC. Cũng phải tách khóa riêng như `result` ở trên.
     */
    surveyRequestProcess: (id: number) =>
      ['procurement', 'survey-requests', id, 'process'] as const,
    /** bao-CR-486 — NSTM chọn được cho YCBG, cùng luật `purchaseRequestAssignableStaff`. */
    surveyRequestAssignableStaff: (id: number) =>
      ['procurement', 'survey-requests', id, 'assignable-staff'] as const,
    /**
     * Khối BÁO CÁO THỰC HIỆN (`/api/execution-report/{entity}/{id}`) — nút · giai
     * đoạn · hồ sơ. Dùng chung YCBG (`survey_request`) và ĐMH (`purchase_order`), bao-CR-602.
     */
    executionReport: (entity: string, id: number) =>
      ['procurement', 'execution-report', entity, id] as const,
    /** Ô chọn dòng hàng + giai đoạn của hộp "Thêm hồ sơ" khi khối còn trống (duoc-CR-611). */
    executionReportFirstDocOptions: (entity: string, id: number) =>
      ['procurement', 'execution-report', entity, id, 'first-doc-options'] as const,
    /** Ô chọn MẪU của hộp "Khởi tạo báo cáo mẫu" (duoc-CR-614). */
    executionReportTemplates: (entity: string, id: number) =>
      ['procurement', 'execution-report', entity, id, 'templates'] as const,
    /** Bảng "Kết quả khảo sát đã duyệt" chọn được cho MỘT dòng của khung xử lý. */
    surveyRequestAvailableLines: (id: number, lineId: number, params?: Record<string, unknown>) =>
      ['procurement', 'survey-requests', id, 'process', 'available', lineId, params ?? {}] as const,
    /** duoc-CR-825 — nguồn định mức của cụm Giá NVL (`/api/packaging-cost/bom-source`); dưới `packagingCost` nên dọn cùng cụm. */
    packagingBomSource: () => ['procurement', 'packagingCost', 'bomSource'] as const,
    purchaseOrders: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-orders', params ?? {}] as const,
    purchaseOrder: (id: number) => ['procurement', 'purchase-orders', id] as const,
    /** Sửa giá sau duyệt — dòng nào bị chặn kèm lý do. Nằm dưới khóa của đơn nên lưu đơn là tự nạp lại. */
    purchaseOrderRepriceLocks: (purchaseOrderId: number) =>
      ['procurement', 'purchase-orders', purchaseOrderId, 'reprice-locks'] as const,
    /** duoc-CR-777 — dữ liệu "Mẫu thu mua" của bản in YCMH mở từ đơn (người đề xuất = người đang in). */
    purchaseOrderPurchasingPrint: (purchaseOrderId: number) =>
      ['procurement', 'purchase-orders', purchaseOrderId, 'purchasing-print'] as const,
    surveys: (params?: Record<string, unknown>) =>
      ['procurement', 'surveys', params ?? {}] as const,
    survey: (id: number) => ['procurement', 'surveys', id] as const,
    purchaseProgress: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-progress', params ?? {}] as const,
    surveyReport: (params?: Record<string, unknown>) =>
      ['procurement', 'survey-report', params ?? {}] as const,

    /**
     * Báo cáo mua hàng. Bảy đường API khác nhau nên bảy khóa riêng — chung một
     * khóa thì đổi tab là ghi đè cache của tab trước, quay lại phải tải lại.
     */
    reportProcurement: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'procurement', params ?? {}] as const,
    reportMatrix: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'matrix', params ?? {}] as const,
    reportRequestMatrix: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'request-matrix', params ?? {}] as const,
    /** Bảng phẳng theo khoảng ngày — khóa mang cả đường API vì mỗi tab một đường. */
    reportRange: (endpoint: string, params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'range', endpoint, params ?? {}] as const,
    reportShippingDetail: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'shipping-detail', params ?? {}] as const,
    reportDaily: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'daily', params ?? {}] as const,
    reportPrLines: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'pr-lines', params ?? {}] as const,
    reportImportLandedCost: (params?: Record<string, unknown>) =>
      ['procurement', 'purchase-report', 'import-landed-cost', params ?? {}] as const,

    /** Số liệu trang Tổng quan Thu mua (`/api/dashboard/overview`). */
    dashboard: () => ['procurement', 'dashboard'] as const,
    /**
     * Số phiếu chờ duyệt cho viên số trên menu Thu mua (`/api/dashboard/menu-badges`, duoc-CR-723). Nằm DƯỚI
     * `['procurement']` để chỗ nào xóa cả nhánh Thu mua sau khi duyệt / gửi phiếu thì số trên menu nạp lại theo.
     */
    menuBadges: () => ['procurement', 'menu-badges'] as const,
    /** bao-CR-453 — danh mục loại chi phí thu mua (`/api/po-cost-types`). */
    poCostTypes: (params?: Record<string, unknown>) =>
      ['procurement', 'po-cost-types', params ?? {}] as const,
  },
  production: {
    all: ['production'] as const,
    /** Số liệu trang Tổng quan Sản xuất (`/api/dashboard/production`). */
    dashboard: () => ['production', 'dashboard'] as const,
    // Danh mục NCC nằm ở phân hệ Sản xuất (không phải Thu mua).
    suppliers: (params?: Record<string, unknown>) =>
      ['production', 'suppliers', params ?? {}] as const,
    supplier: (id: number) => ['production', 'suppliers', id] as const,
    /** Hợp đồng — danh mục dùng chung, đặt ở Sản xuất cùng chỗ với NCC. */
    allContracts: ['production', 'contracts'] as const,
    contracts: (params?: Record<string, unknown>) =>
      ['production', 'contracts', params ?? {}] as const,
    contract: (id: number) => ['production', 'contracts', id] as const,
    /** Dòng khảo sát của một NCC (`/api/survey-report/by-supplier`). */
    supplierSurveys: (params?: Record<string, unknown>) =>
      ['production', 'suppliers', 'surveys', params ?? {}] as const,
    /**
     * KPI giao hàng của NCC, lấy từ báo cáo ma trận. Khóa mang cả năm vì backend
     * mặc định NĂM HIỆN TẠI khi không gửi tham số.
     */
    supplierKpi: (year: string) => ['production', 'suppliers', 'kpi', year] as const,
    /**
     * Định mức sản phẩm (duoc-CR-817). Một GỐC chung `allBoms` để làm mới theo tiền tố trúng cả
     * danh sách lẫn chi tiết một bản; vòng đời (lên hiệu lực, đặt mặc định, hết hiệu lực) làm mới gốc này.
     */
    allBoms: ['production', 'boms'] as const,
    allBomLists: ['production', 'boms', 'list'] as const,
    boms: (params?: Record<string, unknown>) => ['production', 'boms', 'list', params ?? {}] as const,
    bom: (id: number) => ['production', 'boms', 'detail', id] as const,
    /** Kiểm nhãn giữa các định mức của một mã (duoc-CR-928); dưới gốc `allBoms`. */
    bomLabelCheck: (productId: number) => ['production', 'boms', 'label-check', productId] as const,
    /** Các khoản hao hụt thành phẩm của một bản (duoc-CR-924). Ngoài gốc `allBoms`: đổi vòng đời bản không đổi khoản. */
    bomWasteItems: (id: number) => ['production', 'bom-waste-items', id] as const,
    /** Kết quả tính vật tư theo bản và số lượng (duoc-CR-920). Hao hụt khai ở một bản đổi lượng của bản khác dùng nó làm ruột, nên làm mới cả gốc. */
    allMaterialNeeds: ['production', 'material-need'] as const,
    materialNeed: (id: number, qty: number) => ['production', 'material-need', id, qty] as const,
    /** Bộ hao hụt (duoc-CR-924): làm mới gốc này là mới cả danh sách lẫn trang từng bộ. */
    allWasteSets: ['production', 'waste-sets'] as const,
    wasteSets: ['production', 'waste-sets', 'list'] as const,
    wasteSet: (id: number) => ['production', 'waste-sets', 'detail', id] as const,
    /** Dữ liệu phiếu in một bản (duoc-CR-824, B04); dưới gốc `allBoms`. */
    bomPrint: (id: number, levels: string, qty: string) => ['production', 'boms', 'print', id, levels, qty] as const,
    /** Tra ngược định mức (duoc-CR-824, B06); dưới gốc `allBoms` nên đổi vòng đời bản thì tự tải lại. */
    bomWhereUsed: (params?: Record<string, unknown>) => ['production', 'boms', 'where-used', params ?? {}] as const,
    /** Nguồn ô chọn của biểu mẫu định mức (duoc-CR-824): đơn vị, nơi làm, công ty (nạp đủ một lần) và ô tìm mã thành phần theo từ khóa. */
    bomRefOptions: (kind: 'units' | 'processors' | 'companies') => ['production', 'bom-ref-options', kind] as const,
    /** Mã đang chọn ở ô lọc *Có vật tư* (chỉ để hiện tên). */
    bomFilterProduct: (id: number) => ['production', 'bom-filter-product', id] as const,
    bomComponentSearch: (keyword: string, roles: string) => ['production', 'bom-component-search', keyword, roles] as const,
    /** Ba báo cáo sản phẩm (duoc-CR-915): điều thiếu của mã, dữ liệu chưa sạch, các mã cùng ruột. */
    productReportTrend: (report: string, role: number | null) => ['production', 'product-reports', 'trend', report, role] as const,
    productReport: (kind: string, params: Record<string, unknown>) => ['production', 'product-reports', kind, params] as const,
    /** Ma trận nơi gia công được phép (duoc-CR-824, B12) và ô chọn tên pháp lý của màn đó. */
    allowedProcessors: (params?: Record<string, unknown>) => ['production', 'allowed-processors', params ?? {}] as const,
    allowedLegalNameOptions: (keyword: string) => ['production', 'allowed-processors', 'legal-name-options', keyword] as const,
    /** Cặp mã nhà cung cấp: tab của mã và màn duyệt chung gốc này nên duyệt ở bên nào bên kia cũng tải lại. */
    allSupplierCodes: ['production', 'supplier-codes'] as const,
    supplierCodes: (params?: Record<string, unknown>) =>
      ['production', 'supplier-codes', 'list', params ?? {}] as const,
    /** Nguồn ô chọn nhà cung cấp / đơn vị của hộp cặp mã (danh mục đang dùng, nạp đủ một lần). */
    supplierCodeOptions: (kind: 'suppliers' | 'units') => ['production', 'supplier-code-options', kind] as const,
    /** Số tóm tắt trên các thẻ của trang mã (duoc-CR-897); ghi định mức, cặp mã, tệp thì làm mới. */
    allProductSectionSummary: ['production', 'product-section-summary'] as const,
    productSectionSummary: (id: number) => ['production', 'product-section-summary', id] as const,
    /** Lịch sử mua hàng của một mã hoặc một nhà cung cấp, và giá trị đổ vào ô lọc của bảng đó. */
    purchaseHistory: (by: 'product' | 'supplier', code: string, params: Record<string, unknown>) =>
      ['production', 'purchase-history', by, code, 'list', params] as const,
    purchaseHistoryFilters: (by: 'product' | 'supplier', code: string) =>
      ['production', 'purchase-history', by, code, 'filters'] as const,
    /** Lịch sử thay đổi theo bản ghi; mọi mutation định mức và cặp mã làm mới `allProductHistory`. */
    allProductHistory: ['production', 'product-history'] as const,
    productHistory: (object: string, id: number, views: string) =>
      ['production', 'product-history', object, id, views] as const,
    /** Số liệu *Ai đã xem bản này* (duoc-CR-818). Gốc riêng: số đổi theo thời gian chứ không theo thao tác ghi. */
    allFormulaViewStats: ['production', 'formula-view-stats'] as const,
    formulaViewStats: (bomId: number, days: number) =>
      ['production', 'formula-view-stats', bomId, days] as const,
    /** bao-CR-818 — giấy phép, hàm kiểm và màn hạn của nơi gia công; một gốc chung để ghi xong dọn một lần. */
    processorAll: ['production', 'processor'] as const,
    supplierLicenses: (sid: number, includeInactive: boolean) =>
      ['production', 'processor', 'licenses', sid, includeInactive] as const,
    processorCheck: (sid: number) => ['production', 'processor', 'check', sid] as const,
    processorDue: (params?: Record<string, unknown>) => ['production', 'processor', 'due', params ?? {}] as const,
    legalExpiring: (params?: Record<string, unknown>) =>
      ['production', 'processor', 'legal-expiring', params ?? {}] as const,
    /**
     * Tên pháp lý, hồ sơ, giấy tờ (duoc-CR-824, đợt 1c). Một GỐC chung `allLegal`: mọi thao tác ghi làm mới gốc này
     * (danh sách tên, chi tiết, giấy sắp hết hạn, kiểm pháp lý của mã) để các màn không lệch nhau.
     */
    allLegal: ['production', 'legal'] as const,
    /** Từ điển thuộc tính (duoc-CR-886): một gốc cho danh sách, số mã đang dùng, chi tiết, bộ ô của phân loại và giá trị của từng mã. */
    allAttributes: ['production', 'attributes'] as const,
    attributes: (params?: Record<string, unknown>) => ['production', 'attributes', 'list', params ?? {}] as const,
    attributeUsage: ['production', 'attributes', 'usage'] as const,
    attribute: (id: number) => ['production', 'attributes', 'detail', id] as const,
    attributeProducts: (id: number, params?: Record<string, unknown>) => ['production', 'attributes', 'products', id, params ?? {}] as const,
    attributeSections: ['production', 'attributes', 'sections'] as const,
    /** Tra mã theo thuộc tính (duoc-CR-915); dưới gốc `allAttributes` nên ghi giá trị, sửa từ điển thì tự tải lại. */
    productFinder: (params?: object) => ['production', 'attributes', 'finder', params ?? {}] as const,
    productFinderGroups: ['production', 'attributes', 'finder-groups'] as const,
    attributeTemplates: ['production', 'attributes', 'templates'] as const,
    groupAttributes: (groupId: number) => ['production', 'attributes', 'group', groupId] as const,
    similarProducts: (key: string) => ['production', 'similar-products', key] as const,
    productAttributes: (productId: number) => ['production', 'attributes', 'product', productId] as const,
    /** Nguồn ô chọn của các màn thuộc tính: phân loại (id và tên) và đơn vị kèm nhóm, hệ số. */
    attributeRefs: (kind: 'groups' | 'units') => ['production', 'attribute-refs', kind] as const,
    legalNames: (params?: Record<string, unknown>) => ['production', 'legal', 'names', params ?? {}] as const,
    legalRecords: (params?: Record<string, unknown>) => ['production', 'legal', 'records', params ?? {}] as const,
    legalName: (id: number) => ['production', 'legal', 'name', id] as const,
    legalNameProducts: (id: number, params?: Record<string, unknown>) =>
      ['production', 'legal', 'name-products', id, params ?? {}] as const,
    legalDocsExpiring: (params?: Record<string, unknown>) => ['production', 'legal', 'expiring', params ?? {}] as const,
    productLegalNames: (productId: number) => ['production', 'legal', 'product-names', productId] as const,
    legalCheck: (productId: number) => ['production', 'legal', 'check', productId] as const,
    legalRefOptions: (kind: 'brands' | 'companies' | 'processors') => ['production', 'legal', 'ref-options', kind] as const,
  },
  /** Yêu cầu sản xuất (`/api/production-requests`, plan 261225). */
  productionRequest: {
    all: ['production-request'] as const,
    list: (params?: Record<string, unknown>) => ['production-request', 'list', params ?? {}] as const,
    detail: (id: number) => ['production-request', 'detail', id] as const,
  },
  /** Đơn hàng sản xuất (`/api/production-orders`); mỗi thẻ của trang chi tiết một khóa con dưới `detail(id)`. */
  productionOrder: {
    all: ['production-order'] as const,
    list: (params?: Record<string, unknown>) => ['production-order', 'list', params ?? {}] as const,
    waitingLines: (params?: Record<string, unknown>) => ['production-order', 'waiting-lines', params ?? {}] as const,
    prefill: (lineIds: number[]) => ['production-order', 'prefill', lineIds] as const,
    detail: (id: number) => ['production-order', 'detail', id] as const,
    card: (id: number, card: string) => ['production-order', 'detail', id, card] as const,
    line: (id: number, lineId: number) => ['production-order', 'detail', id, 'line', lineId] as const,
    statuses: () => ['production-order', 'meta', 'statuses'] as const,
  },
  /** Tiến độ sản xuất (`/api/production-orders/progress`). */
  productionProgress: {
    all: ['production-progress'] as const,
    list: (params?: Record<string, unknown>) => ['production-progress', 'list', params ?? {}] as const,
  },
  hr: {
    all: ['hr'] as const,
    employees: (params?: Record<string, unknown>) => ['hr', 'employees', params ?? {}] as const,
    employee: (id: number) => ['hr', 'employees', id] as const,
    /** Hồ sơ nhân sự của chính người đang đăng nhập (`/api/employees/me`). */
    myEmployee: () => ['hr', 'employees', 'me'] as const,
    /**
     * Người báo tin của CHÍNH MÌNH (`/api/employees/me/contacts`, bao-CR-508).
     * Nằm DƯỚI `myEmployee` nên nạp lại hồ sơ của tôi là quét luôn bảng này.
     */
    myEmployeeContacts: () => ['hr', 'employees', 'me', 'contacts'] as const,
    /** Hộ gia đình của CHÍNH MÌNH (`/api/employees/me/families`, duoc-CR-676) — dưới `myEmployee`. */
    myEmployeeFamilies: () => ['hr', 'employees', 'me', 'families'] as const,
    /** Đề nghị sửa hồ sơ CỦA TÔI (`/api/employees/me/change-requests`, duoc-CR-676) — dưới `myEmployee`. */
    myChangeRequests: () => ['hr', 'employees', 'me', 'change-requests'] as const,
    /**
     * Đề nghị sửa hồ sơ phía phòng Nhân sự (duoc-CR-676). Gốc `changeRequestsRoot` quét CẢ danh
     * sách, số đếm chờ duyệt lẫn chi tiết một lượt — duyệt/từ chối xong phải nạp lại cả ba.
     */
    changeRequestsRoot: () => ['hr', 'change-requests'] as const,
    changeRequests: (params?: Record<string, unknown>) =>
      ['hr', 'change-requests', 'list', params ?? {}] as const,
    changeRequestPendingCount: () => ['hr', 'change-requests', 'pending-count'] as const,
    changeRequest: (id: number) => ['hr', 'change-requests', 'detail', id] as const,
    /** Sơ đồ tổ chức (duoc-CR-669) — không nằm dưới `employees` vì cũng đổi theo phòng ban; quét bằng `hr.all`. */
    orgChart: () => ['hr', 'org-chart'] as const,
    /** Ô "Lịch nhắc trong tháng" của Tổng quan Nhân sự (duoc-CR-689) — theo tháng `YYYY-MM`. */
    monthlyReminders: (month: string) => ['hr', 'monthly-reminders', month] as const,
    employeeDepartments: (id: number) => ['hr', 'employees', id, 'departments'] as const,
    /**
     * Dòng KIÊM NHIỆM của MỘT hồ sơ (duoc-CR-755) — tab Kiêm nhiệm, hộp đổi pháp nhân, câu hỏi Áp quá trình
     * công tác. Nằm DƯỚI khóa hồ sơ nên `hr.all` / `employee(id)` quét luôn.
     */
    employeeConcurrents: (id: number) => ['hr', 'employees', id, 'concurrents'] as const,
    /** Tệp QĐ của MỘT dòng kiêm nhiệm (entity `employee_concurrent`) — tách khỏi `workHistoryFiles` vì id hai bảng trùng nhau. */
    concurrentFiles: (concurrentId: number) => ['hr', 'concurrents', concurrentId, 'files'] as const,
    /**
     * Người KIÊM NHIỆM ở một phòng (`kind=1`, trang phòng ban) hoặc một công ty (`kind=2`, trang công ty) —
     * `GET /api/employee-concurrents` (duoc-CR-755, tham số theo loại ở duoc-CR-756). Dưới `hr` nên lưu / xóa dòng ở tab
     * hồ sơ, đổi phòng, đổi pháp nhân (đều nạp lại `hr.all`) quét luôn hai bảng này.
     */
    concurrentMembers: (params: { department_id?: number; company_id?: number; kind?: number }) =>
      ['hr', 'concurrent-members', params] as const,
    /**
     * Quá trình công tác của MỘT hồ sơ (phase 04, 03/10/2026) — tab "Quá trình
     * công tác". Nằm DƯỚI khóa hồ sơ nên `invalidateQueries({ queryKey: hr.all })`
     * quét luôn.
     */
    employeeWorkHistory: (id: number) => ['hr', 'employees', id, 'work-history'] as const,
    /** Quá trình công tác của CHÍNH MÌNH (`/api/employees/me/work-history`) — Trang cá nhân đọc bằng khóa này. */
    myWorkHistory: () => ['hr', 'employees', 'me', 'work-history'] as const,
    /** "Hợp đồng của tôi" (duoc-CR-652) — HĐLĐ đã ký của CHÍNH MÌNH, `/api/me/labor-contracts`. */
    myLaborContracts: () => ['hr', 'me', 'labor-contracts'] as const,
    /** Tệp đính kèm của MỘT dòng quá trình công tác (entity `employee_work_history`). */
    workHistoryFiles: (historyId: number) =>
      ['hr', 'work-history', historyId, 'files'] as const,
    //  Hai bảng con của hồ sơ (duoc-CR-314). Nằm DƯỚI khóa hồ sơ nên
    //  `invalidateQueries({ queryKey: hr.all })` quét luôn — không cần nhớ gọi
    //  riêng sau khi sửa hồ sơ.
    employeeContacts: (id: number) => ['hr', 'employees', id, 'contacts'] as const,
    employeeFamilies: (id: number) => ['hr', 'employees', id, 'families'] as const,
    /** Danh sách đối tượng để chọn khi gán lịch làm việc (pháp nhân / phòng ban / nhân sự theo cấp). */
    workScheduleTargets: (level: number) => ['hr', 'work-schedule', 'targets', level] as const,
    /** Lịch làm việc ĐANG ÁP của một nhân sự — thẻ "Lịch làm việc" trên hồ sơ. */
    workScheduleEffective: (employeeId: number) =>
      ['hr', 'work-schedule', 'effective', employeeId] as const,
    /**
     * Lịch đang áp của một nhân sự tại MỘT ngày — hộp xếp ca đọc giờ mẫu tuần (kèm nghỉ trưa) để điền sẵn
     * (duoc-CR-761). Nằm DƯỚI `workScheduleEffective(id)` nên quét khóa đó là quét luôn.
     */
    workScheduleEffectiveOn: (employeeId: number, onDate: string) =>
      ['hr', 'work-schedule', 'effective', employeeId, onDate] as const,
    /** Lưới "Lịch tuần" (ai làm, ai nghỉ) — khóa theo toàn bộ tham số hỏi. */
    workRoster: (params: Record<string, unknown>) => ['hr', 'work-schedule', 'roster', params] as const,
    /** Gốc của MỌI lưới Xem lịch — xếp ca xong phải nạp lại cả lưới đang mở lẫn lưới tuần khác trong bộ nhớ. */
    workRosterRoot: () => ['hr', 'work-schedule', 'roster'] as const,
    /** Gốc của xếp ca theo ngày (duoc-CR-761) — ghi ca xong quét khóa này là quét luôn "Ca của tôi". */
    workShiftsRoot: () => ['hr', 'work-shifts'] as const,
    /**
     * "Ca làm việc" của CHÍNH MÌNH (`/api/work-shifts/me`) — thẻ ở Trang cá nhân, theo khoảng ngày. `stamp` = id thông
     * báo "ca" mới nhất: chuông báo ca đổi là khóa đổi, thẻ tự nạp lại.
     */
    myWorkShifts: (fromDate: string, toDate: string, stamp = 0) =>
      ['hr', 'work-shifts', 'me', fromDate, toDate, stamp] as const,
    departments: (params?: Record<string, unknown>) => ['hr', 'departments', params ?? {}] as const,
    department: (id: number) => ['hr', 'departments', id] as const,
    departmentCompanies: (id: number) => ['hr', 'departments', id, 'companies'] as const,
    /** Cặp (phòng ban × pháp nhân) của một nhóm pháp nhân — khóa theo danh sách id. */
    departmentsByCompanies: (companyIds: number[]) =>
      ['hr', 'departments', 'by-companies', [...companyIds].sort((a, b) => a - b)] as const,
    companies: (params?: Record<string, unknown>) => ['hr', 'companies', params ?? {}] as const,
    /** Danh mục Chức vụ (duoc-CR-320) — nguồn ô chọn "Vị trí / Chức vụ". */
    /** Gói quyền mặc định của MỘT chức vụ (duoc-CR-653). */
    jobPositionRoles: (positionId: number) => ['hr', 'job-position-roles', positionId] as const,
    jobPositions: (params?: Record<string, unknown>) =>
      ['hr', 'job-positions', params ?? {}] as const,
    company: (id: number) => ['hr', 'companies', id] as const,
    /** Mẫu hợp đồng lao động theo pháp nhân (màn "Mẫu hợp đồng"). */
    laborContractTemplates: (params?: Record<string, unknown>) =>
      ['hr', 'labor-contract-templates', params ?? {}] as const,
    /** Danh mục biến của mẫu .docx — gần như bất biến, đọc từ backend. */
    laborContractPlaceholders: () => ['hr', 'labor-contract-placeholders'] as const,
    /** Danh sách biến mẫu HĐLĐ (màn "Danh sách biến", duoc-CR-630). Dưới `hr.all` nên mọi lệnh ghi quét. */
    laborContractVariables: (params?: Record<string, unknown>) =>
      ['hr', 'labor-contract-variables', params ?? {}] as const,
    laborContractVariable: (id: number) => ['hr', 'labor-contract-variable', id] as const,
    /** Ô nhập biến tùy chỉnh trong hộp Lập / Sửa hợp đồng; `includeInactive` = hộp Sửa (hiện biến ngừng dùng chỉ-đọc). */
    laborContractVariableInputFields: (includeInactive: boolean) =>
      ['hr', 'labor-contract-variable-input-fields', includeInactive] as const,
    /** MỘT mẫu (trang soạn trên web). Dưới `hr.all` nên mọi lệnh ghi của HĐLĐ đều quét. */
    laborContractTemplate: (id: number) => ['hr', 'labor-contract-template', id] as const,
    /** Nội dung HTML của một mẫu để soạn trên web (duoc-CR-606). */
    laborContractTemplateContent: (id: number) => ['hr', 'labor-contract-template', id, 'content'] as const,
    /** HĐLĐ của MỘT hồ sơ (tab "Hợp đồng"). Nằm DƯỚI khóa hồ sơ nên `hr.all` quét luôn. */
    employeeLaborContracts: (id: number) => ['hr', 'employees', id, 'labor-contracts'] as const,
    /** HĐLĐ sắp hết hạn của cả phạm vi (thẻ Tổng quan Nhân sự, duoc-CR-620). Mọi lệnh ghi HĐLĐ quét lại. */
    laborContractsExpiring: () => ['hr', 'labor-contracts', 'expiring'] as const,
    /** Mẫu chọn được cho hồ sơ này (theo pháp nhân hiện tại + loại HĐ; 0 = mọi loại). */
    employeeLaborContractTemplates: (id: number, contractType: number) =>
      ['hr', 'employees', id, 'labor-contract-templates', contractType] as const,
    /** Mẫu chọn được cho MỘT hợp đồng (theo pháp nhân + loại của chính HĐ). Nằm dưới khóa HĐ của hồ sơ nên mọi lệnh ghi quét luôn. */
    laborContractTemplateOptions: (employeeId: number, contractId: number) =>
      ['hr', 'employees', employeeId, 'labor-contracts', contractId, 'templates'] as const,
    roles: (params?: Record<string, unknown>) => ['hr', 'roles', params ?? {}] as const,
    /** Danh sách entity/action/scope để dựng ma trận — gần như bất biến. */
    permissionMeta: () => ['hr', 'permission-meta'] as const,
    rolePermissions: (roleId: number) => ['hr', 'roles', roleId, 'permissions'] as const,
    userAccounts: (params?: Record<string, unknown>) => ['hr', 'users', params ?? {}] as const,
    userAccount: (id: number) => ['hr', 'users', id] as const,
    userScope: (userId: number, roleId: number) =>
      ['hr', 'users', userId, 'scope', roleId] as const,

    //  ── Nghỉ phép (CR-259) ────────────────────────────────────────────────
    //  Nằm dưới `hr` vì phân hệ Nghỉ phép ở trong phân hệ Nhân sự. Đổi quỹ hay
    //  duyệt đơn thì dọn cả nhánh `hr.all` — số phép còn lại xuất hiện ở ba màn
    //  khác nhau, dọn lẻ là chắc chắn có màn hiện số cũ.
    leaveRequests: (params?: Record<string, unknown>) =>
      ['hr', 'leave-requests', params ?? {}] as const,
    leaveRequest: (id: number) => ['hr', 'leave-requests', 'detail', id] as const,
    //  ── Phiếu nghỉ bù (duoc-CR-715 phase C) ───────────────────────────────
    //  Nằm dưới `hr` để duyệt/hủy phiếu dọn luôn nhánh quỹ phép (`leave-balances`) qua `hr.all`.
    leaveCompRequests: (params?: Record<string, unknown>) =>
      ['hr', 'leave-comp-requests', params ?? {}] as const,
    leaveCompRequest: (id: number) => ['hr', 'leave-comp-requests', 'detail', id] as const,
    leaveCompToApprove: () => ['hr', 'leave-comp-requests', 'to-approve'] as const,
    //  ── Phiếu thanh toán nghỉ phép (duoc-CR-719) ──────────────────────────
    //  Dưới `hr`: duyệt / hủy phiếu đổi `encashed_days` của quỹ phép, dọn chung qua `hr.all`.
    leaveEncashments: (params?: Record<string, unknown>) =>
      ['hr', 'leave-encashments', params ?? {}] as const,
    leaveEncashment: (id: number) => ['hr', 'leave-encashments', 'detail', id] as const,
    leaveEncashmentToApprove: () => ['hr', 'leave-encashments', 'to-approve'] as const,
    leaveEncashmentPreview: (params: Record<string, unknown>) =>
      ['hr', 'leave-encashments', 'preview', params] as const,
    /** Tệp đính kèm của MỘT tờ đơn (bao-CR-505) — màn chi tiết và trang in dùng chung. */
    leaveAttachments: (id: number) =>
      ['hr', 'leave-requests', 'detail', id, 'attachments'] as const,
    //  ── Hộp việc duyệt (CR-260) ───────────────────────────────────────────
    //  Nằm TRONG nhánh `hr` để một lượt duyệt dọn luôn cả ba tab: ký xong thì
    //  đơn rời tab "Cần tôi duyệt" và rơi sang tab "Tôi đã duyệt" cùng lúc.
    leaveToApprove: () => ['hr', 'leave-requests', 'inbox', 'to-approve'] as const,
    leaveHandled: (params?: Record<string, unknown>) =>
      ['hr', 'leave-requests', 'inbox', 'handled', params ?? {}] as const,
    /** Luồng duyệt của một trang đơn. Khóa mang danh sách id đã sắp xếp. */
    leaveFlowStrips: (ids: number[]) =>
      ['hr', 'leave-requests', 'flow-strips', [...ids].sort((a, b) => a - b)] as const,
    /** Số phép còn lại cho MỘT (người × loại × năm) — ô hiện trên form nộp đơn. */
    leaveBalanceHint: (employeeId: number, leaveTypeId: number, year: number) =>
      ['hr', 'leave-balance-hint', employeeId, leaveTypeId, year] as const,
    leaveBalances: (params?: Record<string, unknown>) =>
      ['hr', 'leave-balances', params ?? {}] as const,
    leaveBalance: (id: number) => ['hr', 'leave-balances', 'detail', id] as const,
    /** Ma trận "Theo nhân sự" (người × loại nghỉ, duoc-CR-717) — Cấp quỹ / duyệt đơn dọn qua `hr.all`. */
    leaveBalanceMatrix: (params?: Record<string, unknown>) =>
      ['hr', 'leave-balances', 'matrix', params ?? {}] as const,
    leaveBalanceSummary: (employeeId: number, year: number) =>
      ['hr', 'leave-balances', 'summary', employeeId, year] as const,
    /** Bảng đối chiếu trước/sau kết sổ năm `year` (duoc-CR-664) — kết sổ lại dọn qua `hr.all`. */
    leaveCloseYearReview: (year: number) =>
      ['hr', 'leave-balances', 'close-year-review', year] as const,
    leaveTypes: (params?: Record<string, unknown>) =>
      ['hr', 'leave-types', params ?? {}] as const,
    /** Bậc thâm niên của MỘT loại nghỉ. `0` = mọi loại. */
    seniorityTiers: (leaveTypeId: number) =>
      ['hr', 'leave-seniority-tiers', leaveTypeId] as const,
    /** Hạn mức theo nhóm của MỘT loại nghỉ (duoc-CR-715). */
    leaveTypeQuotas: (leaveTypeId: number) =>
      ['hr', 'leave-type-quotas', leaveTypeId] as const,
    /** Dòng "loại nghỉ → số ngày/năm" của MỘT chính sách nghỉ phép (duoc-CR-717). */
    leavePolicyLines: (policyId: number) => ['hr', 'leave-policy-lines', policyId] as const,
    /**
     * GỐC của mọi khóa phân bổ chính sách (danh sách + xem trước) — dọn bằng khóa này mới trúng cả
     * `leavePolicyPreview`: `leavePolicyAssignments()` kết thúc bằng `{}` nên KHÔNG khớp tiền tố với
     * khóa xem trước (phần tử thứ ba là chuỗi `'preview'`).
     */
    leavePolicyAssignmentsRoot: ['hr', 'leave-policy-assignments'] as const,
    /** Phân bổ chính sách (duoc-CR-717) — dưới `hr` để mỗi lượt phân bổ dọn luôn nhánh quỹ phép qua `hr.all`. */
    leavePolicyAssignments: (params?: Record<string, unknown>) =>
      ['hr', 'leave-policy-assignments', params ?? {}] as const,
    /** Xem trước phân bổ (trước → sau) cho đúng bộ tham số đang nhập trong hộp phân bổ một người. */
    leavePolicyPreview: (params: Record<string, unknown>) =>
      ['hr', 'leave-policy-assignments', 'preview', params] as const,
    holidays: (params?: Record<string, unknown>) => ['hr', 'holidays', params ?? {}] as const,

    //  ── Đặt phòng họp (duoc-CR-279) ───────────────────────────────────────
    //  Cũng nằm dưới `hr`: một lượt duyệt/hủy phiếu phải dọn cả danh sách phiếu
    //  LẪN lịch đặt phòng — hai màn đọc cùng một dữ liệu, dọn lẻ là chắc chắn
    //  có màn hiện phòng còn trống trong khi nó vừa bị giữ.
    roomBookings: (params?: Record<string, unknown>) =>
      ['hr', 'room-bookings', params ?? {}] as const,
    roomBooking: (id: number) => ['hr', 'room-bookings', 'detail', id] as const,
    //  Hộp việc duyệt nằm TRONG nhánh `hr` để một lượt ký dọn luôn cả ba tab:
    //  ký xong thì phiếu rời "Cần tôi duyệt" và rơi sang "Tôi đã duyệt".
    roomToApprove: () => ['hr', 'room-bookings', 'inbox', 'to-approve'] as const,
    roomHandled: (params?: Record<string, unknown>) =>
      ['hr', 'room-bookings', 'inbox', 'handled', params ?? {}] as const,
    roomBookingAttendees: (id: number) => ['hr', 'room-bookings', 'attendees', id] as const,
    /** Phòng trống trong MỘT khoảng giờ — cảnh báo sớm trên form đặt. */
    roomAvailability: (startAt: string, endAt: string, companyId: number) =>
      ['hr', 'room-availability', startAt, endAt, companyId] as const,
    meetingRooms: (params?: Record<string, unknown>) =>
      ['hr', 'meeting-rooms', params ?? {}] as const,
  },
  /** Phân hệ Văn thư. Danh mục nền nạp cả danh sách nên key không mang tham số lọc. */
  document: {
    all: ['document'] as const,
    numberingRuleAll: ['document', 'numbering-rules'] as const,
    numberPreviewAll: ['document', 'number-preview'] as const,
    /** Văn bản chờ duyệt MỘT BƯỚC (không qua bộ máy duyệt) — nằm dưới `all` để duyệt xong là tự làm mới. */
    legacyPending: ['document', 'legacy-pending'] as const,
    /** Lượt TÔI đã duyệt / trả lại theo đường một bước, trong `days` ngày gần nhất. */
    legacyDecisions: (days: number) => ['document', 'legacy-decisions', days] as const,
    numberingRules: (direction: number) => ['document', 'numbering-rules', direction] as const,
    /**
     * Một quy tắc theo id. Chèn `'detail'` vào giữa là BẮT BUỘC: không có nó thì
     * key trùng hệt `numberingRules(direction)` — quy tắc id 1 và chiều "văn bản
     * đến" (direction 1) dùng chung một ô nhớ, đọc chi tiết xong là danh sách
     * hiện một bản ghi lẻ.
     */
    numberingRule: (id: number) => ['document', 'numbering-rules', 'detail', id] as const,
    /** Mã đưa vào số hiệu, gom từ năm bảng — chỉ nạp khi mở hộp thoại sửa mã. */
    issueCodes: () => ['document', 'issue-codes'] as const,
    docTypes: () => ['document', 'doc-types'] as const,
    docType: (id: number) => ['document', 'doc-types', id] as const,
    securityLevels: () => ['document', 'security-levels'] as const,
    securityLevel: (id: number) => ['document', 'security-levels', id] as const,
    templates: (params?: Record<string, unknown>) =>
      ['document', 'templates', params ?? {}] as const,
    template: (id: number) => ['document', 'templates', id] as const,
    externalParties: () => ['document', 'external-parties'] as const,
    externalParty: (id: number) => ['document', 'external-parties', id] as const,
    books: (year?: number) => ['document', 'books', year ?? 0] as const,
    book: (id: number) => ['document', 'books', id] as const,
    /** Bộ đếm tách riêng theo năm: đổi năm là đọc lại, không đụng bản ghi sổ. */
    bookCounter: (id: number, year: number) => ['document', 'books', id, 'counter', year] as const,

    /** Số liệu trang tổng quan Văn thư, theo bộ lọc của thanh trên cùng trang. */
    dashboard: (params?: Record<string, unknown>) =>
      ['document', 'dashboard', params ?? {}] as const,
    /** Gợi ý cho ô "Nơi lưu trữ cứng" — các giá trị đã từng nhập. */
    storageLocations: () => ['document', 'storage-locations'] as const,
    records: (params?: Record<string, unknown>) => ['document', 'records', params ?? {}] as const,
    record: (id: number) => ['document', 'records', id] as const,
    /** Danh sách phiên bản — KHÔNG kèm nội dung, nhẹ. */
    versions: (documentId: number) => ['document', 'records', documentId, 'versions'] as const,
    /** Một phiên bản KÈM nội dung — tách key để mở bản khác không nạp lại cả danh sách. */
    version: (documentId: number, versionId: number) =>
      ['document', 'records', documentId, 'versions', versionId] as const,
    access: (documentId: number) => ['document', 'records', documentId, 'access'] as const,
    /** Quan hệ cha–con hai chiều + phần khai còn thiếu để gửi duyệt (nhóm E). */
    links: (documentId: number) => ['document', 'records', documentId, 'links'] as const,
    /** Các ô quan hệ form phải tự hiện theo loại, kèm danh sách chọn được (E03). */
    linkSlots: (documentId: number) => ['document', 'records', documentId, 'link-slots'] as const,
    tree: (documentId: number) => ['document', 'records', documentId, 'tree'] as const,
    /** F10 — bảng theo dõi các bản clone của một văn bản gốc. */
    clones: (documentId: number) => ['document', 'records', documentId, 'clones'] as const,
    /** J04 — bản xem trước lúc ban hành. */
    issuePreview: (documentId: number) =>
      ['document', 'records', documentId, 'issue-preview'] as const,
    /** Hộp thư TÔI được gửi danh nghĩa khi ban hành văn bản này (26/08/2026). */
    issueMailboxes: (documentId: number) =>
      ['document', 'records', documentId, 'mailboxes'] as const,
    /** J10 — văn bản này bị văn bản nào sửa đổi / thay thế / bãi bỏ. */
    amendedBy: (documentId: number) =>
      ['document', 'records', documentId, 'amended-by'] as const,
    /** Phạm vi áp dụng của một văn bản (F01–F04). */
    scopes: (documentId: number) => ['document', 'records', documentId, 'scopes'] as const,
    scopeOptions: () => ['document', 'scope-options'] as const,
    /** Chữ ký của một văn bản (J02, J03). */
    signatures: (documentId: number) =>
      ['document', 'records', documentId, 'signatures'] as const,
    signKinds: () => ['document', 'sign-kinds'] as const,
    /** F05 — văn bản đang áp dụng cho chính tôi. Không theo văn bản nào. */
    appliesToMe: () => ['document', 'applies-to-me'] as const,
    /** Quy tắc quan hệ theo LOẠI văn bản — danh mục nền, không theo văn bản nào. */
    linkRulesAll: ['document', 'link-rules'] as const,
    /**
     * Bảng quy tắc, lọc theo loại nguồn. `0` = cả bảng (trang danh mục), id =
     * chỉ quy tắc của một loại (thẻ quan hệ trên trang loại văn bản). Hai chỗ
     * đọc hai danh sách khác nhau nên khóa phải khác nhau; muốn dọn cả hai thì
     * vô hiệu theo `linkRulesAll`.
     */
    linkRules: (sourceTypeId = 0) => ['document', 'link-rules', sourceTypeId] as const,
    linkRule: (id: number) => ['document', 'link-rules', 'detail', id] as const,
    linkRuleOptions: () => ['document', 'link-rules', 'options'] as const,
    permissions: (documentId: number) =>
      ['document', 'records', documentId, 'permissions'] as const,
    suggestions: (params: Record<string, unknown>) => ['document', 'suggestions', params] as const,
    /** Quan hệ tiên quyết còn thiếu của một loại — hỏi trước khi tạo văn bản (E04b). */
    prerequisites: (docTypeId: number) => ['document', 'prerequisites', docTypeId] as const,
    numberPreview: (params: Record<string, unknown>) =>
      ['document', 'number-preview', params] as const,
    /** Thẻ "Người duyệt dự kiến" ở màn tạo/chi tiết nháp (phase 01, duoc-CR-473). */
    approvalPreview: (params: Record<string, unknown>) =>
      ['document', 'approval-preview', params] as const,
    /** Tab "Tệp" (phase 09) — tệp của MỌI phiên bản, khác `attachments/*` của PR. */
    files: (documentId: number) => ['document', 'records', documentId, 'files'] as const,
    /**
     * Tìm TOÀN VĂN (phase 07, duoc-CR-477) — khác `records` (LIKE 6 cột
     * siêu dữ liệu): đọc cả nội dung soạn thảo + chữ trong tệp đính kèm, gọi
     * `/api/documents/search`. Tách khóa riêng, không dùng chung `records`,
     * để bật/tắt công tắc "Tìm cả nội dung" không đọc nhầm cache của nhau.
     */
    search: (params?: Record<string, unknown>) => ['document', 'search', params ?? {}] as const,

    //  ── Cây thư mục (phase 03/04, duoc-CR-475) ────────────────────────────
    /** Tiền tố MỌI biến thể `include_archived` của cây — invalidate cả cụm sau khi sửa/xóa/chuyển. */
    folderTreeAll: ['document', 'folders', 'tree'] as const,
    folderTree: (includeArchived: boolean) =>
      ['document', 'folders', 'tree', includeArchived] as const,
    folderSearch: (q: string) => ['document', 'folders', 'search', q] as const,
    folderDetail: (id: number) => ['document', 'folders', 'detail', id] as const,
    folderDeletePreview: (id: number) => ['document', 'folders', 'detail', id, 'delete-preview'] as const,
    /** ACL TRỰC TIẾP của một thư mục — tách khỏi `folderDetail` vì khác API (`/access`). */
    folderAccess: (folderId: number) => ['document', 'folders', 'detail', folderId, 'access'] as const,
  },
  /**
   * Bộ máy phê duyệt dùng chung — KHÔNG thuộc phân hệ nào. Cùng bộ khóa này
   * phục vụ văn bản, YCMH, ĐMH, khảo sát, YCBG, YCTT.
   */
  approval: {
    all: ['approval'] as const,
    myTasks: (entity: string) => ['approval', 'my-tasks', entity] as const,
    /** "Đã duyệt gần đây" — phiếu chính tôi vừa quyết định, theo số ngày nhìn lại. */
    myHistory: (entity: string, days: number) =>
      ['approval', 'my-history', entity, days] as const,
    options: () => ['approval', 'options'] as const,
    permissionApprovers: (entity: string) => ['approval', 'permission-approvers', entity] as const,
    branchCodes: (entity: string) => ['approval', 'branch-codes', entity] as const,
    flows: (entity: string) => ['approval', 'flows', entity] as const,
    flow: (id: number) => ['approval', 'flows', 'detail', id] as const,
    trail: (instanceId: number) => ['approval', 'trail', instanceId] as const,
    /**
     * Các chặng CHƯA MỞ kèm người duyệt dự kiến. Nằm DƯỚI khóa `trail` của cùng phiên
     * để chỗ nào làm mới dấu vết (duyệt, trả lại, rút) cũng làm mới luôn phần này.
     */
    upcoming: (instanceId: number) => ['approval', 'trail', instanceId, 'upcoming'] as const,
    /** Phiên duyệt của MỘT chứng từ — trang chi tiết chứng từ hỏi bằng key này. */
    ofEntity: (entity: string, entityId: number) =>
      ['approval', 'of-entity', entity, entityId] as const,
    switches: () => ['approval', 'switches'] as const,
    delegations: (employeeId: number) => ['approval', 'delegations', employeeId] as const,
  },
  /** Chuông thông báo trên thanh trên — dùng chung cho mọi phân hệ. */
  notification: {
    all: ['notification'] as const,
    list: (params?: Record<string, unknown>) => ['notification', 'list', params ?? {}] as const,
    alerts: () => ['notification', 'alerts'] as const,
    /**
     * Việc cần làm (`/api/dashboard/tasks`) — nằm chung nhóm `notification` là
     * CỐ Ý (CR-215): "đánh dấu làm xong" phải ẩn cả ở chuông cảnh báo, nên một
     * lần vô hiệu nhóm này là tab việc lẫn chuông cùng nạp lại.
     */
    tasks: (params?: Record<string, unknown>) => ['notification', 'tasks', params ?? {}] as const,
  },
  // Phân hệ đang tắt — giữ chỗ để bật lại không phải nghĩ lại quy ước key.
  sales: {
    all: ['sales'] as const,
  },
  inventory: {
    all: ['inventory'] as const,
    //  Mô hình kho ba cấp (bao-CR-810): danh mục kho dạng cây và bảng tồn của một kho vật lý. Gốc `siteMatrixAll` để sửa
    //  kho con dọn mọi bảng tồn của kho đó.
    warehouseTree: () => ['inventory', 'warehouse-tree'] as const,
    siteMatrixAll: (siteId: number) => ['inventory', 'site-matrix', siteId] as const,
    siteMatrix: (siteId: number, params?: Record<string, unknown>) =>
      ['inventory', 'site-matrix', siteId, params ?? {}] as const,
    /** Danh mục phân loại cho ô lọc ở các màn tồn: nạp trọn một lần rồi lọc tại chỗ. */
    itemGroups: () => ['inventory', 'item-groups'] as const,
    //  Kho sản xuất (bao-CR-810). Gốc `stockDocsAll` để xác nhận / hủy phiếu dọn cả danh sách lẫn từng phiếu.
    stockDocsAll: () => ['inventory', 'stock-docs'] as const,
    stockDocs: (params?: Record<string, unknown>) => ['inventory', 'stock-docs', 'list', params ?? {}] as const,
    stockDoc: (id: number) => ['inventory', 'stock-docs', 'detail', id] as const,
    //  Nằm dưới gốc `stockDocsAll`: duyệt xong (`use-approvals.ts`) dọn gốc đó thì cột *Kiểm duyệt* nạp lại.
    stockDocReviewStrips: (ids: number[]) => ['inventory', 'stock-docs', 'review-strips', ids] as const,
    //  Tồn trước / tồn sau của phiếu đã vào sổ (soát dev 21/12): dưới gốc `stockDocsAll` để xác nhận / hủy dọn luôn.
    stockDocPostedStock: (id: number) => ['inventory', 'stock-docs', 'posted-stock', id] as const,
    stockReasonsAll: () => ['inventory', 'stock-reasons'] as const,
    stockReasons: (docType?: number) => ['inventory', 'stock-reasons', docType ?? 0] as const,
    /** Ô chọn *Theo ĐMH* của phiếu kho: dòng ĐMH cùng công ty với phiếu, kèm lần giao. */
    poLinesAll: () => ['inventory', 'po-lines'] as const,
    poLines: (params?: Record<string, unknown>) => ['inventory', 'po-lines', params ?? {}] as const,
    stockBalancesAll: () => ['inventory', 'stock-balances'] as const,
    /** Lô (bao-CR-810, thiết kế 08): một lô cho hộp chi tiết của KB05; gợi ý lô và tồn theo hạn cho hộp chọn lô ở dòng phiếu. */
    stockLotsAll: () => ['inventory', 'stock-lots'] as const,
    stockLot: (id: number) => ['inventory', 'stock-lots', 'one', id] as const,
    stockLotMatch: (productId: number, lotNo: string, supplierId: number | null) =>
      ['inventory', 'stock-lots', 'match', productId, lotNo, supplierId ?? 0] as const,
    /** Màn Lô hàng (plan 261229): nằm dưới `stockLotsAll` để sửa lô xong cả danh sách và trang lô nạp lại. */
    stockLotList: (params: Record<string, unknown>) => ['inventory', 'stock-lots', 'list', params] as const,
    stockLotDetail: (id: number) => ['inventory', 'stock-lots', 'detail', id] as const,
    stockLotMoves: (id: number, page: number, pageSize: number) =>
      ['inventory', 'stock-lots', 'moves', id, page, pageSize] as const,
    stockLotOptions: (productId: number, warehouseId: number | null, withStock: boolean) =>
      ['inventory', 'stock-lots', 'options', productId, warehouseId ?? 0, withStock] as const,
    stockBalances: (params?: Record<string, unknown>) => ['inventory', 'stock-balances', params ?? {}] as const,
    /** Kho đủ mười cột mới (loại kho, kho tổng, sổ kho sản xuất) cho ô chọn kho của phiếu và tồn kho. */
    stockWarehouses: () => ['inventory', 'stock-warehouses'] as const,
    stockMyWarehouseIds: () => ['inventory', 'stock-warehouses', 'mine'] as const,
    /** Cột *Vào kho con* của phiếu nhập ở kho vật lý: kho con máy xếp cho từng dòng (bao-CR-810, plan 261216 mục 2.2). */
    receiptRoute: (siteId: number, companyId: number | null, lines: readonly unknown[]) =>
      ['inventory', 'receipt-route', siteId, companyId, lines] as const,
    stockCompanies: () => ['inventory', 'stock-companies'] as const,
    productBrands: () => ['inventory', 'product-brands'] as const,
    stockProducts: (search: string) => ['inventory', 'stock-products', search] as const,
    stockSuppliers: (search: string) => ['inventory', 'stock-suppliers', search] as const,
    stockSupplier: (id: number) => ['inventory', 'stock-supplier', id] as const,
    stockUnits: () => ['inventory', 'stock-units'] as const,
    //  Gợi ý quy cách đóng gói theo mã và đơn vị (quy đổi đơn vị đợt 2): nằm dưới `receivingAll` để ghi lần nhận xong quy cách
    //  mới có ngay trong danh sách.
    //  `poItemId` (0 khi không có): gợi ý theo nhà cung cấp của dòng ĐMH, thiếu khóa này thì mở đơn nhà B ngay sau nhà A thấy gợi ý của nhà A.
    packFactors: (productId: number, unitId: number, poItemId = 0) =>
      ['inventory', 'receiving', 'pack-factors', productId, unitId, poItemId] as const,
    /** Báo cáo kho: danh sách báo cáo (kèm ô lọc) và kết quả một báo cáo theo bộ lọc. */
    stockReports: () => ['inventory', 'stock-reports'] as const,
    stockReportOverview: () => ['inventory', 'stock-report-overview'] as const,
    stockReport: (code: string, params?: Record<string, unknown>) =>
      ['inventory', 'stock-reports', code, params ?? {}] as const,
    stockProduct: (id: number) => ['inventory', 'stock-product', id] as const,
    stockEmployees: (search: string) => ['inventory', 'stock-employees', search] as const,
    stockEmployee: (id: number) => ['inventory', 'stock-employee', id] as const,
    stockUsers: (search: string) => ['inventory', 'stock-users', search] as const,
    //  Thủ kho nhận hàng theo ĐMH (bao-CR-810, tài liệu Kho 03). Gốc `receivingAll` để ghi, hủy lần nhận dọn cả danh sách
    //  lẫn chi tiết đơn.
    receivingAll: () => ['inventory', 'receiving'] as const,
    receivingPos: (params?: Record<string, unknown>) => ['inventory', 'receiving', 'list', params ?? {}] as const,
    receivingPo: (id: number) => ['inventory', 'receiving', 'detail', id] as const,
    receivingFilterOptions: () => ['inventory', 'receiving', 'filter-options'] as const,
    receivingDeliveryLog: (deliveryId: number) => ['inventory', 'receiving', 'delivery-log', deliveryId] as const,
    //  Lô đã có của mã theo NCC của đơn (G1): nằm dưới `receivingAll` để ghi lần nhận xong lô mới hiện trong gợi ý.
    receivingLots: (productId: number, supplierCode: string, q = '') =>
      ['inventory', 'receiving', 'lots', productId, supplierCode, q] as const,
    //  Số seri (bao-CR-810 cụm seri, `hop-dong-api-seri.md`): tra seri và lịch sử một seri.
    stockSerialsAll: () => ['inventory', 'serials'] as const,
    stockSerials: (params: Record<string, unknown>) => ['inventory', 'serials', 'list', params] as const,
    stockSerialHistory: (id: number) => ['inventory', 'serials', 'history', id] as const,
    //  Màn Mã chưa có đơn vị (plan 261224 gợi ý đơn vị): danh sách, popup một mã. Ghi xong làm mới cả khối.
    unitSuggestionsAll: () => ['inventory', 'unit-suggestions'] as const,
    unitSuggestions: (params: Record<string, unknown>) => ['inventory', 'unit-suggestions', 'list', params] as const,
    unitSuggestion: (productId: number) => ['inventory', 'unit-suggestions', 'detail', productId] as const,
    //  Thủ kho của một kho vật lý (bao-CR-810 cụm b, `/api/stock/sites/{id}/keepers`), gồm dòng gán cũ còn ở kho con.
    siteKeepers: (siteId: number) => ['inventory', 'site-keepers', siteId] as const,
    //  Ba màn tồn của mô hình kho ba cấp (bao-CR-810 phần C): Kho tổng, Tồn kho, Chi tiết một mã.
    totalMatrix: (params?: Record<string, unknown>) => ['inventory', 'total-matrix', params ?? {}] as const,
    totalMatrixExpand: (productCode: string, brandId: number | null | undefined, companyId?: number) =>
      ['inventory', 'total-matrix', 'expand', productCode, brandId ?? 0, companyId ?? null] as const,
    transitDocs: (onlyLate: boolean, companyId?: number, siteId?: number) =>
      ['inventory', 'transit-docs', onlyLate, companyId ?? null, siteId ?? null] as const,
    stockLookup: (mode: string, params?: Record<string, unknown>) =>
      ['inventory', 'stock-lookup', mode, params ?? {}] as const,
    stockItem: (productCode: string, params?: Record<string, unknown>) =>
      ['inventory', 'stock-item', productCode, params ?? {}] as const,
    //  Các bảng có trang riêng của màn đó: cùng gốc `stock-item` để lệnh làm mới cả màn chạm luôn các bảng này.
    stockItemMoves: (productCode: string, params?: Record<string, unknown>) =>
      ['inventory', 'stock-item', productCode, 'moves', params ?? {}] as const,
    stockItemLots: (productCode: string, params?: Record<string, unknown>) =>
      ['inventory', 'stock-item', productCode, 'lots', params ?? {}] as const,
    stockItemOrders: (productCode: string, params?: Record<string, unknown>) =>
      ['inventory', 'stock-item', productCode, 'orders', params ?? {}] as const,
    /** Màn Quét mã (duoc-CR-906): từ chuỗi vừa quét ra mã hàng kèm tồn. */
    stockScan: (value: string) => ['inventory', 'stock-scan', value] as const,
    stockScanLots: (productId: number) => ['inventory', 'stock-scan-lots', productId] as const,
    stockItemFlow: (productCode: string, params?: Record<string, unknown>) =>
      ['inventory', 'stock-item-flow', productCode, params ?? {}] as const,
  },
  /** Kế toán › Phân quyền kết nối — bản gương VPN của webvpn (duoc-CR-805). */
  accounting: {
    all: ['accounting'] as const,
    /** Tiền tố mọi khóa bản gương VPN — thao tác gửi lệnh sang webvpn làm mất hiệu lực cả cụm. */
    vpnAll: () => ['accounting', 'vpn'] as const,
    vpnServers: () => ['accounting', 'vpn', 'servers'] as const,
    vpnAccessMatrix: (params?: Record<string, unknown>) =>
      ['accounting', 'vpn', 'access-matrix', params ?? {}] as const,
    vpnActivity: (params?: Record<string, unknown>) => ['accounting', 'vpn', 'activity', params ?? {}] as const,
    vpnPerson: (remoteUserId: number) => ['accounting', 'vpn', 'people', remoteUserId] as const,
    vpnSyncMode: () => ['accounting', 'vpn', 'sync-mode'] as const,
    vpnOverview: () => ['accounting', 'vpn', 'overview'] as const,
    vpnBlockedIps: () => ['accounting', 'vpn', 'blocked-ips'] as const,
    vpnOrgs: () => ['accounting', 'vpn', 'orgs'] as const,
    vpnAccountCandidates: () => ['accounting', 'vpn', 'account-candidates'] as const,
    /** Thiết bị NetBird đọc sống từ webvpn — nằm dưới `vpnAll` để đổi tên / xóa xong tự nạp lại. */
    vpnPeers: () => ['accounting', 'vpn', 'peers'] as const,
  },
  finance: {
    all: ['finance'] as const,
    payables: (params?: Record<string, unknown>) => ['finance', 'payables', params ?? {}] as const,
    /**
     * Bốn số tổng của màn Công nợ. Tách khóa khỏi danh sách ở trên vì hai lời
     * gọi ăn chung bộ lọc nhưng KHÁC tham số phân trang — dùng chung khóa thì
     * đổi trang cũng nạp lại tổng, mà tổng thì không đổi theo trang.
     */
    payableSummary: (params?: Record<string, unknown>) =>
      ['finance', 'payables', 'summary', params ?? {}] as const,
    /** Danh sách Yêu cầu thanh toán (YCTT), lọc theo tham số truyền vào. */
    paymentRequests: (params?: Record<string, unknown>) =>
      ['finance', 'payment-requests', params ?? {}] as const,
    /** Một phiếu YCTT theo id — hành động (duyệt/chi…) làm mất hiệu lực khóa này. */
    paymentRequest: (id: number) => ['finance', 'payment-requests', id] as const,
    /**
     * bao-CR-509 — bản xem trước "Cập nhật theo công nợ" của một phiếu. Nằm DƯỚI khóa
     * chi tiết phiếu nên mọi thao tác làm mất hiệu lực phiếu cũng làm mất hiệu lực nó.
     */
    paymentRequestRefreshPreview: (id: number) =>
      ['finance', 'payment-requests', id, 'refresh-preview'] as const,
    /** CR-268 — tiền treo (phiếu trả trước đã chi, chưa đối trừ) theo NCC/đơn. */
    prepayHanging: (params?: Record<string, unknown>) =>
      ['finance', 'payment-requests', 'hanging', params ?? {}] as const,
    /** bao-CR-553 — nguồn ô "Trưởng bộ phận" của YCTT (trưởng phòng mọi phòng). */
    departmentManagers: () => ['finance', 'payment-requests', 'department-managers'] as const,
  },
  system: {
    all: ['system'] as const,
    /** Cấu hình chạy nóng (email, lưu trữ, công tắc quy trình) — một khóa duy nhất. */
    settings: () => ['system', 'settings'] as const,
    /**
     * "Ai xem được báo cáo nào" — tab Báo cáo của Phân quyền tài khoản (phase 06,
     * kế hoạch `plans/261002-0836-phan-quyen-tung-bao-cao`). Một khóa duy nhất:
     * 13 báo cáo nạp cả danh sách một lần, không phân trang.
     */
    reportAccess: () => ['system', 'report-access'] as const,
    /** Đối chiếu DB với kho vector của Trợ lý AI (bao-CR-451) — bài nào chưa vào chỉ mục. */
    ragIndexStatus: () => ['system', 'rag-index-status'] as const,
    backups: (params?: Record<string, unknown>) => ['system', 'backups', params ?? {}] as const,
    auditLogs: (params?: Record<string, unknown>) => ['system', 'audit-logs', params ?? {}] as const,
    /** Nhật ký email (bao-CR-721) — đọc `tab_email_log`, KHÁC `auditLogs`. */
    emailLogs: (params?: Record<string, unknown>) => ['system', 'email-logs', params ?? {}] as const,
    emailLogMeta: () => ['system', 'email-logs', 'meta'] as const,
    emailLogStats: (days: number) => ['system', 'email-logs', 'stats', days] as const,
    emailLogDetail: (id: number) => ['system', 'email-logs', 'detail', id] as const,
    /**
     * Nhật ký của chính màn *Cấu hình hệ thống* (bao-CR-462) — đọc `entity=setting`
     * dạng mảng đơn. Nằm CÙNG nhánh `audit-logs` để lưu cấu hình xong chỉ cần bỏ
     * hiệu lực một nhánh là cả thẻ lịch sử lẫn màn nhật ký toàn hệ cùng nạp lại.
     */
    settingHistory: () => ['system', 'audit-logs', 'setting-history'] as const,
    /**
     * Nhật ký hệ thống gộp theo `request_id` (bao-CR-407) — KHÁC `auditLogs`:
     * khóa kia đọc `tab_audit_log`, khóa này đọc `tab_request_log` làm xương sống.
     */
    systemLogs: (params?: Record<string, unknown>) =>
      ['system', 'system-logs', params ?? {}] as const,
    /** Số liệu ba biểu đồ — CÙNG bộ lọc với danh sách, nên tham số cũng vào khóa. */
    systemLogSummary: (params?: Record<string, unknown>) =>
      ['system', 'system-logs', 'summary', params ?? {}] as const,
    systemLogDetail: (requestId: string) =>
      ['system', 'system-logs', 'detail', requestId] as const,
    /** Phiên đăng nhập toàn hệ (bao-CR-395) — màn Quản trị + thẻ ở hồ sơ nhân sự. */
    loginSessions: (params?: Record<string, unknown>) =>
      ['system', 'login-sessions', params ?? {}] as const,
    /** Việc của bot Agent Hub (ai-CR-036). */
    agentTasks: (params?: Record<string, unknown>) => ['system', 'agent-tasks', params ?? {}] as const,
    agentTask: (id: number) => ['system', 'agent-tasks', 'detail', id] as const,
    agentStats: (days: number) => ['system', 'agent-tasks', 'stats', days] as const,
    /** Liên kết Telegram của chính mình (ai-CR-038). */
    telegramLinks: () => ['system', 'telegram-links'] as const,
    /** Khóa Gemini cá nhân của chính mình (ai-CR-053). */
    aiKey: () => ['system', 'ai-key'] as const,
    /** Trí nhớ bot giữ về CHÍNH MÌNH (ai-CR-138). */
    botMemory: () => ['system', 'bot-memory'] as const,
    /** Bản tin bot tự gửi của CHÍNH MÌNH (ai-CR-140). */
    botBriefs: () => ['system', 'bot-briefs'] as const,
    /**
     * Sổ thay đổi do bot ghi (ai-CR-185) — gốc chung để hoàn tác xong làm tươi cả danh sách
     * (của mình / của mọi người) lẫn chi tiết đang mở: dòng gốc đổi `undo_status`, có thêm dòng ngược.
     */
    botChangesAll: () => ['system', 'bot-changes'] as const,
    botChanges: (params: { limit: number; all: boolean }) => ['system', 'bot-changes', 'list', params] as const,
    botChange: (id: number) => ['system', 'bot-changes', 'detail', id] as const,
    /** Khóa AI công ty (ai-CR-098). */
    companyAiKeys: () => ['system', 'ai-key', 'company'] as const,
    /** Khóa MCP cá nhân (ai-CR-063). */
    mcpKeys: () => ['system', 'mcp-keys'] as const,
    /** Kết nối Google cá nhân (ai-CR-064). */
    googleLink: () => ['system', 'google-link'] as const,
    /** Lịch sử đăng nhập N ngày của MỘT tài khoản (phiên + lần thất bại). */
    loginHistory: (userId: number, days: number) =>
      ['system', 'login-sessions', 'history', userId, days] as const,
    /** Sổ đồng bộ với hệ ngoài — `tab_sync_log` (bao-CR-449). */
    syncLogs: (params?: Record<string, unknown>) =>
      ['system', 'sync-logs', params ?? {}] as const,
    /** Thẻ đếm theo trạng thái — CÙNG nhánh với danh sách để bấm Chạy lại là cả hai cùng nạp lại. */
    syncLogStats: (params?: Record<string, unknown>) =>
      ['system', 'sync-logs', 'stats', params ?? {}] as const,
    /** Bộ chọn cho các ô lọc (nguồn / đối tượng / cờ cảnh báo) — backend là nguồn sự thật. */
    syncLogMeta: () => ['system', 'sync-logs', 'meta'] as const,
    syncLogDetail: (id: number) => ['system', 'sync-logs', 'detail', id] as const,
    /** Việc chạy ngầm (bao-CR-703): danh sách việc nền + lịch sử chạy của một việc — chung nhánh `jobs`. */
    jobs: (params?: Record<string, unknown>) => ['system', 'jobs', params ?? {}] as const,
    jobRuns: (code: string, params?: Record<string, unknown>) =>
      ['system', 'jobs', 'runs', code, params ?? {}] as const,
    /** Hộp thư gửi danh nghĩa địa chỉ khác (26/08/2026). */
    mailboxes: () => ['system', 'mailboxes'] as const,
    /** Mẫu email thông báo theo bước (Đặt xe) — sửa được trong Cấu hình. */
    emailTemplates: () => ['system', 'email-templates'] as const,
    /** Loại trừ email theo cá nhân / phòng ban / công ty. */
    emailExclusions: () => ['system', 'email-exclusions'] as const,
    imports: (params?: Record<string, unknown>) => ['system', 'imports', params ?? {}] as const,
    importDetail: (id: number | string) => ['system', 'imports', 'detail', id] as const,
    importLogs: (id: number | string, params?: Record<string, unknown>) =>
      ['system', 'imports', 'logs', id, params ?? {}] as const,
    importPurgePreview: (id: number | string) => ['system', 'imports', 'purge-preview', id] as const,
    exports: (params?: Record<string, unknown>) => ['system', 'exports', params ?? {}] as const,
    exportEntities: () => ['system', 'exports', 'entities'] as const,
    exportDetail: (id: number | string) => ['system', 'exports', 'detail', id] as const,
  },
  /** Phân hệ Hỗ trợ — phiếu hỗ trợ (ticket) và luồng trao đổi trong từng phiếu. */
  support: {
    all: ['support'] as const,
    tickets: (params?: Record<string, unknown>) => ['support', 'tickets', params ?? {}] as const,
    ticket: (id: number) => ['support', 'tickets', id] as const,
    /** Tệp gửi kèm lúc TẠO phiếu (entity `ticket`) — tách khỏi tệp trong tin nhắn. */
    ticketAttachments: (id: number) => ['support', 'tickets', id, 'attachments'] as const,
  },
  /** Diễn đàn nội bộ — bảng tin cuộn vô hạn + từng bài viết. */
  forum: {
    all: ['forum'] as const,
    /** Feed chung, phân trang con trỏ — khóa của `useInfiniteQuery`. */
    feed: () => ['forum', 'posts', 'feed'] as const,
    /**
     * Bài MỚI NHẤT trên máy chủ (limit=1) — nút "Có bài viết mới" thăm dò bằng
     * khóa này. Tách khỏi `feed` để lời thăm dò không đè cache của feed.
     */
    feedHead: () => ['forum', 'posts', 'head'] as const,
    /** Bài đang ghim (F9a) — dải đầu Bảng tin + tab "Thông báo", không phân trang. */
    pinned: () => ['forum', 'posts', 'pinned'] as const,
    post: (id: number) => ['forum', 'posts', id] as const,
    /** Mọi tủ bài viết cá nhân — dùng để reset cả cụm sau khi đăng/xóa bài. */
    userPostsAll: () => ['forum', 'posts', 'user'] as const,
    /** Tủ bài viết của một người (trang cá nhân) — cũng cuộn vô hạn như feed. */
    userPosts: (userId: number) => ['forum', 'posts', 'user', userId] as const,
    /** Danh sách người đã thích một bài — chỉ nạp khi mở hộp thoại. */
    postLikes: (postId: number) => ['forum', 'posts', postId, 'likes'] as const,
    /** Trang bình luận GỐC của một bài (F4) — phản hồi tải riêng khi bung, không có khóa. */
    comments: (postId: number) => ['forum', 'posts', postId, 'comments'] as const,
    /**
     * Cây nhóm → box của tab "Diễn đàn" (F13b). Khóa này đồng thời là GỐC của
     * nhánh boards — invalidate nó là quét luôn mọi trang thread bên dưới.
     */
    boards: () => ['forum', 'boards'] as const,
    /** Sidebar "Đang sôi nổi" + "Mới nhất" (F13c) — nằm dưới gốc `boards` để
     * invalidate sau khi đăng bài quét luôn (thread mới phải vào "Mới nhất"). */
    boardHighlights: () => ['forum', 'boards', 'highlights'] as const,
    /** Một trang thread của box — phân trang SỐ TRANG, khác feed con trỏ. */
    boardThreads: (boardId: number, page: number) =>
      ['forum', 'boards', boardId, 'threads', page] as const,
    /** Một trang kết quả tìm kiếm (CR-263) — key theo NGUYÊN bộ lọc + số trang. */
    search: (params: Record<string, string | number>) =>
      ['forum', 'search', params] as const,
    /** Tiền tố MỌI trang kết quả tìm kiếm — invalidate cả cụm sau kiểm duyệt. */
    searchAll: () => ['forum', 'search'] as const,
    /** Tùy chọn ô lọc màn tìm kiếm: công ty + phòng ban đã xuất hiện trên bài. */
    searchFilters: () => ['forum', 'search-filters'] as const,
    /** Nhật ký kiểm duyệt (CR-263) — chỉ quản trị viên nạp được. */
    moderationLogs: (page: number, action: number, q: string) =>
      ['forum', 'moderation-logs', page, action, q] as const,
    /** Tiền tố mọi trang nhật ký kiểm duyệt — ẩn/khôi phục xong ghi thêm dòng mới. */
    moderationLogsAll: () => ['forum', 'moderation-logs'] as const,
  },
  /** Trợ lý AI — nhà cung cấp, danh sách hội thoại và từng hội thoại kèm tin. */
  assistant: {
    all: ['assistant'] as const,
    /** Nhà cung cấp + model mặc định — gần như bất biến trong phiên. */
    providers: () => ['assistant', 'providers'] as const,
    conversations: () => ['assistant', 'conversations'] as const,
    conversation: (id: number) => ['assistant', 'conversations', id] as const,
    /** Tình trạng một thẻ đề xuất lấy lại sau khi tải trang, theo mã ký. */
    proposalStatus: (token: string) => ['assistant', 'proposal-status', token] as const,
    /** Nhóm chat bot đang ở (ai-CR-123) — danh sách, chi tiết, tin, bản tóm tắt, nhật ký xem. */
    /** Gốc của mọi khóa nhóm chat — sửa / đồng bộ nhóm thì làm tươi cả cây này. */
    chatGroupsAll: () => ['assistant', 'chat-groups'] as const,
    chatGroupMeta: () => ['assistant', 'chat-groups', 'meta'] as const,
    chatGroups: (params?: Record<string, unknown>) => ['assistant', 'chat-groups', 'list', params ?? {}] as const,
    chatGroup: (id: number) => ['assistant', 'chat-groups', 'detail', id] as const,
    chatGroupMessages: (id: number, params?: Record<string, unknown>) =>
      ['assistant', 'chat-groups', 'detail', id, 'messages', params ?? {}] as const,
    chatGroupSummaries: (id: number) => ['assistant', 'chat-groups', 'detail', id, 'summaries'] as const,
    chatGroupViews: (id: number) => ['assistant', 'chat-groups', 'detail', id, 'views'] as const,
    /** Ai đang nối Telegram / Zalo với tài khoản ERP (ai-CR-131). */
    botUsers: () => ['assistant', 'bot-users'] as const,
    /** Tài khoản Zalo công ty (ai-CR-122) — tình trạng + ảnh QR khi đang đăng nhập. */
    zaloStatus: () => ['assistant', 'zalo-status'] as const,
  },
  /**
   * Kho skill AI (bao-CR-623). Cây `sets → skills → skill` để sửa một skill làm tươi được cả bảng skill của bộ và số
   * skill ở danh sách bộ bằng một tiền tố. Khóa phát hộ và nhật ký lượt gọi đi qua cổng dịch vụ AI nên tách nhánh riêng.
   */
  aiSkill: {
    all: ['ai-skill'] as const,
    sets: () => ['ai-skill', 'sets'] as const,
    set: (id: number) => ['ai-skill', 'sets', id] as const,
    skills: (setId: number) => ['ai-skill', 'sets', setId, 'skills'] as const,
    skillsAll: () => ['ai-skill', 'skill'] as const,
    skill: (id: number) => ['ai-skill', 'skill', id] as const,
    versions: (skillId: number) => ['ai-skill', 'skill', skillId, 'versions'] as const,
    version: (versionId: number) => ['ai-skill', 'version', versionId] as const,
    access: (targetKind: number, targetId: number) => ['ai-skill', 'access', targetKind, targetId] as const,
    keyAdminMeta: () => ['ai-skill', 'key-admin', 'meta'] as const,
    keyAdminKeysAll: () => ['ai-skill', 'key-admin', 'keys'] as const,
    keyAdminKeys: (params: Record<string, unknown>) => ['ai-skill', 'key-admin', 'keys', params] as const,
    calls: (params: Record<string, unknown>) => ['ai-skill', 'calls', params] as const,
    mcpSettings: () => ['ai-skill', 'mcp-settings'] as const,
    /** Ứng dụng AI tự đăng ký OAuth (bao-CR-635). */
    oauthClients: () => ['ai-skill', 'oauth-clients'] as const,
    /** "AI của tôi" (K6). Danh sách khóa của chính mình dùng chung `system.mcpKeys()` với tab cũ. */
    setupClients: () => ['ai-skill', 'setup'] as const,
    setup: (client: string) => ['ai-skill', 'setup', client] as const,
    /** Bản công khai (trang /connect-ai) — khóa riêng để không lẫn với bản đã đăng nhập. */
    publicSetupClients: () => ['ai-skill', 'public-setup'] as const,
    publicSetup: (client: string) => ['ai-skill', 'public-setup', client] as const,
    pendingKeys: () => ['ai-skill', 'pending-keys'] as const,
    lastCall: (keyId: number) => ['ai-skill', 'last-call', keyId] as const,
    visibleSkills: () => ['ai-skill', 'me'] as const,
    overview: () => ['ai-skill', 'overview'] as const,
  },
  /**
   * Phân hệ Công việc (CR-216). `board` là khóa nặng nhất — mọi thao tác trên
   * thẻ (kéo cột, tick xong, đổi PIC, gắn nhãn) đều phải làm nó mới lại, nên
   * mutation nào của task cũng invalidate `board(listId)`.
   */
  work: {
    all: ['work'] as const,
    /** Cây nhóm → list bên trái; đổi khi tạo/sửa/lưu trữ nhóm hoặc list. */
    sidebar: (includeArchived: boolean) => ['work', 'sidebar', includeArchived] as const,
    /** Số liệu màn Tổng quan phân hệ Dự án, theo kỳ (số ngày); có `listId` = báo cáo riêng một dự án — duoc-CR-782. */
    overview: (periodDays?: number, listId?: number | null) =>
      ['work', 'overview', periodDays, listId ?? null] as const,
    /** Việc đang mở của một người phụ trách, bấm từ bảng theo người của màn Tổng quan (duoc-CR-782). */
    overviewPersonTasks: (employeeId: number) => ['work', 'overview', 'person', employeeId] as const,
    /** Diễn biến theo ngày / tuần của một dự án hoặc một người trên màn Tổng quan (duoc-CR-782). */
    overviewTrend: (kind: 'project' | 'person', id: number, periodDays: number) =>
      ['work', 'overview', 'trend', kind, id, periodDays] as const,
    lists: (includeArchived: boolean) => ['work', 'lists', includeArchived] as const,
    /**
     * Bảng liệt kê dự án — cùng dữ liệu `lists` nhưng kèm chủ sở hữu + thành
     * viên. Cố ý nằm DƯỚI nhánh `lists` để mọi chỗ đang invalidate
     * `lists(false)` quét trúng luôn, không thì số việc trên bảng đứng im.
     */
    projects: (includeArchived: boolean) =>
      ['work', 'lists', includeArchived, 'people'] as const,
    list: (id: number) => ['work', 'lists', id] as const,
    /**
     * GỐC của mọi biến thể bảng — dùng để invalidate / quét đệm. Từ bao-CR-483
     * bảng có hai biến thể (`boardMode`), nên đọc/ghi lạc quan phải đi qua
     * `getQueriesData` / `setQueriesData` với khóa này, KHÔNG `getQueryData`.
     */
    board: (listId: number) => ['work', 'lists', listId, 'board'] as const,
    /** Một biến thể bảng: `light` (40 việc/cột, không mô tả) hay `full` (trọn bộ). */
    boardMode: (listId: number, mode: 'light' | 'full') =>
      ['work', 'lists', listId, 'board', mode] as const,
    members: (listId: number) => ['work', 'lists', listId, 'members'] as const,
    /** Thành viên của một NHÓM dự án (bao-CR-482) — đổi khi mời / gỡ / đổi vai trò. */
    groupMembers: (groupId: number) => ['work', 'groups', groupId, 'members'] as const,
    sections: (listId: number) => ['work', 'lists', listId, 'sections'] as const,
    labelFields: (listId: number) => ['work', 'lists', listId, 'label-fields'] as const,
    /** Thùng rác của dự án (duoc-CR-667, B-09) — xóa / khôi phục việc thì làm mới. */
    trash: (listId: number) => ['work', 'lists', listId, 'trash'] as const,
    /**
     * Dòng hoạt động của dự án (D-09). Bộ lọc nằm TRONG khóa nên đổi loại sự
     * kiện / đổi người là một truy vấn khác, không phải nạp lại rồi lọc lại ở
     * trình duyệt — dòng hoạt động cuộn vô hạn, lọc tại chỗ là sai số trang.
     */
    activities: (listId: number, params: Record<string, unknown>) =>
      ['work', 'lists', listId, 'activities', params] as const,
    activityActors: (listId: number) =>
      ['work', 'lists', listId, 'activity-actors'] as const,
    task: (id: number) => ['work', 'tasks', id] as const,
    /** Loại việc đang dùng cho ô chọn của panel chi tiết / bộ lọc (duoc-CR-656). */
    taskTypes: () => ['work', 'task-types'] as const,
    /**
     * Đề xuất kế hoạch AI (kh-AI1-3). Danh sách và chi tiết chung gốc `['work', 'ai-plans']`
     * để lưu / duyệt / từ chối làm mới cả hai một lượt.
     */
    aiPlans: (params?: { status?: number; page: number; page_size: number }) =>
      params ? (['work', 'ai-plans', 'list', params] as const) : (['work', 'ai-plans'] as const),
    aiPlan: (id: number) => ['work', 'ai-plans', 'detail', id] as const,
    /**
     * Bình luận (E-01) và đính kèm (E-03) của một việc.
     *
     * Đặt DƯỚI nhánh `['work','tasks',id]` để mọi chỗ đang invalidate theo id
     * việc quét trúng luôn. Gửi bình luận còn phải làm mới `board(listId)` nữa:
     * huy hiệu số bình luận nằm trên thẻ kanban, không nằm trong khối này.
     */
    taskComments: (taskId: number) => ['work', 'tasks', taskId, 'comments'] as const,
    taskAttachments: (taskId: number) => ['work', 'tasks', taskId, 'attachments'] as const,
    taskMentionable: (taskId: number, q: string) =>
      ['work', 'tasks', taskId, 'mentionable', q] as const,
  },
  vehicleBooking: {
    all: ['vehicle-booking'] as const,
    bookings: (params?: Record<string, unknown>) =>
      ['vehicle-booking', 'bookings', params ?? {}] as const,
    booking: (id: number) => ['vehicle-booking', 'bookings', id] as const,
    /** Hai ô "Công ty" + "Người duyệt" của form đặt xe (duoc-CR-681). */
    pickOptions: () => ['vehicle-booking', 'pick-options'] as const,
    /** Số liệu trang Tổng quan Đặt xe (`/api/vehicle-bookings/overview`). */
    overview: (params?: Record<string, unknown>) =>
      ['vehicle-booking', 'overview', params ?? {}] as const,
    /** Chuyến xe theo dòng thời gian cho lịch Timeline (`/timeline`). */
    timeline: (params?: Record<string, unknown>) =>
      ['vehicle-booking', 'timeline', params ?? {}] as const,
  },
  /** Phân hệ Duyệt dấu — phiếu yêu cầu đóng dấu + danh mục Loại con dấu. */
  sealRequest: {
    all: ['seal-request'] as const,
    list: (params?: Record<string, unknown>) =>
      ['seal-request', 'list', params ?? {}] as const,
    detail: (id: number) => ['seal-request', 'list', id] as const,
    /** Số liệu trang Tổng quan Duyệt dấu (`/api/seal-requests/overview`). */
    overview: (params?: Record<string, unknown>) =>
      ['seal-request', 'overview', params ?? {}] as const,
  },
  sealType: {
    all: ['seal-type'] as const,
    list: (params?: Record<string, unknown>) => ['seal-type', 'list', params ?? {}] as const,
    detail: (id: number) => ['seal-type', 'list', id] as const,
  },
  /** Phân công văn thư theo công ty (Duyệt dấu). */
  sealClerk: {
    all: ['seal-clerk'] as const,
    list: (params?: Record<string, unknown>) => ['seal-clerk', 'list', params ?? {}] as const,
  },
  /** Phân hệ Hồ sơ — kho giấy tờ công ty. */
  dossier: {
    all: ['dossier'] as const,
    /**
     * Hồ sơ phải kèm theo MỘT chứng từ (`/api/dossiers/applicable`).
     *
     * Khóa mang cả loại lẫn id chứng từ: cùng một số `id` tồn tại ở cả bốn loại
     * chứng từ, bỏ `docKind` ra khỏi khóa là ĐMH 363 đọc phải kết quả đã nhớ
     * của YCMH 363.
     */
    applicable: (docKind: string, docId: number) =>
      ['dossier', 'applicable', docKind, docId] as const,
    /** MỘT tờ hồ sơ đầy đủ (`/api/dossiers/{id}`) — hộp sửa nhanh cần các ô mà
     *  danh sách `applicable` không trả về (ngày cấp, người phụ trách, nơi lưu). */
    detail: (id: number) => ['dossier', 'detail', id] as const,
    /** Danh sách gọn để chọn HỒ SƠ TIÊN QUYẾT trong biểu mẫu hồ sơ. */
    candidates: () => ['dossier', 'candidates'] as const,
  },
  /** Phân hệ Điểm cà phê × POS365 (doc/erp/diem-ca-phe/). */
  /**
   * Phân hệ Báo cáo — bản TỔNG HỢP cho các màn biểu đồ. Nguồn là API của Thu mua
   * nhưng khóa đứng riêng: bảng phân trang và bản tổng hợp khác hình dữ liệu,
   * chung khóa là ghi đè cache của nhau.
   */
  report: {
    /**
     * Khung báo cáo Haravan chung (`ReportAnalyticsPage`) — MỘT khóa cho MỌI
     * đường `/summary`, tách nhau bằng chính `endpoint` trong khóa: mỗi báo cáo
     * gọi một đường khác nhau nên không cần một hàm khóa riêng cho từng cái.
     */
    analytics: (endpoint: string, params: Record<string, unknown>) =>
      ['report', 'analytics', endpoint, params] as const,
    /** Hồ sơ cách làm việc (duoc-CR-641): danh sách và hồ sơ từng người. */
    usageProfileList: (params: Record<string, unknown>) => ['report', 'usage-profile', 'list', params] as const,
    usageProfile: (userId: number, weeks: number) => ['report', 'usage-profile', 'detail', userId, weeks] as const,
    /** Bộ chỉ số đánh giá (duoc-CR-649). */
    usageMetricCatalog: () => ['report', 'usage-profile', 'metric-catalog'] as const,
    /** Mức dùng chức năng (duoc-CR-655). */
    featureUsage: (params: Record<string, unknown>) => ['report', 'feature-usage', 'summary', params] as const,
    featureUsageBreakdown: (params: Record<string, unknown>) => ['report', 'feature-usage', 'breakdown', params] as const,
    /** Năng lực theo loại việc (duoc-CR-657). */
    workCapability: (params: Record<string, unknown>) => ['report', 'work-capability', 'summary', params] as const,
    workCapabilityLoad: (params: Record<string, unknown>) => ['report', 'work-capability', 'load', params] as const,
  },
  coffee: {
    all: ['coffee'] as const,
    meta: () => ['coffee', 'meta'] as const,
    myWallet: () => ['coffee', 'my-wallet'] as const,
    policies: () => ['coffee', 'policies'] as const,
    members: (params?: Record<string, unknown>) => ['coffee', 'members', params ?? {}] as const,
    ledger: (params?: Record<string, unknown>) => ['coffee', 'ledger', params ?? {}] as const,
    posOrders: (params?: Record<string, unknown>) =>
      ['coffee', 'pos-orders', params ?? {}] as const,
    syncRuns: () => ['coffee', 'sync-runs'] as const,
    posDashboard: () => ['coffee', 'pos-dashboard'] as const,
    menu: () => ['coffee', 'menu'] as const,
    resetPreview: (period?: string) => ['coffee', 'reset-preview', period ?? ''] as const,
  },
} as const
