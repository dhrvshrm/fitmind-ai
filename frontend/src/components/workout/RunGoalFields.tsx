import { Box, Button, MenuItem, TextField, Typography } from '@mui/material';
import { LONG_RUN_DAYS, RUN_DISTANCES, RUNS_PER_WEEK, SPORT_STRINGS, WEEKDAYS } from '../../constants/sportStrings';
import type { RunDistance } from '../../types/sport';
import { parseRunTime } from '../../utils/runTime';
import { runGoalFieldsStyles as styles } from './RunGoalFields.styles';

const R = SPORT_STRINGS.run;

/** The running goal as typed: times stay text until they are saved. */
export type RunGoalDraft = {
  distance: RunDistance;
  current: string;
  target: string;
  runs: 3 | 4 | 5;
  longDay: 5 | 6;
  raceDate: string;
};

type RunGoalFieldsProps = {
  value: RunGoalDraft;
  onChange: (next: RunGoalDraft) => void;
  /** Shown when a goal is saved, to go back to running without one. */
  onRemove?: () => void;
};

/** Distance, time now, time wanted, runs a week, long-run day and an optional race date. */
export function RunGoalFields({ value, onChange, onRemove }: RunGoalFieldsProps) {
  const set = (patch: Partial<RunGoalDraft>) => onChange({ ...value, ...patch });
  const badCurrent = value.current !== '' && parseRunTime(value.current) === null;
  const badTarget = value.target !== '' && parseRunTime(value.target) === null;

  return (
    <Box sx={styles.root}>
      <Box>
        <Typography variant="subtitle2" component="h4">
          {R.goalTitle}
        </Typography>
        <Typography variant="caption" color="text.secondary">
          {R.goalHelp}
        </Typography>
      </Box>
      <Box sx={styles.fields}>
        <TextField
          select
          size="small"
          label={R.distance}
          value={value.distance}
          onChange={(e) => set({ distance: Number(e.target.value) as RunDistance })}
        >
          {RUN_DISTANCES.map((d) => (
            <MenuItem key={d} value={d}>
              {R.distances[d]}
            </MenuItem>
          ))}
        </TextField>
        <TextField
          size="small"
          label={R.current}
          value={value.current}
          placeholder="30:00"
          error={badCurrent}
          helperText={badCurrent ? R.badTime : R.timeHelp}
          onChange={(e) => set({ current: e.target.value })}
        />
        <TextField
          size="small"
          label={R.target}
          value={value.target}
          placeholder="22:00"
          error={badTarget}
          helperText={badTarget ? R.badTime : R.timeHelp}
          onChange={(e) => set({ target: e.target.value })}
        />
        <TextField
          select
          size="small"
          label={R.runsPerWeek}
          value={value.runs}
          onChange={(e) => set({ runs: Number(e.target.value) as RunGoalDraft['runs'] })}
        >
          {RUNS_PER_WEEK.map((n) => (
            <MenuItem key={n} value={n}>
              {R.runs(n)}
            </MenuItem>
          ))}
        </TextField>
        <TextField
          select
          size="small"
          label={R.longRunDay}
          value={value.longDay}
          onChange={(e) => set({ longDay: Number(e.target.value) as RunGoalDraft['longDay'] })}
        >
          {LONG_RUN_DAYS.map((d) => (
            <MenuItem key={d} value={d}>
              {WEEKDAYS[d]}
            </MenuItem>
          ))}
        </TextField>
        <TextField
          size="small"
          type="date"
          label={R.raceDate}
          value={value.raceDate}
          slotProps={{ inputLabel: { shrink: true } }}
          onChange={(e) => set({ raceDate: e.target.value })}
        />
      </Box>
      {onRemove && (
        <Box>
          <Button size="small" color="inherit" onClick={onRemove}>
            {R.removeGoal}
          </Button>
        </Box>
      )}
    </Box>
  );
}
