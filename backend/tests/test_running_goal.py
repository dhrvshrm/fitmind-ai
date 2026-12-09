"""A running time goal: fitness and paces, an honest timeline, the week of runs, and run-day food."""
from datetime import date, timedelta

import pytest

from app.workouts import planner, running, sports
from tests.conftest import ONBOARDING, register_and_login

API = "/api/v1"
START = date(2026, 12, 7)  # a Monday
GOAL = {"distance_km": 5, "current_seconds": 30 * 60, "target_seconds": 22 * 60, "runs_per_week": 4,
        "long_run_day": 6, "started_on": START.isoformat()}


def _week(goal=GOAL, today=START):
    return planner.build_week(goal="athletic_performance", experience="intermediate", equipment=["full_gym"],
                              injuries=[], days_per_week=4, sport={"sport": "running", "run_goal": goal}, today=today)


def test_fitness_and_paces_match_the_daniels_tables():
    # Daniels' tables: 5 km in 30:00 is about VDOT 31, 22:00 about 44.5, 10 km in 50:00 about 40.
    assert running.vdot(5, 1800) == pytest.approx(30.8, abs=0.3)
    assert running.vdot(5, 1320) == pytest.approx(44.5, abs=0.3)
    assert running.vdot(10, 3000) == pytest.approx(40.0, abs=0.3)
    assert running.race_seconds(5, running.vdot(5, 1320)) == pytest.approx(1320, abs=2)
    p = running.paces(running.vdot(5, 1800))
    # Slowest to fastest: easy, marathon, threshold, interval, repetition.
    assert p["easy_slow"] > p["easy_fast"] > p["marathon"] > p["threshold"] > p["interval"] > p["repetition"]
    assert 360 <= p["threshold"] <= 390  # about 6:15 a km


def test_the_timeline_is_honest_and_a_close_race_gets_a_realistic_time():
    summary = running.summary(running.goal_of(GOAL), START)
    # Eight minutes off a 30-minute 5 km is most of a year of steady training, not a month.
    assert 30 <= summary["weeks_needed"] <= 52 and not summary["reached"]
    times = [m["seconds"] for m in summary["milestones"]]
    assert times == sorted(times, reverse=True) and 1320 < times[-1] < 1800
    soon = running.summary(running.goal_of({**GOAL, "race_date": (START + timedelta(weeks=8)).isoformat()}), START)
    assert soon["weeks_to_race"] == 8 and 1320 < soon["by_race_seconds"] < 1800
    done = running.summary(running.goal_of({**GOAL, "target_seconds": 1900}), START)
    assert done["reached"] and done["weeks_needed"] == 0


@pytest.mark.parametrize("runs", [3, 4, 5])
def test_a_running_week_is_mostly_easy_with_a_long_run_and_strength(runs):
    plan = _week({**GOAL, "runs_per_week": runs})
    week = plan["week"]
    run_days = [d for d in week if d.get("run")]
    assert len(run_days) == runs
    assert week[6]["run"]["kind"] == "long"
    strength = [d for d in week if d["workout_type"] == "strength" or "+" in d["focus"]]
    assert 1 <= len(strength) <= 2
    # Never strength the day before the long run, and at least one day off running.
    assert week[5]["workout_type"] != "strength"
    assert any(not d.get("run") for d in week)
    # About 80% easy: hard sessions are at most two.
    assert sum(1 for d in run_days if d["run"]["kind"] in ("quality", "time_trial")) <= 2
    assert plan["meta"]["run"]["week"] == 1 and plan["meta"]["run"]["paces"]["threshold"] > 0


def test_the_fourth_week_is_lighter_and_ends_with_a_time_trial():
    builds = [running.weekly_minutes(running.goal_of(GOAL), w) for w in (1, 2, 3, 4, 5)]
    assert builds[0][0] < builds[1][0] < builds[2][0]
    assert builds[3][1] and builds[3][0] < builds[2][0]  # lighter
    assert builds[4][0] > builds[0][0]  # the next block starts higher
    assert builds[1][0] <= builds[0][0] * 1.1  # within the 10% rule
    week4 = _week(today=START + timedelta(weeks=3))["week"]
    assert any(d.get("run", {}).get("kind") == "time_trial" for d in week4)


def test_a_slow_start_gets_fartlek_not_hard_intervals():
    slow = running.week_runs(running.goal_of({**GOAL, "current_seconds": 36 * 60}), START)
    names = [e["name"] for run in slow.values() for e in run["exercises"]]
    assert "Fartlek" in names and "Intervals" not in names


def test_long_runs_and_hard_runs_add_carbs():
    goal = running.goal_of(GOAL)
    sunday, tuesday, monday = START + timedelta(days=6), START + timedelta(days=1), START
    assert running.day_kind(goal, sunday) == "long" and running.extra_kcal(goal, sunday, 70) > 0
    assert running.day_kind(goal, tuesday) == "quality"
    assert running.day_kind(goal, monday) is None and running.extra_kcal(goal, monday, 70) == 0


def test_saving_a_goal_starts_week_one_and_a_new_time_keeps_counting(client):
    headers, _ = register_and_login(client, "runner@example.com")
    client.post(f"{API}/users/onboarding", headers=headers, json=ONBOARDING)
    goal = {"distance_km": 5, "current_seconds": 1800, "target_seconds": 1320, "runs_per_week": 4}
    res = client.put(f"{API}/users/personalisation", headers=headers, json={"sport": {"sport": "running", "run_goal": goal}})
    assert res.status_code == 200, res.json()
    saved = res.json()["data"]["sport"]["run_goal"]
    assert saved["started_on"] and saved["runs_per_week"] == 4
    # A time trial result: same goal, a faster current time; the weeks keep counting.
    faster = client.put(f"{API}/users/personalisation", headers=headers,
                        json={"sport": {"sport": "running", "run_goal": {**goal, "current_seconds": 1700}}})
    assert faster.json()["data"]["sport"]["run_goal"]["started_on"] == saved["started_on"]
    plan = client.post(f"{API}/workouts/generate", headers=headers, json={}).json()["data"]["weekly_plan"]
    assert plan["meta"]["run"]["current_seconds"] == 1700 and not plan["run_week_changed"]
    assert sports.setup_of({"sport": "running", "run_goal": saved})["run_goal"]["distance_km"] == 5.0
    off = client.put(f"{API}/users/personalisation", headers=headers, json={"sport": {"sport": "running", "run_goal": "none"}})
    assert "run_goal" not in off.json()["data"]["sport"]
