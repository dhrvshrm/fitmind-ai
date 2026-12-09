/**
 * Copy for the public landing page. Written for anyone in India who wants to get
 * fitter without a second job's worth of planning: what RepEat does, for whom,
 * and why it can be trusted. Every claim describes something the app does today;
 * sample numbers are marked as an example.
 */
export const LANDING_STRINGS = {
  /** Marks sample content (the day's notes and numbers). */
  example: 'Example',
  home: 'RepEat AI home',

  nav: {
    day: 'How it works',
    levels: 'Every level',
    reports: 'Health reports',
    pg: 'Students',
    faq: 'FAQ',
    login: 'Log in',
    start: 'Start free',
    menuAria: 'Open menu',
    closeAria: 'Close menu',
  },

  hero: {
    note: 'your AI fitness and nutrition coach',
    lines: ['Train smarter.', 'Eat better.'],
    lastLine: 'One plan that adapts to you.',
    body:
      'RepEat builds your workouts and your meals as one plan, then keeps adjusting it to your level, your schedule, your health reports and the food you actually eat. Log a full day of meals in one sentence, follow a plan built on verified nutrition data, and train with exercises matched to your experience, from a first walk to a heavy squat.',
    primary: 'Start free',
    secondary: 'See how it works',
    freeNote: 'Free during early access. Set up in two minutes.',
    facts: [
      { value: '1 line', label: 'logs a full day of meals, in English or Hinglish' },
      { value: 'All levels', label: 'from first-time walkers to experienced lifters' },
      { value: 'Your labs', label: 'blood tests and body scans that update your plan' },
    ],
  },

  day: {
    eyebrow: 'How it works',
    title: 'One plan for your training and nutrition, built around a real day.',
    wake: {
      time: '6:45',
      period: 'am',
      title: 'Your day starts with a plan',
      caption:
        'RepEat schedules the day around when you wake, train and sleep: water and a light snack before training, then meals at the right times. Rest days drop the workout and the pre-workout snack automatically.',
      note: '400 ml water before tea.',
      noteSub: 'pre-workout: 1 banana',
    },
    gym: {
      time: '7:30',
      period: 'am',
      title: 'Training that progresses with you',
      caption:
        'Each session opens with a warm-up for the muscles you train that day. Log your sets and RepEat sets your next target: more reps first, then more weight. Breakfast is planned as your post-workout meal.',
      logTitle: 'Dumbbell press',
      logHead: ['Set', 'Last time', 'Today'],
      logRows: [
        ['1', '20 kg x 12', '22 kg x 8'],
        ['2', '20 kg x 12', '22 kg x 8'],
        ['3', '20 kg x 12', '22 kg x 7'],
      ],
      stamp: 'Add weight',
    },
    lunch: {
      time: '1:30',
      period: 'pm',
      title: 'Logging that takes seconds',
      caption:
        'Describe your meal the way you would say it. Verified food data does the maths, and the rest of the day’s plan adjusts to what you actually ate.',
      message: 'dal chawal aur ek roti, raita bhi',
      receiptTitle: 'Lunch, logged',
      receiptRows: [
        ['Dal tadka, 1 bowl', '188 kcal'],
        ['Steamed rice, 1 bowl', '210 kcal'],
        ['Chapati, 1', '120 kcal'],
        ['Cucumber raita, 1 bowl', '84 kcal'],
      ],
      receiptTotal: ['Total', '602 kcal'],
      receiptProtein: 'Protein left today: 62 g',
    },
    desk: {
      time: '4:00',
      period: 'pm',
      title: 'Built for desk jobs',
      caption:
        'Two-minute routines for the neck, back, hips and wrists, plus daily steps and break reminders, so long working hours do not undo your training.',
      card: 'Neck and upper back reset',
      cardMeta: '2 minutes, no equipment',
      steps: ['Chin tucks', 'Shoulder rolls', 'Seated twist'],
    },
    evening: {
      time: '8:30',
      period: 'pm',
      title: 'A plan that fits real life',
      caption:
        'Fasting, festivals, night shifts, seasons and cravings change the plan, not your goal. A craving becomes a lighter version you will actually enjoy, and the rest of the day makes room for it.',
      tags: ['Navratri', 'Jain', 'Night shift', 'Healthy treats', 'Seasonal eating'],
      plan: 'tonight: rajgira roti, aloo sabzi, curd',
    },
    night: {
      time: '10:30',
      period: 'pm',
      title: 'Progress you can see',
      caption:
        'Weight, waist and strength trends side by side, vitamins and minerals for the day, and calorie targets that adjust to how your body actually responds.',
      postcardTitle: '4 weeks in',
      postcardLines: ['Waist: 1.5 cm down', 'Dumbbell press: 18 to 22 kg', '5 of 6 workouts, most weeks'],
    },
  },

  levels: {
    eyebrow: 'For every starting point',
    title: 'Starts where you are.',
    titleAccent: 'Grows with you.',
    body:
      'A first-timer and a regular lifter should not get the same plan. RepEat uses your age, weight, experience and equipment to start you at the right level, and moves you up only when you are ready.',
    cards: [
      {
        label: 'Getting active again',
        title: 'Foundation phase',
        points: [
          'Six weeks where walking leads, with a step target that grows each week',
          'Three short, joint-friendly strength sessions a week',
          'A prompt to check with your doctor first, when it makes sense',
        ],
        today: 'today: 4,000 steps + 2 easy sets',
      },
      {
        label: 'New to the gym',
        title: 'Safe first lifts',
        points: [
          'Machines, cables and dumbbells first; barbells once the basics are solid',
          'Simple everyday meals, with protein that builds up over the first month',
          'At most four training days a week, so recovery keeps up',
        ],
        today: 'today: leg press 3 x 10, RIR 3',
      },
      {
        label: 'Experienced',
        title: 'Serious programming',
        points: [
          'The best-evidenced exercise for every muscle, ranked S, A and B',
          'RIR targets, estimated one-rep max and weekly sets per muscle',
          'Sport-specific training with season phases and match weeks',
        ],
        today: 'today: squat 100 kg x 5, top set',
      },
    ],
    cta: 'Find my starting point',
  },

  reports: {
    eyebrow: 'Blood tests and body scans',
    title: 'Your health reports,',
    titleAccent: 'built into your plan.',
    body:
      'Upload a PDF or a photo. RepEat reads the values, you confirm each one, and your meals, supplements and workouts adjust to match. Your reports stop sitting in a drawer and start shaping what you eat and how you train.',
    points: [
      'Blood tests from any lab: HbA1c, cholesterol, thyroid, vitamin D, B12 and more, tracked over time',
      'Body composition scans: muscle in each limb and the trunk, body fat and visceral fat',
      'A weaker side gets targeted one-sided work; high blood sugar changes what is on your plate',
      'Never a diagnosis. Private, encrypted and deleted with your account',
    ],
    cta: 'Upload a report',
    slipTitle: 'What changed after your reports',
    rows: [
      ['HbA1c', '6.1%', 'Sweets swapped out, more fibre at dinner'],
      ['Vitamin D', '14 ng/mL', 'D3 suggested, plus morning sunlight'],
      ['Left arm', '-0.3 kg', 'One-arm curls and rows, left side first'],
      ['Body fat', '29%', 'Goal suggestion: recomposition'],
    ],
    slipNote: 'you confirm every value',
  },

  pg: {
    eyebrow: 'Students and hostel life',
    title: 'Eating at a mess?',
    titleAccent: 'Still hit your protein.',
    body:
      'Tell RepEat which meals your mess serves and what you keep on your shelf. It plans around the mess menu, tells you how many rotis to take, and fills the gaps with no-cook foods from your shelf, with the cost of every extra.',
    points: [
      'Mess meals planned as roti with whatever is served; log what you actually ate and the day adjusts',
      'Snacks between classes and before bed use only what is on your shelf',
      'Short on protein? It suggests the cheapest fix, like roasted chana at about ₹5 a bowl',
      'Your shopping list covers only your shelf, never the mess supplies',
    ],
    cta: 'Set up mess mode',
    chitTitle: 'Today, mess + shelf',
    chitRows: [
      ['5:40', 'Shelf: dates, banana, coffee', '₹20'],
      ['7:15', 'Mess: breakfast, tea, bread + PB', '₹20'],
      ['1:30', 'Mess: 6 roti + sabzi or dal', ''],
      ['5:00', 'Shelf: chana, peanuts, milk', '₹19'],
      ['8:30', 'Mess: 6 roti + sabzi or dal', ''],
      ['10:00', 'Shelf: milk, roasted chana', '₹15'],
    ],
    chitTotal: ['Extras today', '₹74'],
    chitProtein: '99 g protein, training day',
    chitNote: 'no cooking needed',
  },

  supplements: {
    eyebrow: 'Supplements, without the hype',
    title: 'Only what you need.',
    titleAccent: 'Nothing to sell.',
    body:
      'Set a monthly budget and RepEat suggests the minimum that makes sense for your body, diet and training, food first, with no brands. Whatever you take is placed in your meal plan at the right time.',
    points: [
      'A short list within your budget, each with the reason it is suggested',
      'Protein powder only if your logged meals genuinely fall short',
      'A scoop of whey goes into your post-workout meal and the food around it adjusts',
      'Track it once and your plan and reminders know it is done',
      'Steroids, hormones, SARMs, fat burners and weight-loss drugs are never listed',
    ],
    cta: 'Set my budget',
    boxTitle: 'Today, budget ₹5,000 a month',
    budgets: ['Food only', '₹1,000', '₹2,500', '₹5,000'],
    budgetPicked: '₹5,000',
    // [time, when, what, 'done' once ticked]
    slots: [
      ['08:15', 'Breakfast, after training', 'Whey 1 scoop + creatine 5 g', 'done'],
      ['13:30', 'Lunch', 'Vitamin D3, 1000 IU', ''],
    ],
    total: ['Monthly spend', 'about ₹2,870'],
    never: 'No brands. No steroids or fat burners.',
    note: 'one tap, not three',
  },

  promises: {
    eyebrow: 'Our principles',
    title: 'What we will never do.',
    items: [
      'Let AI guess your numbers. Calories, sets and reps come from verified data and guidelines.',
      'Hide an estimate. Anything approximate is labelled, with a likely range.',
      'Change your plan without asking. New targets and level-ups wait for your approval.',
      'Sell your data. Health details are encrypted and deleted with your account.',
      'Push products. No brands, no paid placements, and food always comes first.',
      'Replace your doctor. For medical conditions, talk to one.',
      'Save a lab value you have not confirmed.',
    ],
    signature: 'the RepEat team',
  },

  faq: {
    eyebrow: 'FAQ',
    title: 'Common questions',
    items: [
      { q: 'Is it free?', a: 'Yes, during early access. No card required.' },
      {
        q: 'How accurate are the calories?',
        a: 'Numbers come from verified food databases first, including standard weights for common street food. Anything else gets a clearly labelled AI estimate with a likely range, and the app asks you to check an estimate that looks off before you save it.',
      },
      {
        q: 'Does it track vitamins and minerals?',
        a: 'Yes. Iron, calcium, magnesium, zinc, vitamins A, C, D and B12, and folate for everything you log, against the daily needs for adults (ICMR-NIN 2020).',
      },
      {
        q: 'Where does the AI come in?',
        a: 'It understands your meals in plain language, chooses dishes and exercises, writes recipes and powers the coach. The numbers themselves always come from data and guidelines.',
      },
      {
        q: 'I have never exercised. Where do I start?',
        a: 'If you are heavier, older or inactive, RepEat starts you with a six-week foundation phase: walking first, three short joint-friendly sessions a week, and harder moves only when the easy ones feel easy. New gym-goers start on machines and simple dumbbell moves.',
      },
      {
        q: 'I play a sport. Can it train me for it?',
        a: 'Yes. Pick your sport, season and match day. Gym sessions add what your sport needs, other days carry conditioning and injury-prevention drills, there is no heavy training before a match, and match-day meals time your carbs.',
      },
      {
        q: 'I run 5 km in 30 minutes. Can it get me to 22?',
        a: 'Tell it your time now and the time you want, for 5 km, 10 km, a half or a full marathon. You get your training paces, an honest timeline with milestones, easy runs, intervals or tempo, a long run and two strength days, extra carbs on hard days, and a time trial every fourth week that moves the plan up.',
      },
      {
        q: 'What equipment do I need?',
        a: 'None. Workouts are built from what you have, from no equipment at all to a full gym, and any exercise can be swapped.',
      },
      {
        q: 'Does it work for my diet?',
        a: 'Plans support vegetarian, eggetarian, non-vegetarian, vegan and Jain diets, your allergies and dislikes, festival fasting, and optional seasonal eating for where you live.',
      },
      {
        q: 'Will I spend all evening cooking?',
        a: 'No. Every meal is three things at most, like roti, dal and sabzi, with one dairy item. Dinner reuses the dal or sabzi from lunch, so you cook once and eat twice, and your protein target is still met.',
      },
      {
        q: 'Can I upload my blood test or body scan?',
        a: 'Yes, as a PDF or a photo. You confirm every value before it is saved, and your meals, supplements and workouts adjust. Files are private and can be deleted at any time.',
      },
      {
        q: 'I have diabetes, thyroid or high blood pressure.',
        a: 'Add it to your health profile if you choose. Meal plans adjust and your coach keeps it in mind. It is never a diagnosis.',
      },
      {
        q: 'Can I still have a cheat meal?',
        a: 'Yes, a smarter one. Pick a craving and RepEat suggests lighter versions, from a protein mug cake to a grilled chicken burger, and the rest of the day makes room.',
      },
      {
        q: 'I do not know how to cook.',
        a: 'Tap the book icon on any dish, or ask about any dish, for the simplest recipe for your exact portion, within your diet and allergies.',
      },
      {
        q: 'What if I eat something off-plan?',
        a: 'Log it. The rest of the day adjusts so you still land near your targets.',
      },
      {
        q: 'Does it work on my phone?',
        a: 'Yes. It runs in any browser and installs to your home screen like an app, with reminders.',
      },
      {
        q: 'Why training and nutrition in one app?',
        a: 'Because progress needs both. Your meal plan knows when you train, and your workouts know how you are eating and recovering.',
      },
    ],
  },

  closing: {
    line: 'Your workouts, meals and steps for tomorrow, planned at your level, in two minutes.',
    note: 'start today',
    primary: 'Start free',
    secondary: 'I already have an account',
  },

  // Login and signup pages share the landing page's look.
  auth: {
    backHome: 'Back to home',
    note: 'today: 22 kg x 8, protein 132 g',
  },

  footer: {
    tagline: 'An AI coach for training and nutrition, built for the way India eats, trains and works.',
    rights: (year: number) => `${year} RepEat AI`,
    disclaimer: 'RepEat provides general fitness and nutrition guidance, not medical advice.',
  },
} as const;
