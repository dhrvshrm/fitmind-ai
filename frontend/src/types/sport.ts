/** Training for a sport; mirrors backend app/workouts/sports.py. */
export type SportKey =
  | 'football'
  | 'cricket'
  | 'running'
  | 'badminton'
  | 'basketball'
  | 'kabaddi'
  | 'tennis'
  | 'swimming';

export type SportPhase = 'off_season' | 'pre_season' | 'in_season';

/** Race distances a running goal can be for, in km. */
export type RunDistance = 5 | 10 | 21.1 | 42.2;

/** A running time goal; times in seconds, long_run_day 5 (Saturday) or 6 (Sunday). */
export type RunGoal = {
  distance_km: RunDistance;
  current_seconds: number;
  target_seconds: number;
  runs_per_week: 3 | 4 | 5;
  long_run_day: 5 | 6;
  race_date?: string | null;
  /** Set by the server: the day week 1 began. */
  started_on?: string;
};

/** Training paces in seconds a kilometre (mirrors backend running.INTENSITY). */
export type RunPaces = {
  easy_fast: number;
  easy_slow: number;
  marathon: number;
  threshold: number;
  interval: number;
  repetition: number;
};

/** Where a runner stands and how long the goal usually takes (backend running.summary). */
export type RunSummary = {
  distance_km: RunDistance;
  current_seconds: number;
  target_seconds: number;
  vdot: number;
  target_vdot: number;
  reached: boolean;
  weeks_needed: number;
  milestones: { week: number; seconds: number }[];
  weeks_to_race: number | null;
  by_race_seconds: number | null;
  paces: RunPaces;
  week: number;
  runs_per_week: number;
};

/** What the plan was built for; match_day is 0 (Monday) to 6 (Sunday), or null. */
export type SportSetup = {
  sport: SportKey;
  phase: SportPhase;
  match_day: number | null;
  run_goal?: RunGoal;
};

/** What is saved: "none" switches the sport off, -1 clears the match day. */
export type SportPayload = {
  sport?: SportKey | 'none';
  phase?: SportPhase;
  match_day?: number;
  /** Running only; "none" removes the goal. */
  run_goal?: Omit<RunGoal, 'started_on'> | 'none';
};
