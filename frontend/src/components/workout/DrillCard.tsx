import { Box, Paper, Typography } from '@mui/material';
import { DirectionsRunRounded, SportsRounded } from '@mui/icons-material';
import type { Exercise } from '../../types/workout';
import { IconBadge } from '../ui/IconBadge';
import { drillCardStyles as styles } from './DrillCard.styles';

/** A sport drill or a step of a run: what to do, how much, and what it's for (no sets to log). */
export function DrillCard({ drill }: { drill: Exercise }) {
  return (
    <Paper variant="outlined" sx={styles.card}>
      <IconBadge icon={drill.pattern === 'run' ? DirectionsRunRounded : SportsRounded} tone="secondary" />
      <Box sx={styles.text}>
        <Typography variant="subtitle1" component="h4" sx={styles.name}>
          {drill.name}
        </Typography>
        <Typography variant="body2">{drill.reps}</Typography>
        {drill.effort && (
          <Typography variant="caption" color="text.secondary">
            {drill.effort}
          </Typography>
        )}
      </Box>
    </Paper>
  );
}
