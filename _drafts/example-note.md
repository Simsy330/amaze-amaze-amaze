---
title: Example note
description: One sentence about this note, used in search results and link previews.
tags: [R, tips]
---

This is a draft. Files in `_drafts/` are never published.

To publish a note, save it in `_posts/` with the date at the start of the file name,
for example `_posts/2026-12-01-cleaning-survey-data.md`. The first paragraph becomes
the summary on the Notes page. Publishing the first note also adds Notes to the menu
and switches on the RSS feed.

Preview drafts locally with `bundle exec jekyll serve --drafts`.

## Code example

```r
library(dplyr)

responses |>
  filter(!is.na(salary)) |>
  summarise(median_salary = median(salary), .by = grade)
```
