# amaze-amaze-amaze

Personal portfolio website, built with Jekyll and published with GitHub Pages at
https://simsy330.github.io/amaze-amaze-amaze/

## How it's organised

- `_layouts/default.html`: the shared page frame (head tags, header, menu, footer). Change these once here.
- `_config.yml`: site title, header text, tagline, menu links and the site address.
- `index.html`, `about.html`, `project.html`, `404.html`: page content only. The block between the `---` lines at the top sets each page's title and description.
- `_projects/`: one Markdown file per project. Each becomes a card on the Projects page and its own page. To add a project, copy an existing file and edit the details at the top. Screenshots go in `assets/projects/`.
- `_layouts/project.html`: the frame for individual project pages.
- `theme.css`: all styling, including dark mode and the light/dark toggle.
- `.github/workflows/check-site.yml`: on every pull request into `main`, builds the site, checks for broken links and runs Lighthouse (accessibility below 90 fails; performance, best practices and SEO show warnings). Settings in `lighthouserc.json`.
- `scripts/screenshot_dashboards.py`: screenshots each project's live dashboard into `assets/projects/<project>.png`, which the site then uses automatically. Run it locally (`pip install playwright`, then `python scripts/screenshot_dashboards.py --channel chrome`), or from the Actions tab with **Dashboard screenshots > Run workflow**, which opens a pull request into `dev` for you to review.
- Printing any page gives a clean, light layout without the menu or buttons.
- `favicon.svg`, `photo.jpg`: site icon and profile photo.

## Workflow

Work on the `dev` branch, then merge into `main`. GitHub Pages rebuilds the live site from `main`.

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
