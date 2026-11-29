"""The simplest way to cook a dish, for the portion someone is eating, on request.

The AI writes the recipe, grounded where we can: for a dish the food database
knows, its ingredients per 100 g (dish_ingredients.json) are scaled to the
portion and handed to the model, so amounts match what the plan counted. The
person's diet and allergies are always in the prompt. Recipes are information
only: they never change logged or planned numbers.

Without AI, a known dish still gets its ingredient list (no steps), and an
unknown one gets an honest "try again later".
"""
import json
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from app.ai import cache
from app.ai import client as ai_client
from app.ai.client import AIError
from app.nutrition import food_db

DATA_FILE = Path(__file__).parent / "data" / "dish_ingredients.json"
# Bump when the prompt or schema changes so old cached recipes are ignored.
RECIPE_PROMPT_VERSION = 2
DEFAULT_PORTION_GRAMS = 250
# Spoon and katori sizes the recipe can be written in.
KATORI_GRAMS = 150


class RecipeIngredient(BaseModel):
    item: str = Field(..., min_length=1, max_length=80)
    amount: str = Field(..., min_length=1, max_length=60)


class Recipe(BaseModel):
    """A recipe as the AI must return it."""

    title: str = Field(..., min_length=2, max_length=80)
    serves: str = Field(..., min_length=2, max_length=80)
    time_minutes: int = Field(..., ge=1, le=240)
    ingredients: List[RecipeIngredient] = Field(..., min_length=1, max_length=20)
    steps: List[str] = Field(..., min_length=1, max_length=12)
    tips: List[str] = Field(default_factory=list, max_length=4)
    oil_tsp: float = Field(0, ge=0, le=8)


class RecipeError(Exception):
    """No recipe could be produced (AI unavailable and the dish isn't known)."""


_SYSTEM = (
    "You write the simplest possible home recipes for Indian kitchens: the fewest steps, "
    "the fewest utensils, common ingredients, and little oil. You never add ingredients "
    "the person can't eat."
)


@lru_cache(maxsize=1)
def _ingredient_data() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def known_ingredients(food_id: Optional[str], grams: float) -> List[Dict[str, str]]:
    """A known dish's main ingredients scaled to the portion, or [] when it isn't mapped."""
    data = _ingredient_data()
    rows = data["dishes"].get(food_id or "")
    if not rows:
        return []
    names = data["ingredients"]
    scale = grams / 100
    out = []
    for key, per_100 in rows:
        info = names.get(key, {"name": key, "unit": None})
        unit = info.get("unit")
        if not unit or not per_100:
            out.append({"item": info["name"], "amount": "to taste"})
            continue
        amount = per_100 * scale
        text = f"{amount:.0f} {unit}" if unit != "piece" else f"{max(amount, 1):.0f}"
        out.append({"item": info["name"], "amount": text})
    return out


def _prompt(dish: str, grams: float, diet: str, grounding: List[Dict[str, str]], oil_tsp: Optional[float] = None) -> str:
    lines = [
        f"Dish: {dish}",
        f"Portion: one serving of about {grams:.0f} g as eaten.",
        f"Diet and allergies: {diet or 'no restrictions given'}.",
    ]
    if grounding:
        lines.append(
            "Main ingredients for this portion (raw amounts, keep close to these so the "
            "calories match the plan): " + "; ".join(f"{g['item']} {g['amount']}" for g in grounding) + "."
        )
    if oil_tsp is not None:
        lines.append(f"Use about {oil_tsp:g} tsp of oil or ghee in total: that is what the plan counts for this dish.")
    lines.append(
        "Write the simplest way to cook exactly this portion. Give every amount in grams or ml "
        f"and also in katori (about {KATORI_GRAMS} g), teaspoons or tablespoons where that is easier. "
        "Keep oil low and give it in teaspoons as oil_tsp. Steps are short and in order, at most 8. "
        "tips are optional: a shortcut, a protein boost or how to store it. serves says the portion "
        "in plain words. If the food is eaten as it is (fruit, milk, curd, nuts), say so in one step, "
        "set oil_tsp to 0 and add nothing to it."
    )
    return "\n".join(lines)


async def recipe_for(user_id: Optional[str], dish: str, grams: Optional[float] = None,
                     food_id: Optional[str] = None, diet: str = "", oil_tsp: Optional[float] = None) -> dict:
    """The simplest recipe for a portion of ``dish``.

    Returns the recipe plus ``grounded`` (built from the dish's known ingredients) and
    ``steps_available`` (False when only the ingredient list could be given).

    Raises:
        RecipeError: when AI is unavailable and the dish isn't one we know.
    """
    grams = grams or DEFAULT_PORTION_GRAMS
    if food_id is None:
        match = food_db.search(dish, 1)
        if match and match[0].score >= food_db.MATCH_THRESHOLD:
            food_id = match[0].food.id
    grounding = known_ingredients(food_id, grams)
    try:
        recipe = await ai_client.generate_json(
            _prompt(dish, grams, diet, grounding, oil_tsp),
            Recipe,
            system=_SYSTEM,
            temperature=0.3,
            user_id=user_id,
            # Dish, portion and diet only: nothing personal goes into the cache.
            cache_key=cache.make_key(f"recipe-v{RECIPE_PROMPT_VERSION}", dish, f"{round(grams, -1):.0f}", diet,
                                     f"{oil_tsp:g}" if oil_tsp is not None else ""),
        )
    except AIError as exc:
        if not grounding:
            raise RecipeError("Couldn't get a recipe right now. Please try again in a little while.") from exc
        return {
            "title": dish, "serves": f"1 portion, about {grams:.0f} g", "time_minutes": None,
            "ingredients": grounding, "steps": [], "tips": [], "oil_tsp": None,
            "grounded": True, "steps_available": False,
        }
    return {**recipe.model_dump(), "grounded": bool(grounding), "steps_available": True}
