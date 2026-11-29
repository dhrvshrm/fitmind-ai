/** How to cook a dish; mirrors backend app/nutrition/recipes.py. */
export type RecipeRequest = {
  dish: string;
  /** The portion as eaten, in grams, when known. */
  grams?: number;
  food_id?: string | null;
  /** The oil or ghee the plan counts for the dish, so the recipe matches. */
  oil_tsp?: number;
};

export type RecipeIngredient = { item: string; amount: string };

/** `POST /nutrition/recipe` -> data. */
export type Recipe = {
  title: string;
  serves: string;
  /** Null when only the ingredient list could be given (AI unavailable). */
  time_minutes: number | null;
  ingredients: RecipeIngredient[];
  steps: string[];
  tips: string[];
  oil_tsp: number | null;
  /** Built from the dish's known ingredients, so it matches the plan's numbers. */
  grounded: boolean;
  steps_available: boolean;
};
