import { useState } from 'react';
import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  LinearProgress,
  Stack,
  Typography,
} from '@mui/material';
import {
  FitnessCenterRounded,
  ForumRounded,
  MenuBookRounded,
  RestaurantRounded,
  WbSunnyRounded,
} from '@mui/icons-material';
import type { SvgIconComponent } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { ROUTES } from '../../constants/routes';
import { TOUR_STORAGE_KEY, TOUR_STRINGS as S } from '../../constants/tourStrings';
import { IconBadge } from '../ui/IconBadge';
import { welcomeTourStyles as styles } from './WelcomeTour.styles';

const STEP_ICONS: SvgIconComponent[] = [
  WbSunnyRounded, RestaurantRounded, MenuBookRounded, FitnessCenterRounded, ForumRounded,
];
const STEP_ROUTES = [ROUTES.TODAY, ROUTES.NUTRITION, ROUTES.MEAL_PLAN, ROUTES.WORKOUTS, ROUTES.COACH];

function tourDone(): boolean {
  try {
    return localStorage.getItem(TOUR_STORAGE_KEY) === '1';
  } catch {
    return true;
  }
}

function markTourDone(): void {
  try {
    localStorage.setItem(TOUR_STORAGE_KEY, '1');
  } catch {
    // Storage blocked: the tour may show again, which is harmless.
  }
}

/** A five-step tour of the app, shown once after sign-up. */
export function WelcomeTour() {
  const navigate = useNavigate();
  const [open, setOpen] = useState(() => !tourDone());
  const [step, setStep] = useState(0);
  const total = S.steps.length;
  const current = S.steps[step];
  const last = step === total - 1;

  function close() {
    markTourDone();
    setOpen(false);
  }

  function go() {
    close();
    navigate(STEP_ROUTES[step]);
  }

  return (
    <Dialog open={open} onClose={close} fullWidth maxWidth="xs">
      <DialogTitle>
        <Typography variant="overline" color="text.secondary" component="p">
          {S.progress(step + 1, total)}
        </Typography>
        {S.title}
      </DialogTitle>
      <DialogContent sx={styles.content}>
        <LinearProgress variant="determinate" value={((step + 1) / total) * 100} sx={styles.progress} />
        <IconBadge icon={STEP_ICONS[step]} tone="primary" size="large" />
        <Typography variant="h6" component="h2">
          {current.title}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {current.body}
        </Typography>
        <Button size="small" onClick={go}>
          {current.cta}
        </Button>
      </DialogContent>
      <DialogActions sx={styles.actions}>
        <Button color="inherit" onClick={close}>
          {S.skip}
        </Button>
        <Stack sx={styles.buttons}>
          {step > 0 && <Button onClick={() => setStep(step - 1)}>{S.back}</Button>}
          <Button variant="contained" onClick={last ? close : () => setStep(step + 1)}>
            {last ? S.done : S.next}
          </Button>
        </Stack>
      </DialogActions>
    </Dialog>
  );
}
