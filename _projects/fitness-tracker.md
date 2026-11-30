---
title: Fitness Tracker
order: 2
summary: "A body-composition dashboard that tracks weight, body fat and muscle over time and projects when I'll reach a target, using a fitted trend."
description: "Fitness Tracker: an R Shiny dashboard by Matthew Sims that tracks nine body-composition measures, fits trends and projects the date, weight and fat-free mass at a chosen body-fat target."
tools: [R, Shiny, bslib, plotly]
live_url: https://simsy330.shinyapps.io/health_tracker/
code_url:                  # TODO: link to the GitHub repo, or leave blank to hide the button
screenshot:                # Optional: set to override the automatic screenshot (assets/projects/fitness-tracker.png)
stats:
  - value: "9"
    label: Body measures tracked
  - value: "4"
    label: Linked views
---

<!--
  Drafted from the live dashboard. Please check:
  - Where the readings come from (a smart scale? which app or export?).
  - The Nutrition tab currently shows an error and "NA kcal", and readings stop in
    early April 2026: worth fixing or refreshing before sharing the link.
  - Why you built it, and anything it has changed for you (for "Result" below).
-->

### The problem

Regular body-composition readings produce a lot of numbers: weight, body fat, visceral fat,
muscle mass, fat-free mass, body water, protein, BMR and BMI. Day to day they're noisy, so it's hard to tell
whether things are genuinely improving, or how long a goal will realistically take.

### Approach

I built a Shiny dashboard around four views:

- **Tracker:** the latest value of all nine measures, each colour-coded by whether it's moving
  in the right direction since the previous reading.
- **Overview:** weight, body fat and muscle mass over any chosen time range.
- **Trends:** a linear trend fitted to body-fat readings. Choose a target body-fat percentage
  and it projects the date you'd reach it, plus the expected weight and fat-free mass at that
  point, drawn on the same chart as the readings.
- **Nutrition:** daily calorie and protein targets compared with seven-day averages and an
  estimated TDEE (total daily energy expenditure).

Focusing on fitted trends and rolling averages rather than single readings smooths out the
daily noise, so the dashboard answers "is this working?" rather than "what did I weigh today?".

### Result

A clear, honest view of progress towards a goal, with a realistic timeline that updates as new
readings come in.
