"""Weekly workout plans and quick sessions from the curated catalogue.

No AI is involved. The week's structure (which days, which split) comes
from training days per week; each session is a list of movement-pattern
slots (squat, hinge, push, pull, core...) filled with exercises the person
can do (equipment, injuries, level), rotated across the week for variety.
Sets, reps and rest come from ``programming``.
"""
from collections import Counter
from datetime import date
from typing import Dict, List, Optional, Sequence

from app.workouts import catalog, foundation, programming, running, sports, technique
from app.workouts.catalog import Exercise

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Training days per week -> (weekday index, session type).
SPLITS: Dict[int, List[tuple]] = {
    1: [(2, "full")],
    2: [(0, "full"), (3, "full")],
    3: [(0, "full"), (2, "full"), (4, "full")],
    4: [(0, "upper"), (1, "lower"), (3, "upper"), (4, "lower")],
    5: [(0, "upper"), (1, "lower"), (3, "upper"), (4, "lower"), (5, "full")],
    6: [(0, "push"), (1, "pull"), (2, "legs"), (3, "push"), (4, "pull"), (5, "legs")],
}
MIN_PULLS_FOR_PULL_DAY = 2
SIX_DAYS_WITHOUT_PULL = [(0, "upper"), (1, "lower"), (2, "full"), (3, "upper"), (4, "lower"), (5, "full")]
DEFAULT_DAYS = {"beginner": 3, "intermediate": 4, "advanced": 5}

# Each slot lists acceptable patterns, best first.
PULL = ["pull_horizontal", "pull_vertical", "rear_delt"]
SESSIONS: Dict[str, List[List[str]]] = {
    # Two pulls to the two pushes, so the back keeps up with chest and shoulders.
    "full": [["squat", "lunge"], ["push_horizontal"], ["hinge", "glute"], PULL,
             ["pull_vertical", "pull_horizontal", "rear_delt"], ["push_vertical", "shoulder_isolation"],
             ["lunge", "glute"], ["core"]],
    # Two chest presses (flat and incline) so chest gets as much work as back and shoulders.
    "upper": [["push_horizontal"], ["pull_horizontal", "pull_vertical"], ["push_vertical"],
              ["pull_vertical", "pull_horizontal"], ["push_horizontal"],
              # Rear delts before side raises: the presses already work the front of the
              # shoulder, and desk-bound backs need the pulling more.
              ["rear_delt", "shoulder_isolation"], ["biceps"], ["triceps"]],
    # Leg curls first where there's a machine: hinges alone leave hamstrings short.
    "lower": [["squat"], ["hinge"], ["lunge"], ["knee_flexion", "glute"], ["calf"], ["core"], ["core"]],
    # A fly after the presses where there's a machine or cables: the chest gets a
    # loaded stretch the presses don't give. Without one, a second press.
    "push": [["push_horizontal"], ["push_vertical"], ["chest_fly", "push_horizontal"], ["shoulder_isolation"], ["triceps"], ["core"]],
    "pull": [["pull_vertical", "pull_horizontal"], ["pull_horizontal", "pull_vertical"], ["rear_delt"], ["biceps"], ["biceps"], ["core"]],
    "legs": [["squat"], ["hinge"], ["lunge"], ["knee_flexion", "glute"], ["calf"], ["core"]],
}
SESSION_LABELS = {
    "full": "Full body", "upper": "Upper body", "lower": "Lower body",
    "push": "Push (chest, shoulders, triceps)", "pull": "Pull (back, biceps)", "legs": "Legs",
    "mobility": "Mobility", "rest": "Rest", "quick": "Quick session",
    "walk": "Walk and mobility", "foundation": "Foundation strength",
    "sport": "Sport conditioning", "match": "Match day", "pre_match": "Light day before the match",
    "post_match": "Recovery after the match",
}
# Back extensions stand in for rows when there's nothing to pull against.
NO_PULL_FALLBACK = "Superman"
MOBILITY_ROUTINE = [
    "Cat_Stretch", "Childs_Pose", "Kneeling_Hip_Flexor", "Upper_Back_Stretch", "Shoulder_Stretch",
    "Standing_Hamstring_and_Calf_Stretch", "Side_Neck_Stretch", "Hug_Knees_To_Chest",
]
# Single-arm and single-leg exercises kept for body-scan focus work (an imbalance
# between sides), so everyday plans keep their two-sided lifts.
FOCUS_ONLY = {
    "Concentration_Curls", "Dumbbell_One-Arm_Triceps_Extension", "Tricep_Dumbbell_Kickback",
    "Cable_One_Arm_Tricep_Extension", "One-Arm_Side_Laterals",
    "Single-Leg_Leg_Extension", "Kettlebell_One-Legged_Deadlift", "Single-Arm_Band_Curl",
    "Single-Arm_Band_Pushdown",
}
# Body-scan focus area -> per session type, the slots that become focus work.
# A slot the session already has for the same muscle is moved up and marked;
# otherwise one is added. Focus work comes right after the main lifts, gets an
# extra set, and is added on top: it never cuts the rest of the session.
# Later patterns in a slot are for when the first can't be done (no machine,
# or an injured knee: legs then get glute, hamstring and hinge work).
FOCUS_SLOTS: Dict[str, Dict[str, List[List[str]]]] = {
    "arms": {
        "upper": [["biceps"], ["triceps"]], "push": [["triceps"]], "pull": [["biceps"]],
        "full": [["biceps"], ["triceps"]],
    },
    "legs": {
        "lower": [["lunge", "glute", "hinge"], ["knee_extension", "lunge", "squat", "knee_flexion", "glute"]],
        "legs": [["lunge", "glute", "hinge"], ["knee_extension", "lunge", "squat", "knee_flexion", "glute"]],
        "full": [["lunge", "glute", "hinge"]],
    },
    "trunk": {
        "upper": [["pull_horizontal", "pull_vertical"], ["core"]], "pull": [["pull_horizontal", "pull_vertical"], ["core"]],
        "push": [["core"]], "lower": [["core"]], "legs": [["core"]], "full": [["core"]],
    },
}
# A focus area worked one side at a time when that limb is unbalanced.
FOCUS_LIMB = {"arms": "arm", "legs": "leg"}
FOCUS_EXTRA_SETS = 1
FOCUS_MAX_SETS = 5
# Main lifts that stay first in every session, before focus work.
LEAD_SLOTS = 2
# Easy conditioning after strength when body fat is high: joint-friendly, steady.
FINISHER_MINUTES = 12
# Beginners get time for 3 sets of their main lifts (enough volume to build muscle).
SESSION_MINUTES = {"beginner": 50, "intermediate": 55, "expert": 60}
WORK_SECONDS_PER_SET = 45
SETUP_SECONDS_PER_EXERCISE = 60


def user_level(experience: Optional[str]) -> str:
    return catalog.EXPERIENCE_LEVEL.get((experience or "").lower(), "beginner")


def training_days(days_per_week: Optional[int], experience: Optional[str]) -> int:
    days = days_per_week or DEFAULT_DAYS.get((experience or "").lower(), 3)
    return min(max(days, 1), 6)


class _Picker:
    """Chooses exercises for slots, rotating through options across the week."""

    def __init__(self, pool: List[Exercise], level: str, variant: int, loaded: bool = False):
        # Everyday slots never get the one-side-at-a-time exercises kept for focus work.
        self.all = pool
        self.pool = [e for e in pool if e.id not in FOCUS_ONLY and e.id not in foundation.FOUNDATION_ONLY]
        self.level = level
        self.variant = variant
        # When weights are available, loaded versions beat bodyweight ones.
        self.loaded = loaded
        self.used_this_week: Counter = Counter()

    def _tier(self, exercise: Exercise) -> tuple:
        """Lower is better: (for beginners) easy to learn first, then quality tier, weights
        (when there are any), compound, closest level.

        A beginner learns the movement on machines, cables and dumbbells before the
        barbell lifts; the best tier is chosen among what they can safely do.
        """
        rank = catalog.LEVEL_RANK[self.level]
        learning = technique.SKILL_RANK[technique.skill_of(exercise)] if self.level == "beginner" else 0
        return (
            learning,
            catalog.tier_rank(exercise),
            self.loaded and not catalog.is_loaded(exercise),
            exercise.mechanic != "compound",
            abs(catalog.LEVEL_RANK.get(exercise.level, 0) - rank),
        )

    def options(self, pattern: str) -> List[Exercise]:
        candidates = [e for e in self.pool if e.coaching.pattern == pattern]
        # Best tier first (S before A before B), then weighted (if weights are available:
        # they can be loaded up week after week), compound, closest level, then name.
        return sorted(candidates, key=lambda e: (*self._tier(e), e.id))

    def focus_pick(self, patterns: Sequence[str], taken: set) -> Optional[Exercise]:
        """For a focus slot: the usual best pick, else one of the focus-only exercises."""
        found = self.pick(patterns, taken)
        if found:
            return found
        for pattern in patterns:
            options = [e for e in self.all if e.coaching.pattern == pattern and e.id not in taken]
            if options:
                return sorted(options, key=lambda e: (*self._tier(e), e.id))[0]
        return None

    def one_side(self, patterns: Sequence[str], taken: set) -> Optional[Exercise]:
        """The best single-arm or single-leg option for a focus slot, if any."""
        for pattern in patterns:
            options = [e for e in self.all if e.coaching.pattern == pattern and e.coaching.per_side and e.id not in taken]
            if options:
                return sorted(options, key=lambda e: (*self._tier(e), e.id))[0]
        return None

    def pick(self, patterns: Sequence[str], taken: set) -> Optional[Exercise]:
        """The best option, rotating only among equally good ones.

        A weaker exercise (a band pull-up at a gym that has a lat pulldown) is
        never picked for variety's sake; repeating the best one in the week is
        fine and makes progress easy to track.
        """
        for pattern in patterns:
            options = [e for e in self.options(pattern) if e.id not in taken]
            if options:
                best = self._tier(options[0])
                top = [e for e in options if self._tier(e) == best]
                turn = self.used_this_week[pattern] + self.variant
                self.used_this_week[pattern] += 1
                return top[turn % len(top)]
        return None


def _minutes(entries: List[dict]) -> float:
    total = 0
    for entry in entries:
        rest = entry["rest"]
        rest_seconds = int(rest[:-1]) if rest.endswith("s") else int(rest.split()[0]) * 60
        total += entry["sets"] * (WORK_SECONDS_PER_SET + rest_seconds) + SETUP_SECONDS_PER_EXERCISE
    return total / 60


def entry_for(exercise: Exercise, goal: str, level: str, main_lift: bool = True) -> dict:
    """A plan exercise: the catalogue summary plus its prescription."""
    summary = exercise.summary()
    return {
        "exercise_id": exercise.id,
        "name": exercise.name,
        **programming.prescribe(exercise, goal, level, main_lift),
        "difficulty": programming.DIFFICULTY.get(exercise.level, "medium"),
        "video_url": exercise.coaching.video_url,
        "pattern": exercise.coaching.pattern,
        "tier": exercise.coaching.tier,
        "primary_muscles": exercise.primary_muscles,
        "secondary_muscles": exercise.secondary_muscles,
        "equipment": exercise.equipment,
        "image": summary["image"],
        "per_side": exercise.coaching.per_side,
        "main_lift": main_lift,
        "skill": technique.skill_of(exercise),
        "rom": technique.rom_cue(exercise),
        "loads_stretch": technique.loads_stretch(exercise),
        "technique": technique.technique_for(exercise, level),
    }


def mobility_session(goal: str, level: str, joints: set, count: int = 6, offset: int = 0) -> List[dict]:
    """A desk-friendly stretching routine that avoids injured joints."""
    start = offset % len(MOBILITY_ROUTINE)
    ids = MOBILITY_ROUTINE[start:] + MOBILITY_ROUTINE[:start]
    safe = [catalog.get(i) for i in ids if not set(catalog.get(i).coaching.loads) & joints]
    return [entry_for(e, goal, level) for e in safe[:count]]


def walk_day(day: str, goal: str, level: str, joints: set, offset: int = 0) -> dict:
    """A day of brisk walking and a short mobility routine (active recovery)."""
    return {"day": day, "workout_type": "cardio", "focus": SESSION_LABELS["walk"],
            "walk_minutes": foundation.WALK_MINUTES,
            "exercises": mobility_session(goal, level, joints, count=4, offset=offset)}


def foundation_plan(goal: str, experience: Optional[str], equipment: Sequence[str], injuries: Sequence[str],
                    days_per_week: Optional[int], variant: int, week_number: int, doctor_check: bool) -> dict:
    """The foundation phase week: 3 gentle strength days, walking days, and rest (see foundation.py)."""
    level = user_level(experience)
    owned = list(equipment) or ["bodyweight"]
    joints = catalog.injured_joints(injuries)
    days = training_days(days_per_week, experience)
    strength_days = foundation.FOUNDATION_STRENGTH_DAYS[: min(days, len(foundation.FOUNDATION_STRENGTH_DAYS))]
    free = [i for i in range(6) if i not in strength_days]
    walk_days = set(free[: max(days - len(strength_days), 0)])
    entries = []
    for _slot, options in foundation.SLOTS:
        exercise = next((catalog.get(i) for i in options
                         if catalog.get(i) and catalog.allowed(catalog.get(i), owned, joints, level)), None)
        if exercise is None:
            continue
        entry = entry_for(exercise, goal, level)
        entry.update({"sets": foundation.SETS, "reps": foundation.REPS, "rest": foundation.REST,
                      "rir": foundation.RIR, "effort": foundation.EFFORT, "technique": None})
        entries.append(entry)
    week = []
    for index, day in enumerate(DAYS):
        if index in strength_days:
            week.append({"day": day, "workout_type": "strength", "focus": SESSION_LABELS["foundation"],
                         "exercises": [dict(e) for e in entries]})
        elif index in walk_days:
            week.append(walk_day(day, goal, level, joints, variant))
        else:
            week.append({"day": day, "workout_type": "rest", "focus": SESSION_LABELS["rest"], "exercises": []})
    notes = ["foundation_phase"]
    if doctor_check:
        notes.append("doctor_check")
    if joints:
        notes.append("injury_adjusted")
    return {
        "week": week,
        "meta": {
            "basis": programming.GUIDELINE_BASIS,
            "level": level,
            "goal": goal,
            "days_per_week": days,
            "session_minutes": 25,
            "weekly_sets": weekly_sets(week),
            "volume_target": VOLUME_TARGET[level],
            "split": "foundation",
            "notes": notes,
            "variant": variant,
            "protected_joints": sorted(joints),
            "body_scan": None,
            "foundation": {
                "week": week_number,
                "of": foundation.FOUNDATION_WEEKS,
                "step_target": foundation.step_target(week_number),
                "step_goal": foundation.STEP_GOAL,
                "walk_minutes": foundation.WALK_MINUTES,
            },
        },
    }


def session_slots(session: str, areas: Sequence[str]) -> List[tuple]:
    """The session's slots as (patterns, focus area or None), focus work after the main lifts."""
    base: List[tuple] = [(patterns, None) for patterns in SESSIONS[session]]
    focus: List[tuple] = []
    for area in areas:
        for patterns in FOCUS_SLOTS.get(area, {}).get(session, []):
            # The session's own slot for that muscle becomes the focus slot.
            same = next((i for i, (p, a) in enumerate(base) if a is None and i >= LEAD_SLOTS and p[0] == patterns[0]), None)
            if same is not None:
                base.pop(same)
            focus.append((patterns, area))
    return base[:LEAD_SLOTS] + focus + base[LEAD_SLOTS:]


def _focus_entry(entry: dict, area: str, side: Optional[str]) -> dict:
    """Mark focus work: an extra set and, for an unbalanced limb, the side to start with."""
    marked = {**entry, "focus_area": area, "sets": min(entry["sets"] + FOCUS_EXTRA_SETS, FOCUS_MAX_SETS)}
    if side and entry.get("per_side"):
        marked["weaker_side"] = side
    return marked


def build_week(
    *,
    goal: str,
    experience: Optional[str],
    equipment: Sequence[str],
    injuries: Sequence[str],
    days_per_week: Optional[int],
    variant: int = 0,
    focus: Optional[dict] = None,
    foundation_week: Optional[int] = None,
    doctor_check: bool = False,
    sport: Optional[dict] = None,
    today: Optional[date] = None,
) -> dict:
    """The weekly plan: days with exercises, plus how it was built.

    ``focus`` comes from the latest body composition scan:
    ``{"areas": ["arms", "legs", "trunk"], "weaker": {"arm": "left"}, "conditioning": bool, ...}``.
    Each area gets dedicated exercises in the sessions that train it, and an
    unbalanced limb is trained one side at a time, weaker side first.
    """
    if foundation_week:
        # Not ready for push-ups and squats yet: walking first, three gentle sessions.
        plan = foundation_plan(goal, experience, equipment, injuries, days_per_week, variant,
                               foundation_week, doctor_check)
        # The base comes first; the sport is remembered so the plan isn't flagged as out of date.
        plan["meta"]["sport"] = sports.setup_of(sport)
        return plan
    focus = focus or {}
    areas = [a for a in focus.get("areas", []) if a in FOCUS_SLOTS]
    weaker = focus.get("weaker") or {}
    level = user_level(experience)
    owned = list(equipment) or ["bodyweight"]
    joints = catalog.injured_joints(injuries)
    pool = [e for e in catalog.curated() if e.coaching.pattern != "mobility" and catalog.allowed(e, owned, joints, level)]
    pool = without_stand_ins(pool, owned)
    picker = _Picker(pool, level, variant, loaded=has_weights(owned))
    days = training_days(days_per_week, experience)
    budget = SESSION_MINUTES[level]
    notes: List[str] = []
    # Back extensions stand in only when nothing to pull against is available at all,
    # not when the one pulling exercise is already used in the session.
    can_pull = any(e.coaching.pattern in PULL for e in pool)
    # A pull day needs at least two different rows or pull-ups; otherwise six days are
    # upper/lower/full twice.
    pulls = [e for e in pool if e.coaching.pattern in ("pull_horizontal", "pull_vertical")]
    schedule = dict(SPLITS[days] if len(pulls) >= MIN_PULLS_FOR_PULL_DAY or days != 6 else SIX_DAYS_WITHOUT_PULL)
    walk_days: set = set()
    if level == "beginner" and days > foundation.BEGINNER_MAX_STRENGTH_DAYS:
        # A beginner recovers from four strength days at most; the extra days they
        # picked become walking and mobility, so weekly volume stays in range.
        schedule = dict(SPLITS[foundation.BEGINNER_MAX_STRENGTH_DAYS])
        free = [i for i in range(6) if i not in schedule]
        walk_days = set(free[: days - foundation.BEGINNER_MAX_STRENGTH_DAYS])
    setup = sports.setup_of(sport)
    special: Dict[int, str] = {}
    sport_days: set = set()
    run_goal = setup.get("run_goal") if setup else None
    run_days: Dict[int, dict] = {}
    if run_goal:
        # A running time goal: the runs set the week and strength fits around them.
        today = today or date.today()
        run_days = running.week_runs(run_goal, today)
        strength = running.strength_days(run_goal)
        schedule = dict(zip(strength, [s for _, s in SPLITS[len(strength)]]))
        walk_days, special, sport_days = set(), {}, set()
    elif setup:
        schedule, walk_days, special, sport_days = _sport_week(setup, days, level)

    week = []
    mobility_day_used = False
    for index, day in enumerate(DAYS):
        session = schedule.get(index)
        if session is None and index in run_days:
            week.append(_run_day(day, run_days[index]))
            continue
        if session is None and index in special:
            week.append(_match_week_day(day, special[index], goal, level, joints, variant))
            continue
        if session is None and index in sport_days:
            week.append({"day": day, "workout_type": "cardio", "focus": SESSION_LABELS["sport"],
                         "sport": setup["sport"], "exercises": sports.drills(setup)})
            continue
        if session is None and index in walk_days:
            week.append(walk_day(day, goal, level, joints, variant))
            continue
        if session is None:
            # One mobility day for desk-bound weeks; the rest are full rest days.
            if not mobility_day_used and index != 6 and index > 0 and schedule.get(index - 1):
                mobility_day_used = True
                week.append({"day": day, "workout_type": "flexibility", "focus": SESSION_LABELS["mobility"],
                             "exercises": mobility_session(goal, level, joints, offset=variant)})
            else:
                week.append({"day": day, "workout_type": "rest", "focus": SESSION_LABELS["rest"], "exercises": []})
            continue
        entries: List[dict] = []
        taken: set = set()
        slots = session_slots(session, areas)
        if setup:
            # What the sport demands, when the session doesn't already train it.
            # They come right after the main lifts, so a short session never cuts them.
            present = {p[0] for p, _ in slots}
            extra = [(patterns, None) for patterns in sports.extra_slots(setup, session) if patterns[0] not in present]
            slots = slots[:LEAD_SLOTS] + extra + slots[LEAD_SLOTS:]
        for patterns, area in slots:
            side = weaker.get(FOCUS_LIMB.get(area, "")) if area else None
            # An unbalanced limb is trained one side at a time; otherwise the usual best pick.
            if area:
                exercise = (picker.one_side(patterns, taken) if side else None) or picker.focus_pick(patterns, taken)
            else:
                exercise = picker.pick(patterns, taken)
            if exercise is not None and area and exercise.id == NO_PULL_FALLBACK and "core" in patterns:
                # Back extensions are kept for the back when there's nothing to pull with;
                # core focus takes another core exercise if there is one.
                exercise = picker.focus_pick(patterns, taken | {NO_PULL_FALLBACK}) or exercise
            if exercise is None and area == "trunk" and set(patterns) & set(PULL):
                # Nothing to row with (or an injured shoulder): back extensions still train the back.
                fallback = catalog.get(NO_PULL_FALLBACK)
                if fallback and catalog.allowed(fallback, owned, joints, level) and fallback.id not in taken:
                    exercise = fallback
                else:
                    # Then a hinge, which trains the back extensors without the shoulder.
                    exercise = picker.focus_pick(["hinge"], taken)
            if exercise is None and not can_pull and set(patterns) & set(PULL):
                fallback = catalog.get(NO_PULL_FALLBACK)
                if fallback and catalog.allowed(fallback, owned, joints, level) and fallback.id not in taken:
                    exercise = fallback
                    if "no_pull_equipment" not in notes:
                        notes.append("no_pull_equipment")
            if exercise is None and area:
                # No second option for that muscle: the session's own exercise for it
                # becomes the focus work (an extra set), so the area is never left out.
                own = next((i for i, e in enumerate(entries) if not e.get("focus_area") and (
                    e["pattern"] in patterns or (area == "trunk" and e["exercise_id"] == NO_PULL_FALLBACK))), None)
                if own is not None:
                    entries[own] = _focus_entry(entries[own], area, side)
                continue
            if exercise is None:
                continue
            taken.add(exercise.id)
            compounds_so_far = sum(1 for e in entries if catalog.get(e["exercise_id"]).mechanic == "compound")
            main_lift = exercise.mechanic == "compound" and compounds_so_far < programming.MAIN_LIFTS_PER_SESSION
            entry = entry_for(exercise, goal, level, main_lift)
            if area:
                # Focus work is the point of the session: it is never cut for time.
                entries.append(_focus_entry(entry, area, side))
                continue
            # The session's own time budget counts only its own work; focus work is on top.
            own = [e for e in entries if not e.get("focus_area")]
            if own and _minutes(own + [entry]) > budget:
                break
            entries.append(entry)
        if setup and setup["phase"] == "in_season":
            # In season, strength stays short so legs are fresh for practice and matches.
            entries = [{**e, "sets": max(sports.MIN_SETS, e["sets"] - sports.IN_SEASON_SET_CUT)} for e in entries]
        day_plan = {"day": day, "workout_type": "strength", "focus": SESSION_LABELS[session], "exercises": entries}
        if index in run_days:
            # Five runs a week: strength comes after the easy run on the same day.
            run = run_days[index]
            day_plan = {**day_plan, "focus": f"{run['focus']} + {SESSION_LABELS[session]}",
                        "exercises": run["exercises"] + entries, "run": {"kind": run["kind"], "minutes": run["minutes"]}}
        if focus.get("conditioning"):
            day_plan["finisher"] = {"minutes": FINISHER_MINUTES, "gym": "full_gym" in owned}
        week.append(day_plan)

    if joints:
        notes.append("injury_adjusted")
    if not has_weights(owned):
        notes.append("bodyweight_only")
    if areas or focus.get("conditioning"):
        notes.append("body_scan_focus")
    if setup:
        notes.append("sport_training")
    return {
        "week": week,
        "meta": {
            "basis": programming.GUIDELINE_BASIS,
            "level": level,
            "goal": goal,
            "days_per_week": days,
            "session_minutes": budget,
            "weekly_sets": weekly_sets(week),
            # Hard sets a week per muscle that grow it (beginners need fewer).
            # In season the gym keeps strength, so the target is the lower maintenance range.
            "volume_target": sports.MAINTENANCE_VOLUME if setup and setup["phase"] == "in_season" else VOLUME_TARGET[level],
            "split": split_name(schedule),
            "notes": notes,
            "variant": variant,
            "protected_joints": sorted(joints),
            # The scan the plan was built around (so a newer scan can flag it).
            "body_scan": {
                "id": focus.get("scan_id"), "measured_at": focus.get("measured_at"), "areas": areas,
                "weaker": weaker, "conditioning": bool(focus.get("conditioning")),
            } if focus.get("scan_id") else None,
            # The sport the plan was built for (a change flags the plan).
            "sport": setup,
            # A running goal: fitness, paces, timeline and which week of the plan this is.
            "run": running.summary(run_goal, today) if run_goal else None,
        },
    }


def _run_day(day: str, run: dict) -> dict:
    return {"day": day, "workout_type": "cardio", "focus": run["focus"], "sport": "running",
            "run": {"kind": run["kind"], "minutes": run["minutes"]}, "exercises": run["exercises"]}


def _sport_week(setup: dict, days: int, level: str) -> tuple:
    """Lay out a sport week: strength days by phase, away from the match and the day before,
    sport conditioning on the other days they picked, and the match week's own days.

    Returns (schedule, walk_days, special_days, sport_days).
    """
    count = sports.strength_days(setup, days)
    if level == "beginner":
        count = min(count, foundation.BEGINNER_MAX_STRENGTH_DAYS)
    blocked = sports.blocked_days(setup)
    match = setup.get("match_day")
    special: Dict[int, str] = {}
    if match is not None:
        special[match] = "match"
        special[(match - 1) % 7] = "pre_match"
        special[(match + 1) % 7] = "post_match"
    # Strength days spread evenly over the days that are free of the match week.
    available = [d for d in range(7) if d not in blocked and d not in special]
    if match is None or 6 not in special:
        # Sunday stays a rest day unless the match week needs it.
        available = [d for d in available if d != 6] or available
    sessions = [session for _, session in SPLITS[count]]
    count = min(count, len(available))
    if count == 1:
        picked = [available[0]]
    else:
        picked = [available[round(i * (len(available) - 1) / (count - 1))] for i in range(count)]
    schedule: Dict[int, str] = dict(zip(picked, sessions))
    free = [i for i in range(7) if i not in schedule and i not in special and i != 6]
    sport_days = set(free[: max(days - len(schedule) - (1 if match is not None else 0), 0)])
    return schedule, set(), special, sport_days


def _match_week_day(day: str, kind: str, goal: str, level: str, joints: set, offset: int) -> dict:
    """The match itself, the light day before, and the recovery day after."""
    if kind == "match":
        return {"day": day, "workout_type": "rest", "focus": SESSION_LABELS["match"], "match": True, "exercises": []}
    return {"day": day, "workout_type": "flexibility", "focus": SESSION_LABELS[kind],
            "walk_minutes": foundation.WALK_MINUTES,
            "exercises": mobility_session(goal, level, joints, count=4, offset=offset)}


# Exercises that stand in for a better one when equipment is missing: a floor
# press is for people without a bench, not a second chest press at the gym.
STAND_INS = {"Dumbbell_Floor_Press": {"bench", "full_gym"}}


def without_stand_ins(pool: List[Exercise], owned: Sequence[str]) -> List[Exercise]:
    return [e for e in pool if not (STAND_INS.get(e.id, set()) & set(owned))]


WEIGHTS = {"full_gym", "dumbbells", "barbell", "kettlebell"}



def has_weights(owned: Sequence[str]) -> bool:
    return bool(WEIGHTS & set(owned))


# Hard sets per muscle per week: about 10-20 grows muscle in trained lifters
# (Schoenfeld et al. 2017; Pelland et al. 2024); beginners grow on fewer.
VOLUME_TARGET = {"beginner": [6, 12], "intermediate": [10, 20], "expert": [12, 20]}


def split_name(schedule: Dict[int, str]) -> str:
    """The split's usual name: full_body, upper_lower, upper_lower_full or push_pull_legs."""
    sessions = set(schedule.values())
    if sessions <= {"full"}:
        return "full_body"
    if sessions == {"upper", "lower"}:
        return "upper_lower"
    if {"push", "pull", "legs"} <= sessions:
        return "push_pull_legs"
    return "upper_lower_full"


def weekly_sets(week: List[dict]) -> Dict[str, int]:
    """Hard sets per muscle across the week (mobility excluded).

    A set counts fully for the muscles an exercise mainly works and half for
    the ones it also works (a squat trains glutes too), the usual way to tally volume.
    """
    totals: Counter = Counter()
    for day in week:
        for entry in day["exercises"]:
            if entry.get("pattern") in ("mobility", "conditioning") or not entry.get("primary_muscles"):
                continue
            for muscle in entry["primary_muscles"]:
                totals[muscle] += entry["sets"]
            for muscle in entry.get("secondary_muscles") or []:
                if muscle not in entry["primary_muscles"]:
                    totals[muscle] += entry["sets"] / 2
    return {m: round(v, 1) for m, v in sorted(totals.items(), key=lambda kv: -kv[1])}


# --- Quick sessions and swaps --------------------------------------------------------
QUICK_MINUTES = (10, 15, 20)
QUICK_WORK_SECONDS = 40
QUICK_REST_SECONDS = 20
WARM_UP_SECONDS = 60
MIN_ROUNDS = 2


def _station_seconds(exercise: Exercise) -> int:
    """One exercise in a circuit: work (both sides if needed) plus rest."""
    work = QUICK_WORK_SECONDS * (2 if exercise.coaching.per_side else 1)
    return work + QUICK_REST_SECONDS


def _fit_circuit(picks: List[Exercise], seconds: int) -> tuple:
    """As many exercises as fit at least two rounds in the time, and the rounds that fit."""
    for count in range(len(picks), 1, -1):
        round_seconds = sum(_station_seconds(e) for e in picks[:count])
        rounds = seconds // round_seconds
        if rounds >= MIN_ROUNDS:
            return picks[:count], rounds
    return picks[:2], 1


QUICK_PATTERNS = [["squat", "lunge"], ["push_horizontal"], ["glute", "hinge"], PULL + ["core"], ["core"], ["cardio"]]


def quick_session(
    *, minutes: int, place: str, goal: str, experience: Optional[str], equipment: Sequence[str],
    injuries: Sequence[str], variant: int = 0,
) -> dict:
    """A short circuit: 40 s work, 20 s rest, rounds sized to the time available.

    ``place`` is "home" (bodyweight plus any home equipment) or "gym".
    """
    level = user_level(experience)
    owned = ["full_gym"] if place == "gym" else [e for e in equipment if e != "full_gym"] or ["bodyweight"]
    joints = catalog.injured_joints(injuries)
    pool = [e for e in catalog.curated()
            if e.coaching.pattern != "mobility" and e.id not in FOCUS_ONLY and catalog.allowed(e, owned, joints, level)]
    picker = _Picker(pool, level, variant, loaded=has_weights(owned))
    taken: set = set()
    picks = []
    for patterns in QUICK_PATTERNS:
        exercise = picker.pick(patterns, taken)
        if exercise:
            taken.add(exercise.id)
            picks.append(exercise)
    warm_up = catalog.get("Arm_Circles")
    picks, rounds = _fit_circuit(picks, minutes * 60 - WARM_UP_SECONDS)
    exercises = [{**entry_for(warm_up, goal, level), "sets": 1, "reps": "60s", "rest": "0s", "effort": "Easy warm-up"}]
    for exercise in picks:
        entry = entry_for(exercise, goal, level)
        side = " each side" if exercise.coaching.per_side else ""
        exercises.append({**entry, "sets": rounds, "reps": f"{QUICK_WORK_SECONDS}s{side}",
                          "rest": f"{QUICK_REST_SECONDS}s", "effort": "Good form at a steady pace"})
    return {
        "workout_type": "strength",
        "focus": SESSION_LABELS["quick"],
        "minutes": minutes,
        "place": place,
        "rounds": rounds,
        "exercises": exercises,
    }


SWAP_LIMIT = 6


def swap_options(entry: dict, *, equipment: Sequence[str], injuries: Sequence[str], experience: Optional[str],
                 exclude: set) -> List[Exercise]:
    """Allowed exercises with the same movement pattern (a squat for a squat)."""
    level = user_level(experience)
    owned = list(equipment) or ["bodyweight"]
    joints = catalog.injured_joints(injuries)
    picker = _Picker(
        [e for e in catalog.curated() if catalog.allowed(e, owned, joints, level)], level, 0,
    )
    return [e for e in picker.options(entry.get("pattern") or "") if e.id not in exclude][:SWAP_LIMIT]
