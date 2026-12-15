import { PRINT_TEMPLATES, type CommonPrintTemplateValue } from '@/shared/print/print-modes'

const CHOICE_SEPARATOR = ':'

/** Một lựa chọn của ô *Mẫu in*: (mẫu phiếu, chế độ), chuỗi vì ô chọn chỉ nhận chuỗi (như YCMH `encodePrintChoice`). */
export function encodeStockPrintChoice(template: number, mode: CommonPrintTemplateValue): string {
  return `${template}${CHOICE_SEPARATOR}${mode}`
}

export function decodeStockPrintChoice(value: string): { template: number; mode: CommonPrintTemplateValue } | null {
  const [template, mode, ...rest] = value.split(CHOICE_SEPARATOR)
  const code = Number(template)
  if (rest.length > 0 || !Number.isInteger(code) || code <= 0) return null
  if (!PRINT_TEMPLATES.some((option) => option.value === mode)) return null
  return { template: code, mode: mode as CommonPrintTemplateValue }
}
