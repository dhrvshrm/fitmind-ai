/** Vitamins and minerals; mirrors backend app/nutrition/micros.py. */
export type MicroKey =
  | 'iron_mg'
  | 'calcium_mg'
  | 'magnesium_mg'
  | 'zinc_mg'
  | 'vit_a_ug'
  | 'vit_c_mg'
  | 'folate_ug'
  | 'b12_ug'
  | 'vit_d_ug';

export type MicroNutrient = { key: MicroKey; unit: 'mg' | 'ug'; amount: number; target: number };

/** `GET /nutrition/micros` -> data. */
export type MicrosSummary = {
  date: string;
  nutrients: MicroNutrient[];
  /** Logged foods with vitamin and mineral data, out of all logged foods. */
  covered_items: number;
  total_items: number;
};
