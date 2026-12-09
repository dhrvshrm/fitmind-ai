"""Meal plans: create, adjust and log from them (see app/nutrition/meal_planner.py).

Edits always re-apply the person's current diet rules, so a plan can never
offer a food they've since said they're allergic to. Each change is saved
as a new version of the plan.
"""
import logging
from datetime import date, timedelta, timezone
from zoneinfo import ZoneInfo
from typing import Any, Dict, List, Optional

from app.ai.client import AIError, AIQuotaError
from app.config.settings import get_settings
from app.models import audit, diet_plan
from app.models.user import User
from app.nutrition import cooking_fat, day_sync, food_db, meal_planner, mess, plan_supplements, routine
from app.nutrition.diet_rules import DietRules
from app.nutrition.food_db import Food
from app.services import nutrition_service, user_service
from app.nutrition import fasting, grocery  # Phase 8: fasting modes and grocery list
from app.nutrition import seasons
from app.workouts import running, sports
from app.services import fasting_service
from app.services import workout_service
from app.services import analytics_service
from app.health import plan_rules  # Phase 12 health rules
from app.utils.time import get_current_timezone, local_today, local_today_iso

logger = logging.getLogger(__name__)

TARGET_KEYS = ("calories", "protein", "carbs", "fats", "fiber")
# Answers that change which foods are allowed; a plan made before they changed is out of date.
PREFERENCE_KEYS = (
    "diet_type", "eats_eggs", "eats_dairy", "allergies", "intolerances", "excluded", "dislikes",
    "follow_season", "follow_taseer",
)
# A plan is out of date when today's targets differ from the plan's by more than this.
STALE_CALORIE_FRACTION = 0.03
STALE_PROTEIN_FRACTION = 0.05
# Days of "logged from plan" history kept on the plan.
LOGGED_DAYS_KEPT = 7
# Target flags that call for a professional's advice alongside any plan.
MEDICAL_FLAGS = {"minor", "pregnancy_or_breastfeeding"}


class DietPlanError(Exception):
    """A plan request that can't be completed; ``kind`` maps to the HTTP status."""

    def __init__(self, message: str, kind: str = "invalid"):
        super().__init__(message)
        self.kind = kind


class _Context:
    """Everything a plan change needs about the person, loaded once."""

    def __init__(self, user: User, targets: Dict[str, Any], pool: List[Food], rules: DietRules):
        self.user = user
        self.targets = targets
        self.pool = pool
        self.rules = rules
        self.foods = {f.id: f for f in pool}
        self.prefs = user.food_preferences or {}
        self.access = user.food_access or {}


async def _context(user_id: str) -> _Context:
    user = await User.get_by_id(user_id)
    if user is None:
        raise DietPlanError("User not found", "not_found")
    targets = await user_service.get_targets(user)
    if not targets:
        raise DietPlanError("Add your age, sex, height and weight in your profile to get a meal plan")
    # A long or hard run today: part of its energy is added, all of it as carbs.
    run_goal = (sports.setup_of(getattr(user, "sport", None)) or {}).get("run_goal")
    run_day = running.day_kind(run_goal, local_today())
    run_kcal = running.extra_kcal(run_goal, local_today(), user.weight_kg)
    if run_kcal:
        targets = {**targets, "calories": targets["calories"] + run_kcal,
                   "carbs": targets.get("carbs", 0) + round(run_kcal / 4)}
    rules = DietRules.from_preferences(user.food_preferences)
    # An active fasting or festival mode adds its food rules, like an allergy would.
    fasting_mode = await fasting_service.active_mode(user_id)
    rules = rules.with_fasting_mode((fasting_mode or {}).get("mode"))
    own = await nutrition_service.user_foods_as_foods(user_id)
    # What's in season where they live (none when the region isn't a known place).
    season = season_of(user)
    # Beginners start on simple, familiar home food (the targets don't change).
    simple = is_beginner(user)
    pool = meal_planner.food_pool(rules, user.food_preferences, own, season, simple)
    # Health profile rules (app/health/plan_rules.py), from consented data only.
    targets, pool, health_notes = await plan_rules.apply_to_plan(user_id, targets, pool, user.weight_kg)
    ctx = _Context(user, targets, pool, rules)
    ctx.health_notes = health_notes
    ctx.health_flags = await _health_flags(user_id)
    ctx.fasting_mode = fasting_mode
    ctx.season = season
    ctx.simple = simple
    ctx.ramp = protein_ramp(user)
    # A match today or tomorrow shapes where the carbs go.
    ctx.run_day = run_day
    ctx.run_kcal = run_kcal
    ctx.match = sports.match_status(sports.setup_of(getattr(user, "sport", None)), local_today().weekday())
    # Mess mode: shelf foods can be planned and swapped in even when they aren't
    # everyday plan foods (a whey shake).
    ctx.shelf = mess.shelf_foods(ctx.access, rules) if mess.is_on(ctx.access) else []
    # Supplements they take go into the plan (whey as food, creatine listed).
    from app.services import supplement_service

    ctx.supplements = await supplement_service.list_user_supplements(user_id)
    for food in ctx.shelf:
        ctx.foods.setdefault(food.id, food)
    return ctx


def _target_subset(targets: Dict[str, Any]) -> Dict[str, int]:
    return {key: targets[key] for key in TARGET_KEYS}


# A beginner's protein builds up over the first month, so the first plans feel like
# normal home food: (days since joining, share of the protein target). Calories stay
# the same; the protein not eaten yet is made up with carbs.
PROTEIN_RAMP = ((14, 0.8), (28, 0.9))


def protein_ramp(user: Optional[User], today: Optional[date] = None) -> Optional[Dict[str, Any]]:
    """Where a beginner is on the protein ramp, or None once they're past it (or not a beginner)."""
    if not is_beginner(user) or user.created_at is None:
        return None
    joined = user.created_at.date() if hasattr(user.created_at, "date") else user.created_at
    days = ((today or local_today()) - joined).days
    for until, share in PROTEIN_RAMP:
        if days < until:
            return {"share": share, "full_on": (joined + timedelta(days=PROTEIN_RAMP[-1][0])).isoformat()}
    return None


def ramped_targets(targets: Dict[str, int], ramp: Optional[Dict[str, Any]]) -> Dict[str, int]:
    """The day's targets on the protein ramp: less protein, the same calories (more carbs)."""
    if not ramp:
        return targets
    protein = round(targets["protein"] * ramp["share"])
    carbs = targets["carbs"] + round((targets["protein"] - protein) * 4 / 4)
    return {**targets, "protein": protein, "carbs": carbs}


def _preferences(prefs: Dict[str, Any]) -> Dict[str, Any]:
    return {key: prefs.get(key) for key in PREFERENCE_KEYS}


def _notes(meals: List[dict], plan_targets: Dict[str, int], ctx: _Context,
           rule_based: bool = False) -> List[dict]:
    notes = []
    if rule_based:
        notes.append({"code": "rule_based", "values": {}})
    short = meal_planner.protein_note(meals, plan_targets)
    mess_plan = any(m.get("source") in ("mess", "shelf") for m in meals)
    # In mess mode the mess plate can't be swapped: the shelf suggestion replaces this note.
    if short and not mess_plan:
        notes.append(short)
    if ctx.prefs.get("allergies") or ctx.prefs.get("intolerances") or ctx.prefs.get("diet_type") in ("jain", "vegan"):
        notes.append({"code": "check_ingredients", "values": {}})
    if set(ctx.targets.get("flags") or []) & MEDICAL_FLAGS:
        notes.append({"code": "medical_advice", "values": {}})
    notes += [n for n in getattr(ctx, "health_notes", []) if n["code"] not in {x["code"] for x in notes}]
    notes += [n for n in _mode_notes(getattr(ctx, "fasting_mode", None)) if n["code"] not in {x["code"] for x in notes}]
    run_day = getattr(ctx, "run_day", None)
    if run_day in running.RUN_DAY_PROMPTS:
        notes.append({"code": f"run_{run_day}", "values": {"kcal": getattr(ctx, "run_kcal", 0)}})
    match = getattr(ctx, "match", None)
    if match:
        notes.append({"code": "match_day" if match == "match" else "pre_match", "values": {}})
    ramp = getattr(ctx, "ramp", None)
    if ramp:
        # Protein builds up over the first month; the note says how far along they are.
        notes.append({"code": "protein_ramp", "values": {"percent": round(ramp["share"] * 100), "full_on": ramp["full_on"]}})
    season = getattr(ctx, "season", None)
    if season and season.season != seasons.SEASON_MILD:
        # Plain, evidence-based habits for the weather (water in summer, warm food in winter).
        notes.append({"code": "season_tip", "values": {"season": season.season}})
    if mess_plan:
        notes += _mess_notes(meals, plan_targets, ctx, short)
    return notes


# --- PG and hostel mess mode ---------------------------------------------------------
# Below this share of the calorie target, a mess day gets a note (more roti, a banana).
MESS_CALORIES_OK_SHARE = 0.92


def _mess_notes(meals: List[dict], targets: Dict[str, int], ctx: _Context,
                protein_short: Optional[dict]) -> List[dict]:
    """What the shelf extras cost a day, the cheapest protein to add if short,
    and how far the day is under its calories (someone trying not to lose weight)."""
    # Every shelf food counts, including one added to a mess meal (milk with breakfast).
    cost = sum(mess.item_cost(i) or 0 for m in meals for i in m["items"])
    notes = [{"code": "mess_mode", "values": {"extras_inr": round(cost)}}]
    if protein_short:
        suggestion = mess.shelf_suggestion(ctx.access, ctx.rules)
        if suggestion:
            notes.append({"code": "shelf_suggestion", "values": {**suggestion, "grams": protein_short["values"]["grams"]}})
    kcal = sum(m["totals"]["kcal"] for m in meals)
    if kcal < targets["calories"] * MESS_CALORIES_OK_SHARE:
        notes.append({"code": "mess_calories_short", "values": {"kcal": round(targets["calories"] - kcal)}})
    return notes


def _mess_day(ctx: _Context, slots: List[dict], targets: Dict[str, int], variant: int) -> tuple:
    """A day where the mess serves the main meals and the shelf covers the rest.

    Returns (meals, skipped slot ids): a shelf meal with nothing suitable on
    the shelf is left out rather than filled with something to buy.
    """
    served = set(mess.mess_meals(ctx.access))
    meals = []
    for slot in slots:
        items = []
        if slot["id"] in served:
            for food, servings in mess.mess_plate(slot["id"], variant, ctx.rules):
                ctx.foods[food.id] = food
                item = meal_planner.build_item(food, meal_planner.snap(food, servings))
                if not mess.refillable(food):
                    # One katori of the side dish, eaten whole; only chapati and rice grow.
                    item["max_quantity"] = item["min_quantity"] = item["quantity"]
                items.append(item)
            meals.append({**slot, "source": "mess", "items": items})
            continue
        for food, servings in mess.shelf_combo(slot["id"], ctx.shelf):
            if meal_planner.suits_meal(food, slot):
                items.append(meal_planner.build_item(food, meal_planner.snap(food, servings)))
        meals.append({**slot, "source": "shelf", "items": items})
    for meal in meals:
        meal["totals"] = meal_planner.totals_of(meal["items"])
    plan_supplements.add_to_meals(meals, ctx.supplements)
    # Everything on the shelf gets used somewhere (chana with lunch, coffee at breakfast).
    mess.use_whole_shelf(meals, ctx.shelf, ctx.foods, targets)
    meal_planner.fit_portions(meals, targets, ctx.foods)
    extra = {**meal_planner.bedtime_slot(ctx.user.lifestyle), "source": "shelf"}
    # A small shelf has few protein foods, so one may come twice (chana at two snacks).
    meal_planner.boost_protein(meals, targets, ctx.shelf, ctx.foods, extra_slot=extra, same_food_per_day=2)
    meal_planner.trim_fat(meals, targets, ctx.shelf, ctx.foods)
    # A fat swap can take a shelf food out of the day: put any back.
    mess.use_whole_shelf(meals, ctx.shelf, ctx.foods, targets)
    for meal in meals:
        meal["totals"] = meal_planner.totals_of(meal["items"])
    skipped = [m["id"] for m in meals if not m["items"]]
    return [m for m in meals if m["items"]], skipped


# --- Fasting modes and shift times (Phase 8) ----------------------------------
def _mode_summary(mode: Optional[dict]) -> Optional[dict]:
    """What a plan stores about the fasting mode it was made for."""
    if not mode:
        return None
    keys = ("id", "mode", "start_date", "end_date", "dawn_time", "sunset_time", "times_given")
    return {k: mode[k] for k in keys if k in mode}


def _mode_notes(mode: Optional[dict]) -> List[dict]:
    """Plan notes saying a mode is on, and what it means for the day."""
    spec = fasting.get_mode((mode or {}).get("mode"))
    if spec is None:
        return []
    notes = [{"code": "fasting_mode", "values": {"mode": spec.key, "end_date": mode["end_date"]}}]
    for code in spec.note_codes:
        if code == "ramadan_timings":
            notes.append({"code": code, "values": {
                "dawn": mode.get("dawn_time"), "sunset": mode.get("sunset_time"),
                "given": bool(mode.get("times_given")),
            }})
        else:
            notes.append({"code": code, "values": {}})
    if spec.restricts_food:
        notes.append({"code": "check_ingredients", "values": {}})
    return notes


def _mode_lines(mode: Optional[dict]) -> List[str]:
    """Extra planner instructions for an active mode."""
    spec = fasting.get_mode((mode or {}).get("mode"))
    return [spec.prompt] if spec and spec.prompt else []


def _local_season(user: User) -> Optional[seasons.SeasonContext]:
    """The season where the user lives today, from the city or state they gave."""
    region = (user.food_access or {}).get("region")
    taseer = bool((user.food_preferences or {}).get("follow_taseer"))
    return seasons.context_for(region, local_today(), taseer)


def season_of(user: Optional[User]) -> Optional[seasons.SeasonContext]:
    """The season a plan follows: only when the user switched seasonal eating on.
    Off, plans use everyday foods found almost everywhere."""
    if user is None or not (user.food_preferences or {}).get("follow_season"):
        return None
    return _local_season(user)


def _season_lines(ctx: "_Context") -> List[str]:
    """Extra planner lines: the season (when followed) and simple food for beginners."""
    season = getattr(ctx, "season", None)
    lines = season.prompt_lines() if season else []
    if getattr(ctx, "simple", False):
        lines.append(meal_planner.BEGINNER_PROMPT)
    run_day = getattr(ctx, "run_day", None)
    if run_day in running.RUN_DAY_PROMPTS:
        lines.append(running.RUN_DAY_PROMPTS[run_day])
    match = getattr(ctx, "match", None)
    if match == "match":
        lines.append(sports.MATCH_DAY_PROMPT)
    elif match == "pre_match":
        lines.append(sports.PRE_MATCH_PROMPT)
    return lines


def is_beginner(user: Optional[User]) -> bool:
    """New to training (and so to eating to a plan): no answer counts as a beginner."""
    return bool(user) and (user.experience_level or "beginner") == "beginner"


def _season_summary(season: Optional[seasons.SeasonContext]) -> Optional[dict]:
    return season.summary() if season else None


def season_view(season: Optional[seasons.SeasonContext]) -> Optional[dict]:
    """What the meal plan screen shows about the season where they live."""
    if season is None:
        return None
    return {
        "region": season.region,
        "zone": season.zone,
        "season": season.season,
        "in_season": [p.name for p in season.in_season],
        "out_of_season": [p.name for p in season.out_of_season],
        "follow_taseer": bool(season.taseer_avoid) or None,
    }


async def season_status(user_id: str) -> dict:
    """The season where the user lives, or why there isn't one (no or unknown place)."""
    user = await User.get_by_id(user_id)
    if user is None:
        raise DietPlanError("User not found", "not_found")
    prefs = user.food_preferences or {}
    return {
        "region": (user.food_access or {}).get("region"),
        "follow_season": bool(prefs.get("follow_season")),
        "follow_taseer": bool(prefs.get("follow_taseer")),
        # Shown even while off, so people can see what turning it on would do.
        "season": season_view(_local_season(user)),
    }


def _mode_key(mode: Optional[dict]) -> Optional[str]:
    return (mode or {}).get("mode")


def _current_times(plan: dict, user: Optional[User], mode: Optional[dict]) -> Optional[Dict[str, str]]:
    """Meal times from the person's routine as it is now (a new shift, new wake time),
    or None when the plan's meals no longer match the routine's slots."""
    if user is None:
        return None
    slots = meal_planner.plan_slots(user.lifestyle, user.workout_time, _trains(user), mode)
    times = {s["id"]: s["time"] for s in slots}
    # Shelf meals with nothing suitable on the shelf were left out on purpose.
    plan_ids = {m["id"] for m in plan["meals"]} | set(plan.get("skipped_slots") or [])
    # A protein snack before bed may be added on top of the routine's meals.
    if "bedtime" in plan_ids and "bedtime" not in times:
        times["bedtime"] = meal_planner.bedtime_slot(user.lifestyle)["time"]
    return times if set(times) == plan_ids else None


def _remove_disallowed(meals: List[dict], ctx: _Context) -> None:
    """Last line of defence: drop any food the current rules forbid."""
    for meal in meals:
        kept = [i for i in meal["items"] if i["food_id"] in ctx.foods and ctx.rules.allows(ctx.foods[i["food_id"]])]
        if len(kept) != len(meal["items"]):
            logger.warning("Removed disallowed foods from a plan meal %s", meal["id"])
        meal["items"] = kept
        meal["totals"] = meal_planner.totals_of(kept)


async def _health_flags(user_id: str) -> List[str]:
    """The health rules in force (from the health profile, lab values and body scans)."""
    try:
        return sorted(await plan_rules.load_flags(user_id))
    except Exception:  # Health data must never stop someone getting a plan.
        logger.exception("Could not load health flags for %s", user_id)
        return []


async def _save(user_id: str, meals: List[dict], plan_targets: Dict[str, int], ctx: _Context,
                change: str, previous: Optional[dict], rule_based: bool = False,
                extra: Optional[Dict[str, Any]] = None) -> dict:
    fields = {
        "targets": plan_targets,
        "preferences": _preferences(ctx.prefs),
        "meals": meals,
        "totals": meal_planner.totals_of([i for m in meals for i in m["items"]]),
        "notes": _notes(meals, plan_targets, ctx, rule_based),
        # A whole new plan is made for today's mode; edits keep the plan's own.
        "fasting_mode": (
            _mode_summary(getattr(ctx, "fasting_mode", None))
            if previous is None or change in ("created", "regenerated")
            else previous.get("fasting_mode")
        ),
        # Where a beginner was on the protein ramp when the plan was made.
        "protein_ramp": (
            getattr(ctx, "ramp", None)
            if previous is None or change in ("created", "regenerated")
            else previous.get("protein_ramp")
        ),
        # The season and place the plan was made for: a new season or a move flags it.
        "season": (
            _season_summary(getattr(ctx, "season", None))
            if previous is None or change in ("created", "regenerated")
            else previous.get("season")
        ),
    }
    # The health rules the plan was made with: a new lab report that changes them
    # flags the plan, even when calorie targets stay the same.
    if previous is None or change in ("created", "regenerated"):
        fields["health_flags"] = getattr(ctx, "health_flags", [])
    elif "health_flags" in previous:
        fields["health_flags"] = previous["health_flags"]
    if extra is not None:
        fields.update(extra)
    elif previous is not None and change not in ("created", "regenerated"):
        # An edit (a swap, a new option) keeps how the plan was made.
        fields.update({k: previous[k] for k in ("mess_mode", "skipped_slots", "supplements_used")
                       if k in previous})
    doc = await diet_plan.save_version(user_id, fields, change, previous)
    await audit.record_change(
        user_id,
        "diet_plan",
        change,
        before={"version": previous["version"]} if previous else None,
        after={"version": doc["version"]},
        actor=audit.ACTOR_AI if doc["created_by"] == "ai" else audit.ACTOR_USER,
        entity_id=doc["id"],
    )
    return doc


def _is_stale(plan: dict, user: User, targets: Optional[Dict[str, Any]]) -> bool:
    """True when the profile has moved on since the plan was made."""
    if not targets:
        return False
    planned = plan["targets"]
    if abs(targets["calories"] - planned["calories"]) > planned["calories"] * STALE_CALORIE_FRACTION:
        return True
    if abs(targets["protein"] - planned["protein"]) > planned["protein"] * STALE_PROTEIN_FRACTION:
        return True
    return _preferences(user.food_preferences or {}) != plan.get("preferences")


async def _present(plan: dict, user: Optional[User] = None) -> dict:
    """The plan as returned to the app, with today's logging state and staleness."""
    user = user or await User.get_by_id(plan["user_id"])
    targets = await user_service.get_targets(user) if user else None
    if user:  # Compare against health-adjusted targets, as the plan was made with them.
        targets = await plan_rules.adjusted_targets(user.id, targets, user.weight_kg)
    if targets:  # A beginner's protein builds up: compare against where they are on the ramp.
        targets = ramped_targets(targets, protein_ramp(user))
    data = {k: v for k, v in plan.items() if k not in ("user_id", "logged", "logged_links")}
    data["stale"] = bool(user) and _is_stale(plan, user, targets)
    tracked: List[dict] = []
    if user:
        from app.services import supplement_service

        tracked = await supplement_service.list_user_supplements(user.id)
    if user and plan.get("health_flags") is not None:
        data["health_changed"] = await _health_flags(user.id) != plan["health_flags"]
        data["stale"] = data["stale"] or data["health_changed"]
    data.pop("health_flags", None)
    if user and plan.get("supplements_used") is not None:
        now = plan_supplements.signature(tracked)
        data["supplements_changed"] = now != plan["supplements_used"]
        data["stale"] = data["stale"] or data["supplements_changed"]
    # Fasting mode on today, and whether the plan was made for it.
    active = await fasting_service.active_mode(plan["user_id"])
    data["fasting_mode"] = plan.get("fasting_mode")
    data["active_fasting_mode"] = _mode_summary(active)
    data["mode_changed"] = _mode_key(active) != _mode_key(plan.get("fasting_mode"))
    # Meal times follow the routine as it is now (a new shift moves them, foods stay).
    times = _current_times(plan, user, plan.get("fasting_mode"))
    if times:
        data["meals"] = [{**m, "time": times[m["id"]]} for m in plan["meals"]]
    # How much oil, ghee or butter each dish assumes (already in its calories).
    data["meals"] = cooking_fat.annotate(data["meals"])
    # A supplement already ticked off today is done: the plan says so instead of asking again.
    data["meals"] = plan_supplements.mark_taken(data["meals"], {t["id"] for t in tracked if t.get("taken_today")})
    if plan.get("mess_mode"):
        # Rough cost of the shelf extras, per item and per meal.
        for meal in data["meals"]:
            meal["items"] = [{**i, "cost_inr": mess.item_cost(i)} for i in meal["items"]]
            cost = round(sum(i["cost_inr"] or 0 for i in meal["items"]))
            if cost:
                meal["cost_inr"] = cost
        data["extras_cost_inr"] = sum(m.get("cost_inr", 0) for m in data["meals"])
    # Season where they live now, and whether the plan was made for it.
    current_season = season_of(user)
    data["season"] = season_view(current_season)
    data["season_changed"] = bool(user) and _season_summary(current_season) != plan.get("season")
    data["stale"] = data["stale"] or data["mode_changed"] or data["season_changed"] or (bool(user) and times is None)
    data["shift_aware"] = bool(user) and routine.is_shift_schedule(user.lifestyle)
    # Today's food log laid over the plan: hand-logged meals fill their slots,
    # and the meals still to come get a portion hint.
    today = local_today_iso()
    logs = [_log_view(m) for m in await nutrition_service.get_daily_nutrition(plan["user_id"], today)]
    logged_ids = plan.get("logged", {}).get(today, [])
    # No training today (a rest or mobility day): no pre-workout snack, no
    # "after workout" meal and no workout in the day. The day is lighter by
    # the snack, so the portion hints don't ask for it back.
    day_targets = plan["targets"]
    training = bool(user) and await workout_service.trains_today(user)
    data["rest_day"] = None
    if user and _trains(user) and not training:
        before = data["meals"]
        data["meals"] = meal_planner.rest_day_meals(before, set(logged_ids))
        dropped = [m for m in before if m["id"] not in {x["id"] for x in data["meals"]}]
        kcal = round(sum(m["totals"]["kcal"] for m in dropped))
        carbs = round(sum(m["totals"]["carbs"] for m in dropped))
        data["rest_day"] = {"kcal_less": kcal}
        # The day's numbers match what's on the plate: fewer calories and carbs,
        # the same protein (recovery needs it as much on a rest day).
        data["totals"] = meal_planner.totals_of([i for m in data["meals"] for i in m["items"]])
        day_targets = {**day_targets, "calories": day_targets["calories"] - kcal}
        if "carbs" in day_targets:
            day_targets["carbs"] = day_targets["carbs"] - carbs
        data["targets"] = day_targets
    sync = day_sync.sync_day(
        data["meals"],
        logged_ids,
        plan.get("logged_links", {}).get(today, {}),
        logs,
        day_targets,
    )
    data["logged_today"] = sync["logged_ids"]
    data["today"] = {"meals": sync["meals"], "day": sync["day"]}
    data["routine"] = routine.daily_routine(
        data["meals"],
        user.lifestyle if user else None,
        user.workout_time if user else None,
        training,
        (targets or {}).get("water_ml"),
        plan.get("fasting_mode"),
    )
    return data


def _log_view(meal) -> dict:
    """A logged meal as day_sync reads it, with the local time it was eaten or logged."""
    time = meal.eaten_at
    if not time and meal.created_at:
        created = meal.created_at if meal.created_at.tzinfo else meal.created_at.replace(tzinfo=timezone.utc)
        time = created.astimezone(ZoneInfo(get_current_timezone())).strftime("%H:%M")
    supplement_ids = [i.get("user_supplement_id") for i in meal.items or [] if i.get("provenance") == "supplement"]
    return {
        "supplement": bool(supplement_ids),
        "supplement_ids": supplement_ids,
        "id": meal.id,
        "name": meal.name,
        "calories": meal.calories,
        "protein": meal.protein,
        "meal_type": meal.meal_type,
        "eaten_at": meal.eaten_at,
        "time": time,
    }


def _trains(user: User) -> bool:
    return (user.workout_days_per_week or 0) > 0


async def _active(user_id: str) -> dict:
    plan = await diet_plan.get_active(user_id)
    if plan is None:
        raise DietPlanError("You don't have a meal plan yet", "not_found")
    return plan


def _meal(plan: dict, meal_id: str) -> dict:
    meal = next((m for m in plan["meals"] if m["id"] == meal_id), None)
    if meal is None:
        raise DietPlanError("Meal not found in your plan", "not_found")
    return meal


async def _logged_today(plan: dict, meal_id: str) -> bool:
    """Whether the meal was logged from the plan today and that log still exists.

    Deleting the log from the food diary opens the meal again.
    """
    today = local_today_iso()
    if meal_id not in plan.get("logged", {}).get(today, []):
        return False
    link = plan.get("logged_links", {}).get(today, {}).get(meal_id)
    if not link:  # Logged before links were recorded.
        return True
    logs = await nutrition_service.get_daily_nutrition(plan["user_id"], today)
    return any(m.id == link for m in logs)


async def _ensure_not_logged_today(plan: dict, meal_id: str) -> None:
    """A meal already logged today can't be changed: what was eaten is on record."""
    if await _logged_today(plan, meal_id):
        raise DietPlanError("This meal is already logged for today. You can change it from tomorrow")


def _item(meal: dict, index: int) -> dict:
    if not 0 <= index < len(meal["items"]):
        raise DietPlanError("Food not found in this meal", "not_found")
    return meal["items"][index]


def _copy_meals(plan: dict) -> List[dict]:
    return [{**m, "items": [dict(i) for i in m["items"]]} for m in plan["meals"]]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
async def get_plan(user_id: str) -> Optional[dict]:
    """The user's current plan, or None."""
    plan = await diet_plan.get_active(user_id)
    return await _present(plan) if plan else None


async def create_plan(user_id: str) -> dict:
    """Make a new plan from current targets and answers (replacing any current one).

    Raises:
        DietPlanError: if targets can't be computed yet or the AI is unavailable.
    """
    ctx = await _context(user_id)
    previous = await diet_plan.get_active(user_id)
    mode = getattr(ctx, "fasting_mode", None)
    slots = meal_planner.plan_slots(ctx.user.lifestyle, ctx.user.workout_time, _trains(ctx.user), mode)
    # A new plan should feel new: steer away from the dishes in the last one.
    avoid = [i["name"] for m in previous["meals"] for i in m["items"]] if previous else []
    plan_targets = ramped_targets(_target_subset(ctx.targets), getattr(ctx, "ramp", None))
    if mess.is_on(ctx.access) and not routine.is_ramadan(mode):
        # The mess decides the main meals; no AI is needed to fill a shelf.
        meals, skipped = _mess_day(ctx, slots, plan_targets, previous["version"] if previous else 0)
        doc = await _save(user_id, meals, plan_targets, ctx, "regenerated" if previous else "created",
                          previous, extra={"mess_mode": True, "skipped_slots": skipped,
                                           "supplements_used": plan_supplements.signature(ctx.supplements)})
        await analytics_service.track(user_id, analytics_service.MEAL_PLAN_CREATED, {"source": "mess"})
        return await _present(doc, ctx.user)
    rule_based = False
    try:
        pick = await meal_planner.pick_meals(
            plan_targets, slots, ctx.pool, ctx.prefs, ctx.access, user_id, avoid_names=avoid,
            extra_lines=_mode_lines(mode) + _season_lines(ctx),
        )
    except AIError as e:
        # A plan is always made: without AI, from the same allowed foods by meal templates.
        logger.info("AI meal plan unavailable for %s, using rules: %s", user_id, e)
        variant = previous["version"] if previous else 0
        pick = meal_planner.rule_based_pick(slots, ctx.pool, variant, _mode_key(mode))
        rule_based = True
    meals = meal_planner.assemble(pick, slots, ctx.foods)
    _remove_disallowed(meals, ctx)
    meal_planner.enforce_meal_fit(meals, ctx.pool, ctx.foods)
    # A scoop of whey is part of a meal: portions around it shrink, protein isn't counted twice.
    plan_supplements.add_to_meals(meals, ctx.supplements)
    meal_planner.fit_portions(meals, plan_targets, ctx.foods)
    # Resizing can't fix a day of rice and roti: add simple protein foods (and, if
    # still short, a protein snack before bed) until protein is on target.
    extra = None if routine.is_ramadan(mode) else meal_planner.bedtime_slot(ctx.user.lifestyle)
    meal_planner.boost_protein(meals, plan_targets, ctx.pool, ctx.foods, extra_slot=extra)
    meal_planner.trim_fat(meals, plan_targets, ctx.pool, ctx.foods)
    doc = await _save(user_id, meals, plan_targets, ctx, "regenerated" if previous else "created",
                      previous, rule_based,
                      extra={"supplements_used": plan_supplements.signature(ctx.supplements)})
    await analytics_service.track(
        user_id, analytics_service.MEAL_PLAN_CREATED, {"source": "rules" if rule_based else "ai"}
    )
    return await _present(doc, ctx.user)


async def regenerate_meal(user_id: str, meal_id: str) -> dict:
    """Replace one meal with a different option, keeping the rest of the day.

    Raises:
        DietPlanError: if there's no plan or meal, or the AI is unavailable.
    """
    plan = await _active(user_id)
    current = _meal(plan, meal_id)
    await _ensure_not_logged_today(plan, meal_id)
    ctx = await _context(user_id)
    if current.get("source") == "mess":
        raise DietPlanError("This meal comes from your mess. Swap a dish for what was served, "
                            "or log what you actually ate")
    if current.get("source") == "shelf":
        return await _regenerate_shelf_meal(user_id, plan, current, ctx)
    slot = {k: current[k] for k in ("id", "meal_type", "time", "share")}
    others = [m for m in plan["meals"] if m["id"] != meal_id]
    pool = meal_planner.pool_without_meal(ctx.pool, current["items"])
    rule_based = False
    try:
        pick = await meal_planner.pick_meals(
            plan["targets"], [slot], pool, ctx.prefs, ctx.access, user_id,
            avoid_names=[i["name"] for i in current["items"]], keep=others,
            extra_lines=_mode_lines(getattr(ctx, "fasting_mode", None)) + _season_lines(ctx),
        )
    except AIError as e:
        logger.info("AI meal option unavailable for %s, using rules: %s", user_id, e)
        others_ids = {i["food_id"] for m in others for i in m["items"]}
        pick = meal_planner.rule_based_pick([slot], [f for f in pool if f.id not in others_ids], plan["version"],
                                            _mode_key(getattr(ctx, "fasting_mode", None)))
        rule_based = True
    meals = _copy_meals(plan)
    new_meal = meal_planner.assemble(pick, [slot], ctx.foods)[0]
    meals[[m["id"] for m in meals].index(meal_id)] = new_meal
    _remove_disallowed([new_meal], ctx)
    meal_planner.enforce_meal_fit([new_meal], ctx.pool, ctx.foods)
    plan_supplements.add_to_meals(meals, ctx.supplements, only=[meal_id])
    meal_planner.fit_portions(meals, plan["targets"], ctx.foods, fixed=[m["id"] for m in others])
    meal_planner.boost_protein(meals, plan["targets"], ctx.pool, ctx.foods, fixed=[m["id"] for m in others])
    meal_planner.trim_fat(meals, plan["targets"], ctx.pool, ctx.foods, fixed=[m["id"] for m in others])
    doc = await _save(user_id, meals, plan["targets"], ctx, "meal_regenerated", plan, rule_based)
    return await _present(doc, ctx.user)


async def _regenerate_shelf_meal(user_id: str, plan: dict, current: dict, ctx: _Context) -> dict:
    """A different shelf food for a shelf meal (roasted chana instead of peanuts)."""
    used = {i["food_id"] for i in current["items"]}
    options = [f for f in ctx.shelf if f.id not in used and meal_planner.suits_meal(f, current)]
    if not options:
        raise DietPlanError("Nothing else on your shelf suits this meal. Add more foods in mess mode")
    food = options[plan["version"] % len(options)]
    meals = _copy_meals(plan)
    meal = next(m for m in meals if m["id"] == current["id"])
    meal["items"] = [meal_planner.build_item(food, meal_planner.snap(food, 1.0))]
    plan_supplements.add_to_meals(meals, ctx.supplements, only=[current["id"]])
    others = [m["id"] for m in meals if m["id"] != current["id"]]
    meal_planner.fit_portions(meals, plan["targets"], ctx.foods, fixed=others)
    meal_planner.boost_protein(meals, plan["targets"], ctx.shelf, ctx.foods, fixed=others)
    doc = await _save(user_id, meals, plan["targets"], ctx, "meal_regenerated", plan)
    return await _present(doc, ctx.user)


async def swap_options(user_id: str, meal_id: str, index: int, query: Optional[str] = None) -> List[dict]:
    """Foods that could replace one item, sized to roughly the same calories."""
    plan = await _active(user_id)
    meal = _meal(plan, meal_id)
    item = _item(meal, index)
    if plan_supplements.is_supplement_item(item):
        return []  # Your own product: change it on the Supplements page.
    ctx = await _context(user_id)
    exclude = {i["food_id"] for i in meal["items"]}
    original = ctx.foods.get(item["food_id"]) or food_db.get_food(item["food_id"])
    # A shelf meal swaps within the shelf; a mess dish for whatever the mess served.
    pool = ctx.shelf if meal.get("source") == "shelf" else ctx.pool
    return meal_planner.swap_options(item, pool, exclude, query, original, meal=meal)


async def swap_item(user_id: str, meal_id: str, index: int, food_id: str) -> dict:
    """Replace one food with another allowed food of about the same calories.

    Raises:
        DietPlanError: if the plan, meal or item is missing, or the food isn't allowed.
    """
    plan = await _active(user_id)
    original = _item(_meal(plan, meal_id), index)
    if plan_supplements.is_supplement_item(original):
        raise DietPlanError("That's your supplement. Change it on the Supplements page")
    await _ensure_not_logged_today(plan, meal_id)
    ctx = await _context(user_id)
    food = ctx.foods.get(food_id)
    if food is None:
        raise DietPlanError("That food can't be added to your plan")
    if not meal_planner.suits_meal(food, _meal(plan, meal_id)):
        raise DietPlanError("That food doesn't suit this meal. Pick something lighter before a workout, "
                            "and no tea or coffee late in the day")
    per_serving = food.per_100g.scaled(food.serving.grams / 100).kcal or 1
    replacement = meal_planner.build_item(
        food, meal_planner.snap(food, original["nutrients"]["kcal"] / per_serving)
    )
    meals = _copy_meals(plan)
    meal = next(m for m in meals if m["id"] == meal_id)
    meal["items"][index] = replacement
    meal["totals"] = meal_planner.totals_of(meal["items"])
    doc = await _save(user_id, meals, plan["targets"], ctx, "item_swapped", plan)
    return await _present(doc, ctx.user)


async def log_plan_meal(user_id: str, meal_id: str):
    """Log one planned meal as eaten today.

    Returns:
        (the logged Meal, the plan as presented).

    Raises:
        DietPlanError: if there's no plan or meal, or it was already logged today.
    """
    plan = await _active(user_id)
    meal = _meal(plan, meal_id)
    today = local_today_iso()
    logged = {d: ids for d, ids in plan.get("logged", {}).items()
              if d >= (local_today() - timedelta(days=LOGGED_DAYS_KEPT)).isoformat()}
    if await _logged_today(plan, meal_id):
        raise DietPlanError("You've already logged this meal today")
    # The meal's food is logged; its supplements are ticked off, which logs their
    # macros once (ticking it on the Supplements page as well won't count it twice).
    foods_only = [i for i in meal["items"] if not plan_supplements.is_supplement_item(i)]
    totals = meal_planner.totals_of(foods_only)
    logged_meal = await nutrition_service.log_meal(
        user_id,
        name=", ".join(i["name"] for i in foods_only),
        calories=totals["kcal"],
        protein=totals["protein"],
        carbs=totals["carbs"],
        fats=totals["fat"],
        fiber=totals["fiber"],
        meal_type=meal["meal_type"],
        # The time shown in the plan, which follows the current routine (see _present).
        eaten_at=(_current_times(plan, await User.get_by_id(user_id), plan.get("fasting_mode")) or {}).get(
            meal_id, meal["time"]
        ),
        items=[{**{k: v for k, v in i.items() if k not in ("per_100g", "max_quantity", "min_quantity")}, "edited": False} for i in foods_only],
    )
    from app.services import supplement_service

    for item in meal["items"]:
        if plan_supplements.is_supplement_item(item):
            try:
                await supplement_service.mark_taken(user_id, item["user_supplement_id"])
            except supplement_service.SupplementError:
                pass  # Stopped tracking it since the plan was made.
    logged[today] = [*(i for i in logged.get(today, []) if i != meal_id), meal_id]
    links = {d: ids for d, ids in plan.get("logged_links", {}).items() if d in logged}
    links[today] = {**links.get(today, {}), meal_id: logged_meal.id}
    await diet_plan.set_logged(user_id, plan["id"], logged, links)
    return logged_meal, await _present({**plan, "logged": logged, "logged_links": links})


async def grocery_list(user_id: str, days: int = grocery.DEFAULT_DAYS) -> dict:
    """The current plan's dishes over ``days`` days as one shopping list, grouped by aisle.

    Returns ``grocery.build_list`` output plus ``plan_id``, ``plan_version``
    and the plan's ``fasting_mode`` (so the list can say it's for a fast).

    Raises:
        DietPlanError: if there's no plan or ``days`` is out of range (1 to 14).
    """
    if not 1 <= days <= grocery.MAX_DAYS:
        raise DietPlanError(f"Pick between 1 and {grocery.MAX_DAYS} days")
    plan = await _active(user_id)
    return {
        # Follow the fast the plan was made for: no onion or garlic in a Navratri list.
        # The mess buys its own food: only the shelf goes on the list.
        **grocery.build_list([{**m, "items": [i for i in m["items"] if not plan_supplements.is_supplement_item(i)]}
                              for m in plan["meals"] if m.get("source") != "mess"], days,
                             fasting.get_mode((plan.get("fasting_mode") or {}).get("mode"))),
        "plan_id": plan["id"],
        "plan_version": plan["version"],
        "fasting_mode": plan.get("fasting_mode"),
    }
