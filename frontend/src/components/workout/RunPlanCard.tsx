import { Alert, Box, Typography } from '@mui/material';
import { RUN_PACE_KEYS, SPORT_STRINGS } from '../../constants/sportStrings';
import type { RunSummary } from '../../types/sport';
import { formatPace, formatRunTime } from '../../utils/runTime';
import { SectionCard } from '../ui/SectionCard';
import { runPlanCardStyles as styles } from './RunPlanCard.styles';

const R = SPORT_STRINGS.run;
const BLOCK_WEEKS = 4;

/** Where a runner stands: time now and goal, the honest timeline, and their training paces. */
export function RunPlanCard({ run }: { run: RunSummary }) {
  const block = Math.floor((run.week - 1) / BLOCK_WEEKS) + 1;
  const inBlock = ((run.week - 1) % BLOCK_WEEKS) + 1;
  const tooSoon = run.weeks_to_race !== null && run.by_race_seconds !== null;

  return (
    <SectionCard title={R.cardTitle} subtitle={`${R.distances[run.distance_km]} · ${R.week(run.week, block, inBlock)}`}>
      <Box sx={styles.times}>
        <Box>
          <Typography variant="overline" color="text.secondary">
            {R.from}
          </Typography>
          <Typography sx={styles.time}>{formatRunTime(run.current_seconds)}</Typography>
        </Box>
        <Typography sx={styles.arrow} aria-hidden>
          →
        </Typography>
        <Box>
          <Typography variant="overline" color="text.secondary">
            {R.to}
          </Typography>
          <Typography sx={{ ...styles.time, color: 'primary.main' }}>{formatRunTime(run.target_seconds)}</Typography>
        </Box>
      </Box>

      {run.reached ? (
        <Alert severity="success" sx={styles.alert}>
          {R.reached}
        </Alert>
      ) : (
        <>
          <Typography variant="body2" sx={styles.timeline}>
            {R.timeline(run.weeks_needed)}
          </Typography>
          <Box sx={styles.milestones}>
            {run.milestones.map((m) => (
              <Box key={m.week} sx={styles.milestone}>
                <Typography variant="caption" color="text.secondary">
                  {R.milestone(m.week)}
                </Typography>
                <Typography variant="subtitle2">{formatRunTime(m.seconds)}</Typography>
              </Box>
            ))}
            <Box sx={styles.milestone}>
              <Typography variant="caption" color="text.secondary">
                {R.milestone(run.weeks_needed)}
              </Typography>
              <Typography variant="subtitle2" color="primary">
                {formatRunTime(run.target_seconds)}
              </Typography>
            </Box>
          </Box>
          {tooSoon && (
            <Alert severity="info" sx={styles.alert}>
              {R.tooSoon(run.weeks_to_race ?? 0, formatRunTime(run.by_race_seconds ?? 0))}
            </Alert>
          )}
        </>
      )}

      <Typography variant="subtitle2" component="h4" sx={styles.pacesTitle}>
        {R.pacesTitle}
      </Typography>
      <Typography variant="caption" color="text.secondary">
        {R.pacesHelp}
      </Typography>
      <Box sx={styles.paces}>
        {RUN_PACE_KEYS.map((key) => (
          <Box key={key} sx={styles.pace}>
            <Typography variant="body2" color="text.secondary">
              {R.paces[key]}
            </Typography>
            <Typography variant="body2" sx={styles.paceValue}>
              {key === 'easy_fast'
                ? R.easyRange(formatPace(run.paces.easy_fast), formatPace(run.paces.easy_slow))
                : formatPace(run.paces[key])}
            </Typography>
          </Box>
        ))}
      </Box>
      <Typography variant="caption" color="text.secondary" sx={styles.footnote}>
        {R.howItWorks}
      </Typography>
    </SectionCard>
  );
}
