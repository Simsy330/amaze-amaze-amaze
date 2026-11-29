# amaze-amaze-amaze

Personal portfolio website, built with Jekyll and published with GitHub Pages at
https://simsy330.github.io/amaze-amaze-amaze/

## How it's organised

- `_layouts/default.html`: the shared page frame (head tags, header, menu, footer). Change these once here.
- `_config.yml`: site title, header text, tagline, menu links and the site address.
- `index.html`, `about.html`, `project.html`, `404.html`: page content only. The block between the `---` lines at the top sets each page's title and description.
- `theme.css`: all styling, including dark mode.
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
