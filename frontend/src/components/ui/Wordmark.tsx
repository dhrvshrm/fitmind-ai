import { Box, Typography } from '@mui/material';
import { STRINGS } from '../../constants/strings';
import { wordmarkStyles as styles } from './Wordmark.styles';

/** public/brand-logo.png is a wide tile: the infinity mark is wider than it is tall. */
const LOGO_RATIO = 1.6;

type WordmarkProps = {
  /** Size of the mark in px; the name scales with it. */
  size?: number;
};

/**
 * The RepEat mark and name: the dumbbell-and-fork infinity on its dark tile,
 * "RepEat" in the display serif and an italic "AI" in brand ink. Used by every top bar.
 */
export function Wordmark({ size = 32 }: WordmarkProps) {
  return (
    <Box sx={styles.root}>
      <Box component="img" src="/brand-logo.png" alt="" width={Math.round(size * LOGO_RATIO)} height={size} sx={styles.mark(size)} />
      <Typography component="span" sx={styles.name(size)}>
        {STRINGS.navbar.brandName}
        <Box component="span" sx={styles.ai}>
          {STRINGS.navbar.brandAI}
        </Box>
      </Typography>
    </Box>
  );
}
