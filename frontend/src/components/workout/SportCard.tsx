import { useState } from 'react';
import { Box, Button, MenuItem, TextField, Typography } from '@mui/material';
import toast from 'react-hot-toast';
import {
  NO_MATCH_DAY,
  NO_SPORT,
  SPORT_PHASES,
  SPORT_STRINGS,
  SPORTS,
  WEEKDAYS,
} from '../../constants/sportStrings';
import { useUserProfile } from '../../hooks/queries/useProfileQueries';
import { useUpdateSport } from '../../hooks/queries/useWorkoutQueries';
import { resolveApiError } from '../../lib/apiClient';
import type { RunGoal, SportKey, SportPayload, SportPhase } from '../../types/sport';
import { formatRunTime, parseRunTime } from '../../utils/runTime';
import { SectionCard } from '../ui/SectionCard';
import { RunGoalFields, type RunGoalDraft } from './RunGoalFields';
import { sportCardStyles as styles } from './SportCard.styles';

const S = SPORT_STRINGS.card;

type Draft = {
  sport: SportKey | typeof NO_SPORT;
  phase: SportPhase;
  matchDay: number;
  run: RunGoalDraft;
  removeGoal: boolean;
};

function runDraftOf(goal?: RunGoal): RunGoalDraft {
  return {
    distance: goal?.distance_km ?? 5,
    current: goal ? formatRunTime(goal.current_seconds) : '',
    target: goal ? formatRunTime(goal.target_seconds) : '',
    runs: goal?.runs_per_week ?? 4,
    longDay: goal?.long_run_day ?? 6,
    raceDate: goal?.race_date ?? '',
  };
}

/** The goal to save, or null when the times aren't filled in (or don't parse). */
function goalOf(run: RunGoalDraft): SportPayload['run_goal'] | null {
  const current = parseRunTime(run.current);
  const target = parseRunTime(run.target);
  if (current === null || target === null) return null;
  return {
    distance_km: run.distance,
    current_seconds: current,
    target_seconds: target,
    runs_per_week: run.runs,
    long_run_day: run.longDay,
    race_date: run.raceDate || null,
  };
}

/** Pick a sport, season phase and match day (or, for running, a time goal); the next plan trains for it. */
export function SportCard() {
  const profile = useUserProfile();
  const update = useUpdateSport();
  const saved = profile.data?.sport;
  const initial: Draft = {
    sport: (saved?.sport as SportKey | undefined) ?? NO_SPORT,
    phase: saved?.phase ?? 'off_season',
    matchDay: saved?.match_day ?? NO_MATCH_DAY,
    run: runDraftOf(saved?.run_goal),
    removeGoal: false,
  };
  const [draft, setDraft] = useState<Draft | null>(null);
  const current = draft ?? initial;
  const playing = current.sport !== NO_SPORT;
  const running = current.sport === 'running';
  const goal = running ? goalOf(current.run) : null;
  const halfTyped = running && !goal && (current.run.current !== '' || current.run.target !== '');

  async function handleSave() {
    const payload: SportPayload = { sport: current.sport };
    if (playing && !running) Object.assign(payload, { phase: current.phase, match_day: current.matchDay });
    if (running && goal) payload.run_goal = goal;
    if (running && current.removeGoal) payload.run_goal = 'none';
    try {
      await update.mutateAsync(payload);
      toast.success(S.saved);
      setDraft(null);
    } catch (err) {
      toast.error(resolveApiError(err, S.error));
    }
  }

  if (!profile.data) return null;

  return (
    <SectionCard title={S.title} subtitle={S.subtitle}>
      <Box sx={styles.fields}>
        <TextField
          select
          size="small"
          label={S.sport}
          value={current.sport}
          onChange={(e) => setDraft({ ...current, sport: e.target.value as Draft['sport'] })}
        >
          <MenuItem value={NO_SPORT}>{S.noSport}</MenuItem>
          {SPORTS.map((sport) => (
            <MenuItem key={sport} value={sport}>
              {SPORT_STRINGS.names[sport]}
            </MenuItem>
          ))}
        </TextField>
        {!running && (
          <TextField
            select
            size="small"
            label={S.phase}
            value={current.phase}
            disabled={!playing}
            helperText={playing ? SPORT_STRINGS.phaseHelp[current.phase] : undefined}
            onChange={(e) => setDraft({ ...current, phase: e.target.value as SportPhase })}
          >
            {SPORT_PHASES.map((phase) => (
              <MenuItem key={phase} value={phase}>
                {SPORT_STRINGS.phases[phase]}
              </MenuItem>
            ))}
          </TextField>
        )}
        {!running && (
          <TextField
            select
            size="small"
            label={S.matchDay}
            value={current.matchDay}
            disabled={!playing}
            onChange={(e) => setDraft({ ...current, matchDay: Number(e.target.value) })}
          >
            <MenuItem value={NO_MATCH_DAY}>{S.noMatchDay}</MenuItem>
            {WEEKDAYS.map((day, index) => (
              <MenuItem key={day} value={index}>
                {day}
              </MenuItem>
            ))}
          </TextField>
        )}
      </Box>
      {running && !current.removeGoal && (
        <RunGoalFields
          value={current.run}
          onChange={(run) => setDraft({ ...current, run })}
          onRemove={saved?.run_goal ? () => setDraft({ ...current, removeGoal: true, run: runDraftOf() }) : undefined}
        />
      )}
      <Box sx={styles.footer}>
        <Typography variant="caption" color="text.secondary">
          {running && goal ? SPORT_STRINGS.run.noteWithGoal : playing ? SPORT_STRINGS.note : ''}
        </Typography>
        <Button variant="contained" onClick={handleSave} disabled={!draft || halfTyped || update.isPending}>
          {update.isPending ? S.saving : S.save}
        </Button>
      </Box>
    </SectionCard>
  );
}
