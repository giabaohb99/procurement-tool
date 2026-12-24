import { describe, expect, it } from 'vitest'

import { sortByNameFit } from './name-fit'

const items = ['Chai HDPE tròn cổ 43 250ml', 'Chai PET tròn cổ 43 500ml', 'Nắp PET cổ 43', 'Thùng 500ml x 40 chai'].map((name) => ({ name }))
const names = (product: string) => sortByNameFit(items, product).map((i) => i.name)

describe('sortByNameFit', () => {
  it('puts the item sharing the most words first and keeps other families behind', () => {
    expect(names('chai pet 500ML màu trắng')).toEqual(['Chai PET tròn cổ 43 500ml', 'Chai HDPE tròn cổ 43 250ml', 'Nắp PET cổ 43', 'Thùng 500ml x 40 chai'])
  })

  it('shows one of each family before repeating when the product has no name yet', () => {
    expect(names('')).toEqual(['Chai HDPE tròn cổ 43 250ml', 'Nắp PET cổ 43', 'Thùng 500ml x 40 chai', 'Chai PET tròn cổ 43 500ml'])
  })

  it('survives names made of symbols only', () => {
    expect(sortByNameFit([{ name: '---' }, { name: 'Nắp' }], '///').map((i) => i.name)).toEqual(['---', 'Nắp'])
  })
})
