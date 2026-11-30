# amaze-amaze-amaze

Personal portfolio website, built with Jekyll and published with GitHub Pages at
https://simsy330.github.io/amaze-amaze-amaze/

## How it's organised

- `_layouts/default.html`: the shared page frame (head tags, header, menu, footer). Change these once here.
- `_config.yml`: site title, header text, tagline, menu links and the site address.
- `index.html`, `about.html`, `project.html`, `cv.html`, `explore.html`, `uses.html`, `accessibility.html`, `privacy.html`, `404.html`: page content only. The block between the `---` lines at the top sets each page's title and description.
- `_projects/`: one Markdown file per project. Each becomes a card on the Projects page and its own page. To add a project, copy an existing file and edit the details at the top. Each file follows a case-study outline (problem, approach, result) and can show optional headline numbers (`stats:`). Screenshots go in `assets/projects/`.
- `_layouts/project.html`: the frame for individual project pages. Each project page lists related projects (sharing a tool) and has a reading progress bar and back-to-top button; the Projects page can be filtered by tool.
- `_data/cv.yml`: your CV in one file: headline, roles, education, skills and volunteering. It feeds the CV page (`cv.html`, which prints as a clean PDF), the Skills and Career sections on the About page, and the profile data search engines read. Fill in the dates marked `TODO`; blank fields are simply left out.
- `_posts/`: notes (blog posts), one Markdown file each, named `YYYY-MM-DD-title.md`. The first published note adds **Notes** to the menu and switches on the RSS feed (`feed.xml`). `_drafts/example-note.md` shows the format; drafts are never published (preview them with `bundle exec jekyll serve --drafts`).
- `assets/share/`: link-preview images, one per page, used automatically in LinkedIn/Slack/X previews. After adding or renaming pages, rebuild them: `bundle exec jekyll build`, then `python scripts/make_share_images.py --channel chrome`.
- `theme.css`: all styling, including dark mode and the light/dark toggle.
- `.github/workflows/check-site.yml`: on every pull request into `main` or `dev`, builds the site, checks for broken links and runs Lighthouse (accessibility below 90 fails; performance, best practices and SEO show warnings). Settings in `lighthouserc.json`.
- `scripts/screenshot_dashboards.py`: screenshots each project's live dashboard into `assets/projects/<project>.png`, which the site then uses automatically. Run it locally (`pip install playwright`, then `python scripts/screenshot_dashboards.py --channel chrome`), or from the Actions tab with **Dashboard screenshots > Run workflow**, which opens a pull request into `dev` for you to review.
- `scripts/make_thumbnails.py`: makes 480/960/1280px WebP copies of the project screenshots, which pages load instead of the full PNGs (about a third of the size). The screenshot script runs it automatically.
- `scripts/check_dashboards.py` and `.github/workflows/dashboard-health.yml`: every Monday, opens each live dashboard, clicks through every tab and looks for Shiny errors. If it finds any, it opens a GitHub issue labelled `dashboard-health` (or comments on the open one). Run it any time from Actions > **Dashboard health** > Run workflow.
- `scripts/make_cv_pdf.py` and `.github/workflows/cv-pdf.yml`: rebuild `assets/cv.pdf` from the CV page whenever the CV changes on `dev`, and commit it back to `dev`. The CV page's **Download PDF** button links to it. To make it locally, run the preview, then `python scripts/make_cv_pdf.py --channel chrome`.
- `explore.html`, `assets/js/explore.js` and `_data/cpi.json`: the interactive UK inflation chart and "worth today" calculator, drawn in plain JavaScript and SVG. ONS publishes new figures monthly; refresh the data with `python scripts/fetch_inflation.py` (no extra packages needed), then commit `_data/cpi.json`.
- Footer links (Uses, Accessibility, Privacy) are set under `footer_links` in `_config.yml`.
- Python scripts need `pip install playwright pillow`; shared helpers are in `scripts/dashboards.py`.
- Printing any page gives a clean, light layout without the menu or buttons.
- `favicon.svg`, `photo.jpg`: site icon and profile photo.

## Workflow

Work on the `dev` branch, then merge into `main`. GitHub Pages rebuilds the live site from `main`.

Dependabot (`.github/dependabot.yml`) opens a pull request into `dev` once a month when the Jekyll gems or GitHub Actions have updates.

## Previewing locally

Needs Ruby (with DevKit) and Bundler. The first time:

```
bundle install
```

Then:

```
bundle exec jekyll serve --port 8765
```

and visit http://localhost:8765/amaze-amaze-amaze/. Pages rebuild automatically when you save.
