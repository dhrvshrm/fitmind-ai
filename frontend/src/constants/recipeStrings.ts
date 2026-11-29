/** Copy for recipes on request. */
export const RECIPE_STRINGS = {
  howToCook: (dish: string) => `How to cook ${dish}`,
  howToMake: 'How to make it',
  dialog: {
    loading: 'Writing the simplest way to cook it...',
    time: (minutes: number) => `About ${minutes} min`,
    oil: (tsp: number) => (tsp === 0 ? 'No oil' : `${tsp} tsp oil`),
    ingredients: 'You need',
    steps: 'Steps',
    tips: 'Tips',
    grounded: 'Amounts match what your plan counts for this portion.',
    noSteps: 'Steps are not available right now, but here is what goes into it. Try again in a little while for the full method.',
    note: 'A recipe never changes what is logged or planned.',
    error: 'Could not get a recipe right now. Please try again.',
    close: 'Close',
  },
  ask: {
    title: 'How do I cook...?',
    subtitle: 'Any dish, the simplest way, for one portion, within your diet and allergies.',
    label: 'Dish',
    placeholder: 'e.g. moong dal, paneer bhurji, protein mug cake',
    show: 'Show recipe',
  },
};
