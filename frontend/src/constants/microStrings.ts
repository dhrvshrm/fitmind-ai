/** Copy for vitamins and minerals. */
import type { MicroKey } from '../types/micros';

export const MICRO_STRINGS = {
  title: 'Vitamins and minerals',
  subtitle: 'From what you logged today, against the daily needs for adults (ICMR-NIN 2020).',
  names: {
    iron_mg: 'Iron',
    calcium_mg: 'Calcium',
    magnesium_mg: 'Magnesium',
    zinc_mg: 'Zinc',
    vit_a_ug: 'Vitamin A',
    vit_c_mg: 'Vitamin C',
    folate_ug: 'Folate',
    b12_ug: 'Vitamin B12',
    vit_d_ug: 'Vitamin D',
  } satisfies Record<MicroKey, string>,
  units: { mg: 'mg', ug: 'mcg' },
  amount: (amount: number, target: number, unit: string) => `${amount} of ${target} ${unit}`,
  coverage: (covered: number, total: number) =>
    `Based on ${covered} of ${total} foods logged today; some foods have no vitamin and mineral data yet. Vitamin D and B12 are only counted for milk, curd, eggs and chicken.`,
  empty: 'Log a meal to see your vitamins and minerals for today.',
  loadError: 'Could not load vitamins and minerals.',
};
