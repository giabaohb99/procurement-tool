export const MAX_CALC_QTY = 1_000_000_000

export const isValidCalcQty = (qty: number) => qty > 0 && qty <= MAX_CALC_QTY
