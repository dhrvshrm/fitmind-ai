"""Vitamins and minerals from logged food, against daily targets."""
from app.nutrition import micros
from tests.conftest import ONBOARDING, register_and_login

API = "/api/v1"


def test_portions_scale_and_unknown_foods_have_no_data():
    milk = micros.for_food("usda:171267", 250)
    assert milk["calcium_mg"] == 300 and milk["b12_ug"] > 1
    assert micros.for_food("indb:ASC155", 150)["iron_mg"] > 0  # mixed dal, from INDB
    assert micros.for_food("est:samosa", 80) is None


def test_targets_differ_for_women():
    men = {n["key"]: n["target"] for n in micros.day_summary([], "male")["nutrients"]}
    women = {n["key"]: n["target"] for n in micros.day_summary([], "female")["nutrients"]}
    assert men["iron_mg"] == 19 and women["iron_mg"] == 29


def test_todays_micros_come_from_logged_meals(client):
    headers, _ = register_and_login(client)
    client.post(f"{API}/users/onboarding", headers=headers, json=ONBOARDING)
    item = {"name": "Milk", "food_id": "usda:171267", "source": "USDA", "verified": True, "quantity": 1,
            "unit": "glass", "grams": 250, "nutrients": {"kcal": 125, "protein": 8, "carbs": 12, "fat": 5, "fiber": 0}}
    other = {**item, "name": "Samosa", "food_id": "est:samosa", "grams": 80}
    client.post(f"{API}/nutrition/meal", headers=headers,
                json={"name": "Milk and samosa", "calories": 365, "items": [item, other]})
    data = client.get(f"{API}/nutrition/micros", headers=headers).json()["data"]
    calcium = next(n for n in data["nutrients"] if n["key"] == "calcium_mg")
    assert calcium["amount"] == 300 and calcium["target"] == 1000
    assert data["covered_items"] == 1 and data["total_items"] == 2
