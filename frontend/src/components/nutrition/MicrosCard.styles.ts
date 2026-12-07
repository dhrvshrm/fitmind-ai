export const microsCardStyles = {
  grid: {
    display: 'grid',
    gap: 1.5,
    gridTemplateColumns: { xs: 'minmax(0, 1fr)', sm: 'repeat(2, minmax(0, 1fr))' },
  },
  row: {
    display: 'flex',
    flexDirection: 'column',
    gap: 0.5,
  },
  head: {
    display: 'flex',
    justifyContent: 'space-between',
    gap: 1,
  },
  bar: {
    height: 6,
    borderRadius: 3,
  },
  note: {
    display: 'block',
    mt: 2,
  },
};
