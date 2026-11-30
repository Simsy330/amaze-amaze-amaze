---
title: Finance Analytics
order: 1
summary: "A personal finance dashboard that brings every account into one place, tracking spending, income and savings over time and flagging anything unusual."
description: "Finance Analytics: an R Shiny dashboard by Matthew Sims that combines several bank, savings and investment accounts to track spending, income and savings, with trend projections and anomaly detection."
tools: [R, Shiny, bslib, plotly, DT]
live_url: https://simsy330.shinyapps.io/finance_analytics/
code_url:                  # TODO: link to the GitHub repo, or leave blank to hide the button
screenshot:                # Optional: set to override the automatic screenshot (assets/projects/finance-analytics.png)
stats:
  - value: "7"
    label: Accounts combined
  - value: "10"
    label: Spending categories
  - value: "5"
    label: Linked views
---

<!--
  Drafted from the live dashboard. Please check:
  - Where the data comes from (bank exports? an API?) and how often it refreshes.
  - Why you built it, and anything it has changed for you (for "Result" below).
-->

### The problem

Money was spread across a current account, several savings pots, a Cash ISA, an investment
account and shared expenses on Splitwise. Each app shows its own transactions, but none of them
answers the questions that matter month to month: where is the money going, is this month
normal, and am I actually saving?

### Approach

I combined the transactions from all seven accounts into one dataset, sorted spending into ten
categories, and built a Shiny dashboard around five views:

- **Overview:** headline totals for spending, income, savings and savings rate, with monthly
  spending stacked by category against income, and month-end balances across every account.
- **Spending:** how this month is tracking against a typical month (the median of the last six),
  a period-on-period comparison of what changed, and a drill-down into any category.
- **Merchants:** the biggest merchants over the period, plus automatic detection of regular
  payments: the same amount paid in three or more months.
- **Accounts:** balances per account and a searchable table of every transaction.
- **Outlook:** monthly savings with a straight-line trend projected from complete months, and
  unusually large payments flagged when they're more than two standard deviations above the
  usual for their category.

Every view responds to the same filters: a date range (from this month up to all time, or a
custom period), categories, a merchant search, and an option to leave out rent and bills.

A few details that keep the numbers honest: partial months are clearly labelled, "typical"
uses the median so one big month doesn't skew it, and investment figures count money paid in
while ignoring capital gains and dividends.

### Result

One place to see the whole picture: a quick monthly check-in shows whether spending is on
track, which subscriptions are still running, and how savings are trending.
