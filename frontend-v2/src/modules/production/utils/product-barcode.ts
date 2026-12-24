/** Khớp cột `barcode` ở máy chủ. */
export const PRODUCT_BARCODE_MAX_LENGTH = 50

/** Mã EAN hay được chép kèm dấu cách; máy chủ cũng bỏ y như vậy. */
export const normalizeBarcode = (text: string) => text.replace(/\s+/g, '')
