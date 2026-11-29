import { useState } from 'react';
import { Box, Button, TextField } from '@mui/material';
import { MenuBookRounded } from '@mui/icons-material';
import { RECIPE_STRINGS } from '../../constants/recipeStrings';
import type { RecipeRequest } from '../../types/recipe';
import { SectionCard } from '../ui/SectionCard';
import { RecipeDialog } from './RecipeDialog';
import { askRecipeCardStyles as styles } from './AskRecipeCard.styles';

const S = RECIPE_STRINGS.ask;
const DISH_MAX = 120;

/** "How do I cook...?": the simplest recipe for any dish, one portion, within the diet. */
export function AskRecipeCard() {
  const [dish, setDish] = useState('');
  const [request, setRequest] = useState<RecipeRequest | null>(null);
  const trimmed = dish.trim();

  function show() {
    if (trimmed.length >= 2) setRequest({ dish: trimmed });
  }

  return (
    <SectionCard title={S.title} subtitle={S.subtitle}>
      <Box sx={styles.row}>
        <TextField
          size="small"
          label={S.label}
          placeholder={S.placeholder}
          value={dish}
          onChange={(e) => setDish(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') show();
          }}
          sx={styles.field}
          slotProps={{ htmlInput: { maxLength: DISH_MAX } }}
        />
        <Button variant="contained" startIcon={<MenuBookRounded />} onClick={show} disabled={trimmed.length < 2}>
          {S.show}
        </Button>
      </Box>
      {request && <RecipeDialog request={request} onClose={() => setRequest(null)} />}
    </SectionCard>
  );
}
