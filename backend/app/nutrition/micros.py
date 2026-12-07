"""Vitamins and minerals in what someone ate, against daily targets.

Per-100 g values come from data/micros.json (INDB dishes; a few USDA single
foods, which are the only source of vitamin D and B12). Targets are the
ICMR-NIN 2020 recommended dietary allowances for adults. Foods without data
are counted, so the screen can say how complete the picture is.
"""
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_FILE = Path(__file__).parent / "data" / "micros.json"

# key, unit, daily target for men, daily target for women (ICMR-NIN 2020 RDA).
NUTRIENTS = (
    ("iron_mg", "mg", 19, 29),
    ("calcium_mg", "mg", 1000, 1000),
    ("magnesium_mg", "mg", 440, 370),
    ("zinc_mg", "mg", 17, 13.2),
    ("vit_a_ug", "ug", 1000, 840),
    ("vit_c_mg", "mg", 80, 65),
    ("folate_ug", "ug", 300, 300),
    ("b12_ug", "ug", 2.5, 2.5),
    ("vit_d_ug", "ug", 15, 15),
)


@lru_cache(maxsize=1)
def _data() -> Dict[str, Dict[str, float]]:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def for_food(food_id: Optional[str], grams: float) -> Optional[Dict[str, float]]:
    """A portion's vitamins and minerals, or None when the food has no data."""
    per_100 = _data().get(food_id or "")
    if per_100 is None:
        return None
    return {key: round(value * grams / 100, 2) for key, value in per_100.items()}


def day_summary(meals: List[Dict[str, Any]], gender: Optional[str]) -> Dict[str, Any]:
    """Totals for a day's logged meals, each against its target."""
    totals = {key: 0.0 for key, *_ in NUTRIENTS}
    covered = total = 0
    for meal in meals:
        items = meal.get("items") or []
        if not items:
            total += 1  # an old meal logged without its foods
            continue
        for item in items:
            total += 1
            values = for_food(item.get("food_id"), float(item.get("grams") or 0))
            if values is None:
                continue
            covered += 1
            for key, value in values.items():
                totals[key] = totals.get(key, 0) + value
    female = (gender or "").lower() == "female"
    return {
        "nutrients": [
            {"key": key, "unit": unit, "amount": round(totals[key], 1), "target": women if female else men}
            for key, unit, men, women in NUTRIENTS
        ],
        "covered_items": covered,
        "total_items": total,
    }
