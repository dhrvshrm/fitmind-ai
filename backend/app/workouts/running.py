"""A running goal: from today's time to a target time over a distance.

Someone who runs 5 km in 30:00 and wants 22:00 gets:
- their fitness as a VDOT (Daniels and Gilbert), from which every training pace
  comes: easy, marathon, threshold (tempo), interval and repetition;
- an honest timeline: how long the gap usually takes, with a milestone time for
  every four-week block, and a warning when a race date is too soon;
- a week of runs: about 80% easy (Seiler 2010), one or two quality sessions,
  a long run, and strength twice a week (Balsalobre-Fernandez 2016: strength
  training improves running economy);
- four-week blocks: three building weeks (about 8% more running each, within the
  usual 10% rule) and a lighter fourth week that ends with a time trial, whose
  result becomes the new current time.

Paces are trained at today's fitness, not the goal's: running goal pace before the
body is ready is how injuries happen. The plan moves on as time trials improve.
"""
import math
from datetime import date
from typing import Dict, List, Optional, Tuple

DISTANCES = (5.0, 10.0, 21.1, 42.2)
RUNS_PER_WEEK = (3, 4, 5)
LONG_RUN_DAYS = (5, 6)  # Saturday or Sunday
BLOCK_WEEKS = 4

# Share of VDOT each kind of running is done at (Daniels' Running Formula).
INTENSITY = {"easy_fast": 0.70, "easy_slow": 0.62, "marathon": 0.80, "threshold": 0.88,
             "interval": 0.975, "repetition": 1.05}

# How fast VDOT usually rises with consistent training, a point a week, by level.
# Newer runners improve fastest (a 30-minute 5 km runner often gains 2 to 3 minutes
# in the first two months); the closer to their ceiling, the slower.
GAIN_PER_WEEK = ((35, 0.45), (45, 0.30), (55, 0.20), (99, 0.12))
MIN_WEEKS = 4
# Below this VDOT (about a 33-minute 5 km) hard intervals wait: fartlek instead.
FARTLEK_BELOW = 28

# Weekly running minutes: where a plan starts, and the most it builds to, by distance.
START_MINUTES = {3: 105, 4: 140, 5: 170}
MAX_MINUTES = {5.0: 260, 10.0: 320, 21.1: 400, 42.2: 480}
BUILD_STEP = 0.08  # each building week
BLOCK_STEP = 0.05  # each new block starts a little higher than the last
LIGHT_WEEK = 0.75  # the fourth week of a block
LONG_SHARE = 0.28
LONG_MAX = {5.0: 65, 10.0: 80, 21.1: 115, 42.2: 160}
WARM_UP = 10
COOL_DOWN = 10

# Where the runs go (Monday = 0), with the long run on the chosen day.
LAYOUT = {
    3: [(1, "quality"), (3, "easy_strides")],
    4: [(1, "quality"), (2, "easy"), (4, "easy_strides")],
    5: [(0, "easy_strides"), (1, "quality"), (3, "quality2"), (4, "easy")],
}


# --- Fitness from a race time (Daniels and Gilbert, 1979) -------------------------
def _vo2(speed: float) -> float:
    """Oxygen cost of running at a speed in metres a minute."""
    return -4.60 + 0.182258 * speed + 0.000104 * speed ** 2


def _share(minutes: float) -> float:
    """The share of VO2max that can be held for a race lasting this many minutes."""
    return 0.8 + 0.1894393 * math.exp(-0.012778 * minutes) + 0.2989558 * math.exp(-0.1932605 * minutes)


def vdot(distance_km: float, seconds: float) -> float:
    minutes = seconds / 60
    return _vo2(distance_km * 1000 / minutes) / _share(minutes)


def race_seconds(distance_km: float, fitness: float) -> float:
    """The race time a VDOT predicts for a distance (the inverse of vdot)."""
    low, high = 60.0, 60.0 * 60 * 8
    for _ in range(60):
        mid = (low + high) / 2
        if vdot(distance_km, mid) > fitness:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def pace_seconds(fitness: float, intensity: float) -> float:
    """Seconds a kilometre at a share of VDOT."""
    target = fitness * intensity
    # Solve 0.000104 v^2 + 0.182258 v - 4.60 - target = 0 for the speed v.
    a, b, c = 0.000104, 0.182258, -4.60 - target
    speed = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return 1000 / speed * 60


def paces(fitness: float) -> Dict[str, int]:
    """Training paces in seconds a kilometre."""
    return {key: round(pace_seconds(fitness, share)) for key, share in INTENSITY.items()}


# --- The goal ---------------------------------------------------------------------
def goal_of(raw: Optional[dict]) -> Optional[dict]:
    """A clean running goal, or None when it's missing or doesn't make sense."""
    raw = raw or {}
    try:
        distance = float(raw.get("distance_km"))
        current = int(raw.get("current_seconds"))
        target = int(raw.get("target_seconds"))
    except (TypeError, ValueError):
        return None
    if distance not in DISTANCES or current <= 0 or target <= 0:
        return None
    runs = raw.get("runs_per_week") if raw.get("runs_per_week") in RUNS_PER_WEEK else 4
    long_day = raw.get("long_run_day") if raw.get("long_run_day") in LONG_RUN_DAYS else 6
    return {
        "distance_km": distance, "current_seconds": current, "target_seconds": target,
        "runs_per_week": runs, "long_run_day": long_day,
        "race_date": raw.get("race_date") or None, "started_on": raw.get("started_on") or None,
    }


def _gain_per_week(fitness: float) -> float:
    return next(rate for ceiling, rate in GAIN_PER_WEEK if fitness < ceiling)


def weeks_needed(start: float, goal: float) -> int:
    """Weeks of consistent training the VDOT gap usually takes."""
    weeks, fitness = 0, start
    while fitness < goal and weeks < 520:
        fitness += _gain_per_week(fitness)
        weeks += 1
    return max(weeks, MIN_WEEKS) if goal > start else 0


def fitness_after(start: float, weeks: int) -> float:
    fitness = start
    for _ in range(weeks):
        fitness += _gain_per_week(fitness)
    return fitness


def week_number(goal: dict, today: date) -> int:
    """Which week of the plan today falls in (1 on the day the goal was set)."""
    try:
        started = date.fromisoformat(goal["started_on"])
    except (TypeError, ValueError):
        return 1
    return max(1, (today - started).days // 7 + 1)


def summary(goal: dict, today: date) -> dict:
    """Fitness, paces, timeline and milestones for the Workouts page."""
    distance = goal["distance_km"]
    now = vdot(distance, goal["current_seconds"])
    aim = vdot(distance, goal["target_seconds"])
    needed = weeks_needed(now, aim)
    milestones = []
    for weeks in range(BLOCK_WEEKS, needed, BLOCK_WEEKS * 2):
        milestones.append({"week": weeks, "seconds": round(race_seconds(distance, fitness_after(now, weeks)))})
    weeks_to_race = None
    by_race = None
    if goal.get("race_date"):
        try:
            weeks_to_race = max(0, (date.fromisoformat(goal["race_date"]) - today).days // 7)
        except ValueError:
            weeks_to_race = None
    if weeks_to_race is not None and weeks_to_race < needed:
        # Too soon for the full goal: what is realistic by race day.
        by_race = round(race_seconds(distance, fitness_after(now, weeks_to_race)))
    return {
        "distance_km": distance,
        "current_seconds": goal["current_seconds"],
        "target_seconds": goal["target_seconds"],
        "vdot": round(now, 1),
        "target_vdot": round(aim, 1),
        "reached": aim <= now,
        "weeks_needed": needed,
        "milestones": milestones[:4],
        "weeks_to_race": weeks_to_race,
        "by_race_seconds": by_race,
        "paces": paces(now),
        "week": week_number(goal, today),
        "runs_per_week": goal["runs_per_week"],
    }


# --- The week's runs --------------------------------------------------------------
def _clock(seconds: float) -> str:
    seconds = int(round(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def _pace(seconds: float) -> str:
    return f"{_clock(seconds)} /km"


def weekly_minutes(goal: dict, week: int) -> Tuple[int, bool]:
    """This week's running minutes, and whether it's the lighter time-trial week."""
    block, in_block = divmod(week - 1, BLOCK_WEEKS)
    start = START_MINUTES[goal["runs_per_week"]] * (1 + BLOCK_STEP) ** block
    light = in_block == BLOCK_WEEKS - 1
    minutes = start * (1 + BUILD_STEP) ** min(in_block, BLOCK_WEEKS - 2)
    minutes = min(minutes, MAX_MINUTES[goal["distance_km"]])
    return round(minutes * (LIGHT_WEEK if light else 1)), light


def _entry(name: str, dose: str, purpose: str) -> dict:
    """A run step in the same shape as sport drills, so the Workouts page shows it as is."""
    return {"exercise_id": None, "name": name, "sets": 1, "reps": dose, "rest": "as needed",
            "difficulty": "medium", "pattern": "run", "effort": purpose}


def _easy(minutes: int, p: Dict[str, int], strides: bool = False) -> List[dict]:
    steps = [_entry("Easy run", f"{minutes} min at {_pace(p['easy_fast'])} to {_pace(p['easy_slow'])}",
                    "aerobic base: you can talk in full sentences")]
    if strides:
        steps.append(_entry("Strides", "6 x 20 s quick and relaxed, walk back between",
                            "speed and form without tiring you"))
    return steps


def _intervals(goal: dict, week: int, fitness: float, p: Dict[str, int]) -> Tuple[str, List[dict]]:
    """Interval session: reps at interval pace, getting longer through the block."""
    warm = [_entry("Warm-up", f"{WARM_UP} min easy jog, then 4 strides", "ready to run fast")]
    cool = [_entry("Cool-down", f"{COOL_DOWN} min easy jog", "recovery")]
    in_block = (week - 1) % BLOCK_WEEKS
    if fitness < FARTLEK_BELOW:
        reps = (6, 7, 8)[min(in_block, 2)]
        main = _entry("Fartlek", f"{reps} x 1 min brisk (about {_pace(p['threshold'])}) with 2 min easy jog",
                      "speed without strain while the base builds")
        return "Fartlek", warm + [main] + cool
    metres, reps = ((400, 6), (600, 5), (800, 5))[min(in_block, 2)]
    if goal["distance_km"] >= 10:
        metres, reps = ((800, 5), (1000, 5), (1200, 4))[min(in_block, 2)]
    # Each new block adds a rep (eight at most).
    reps = min(reps + (week - 1) // BLOCK_WEEKS, 8)
    rep_time = p["interval"] * metres / 1000
    main = _entry("Intervals", f"{reps} x {metres} m in {_clock(rep_time)} each ({_pace(p['interval'])}), "
                               f"jog {_clock(rep_time)} between", "raises VO2max: the engine for a faster race")
    return "Intervals", warm + [main] + cool


def _tempo(week: int, p: Dict[str, int]) -> Tuple[str, List[dict]]:
    in_block = (week - 1) % BLOCK_WEEKS
    minutes = (15, 20, 24)[min(in_block, 2)]
    block = (week - 1) // BLOCK_WEEKS
    minutes = min(minutes + 3 * block, 40)
    main = _entry("Tempo run", f"{minutes} min at {_pace(p['threshold'])}, comfortably hard",
                  "raises the pace you can hold for long: threshold")
    return "Tempo run", [_entry("Warm-up", f"{WARM_UP} min easy jog", "ready to run")] + [main] + [
        _entry("Cool-down", f"{COOL_DOWN} min easy jog", "recovery")]


def _time_trial(goal: dict, p: Dict[str, int]) -> List[dict]:
    distance = goal["distance_km"]
    return [
        _entry("Warm-up", f"{WARM_UP} min easy jog, then 4 strides", "ready to race"),
        _entry("Time trial", f"{distance:g} km all out, on a flat route",
               "enter the time as your new current time and the plan moves up"),
        _entry("Cool-down", f"{COOL_DOWN} min easy jog", "recovery"),
    ]


def week_runs(goal: dict, today: date) -> Dict[int, dict]:
    """This week's runs by weekday: {day index: {"kind", "focus", "minutes", "exercises"}}."""
    week = week_number(goal, today)
    fitness = vdot(goal["distance_km"], goal["current_seconds"])
    p = paces(fitness)
    total, light = weekly_minutes(goal, week)
    long_minutes = min(round(total * LONG_SHARE / 5) * 5, LONG_MAX[goal["distance_km"]])
    runs: Dict[int, dict] = {}
    quality: List[Tuple[int, str]] = []
    easy_days: List[Tuple[int, bool]] = []
    for day, kind in LAYOUT[goal["runs_per_week"]]:
        if kind.startswith("quality"):
            quality.append((day, kind))
        else:
            easy_days.append((day, kind == "easy_strides"))
    for day, kind in quality:
        if light and kind == "quality" and goal["distance_km"] <= 10:
            runs[day] = {"kind": "time_trial", "focus": "Time trial", "exercises": _time_trial(goal, p)}
            continue
        if light and kind == "quality":
            # Half and full marathon: no race-length trial, a short tempo keeps the legs sharp.
            focus, steps = _tempo(1, p)
            runs[day] = {"kind": "quality", "focus": focus, "exercises": steps}
            continue
        # With one quality day, intervals and tempo take turns week by week;
        # with two, the first is intervals and the second tempo. Half and full
        # marathon training leans on tempo.
        long_race = goal["distance_km"] >= 21
        use_tempo = (kind == "quality2") or (long_race and kind == "quality" and week % 2 == 1) or (
            not long_race and len(quality) == 1 and week % 2 == 0)
        focus, steps = _tempo(week, p) if use_tempo else _intervals(goal, week, fitness, p)
        if light and kind == "quality2":
            focus, steps = "Easy run", _easy(30, p)
        runs[day] = {"kind": "quality", "focus": focus, "exercises": steps}
    quality_minutes = len(quality) * 45
    easy_total = max(total - long_minutes - quality_minutes, 20 * max(len(easy_days), 1))
    each = max(20, round(easy_total / max(len(easy_days), 1) / 5) * 5)
    for day, strides in easy_days:
        runs[day] = {"kind": "easy", "focus": "Easy run", "exercises": _easy(each, p, strides)}
    long_steps = [_entry("Long run", f"{long_minutes} min at {_pace(p['easy_fast'])} to {_pace(p['easy_slow'])}",
                         "endurance: the run that makes race distance feel short")]
    if goal["distance_km"] >= 21 and not light and week % 2 == 0:
        long_steps.append(_entry("Finish at race pace", f"last 15 min at {_pace(p['marathon'])}",
                                 "practise the pace you will race at"))
    runs[goal["long_run_day"]] = {"kind": "long", "focus": "Long run", "exercises": long_steps}
    for day, run in runs.items():
        run["minutes"] = _minutes_of(run, long_minutes, each)
    return runs


def _minutes_of(run: dict, long_minutes: int, easy_each: int) -> int:
    if run["kind"] == "long":
        return long_minutes
    if run["kind"] == "easy":
        return easy_each
    return WARM_UP + COOL_DOWN + 25


def strength_days(goal: dict) -> List[int]:
    """Gym days for a runner: away from the hard runs, never the day before the long run."""
    runs = {day for day, _ in LAYOUT[goal["runs_per_week"]]} | {goal["long_run_day"]}
    hard = {day for day, kind in LAYOUT[goal["runs_per_week"]] if kind.startswith("quality")}
    before_long = (goal["long_run_day"] - 1) % 7
    free = [d for d in range(7) if d not in runs and d != before_long]
    if len(free) >= 2:
        # Spread apart: the first and the last free day.
        return [free[0], free[-1]]
    if free:
        return free
    # Five runs a week leaves no free day: strength goes after an easy run.
    easy = [d for d in sorted(runs) if d not in hard and d != goal["long_run_day"] and d != before_long]
    return easy[:1]


# --- Food on run days -------------------------------------------------------------
# Long and hard runs run on carbohydrate (Burke 2011; ISSN 2017): more carbs that day,
# a light carb snack before, carbs and protein after.
RUN_DAY_PROMPTS = {
    "long": ("Today has a long run: add carbs to the meals before and after it (rice, roti, poha, banana), "
             "keep the meal before it light and low in fat and fibre, and have carbs with protein after."),
    "quality": ("Today has a hard run (intervals, tempo or a time trial): a light carb snack 60 to 90 minutes "
                "before (banana, toast, dates), and a meal with carbs and protein after."),
}
# Share of a run's energy added to the day's calories (easy days are already in the
# activity level; long and hard days burn more than the average).
EXTRA_ENERGY_SHARE = 0.5


def day_kind(goal: Optional[dict], today: date) -> Optional[str]:
    """"long", "quality" or "easy" when today has a run, else None."""
    if not goal:
        return None
    run = week_runs(goal, today).get(today.weekday())
    if run is None:
        return None
    return "quality" if run["kind"] in ("quality", "time_trial") else run["kind"]


def extra_kcal(goal: Optional[dict], today: date, weight_kg: Optional[float]) -> int:
    """Extra calories for a long or hard run today: about 1 kcal per kg per km, half of it."""
    kind = day_kind(goal, today)
    if kind not in ("long", "quality") or not weight_kg:
        return 0
    run = week_runs(goal, today)[today.weekday()]
    fitness = vdot(goal["distance_km"], goal["current_seconds"])
    km = run["minutes"] * 60 / pace_seconds(fitness, INTENSITY["easy_fast"])
    return round(weight_kg * km * EXTRA_ENERGY_SHARE)
