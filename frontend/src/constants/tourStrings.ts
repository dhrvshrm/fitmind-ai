/** Copy for the first-run walkthrough. */
export const TOUR_STORAGE_KEY = 'repeat-tour-done';

export const TOUR_STRINGS = {
  title: 'Welcome to RepEat',
  progress: (step: number, total: number) => `Step ${step} of ${total}`,
  steps: [
    {
      title: 'Start every day on Today',
      body: 'Your next meal, today\'s workout, water, steps and a quick recovery check, all in one place. Open it each morning and follow it top to bottom.',
      cta: 'Open Today',
    },
    {
      title: 'Log what you eat, in one line',
      body: 'Type or say what you ate, like "2 roti, dal and a bowl of curd". RepEat works out the calories, protein and vitamins. You check it and save.',
      cta: 'Log a meal',
    },
    {
      title: 'Follow your meal plan',
      body: 'A day of meals built for your targets, diet and budget. Tap "I ate this" to log a meal, swap any dish, or ask how to cook it.',
      cta: 'See my meal plan',
    },
    {
      title: 'Train with your weekly plan',
      body: 'Workouts matched to your level and equipment. Log your sets and RepEat tells you what to lift next time.',
      cta: 'See my workouts',
    },
    {
      title: 'Ask your coach, add your reports',
      body: 'Ask the AI coach anything, from what to order to how to fix a stalled lift. Add a blood test or a body scan on Health and your plans adjust.',
      cta: 'Talk to my coach',
    },
  ],
  back: 'Back',
  next: 'Next',
  skip: 'Skip tour',
  done: 'Get started',
};
