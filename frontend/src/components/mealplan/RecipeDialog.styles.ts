export const recipeDialogStyles = {
  content: {
    display: 'flex',
    flexDirection: 'column',
    gap: 2,
  },
  meta: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: 1,
  },
  heading: {
    fontWeight: 600,
    mb: 0.75,
  },
  ingredients: {
    m: 0,
    p: 0,
    listStyle: 'none',
    display: 'grid',
    gap: 0.5,
  },
  ingredient: {
    display: 'flex',
    justifyContent: 'space-between',
    gap: 2,
    py: 0.5,
    borderBottom: '1px dashed',
    borderColor: 'divider',
  },
  amount: {
    color: 'text.secondary',
    textAlign: 'right',
  },
  steps: {
    m: 0,
    pl: 2.5,
    display: 'grid',
    gap: 0.75,
  },
  tips: {
    m: 0,
    pl: 2.5,
    display: 'grid',
    gap: 0.5,
  },
};
