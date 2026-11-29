"""Simplest recipes on request: grounded in the dish's ingredients, within diet and allergies."""
import json

from app.nutrition import recipes
from tests.conftest import register_and_login

API = "/api/v1"
RECIPE = json.dumps({
    "title": "Simple dal tadka",
    "serves": "1 portion, about 250 g",
    "time_minutes": 25,
    "ingredients": [{"item": "Toor dal", "amount": "45 g (a third of a katori)"},
                    {"item": "Oil", "amount": "1 tsp"}],
    "steps": ["Wash and pressure-cook the dal with turmeric for 3 whistles.",
              "Heat the oil, add cumin and garlic, pour over the dal."],
    "tips": ["Add a handful of spinach for more fibre."],
    "oil_tsp": 1,
})


def _user(client, prefs=None):
    headers, _ = register_and_login(client)
    if prefs:
        client.put(f"{API}/users/personalisation", headers=headers, json={"food_preferences": prefs})
    return headers


def test_known_dishes_are_grounded_in_their_ingredients_scaled_to_the_portion():
    rows = recipes.known_ingredients("indb:ASC113", 200)  # boiled rice, 200 g cooked
    assert rows == [{"item": "Rice", "amount": "70 g"}]
    assert recipes.known_ingredients("not:a:dish", 200) == []


def test_a_recipe_comes_back_for_the_portion_and_the_diet(client, ai_providers):
    headers = _user(client, {"diet_type": "jain", "allergies": ["Peanuts"]})
    ai_providers.gemini.append(RECIPE)
    res = client.post(f"{API}/nutrition/recipe", headers=headers, json={"dish": "dal", "grams": 250})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["title"] == "Simple dal tadka" and data["steps_available"] is True
    assert data["grounded"] is True  # "dal" is a dish the database knows
    prompt = ai_providers.calls[-1]["prompt"]
    assert "about 250 g" in prompt and "Jain" in prompt and "allergic to Peanuts" in prompt
    assert "Main ingredients for this portion" in prompt


def test_without_ai_a_known_dish_still_lists_its_ingredients(client, ai_providers):
    headers = _user(client)
    res = client.post(f"{API}/nutrition/recipe", headers=headers, json={"dish": "boiled rice", "grams": 200})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["steps_available"] is False and data["steps"] == []
    assert data["ingredients"] == [{"item": "Rice", "amount": "70 g"}]


def test_without_ai_an_unknown_dish_says_try_again(client, ai_providers):
    headers = _user(client)
    res = client.post(f"{API}/nutrition/recipe", headers=headers, json={"dish": "zorblax casserole"})
    assert res.status_code == 503
    assert "try again" in res.json()["message"]


def test_a_recipe_never_changes_what_is_logged(client, ai_providers):
    headers = _user(client)
    ai_providers.gemini.append(RECIPE)
    client.post(f"{API}/nutrition/recipe", headers=headers, json={"dish": "dal"})
    today = client.get(f"{API}/nutrition/today", headers=headers).json()["data"]
    assert today["meals_logged"] == 0


def test_invalid_requests_are_rejected(client):
    headers = _user(client)
    assert client.post(f"{API}/nutrition/recipe", headers=headers, json={"dish": "a"}).status_code == 422
    assert client.post(f"{API}/nutrition/recipe", headers=headers, json={"dish": "dal", "grams": 0}).status_code == 422


def test_the_recipe_uses_the_oil_the_plan_counts(client, ai_providers):
    headers = _user(client)
    ai_providers.gemini.append(RECIPE)
    client.post(f"{API}/nutrition/recipe", headers=headers, json={"dish": "lobia curry", "grams": 150, "oil_tsp": 0.5})
    assert "about 0.5 tsp of oil or ghee" in ai_providers.calls[-1]["prompt"]
