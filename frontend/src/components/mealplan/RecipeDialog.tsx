import {
  Alert,
  Box,
  Button,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Skeleton,
  Typography,
  useMediaQuery,
  useTheme,
} from '@mui/material';
import { OpacityRounded, TimerRounded } from '@mui/icons-material';
import { RECIPE_STRINGS } from '../../constants/recipeStrings';
import { useRecipe } from '../../hooks/queries/useNutritionQueries';
import { queryErrorMessage } from '../../hooks/queries/queryHelpers';
import type { RecipeRequest } from '../../types/recipe';
import { ErrorState } from '../ui/ErrorState';
import { recipeDialogStyles as styles } from './RecipeDialog.styles';

const S = RECIPE_STRINGS.dialog;

type RecipeDialogProps = {
  request: RecipeRequest;
  onClose: () => void;
};

/** The simplest way to cook a portion of a dish: ingredients with amounts, steps and tips. */
export function RecipeDialog({ request, onClose }: RecipeDialogProps) {
  const theme = useTheme();
  const fullScreen = useMediaQuery(theme.breakpoints.down('sm'));
  const query = useRecipe(request);
  const recipe = query.data;
  const error = queryErrorMessage(query.error, S.error);

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm" fullScreen={fullScreen} scroll="paper">
      <DialogTitle>
        {recipe?.title ?? RECIPE_STRINGS.howToCook(request.dish)}
        {recipe && (
          <Typography variant="body2" color="text.secondary">
            {recipe.serves}
          </Typography>
        )}
      </DialogTitle>
      <DialogContent dividers sx={styles.content}>
        {query.isPending && (
          <>
            <Typography variant="body2" color="text.secondary">
              {S.loading}
            </Typography>
            <Skeleton variant="rounded" height={120} />
            <Skeleton variant="rounded" height={160} />
          </>
        )}
        {error && !recipe && <ErrorState message={error} onRetry={() => query.refetch()} />}
        {recipe && (
          <>
            <Box sx={styles.meta}>
              {recipe.time_minutes !== null && (
                <Chip size="small" variant="outlined" icon={<TimerRounded />} label={S.time(recipe.time_minutes)} />
              )}
              {recipe.oil_tsp !== null && (
                <Chip size="small" variant="outlined" icon={<OpacityRounded />} label={S.oil(recipe.oil_tsp)} />
              )}
            </Box>
            {!recipe.steps_available && (
              <Alert severity="info" variant="outlined">
                {S.noSteps}
              </Alert>
            )}
            <Box>
              <Typography variant="subtitle2" sx={styles.heading}>
                {S.ingredients}
              </Typography>
              <Box component="ul" sx={styles.ingredients}>
                {recipe.ingredients.map((ingredient) => (
                  <Box component="li" key={ingredient.item} sx={styles.ingredient}>
                    <Typography variant="body2">{ingredient.item}</Typography>
                    <Typography variant="body2" sx={styles.amount}>
                      {ingredient.amount}
                    </Typography>
                  </Box>
                ))}
              </Box>
              {recipe.grounded && (
                <Typography variant="caption" color="text.secondary">
                  {S.grounded}
                </Typography>
              )}
            </Box>
            {recipe.steps.length > 0 && (
              <Box>
                <Typography variant="subtitle2" sx={styles.heading}>
                  {S.steps}
                </Typography>
                <Box component="ol" sx={styles.steps}>
                  {recipe.steps.map((step) => (
                    <Typography component="li" variant="body2" key={step}>
                      {step}
                    </Typography>
                  ))}
                </Box>
              </Box>
            )}
            {recipe.tips.length > 0 && (
              <Box>
                <Typography variant="subtitle2" sx={styles.heading}>
                  {S.tips}
                </Typography>
                <Box component="ul" sx={styles.tips}>
                  {recipe.tips.map((tip) => (
                    <Typography component="li" variant="body2" color="text.secondary" key={tip}>
                      {tip}
                    </Typography>
                  ))}
                </Box>
              </Box>
            )}
            <Typography variant="caption" color="text.secondary">
              {S.note}
            </Typography>
          </>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>{S.close}</Button>
      </DialogActions>
    </Dialog>
  );
}
