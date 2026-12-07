"""Build app/nutrition/data/micros.json: vitamins and minerals per 100 g.

INDB dishes come from the Indian Nutrient Databank (INDB.xlsx, see import_indb.py).
A few everyday single foods from USDA FoodData Central are added by hand below,
including vitamin B12, which INDB doesn't list.

Usage (from backend/):
    python scripts/build_micros.py <folder containing INDB.xlsx>
"""
import json
import sys
from pathlib import Path

import openpyxl

DATA = Path(__file__).resolve().parents[1] / "app" / "nutrition" / "data"
OUTPUT = DATA / "micros.json"

# Our key -> INDB column (per 100 g).
COLUMNS = {
    "iron_mg": "iron_mg", "calcium_mg": "calcium_mg", "magnesium_mg": "magnesium_mg",
    "zinc_mg": "zinc_mg", "vit_a_ug": "vita_ug", "vit_c_mg": "vitc_mg", "folate_ug": "folate_ug",
}

# USDA FoodData Central (SR Legacy) values per 100 g for everyday single foods.
USDA = {
    "usda:171265": {"iron_mg": 0.03, "calcium_mg": 113, "magnesium_mg": 10, "zinc_mg": 0.37, "vit_a_ug": 46, "vit_c_mg": 0, "folate_ug": 5, "b12_ug": 0.45, "vit_d_ug": 1.3},
    "usda:171267": {"iron_mg": 0.03, "calcium_mg": 120, "magnesium_mg": 11, "zinc_mg": 0.48, "vit_a_ug": 55, "vit_c_mg": 0, "folate_ug": 5, "b12_ug": 0.53, "vit_d_ug": 1.2},
    "usda:171284": {"iron_mg": 0.05, "calcium_mg": 121, "magnesium_mg": 12, "zinc_mg": 0.59, "vit_a_ug": 27, "vit_c_mg": 0.5, "folate_ug": 7, "b12_ug": 0.37, "vit_d_ug": 0.1},
    "usda:173424": {"iron_mg": 1.19, "calcium_mg": 50, "magnesium_mg": 10, "zinc_mg": 1.05, "vit_a_ug": 149, "vit_c_mg": 0, "folate_ug": 44, "b12_ug": 1.11, "vit_d_ug": 2.2},
    "usda:172183": {"iron_mg": 0.08, "calcium_mg": 7, "magnesium_mg": 11, "zinc_mg": 0.03, "vit_a_ug": 0, "vit_c_mg": 0, "folate_ug": 4, "b12_ug": 0.09, "vit_d_ug": 0},
    "usda:171477": {"iron_mg": 1.04, "calcium_mg": 15, "magnesium_mg": 29, "zinc_mg": 1.0, "vit_a_ug": 6, "vit_c_mg": 0, "folate_ug": 4, "b12_ug": 0.34, "vit_d_ug": 0.1},
    "usda:173944": {"iron_mg": 0.26, "calcium_mg": 5, "magnesium_mg": 27, "zinc_mg": 0.15, "vit_a_ug": 3, "vit_c_mg": 8.7, "folate_ug": 20, "b12_ug": 0, "vit_d_ug": 0},
    "usda:171688": {"iron_mg": 0.12, "calcium_mg": 6, "magnesium_mg": 5, "zinc_mg": 0.04, "vit_a_ug": 3, "vit_c_mg": 4.6, "folate_ug": 3, "b12_ug": 0, "vit_d_ug": 0},
    "usda:169097": {"iron_mg": 0.1, "calcium_mg": 40, "magnesium_mg": 10, "zinc_mg": 0.07, "vit_a_ug": 11, "vit_c_mg": 53.2, "folate_ug": 30, "b12_ug": 0, "vit_d_ug": 0},
    "usda:169910": {"iron_mg": 0.16, "calcium_mg": 11, "magnesium_mg": 10, "zinc_mg": 0.09, "vit_a_ug": 54, "vit_c_mg": 36.4, "folate_ug": 43, "b12_ug": 0, "vit_d_ug": 0},
    "usda:173806": {"iron_mg": 1.52, "calcium_mg": 54, "magnesium_mg": 176, "zinc_mg": 3.31, "vit_a_ug": 0, "vit_c_mg": 0, "folate_ug": 97, "b12_ug": 0, "vit_d_ug": 0},
    "usda:170567": {"iron_mg": 3.71, "calcium_mg": 269, "magnesium_mg": 270, "zinc_mg": 3.12, "vit_a_ug": 0, "vit_c_mg": 0, "folate_ug": 44, "b12_ug": 0, "vit_d_ug": 0},
    "usda:173904": {"iron_mg": 4.25, "calcium_mg": 52, "magnesium_mg": 138, "zinc_mg": 3.64, "vit_a_ug": 0, "vit_c_mg": 0, "folate_ug": 32, "b12_ug": 0, "vit_d_ug": 0},
    "usda:172688": {"iron_mg": 2.47, "calcium_mg": 163, "magnesium_mg": 76, "zinc_mg": 1.8, "vit_a_ug": 0, "vit_c_mg": 0, "folate_ug": 42, "b12_ug": 0, "vit_d_ug": 0},
    "usda:173757": {"iron_mg": 2.89, "calcium_mg": 49, "magnesium_mg": 48, "zinc_mg": 1.53, "vit_a_ug": 1, "vit_c_mg": 1.3, "folate_ug": 172, "b12_ug": 0, "vit_d_ug": 0},
    "usda:172475": {"iron_mg": 2.66, "calcium_mg": 683, "magnesium_mg": 58, "zinc_mg": 1.57, "vit_a_ug": 0, "vit_c_mg": 0.2, "folate_ug": 27, "b12_ug": 0, "vit_d_ug": 0},
}


def build(folder: Path) -> dict:
    known = {f["id"] for f in json.loads((DATA / "indb_foods.json").read_text(encoding="utf-8"))}
    ws = openpyxl.load_workbook(folder / "INDB.xlsx", read_only=True).active
    rows = ws.iter_rows(values_only=True)
    header = list(next(rows))
    index = {name: header.index(name) for name in ["food_code", *COLUMNS.values()]}
    out = {}
    for row in rows:
        food_id = f"indb:{row[index['food_code']]}"
        if food_id not in known:
            continue
        values = {}
        for key, column in COLUMNS.items():
            value = row[index[column]]
            values[key] = round(float(value), 2) if isinstance(value, (int, float)) else 0.0
        # INDB's vitamin D figures are implausible for plant dishes (7 ug in a chapati),
        # so vitamin D and B12 come only from the USDA foods below.
        out[food_id] = values
    out.update(USDA)
    return out


if __name__ == "__main__":
    data = build(Path(sys.argv[1]))
    OUTPUT.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {len(data)} foods to {OUTPUT}")
