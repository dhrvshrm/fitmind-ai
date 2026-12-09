# RepEat AI

**A fitness and nutrition coach built for how India eats, trains and works.**

Most calorie apps are built around Western food and barcodes. Indian meals are home-cooked, mixed, and described in a mix of English and Hindi, and most people trying to get fit are also juggling an office day, a college timetable or a hostel mess. RepEat lets you log food the way you'd tell a friend about it, then turns that into accurate nutrition, personal targets, a meal plan and a workout plan that fit around your day.

<p>
  <img alt="React" src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black" />
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-6-3178C6?logo=typescript&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" />
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" />
  <img alt="MongoDB" src="https://img.shields.io/badge/MongoDB-Atlas-47A248?logo=mongodb&logoColor=white" />
  <img alt="MUI" src="https://img.shields.io/badge/MUI-9-007FFF?logo=mui&logoColor=white" />
  <img alt="PWA" src="https://img.shields.io/badge/PWA-installable-5A0FC8?logo=pwa&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-yellow" />
</p>

- **Live app:** https://fitmind-ai-lyart.vercel.app
- **API docs:** https://fitmind-backend-vr5y.onrender.com/docs

> The backend runs on a free tier and sleeps when idle, so the first request can take up to a minute.

---

## What you can do today

A short five-step tour after sign-up shows where everything is: Today, logging food, the meal plan, workouts, and the coach and health reports.

### See your whole day on one screen

Open the app and Today shows what matters right now: your next meal with a one-tap "I ate this", how much of your calories and protein is left, today's workout, water, and a quick check on how rested you feel. Miss a couple of days and it offers an easy restart, not a guilt trip. The app installs on your phone's home screen and reminds you at your own meal and workout times.

### Log a whole day in one sentence

Type or speak something like *"subah 2 idli aur chai, dopahar ko dal chawal, raat ko khichdi"*. RepEat splits it into meals, works out the portions, and shows calories, protein, carbs and fat for each one. English, Hindi and Hinglish all work. You can also scan a packet's barcode or take a photo of your plate.

### Nutrition numbers you can trust

The numbers come from proper food databases first: INDB for Indian dishes, USDA for everyday staples and Open Food Facts for packaged food. Common street food and snacks (samosa, kachori, kadhi, pani puri, vada pav, momos and more) are built from standard piece weights, so they don't depend on a guess. The AI only fills in when a food isn't known at all; those numbers are marked as estimates with a likely range, and the app asks you to check one that looks much higher than a similar food or a portion bigger than usual. A plate of rajma chawal counts as one plate, not a plate of each. Every item shows where its numbers came from, and you can fix anything before saving.

### A meal plan that looks like home food

Your daily plan is made of real Indian dishes that fit your targets, diet (veg, eggetarian, non-veg, Jain), allergies, dislikes and budget. It is built for someone cooking for themselves: each meal is three things at most (roti, dal, sabzi), with one dairy item, and dinner reuses the lunch dal or sabzi, so you cook once and eat twice. Protein still lands within about 10% of your target, because portions grow and plain sides make way for protein instead of piling on extra dishes. Swap any dish, ask for something different, or log a meal straight from the plan. Training in the morning? The day starts with water and a light pre-workout snack and ends with a wind-down before sleep. Rest days drop the pre-workout snack.

- **Grocery list:** the week's shopping, built from your plan and grouped by section of the shop.
- **Fasting and festival modes:** Navratri, Ramadan (sehri and iftar), Ekadashi and Jain Paryushan, each with the right food rules and meal times.
- **Night and rotating shifts:** meal times follow your shift, not a 9 to 5.
- **Food that fits your region and season:** switch on seasonal eating and add your city or state, and the plan prefers what is in season there and leaves out what is hard to find fresh. A Kashmir winter brings haak, nadru and shalgam, not bhindi. Left off, plans use everyday foods found almost anywhere. Staples stay on all year, each season gets simple habits (water and chaach in summer, warm food in winter), and following thandi and garam taseer is an option you can switch on.
- **Vitamins and minerals:** iron, calcium, magnesium, zinc, vitamins A, C, D and B12, and folate for everything you log, as a daily total against the needs for adults (ICMR-NIN 2020), with a note on how many of your foods have that data.
- **Recipes on request:** tap the book icon on any dish in your plan or a treat, or ask for anything, and get the simplest way to cook your portion, with amounts in grams and katori, short steps and the oil in teaspoons, within your diet and allergies.
- **Healthy treat meals:** craving something sweet, a cake, pizza, a burger, tikka or street food? Pick it and get lighter versions like a chocolate protein mug cake, a grilled chicken burger or a paneer roti pizza. Each one fits your diet, allergies and health profile, and once you log it the rest of the day makes room. Two a week is the suggestion.

### PG and hostel mess mode

Nobody knows what the mess will cook tomorrow, but there is always roti and some sabzi or dal. Tell RepEat which meals the mess serves and what you keep on your shelf (milk, eggs, roasted chana, peanuts, bread). It tells you how many roti to take, fills the gaps with your shelf food, and shows what the extras cost. Short on protein? It names the cheapest fix.

### Workouts that pick the best exercise for you

Weekly plans follow ACSM and WHO guidelines for sets, reps and rest, and fit your equipment (full gym, dumbbells or nothing at home), your level, any injuries and how recovered you are. Every training day starts with a proper warm-up.

Every exercise in the library is ranked S, A or B by how well it works for its muscle, and plans always pick the best one you can actually do. A beginner at home gets pike push-ups and backpack squats; someone in a full gym gets hack squats and incline curls. You can filter the library by tier and by the muscle an exercise mainly trains. Every exercise has photos, a body map of the muscles it works, setup, form tips and common mistakes.

Beginners start on machines, cables and simple dumbbell moves that are easy to learn, and move to barbell lifts once the basics are solid. Every exercise shows its full range of motion and how many reps to keep in reserve (RIR), exercises that load the muscle at its stretch are marked, and trained lifters get lengthened partials. The plan names its split (full body, upper/lower, push/pull/legs) and shows the weekly hard sets per muscle against the range that builds muscle at your level. Weight goes up by double progression (more reps first, then more weight), and a deload week is suggested when lifts stall. Beginners train at most four days; extra days they pick become walking and mobility days.

Play a sport? Pick football, cricket, running, badminton, basketball, kabaddi, tennis or swimming, your season and your match day. Gym days add what the sport needs, the other days carry sprints, agility and injury-prevention drills, in season the gym stays short, there is no gym the day before a match and a recovery day after, and match-day meals put the carbs where you need them.

**Running for a time.** Runs 5 km in 30:00 and wants 22:00? Enter your time now and the time you want, for 5 km, 10 km, a half or a full marathon, with 3 to 5 runs a week and an optional race date.

- **Paces:** worked out from your current fitness (Jack Daniels' VDOT): easy, tempo, interval and fast repeats. Training is at today's paces, not goal pace, because running goal pace too early is how runners get hurt.
- **An honest timeline:** how many weeks the gap usually takes, a milestone time every couple of months, and a realistic time for race day when the race is sooner than that.
- **The week:** about 80% easy running, one or two harder sessions (intervals or a tempo run, fartlek for newer runners), a long run on Saturday or Sunday, and two full-body strength days that include calf and hip work, never the day before the long run.
- **Four-week blocks:** three weeks build the running a little at a time, and the fourth is lighter and ends with a time trial. Enter the new time and the paces move up.
- **Food:** long and hard run days get extra calories as carbs, with a light snack before and carbs and protein after.

Someone heavier, older or inactive starts with a six-week foundation phase: walking is the main workout with a daily step target that starts low and grows each week, three short gentle strength sessions (wall push-ups, sit-to-stands from a chair, glute bridges) on non-consecutive days, and moves that get harder only when the easy version feels easy. Steps show on the workout page for everyone, because walking is part of training.

Food starts simple for beginners too: everyday home food, and a protein target that builds up over the first month (80%, then 90%, then the full amount) with calories unchanged.

The plan grows with you. Log your weight and reps and each exercise tells you what to aim for next time: more reps first, then a bit more weight, or a harder version for bodyweight moves. New personal records are celebrated, an easy week is suggested when you stop progressing, and when you're ready the app offers to move you up from beginner to intermediate to advanced. Short on time? A 10, 15 or 20 minute session fits the day.

### Built for desk jobs

Log your daily steps and the app adjusts how active it thinks you are. Short routines for the neck, back, hips and wrists, plus gentle break reminders during work hours, help undo long hours of sitting.

### A private health profile

With your clear permission, you can add conditions like diabetes, thyroid or blood pressure, and the plans become safer for you. You only see options that apply to you, so pregnancy or PCOS never show up for men. All health data is encrypted and deleted along with your account.

### Upload your blood test

Upload a PDF or photo of any lab report: full body checkup, lipid profile, thyroid, HbA1c, vitamin D, B12. RepEat reads the values, you check each one before it's saved, and you can see how they change over time with plain-language explanations. Your meal plan and supplement suggestions take them into account. It never gives a diagnosis.

### Upload your body composition scan

Got an InBody (or similar) scan at the gym? Upload it and RepEat reads your weight, muscle, body fat, visceral fat and the muscle in each arm, leg and your trunk. If one side or one area is behind, the workout plan adds exercises for exactly that, and a weaker arm or leg is trained one side at a time. Your calorie targets use your lean mass, and if the scan doesn't match your goal (trying to bulk with high body fat, say), the app suggests a better goal. You decide.

### Supplements, only what you need

Tell RepEat what you can spend a month and it suggests the bare minimum for your body, diet and training, food first, no brands, nothing to sell. Track what you take, and your meal plan makes room for it at the right time of day. Steroids, hormones, SARMs, fat burners and weight-loss drugs are never listed or tracked.

### Progress you can actually see

A smoothed weight trend that ignores daily water swings, waist and hip measurements, and private progress photos. After a few weeks, RepEat compares what you ate with how your weight moved and suggests a better calorie target, which you can accept or ignore. It points out habits worth a look, writes a short note each week, and lets you mark weddings, festivals or trips as flexible days. Friend challenges and a shareable weekly summary keep it social.

### A coach that can take action

The chat coach sees your plan, targets, workouts and recovery. Ask it to log a meal, add water, swap a dish or start a quick workout, and it shows exactly what will change before anything happens. Paste a restaurant menu and ask "what should I order?" to get the best picks for what's left of your day.

---

## Later

- Full data privacy compliance (DPDP) before opening to the public.
- A paid AI tier that doesn't train on health data.
- Family-style plans and real food prices, so your budget becomes a real limit.

---

## How a user moves through the app

```mermaid
flowchart TD
    A[Landing page] --> B[Sign up]
    B --> C["Onboarding: body, goal, diet, equipment, schedule, mess or shift"]
    C --> D["Five-step welcome tour"]
    D --> E[Today screen]

    E --> F[Log food by typing, speaking, barcode or photo]
    E --> G[Follow the meal plan]
    E --> H[Do the workout and log sets]
    E --> I[Water, steps and recovery check-in]
    E --> J[Ask the coach]

    F --> K[Calories and protein left update]
    G --> K
    H --> L[Next targets and personal records]
    J --> M[Coach logs, swaps or starts a workout after you confirm]

    K --> N[Weekly progress: weight trend, photos, weekly note]
    L --> N
    I --> N
    N --> O[Suggested calorie target or level-up]
    O --> E

    E -.-> P["Health: profile, blood test, body scan, supplements"]
    P --> Q[Review the values and confirm]
    Q --> R[Meal and workout plans update]
    R --> E
```

In words: you sign up, answer a few questions about yourself, get a short tour, and land on Today. Every day you log food, follow the meal plan, train and check in. Every week the app looks at what happened and suggests small changes. Whenever you add health details, a blood test or a body scan, the plans update to match.

---

## Under the hood

| Layer | Stack |
|---|---|
| Frontend | React 19, TypeScript, Vite, MUI, TanStack Query, Zustand, installable PWA with Web Push |
| Backend | FastAPI, Python 3.12, MongoDB, WebSockets, APScheduler |
| AI | Gemini and Groq (Whisper for speech), with validated structured output, rule-based fallbacks, caching and per-user limits |
| Data | INDB, USDA FoodData Central, Open Food Facts, free-exercise-db, Wikimedia Commons |
| Infrastructure | Docker, Render, Vercel, MongoDB Atlas, Cloudflare R2 |

Designed and built end to end by **Dhruv Sharma**: product, backend, frontend, AI integration and deployment.

## License

MIT, see [LICENSE](LICENSE).
