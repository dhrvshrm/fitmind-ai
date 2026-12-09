/** Copy for training for a sport. */
import type { RunDistance, RunPaces, SportKey, SportPhase } from '../types/sport';

export const SPORTS: SportKey[] = [
  'football', 'cricket', 'running', 'badminton', 'basketball', 'kabaddi', 'tennis', 'swimming',
];
export const SPORT_PHASES: SportPhase[] = ['off_season', 'pre_season', 'in_season'];
/** Monday first, matching the backend's 0-6. */
export const WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
export const NO_SPORT = 'none';
export const NO_MATCH_DAY = -1;
export const RUN_DISTANCES: RunDistance[] = [5, 10, 21.1, 42.2];
export const RUNS_PER_WEEK = [3, 4, 5] as const;
export const LONG_RUN_DAYS = [5, 6] as const;
/** Easy first, as it is most of the running; easy_slow is shown with easy_fast as a range. */
export const RUN_PACE_KEYS: Exclude<keyof RunPaces, 'easy_slow'>[] = ['easy_fast', 'marathon', 'threshold', 'interval', 'repetition'];

export const SPORT_STRINGS = {
  names: {
    football: 'Football',
    cricket: 'Cricket',
    running: 'Running',
    badminton: 'Badminton',
    basketball: 'Basketball',
    kabaddi: 'Kabaddi',
    tennis: 'Tennis',
    swimming: 'Swimming',
  } satisfies Record<SportKey, string>,
  phases: {
    off_season: 'Off-season',
    pre_season: 'Pre-season',
    in_season: 'In season',
  } satisfies Record<SportPhase, string>,
  phaseHelp: {
    off_season: 'Build strength: up to four gym days, plus sport conditioning.',
    pre_season: 'Get match-fit: three gym days and more conditioning.',
    in_season: 'Stay fresh: two short gym days, so practice and matches come first.',
  } satisfies Record<SportPhase, string>,
  card: {
    title: 'Train for your sport',
    subtitle:
      'Pick your sport and the plan adds what it needs: the right strength work, injury-proofing drills and a match-week schedule.',
    sport: 'Sport',
    noSport: 'No sport, just fitness',
    phase: 'Season',
    matchDay: 'Match day',
    noMatchDay: 'No fixed match day',
    save: 'Save my sport',
    saving: 'Saving...',
    saved: 'Saved. Make a new plan to train for it.',
    error: 'Could not save. Please try again.',
  },
  changed: 'Your sport, season or match day changed. Make a new plan to train for it.',
  matchDay: 'Match day. Warm up well, drink water through the day, and enjoy it. No gym today.',
  note:
    'Built for your sport: the gym days add what it needs and the other days carry its conditioning and injury-prevention drills.',
  run: {
    goalTitle: 'Your running goal',
    goalHelp:
      'Tell us your time today and the time you want. The plan sets your paces, how often you run and what each run is, and moves up as your time trials get faster.',
    distance: 'Distance',
    distances: { 5: '5 km', 10: '10 km', 21.1: 'Half marathon', 42.2: 'Marathon' } satisfies Record<RunDistance, string>,
    current: 'Your time now',
    target: 'Time you want',
    timeHelp: 'mm:ss, or h:mm:ss',
    badTime: 'Use mm:ss, like 28:45',
    runsPerWeek: 'Runs a week',
    runs: (n: number) => `${n} runs`,
    longRunDay: 'Long run on',
    raceDate: 'Race date (optional)',
    removeGoal: 'Remove goal',
    noteWithGoal:
      'Your week is built around your runs: easy runs, one or two harder sessions, a long run, and two strength days with calf and hip work that make running cheaper on the legs.',
    // The summary card on the Workouts page.
    cardTitle: 'Your running plan',
    from: 'Now',
    to: 'Goal',
    week: (week: number, block: number, inBlock: number) => `Week ${week} · block ${block}, week ${inBlock} of 4`,
    reached: 'Your current time already beats this goal. Set a faster one to keep improving.',
    timeline: (weeks: number) =>
      `With steady training this usually takes about ${weeks} weeks. Here is what to expect on the way:`,
    milestone: (week: number) => `Week ${week}`,
    tooSoon: (weeks: number, time: string) =>
      `Your race is ${weeks} weeks away: about ${time} is realistic by then. Run that well, and the goal comes after.`,
    pacesTitle: 'Your training paces',
    pacesHelp: 'Set from your time now, not your goal. Training at goal pace too early is how runners get hurt.',
    paces: {
      easy_fast: 'Easy and long runs',
      marathon: 'Marathon pace',
      threshold: 'Tempo',
      interval: 'Intervals',
      repetition: 'Fast repeats',
    } satisfies Record<Exclude<keyof RunPaces, 'easy_slow'>, string>,
    easyRange: (fast: string, slow: string) => `${fast} to ${slow}`,
    howItWorks:
      'Every fourth week is lighter and ends with a time trial. Enter your new time in Train for your sport and the paces move up.',
    weekChanged: "A new week of your running plan is ready. Make a new plan to see this week's runs.",
  },
  mealNotes: {
    run_long: (kcal: number) =>
      `Long run today: about ${kcal} kcal more, all from carbs, around the run. Keep the meal before it light.`,
    run_quality: (kcal: number) =>
      `Hard run today: about ${kcal} kcal more from carbs, a light carb snack an hour before and protein with carbs after.`,
    match_day:
      'Match day: most of your carbs come in a familiar meal 3 to 4 hours before the match, with a small snack an hour before and a protein meal after.',
    pre_match: 'Match tomorrow: today is a little higher in carbs, with an easy, familiar dinner.',
  },
};
