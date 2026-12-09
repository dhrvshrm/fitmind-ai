import { FONTS } from '../../theme';

export const runPlanCardStyles = {
  times: {
    display: 'flex',
    alignItems: 'flex-end',
    gap: 2,
  },
  time: {
    fontFamily: FONTS.display,
    fontWeight: 700,
    fontSize: { xs: '1.8rem', sm: '2.2rem' },
    lineHeight: 1.1,
  },
  arrow: {
    fontSize: '1.5rem',
    color: 'text.secondary',
    pb: 0.5,
  },
  timeline: {
    mt: 2,
  },
  milestones: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: 1,
    mt: 1,
  },
  milestone: {
    display: 'grid',
    px: 1.5,
    py: 0.75,
    border: 1,
    borderColor: 'divider',
    borderRadius: 2,
    minWidth: 84,
  },
  alert: {
    mt: 1.5,
  },
  pacesTitle: {
    mt: 2.5,
  },
  paces: {
    display: 'grid',
    gridTemplateColumns: { xs: 'minmax(0, 1fr)', sm: 'repeat(2, minmax(0, 1fr))' },
    columnGap: 3,
    mt: 1,
  },
  pace: {
    display: 'flex',
    justifyContent: 'space-between',
    gap: 2,
    py: 0.75,
    borderBottom: 1,
    borderColor: 'divider',
  },
  paceValue: {
    fontWeight: 600,
    fontVariantNumeric: 'tabular-nums',
    whiteSpace: 'nowrap',
  },
  footnote: {
    display: 'block',
    mt: 1.5,
  },
};
