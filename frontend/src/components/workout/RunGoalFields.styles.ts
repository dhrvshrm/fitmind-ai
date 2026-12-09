export const runGoalFieldsStyles = {
  root: {
    display: 'grid',
    gap: 1.5,
    mt: 2,
    pt: 2,
    borderTop: 1,
    borderColor: 'divider',
  },
  fields: {
    display: 'grid',
    gap: 1.5,
    gridTemplateColumns: { xs: 'minmax(0, 1fr)', sm: 'repeat(3, minmax(0, 1fr))' },
    alignItems: 'start',
  },
};
