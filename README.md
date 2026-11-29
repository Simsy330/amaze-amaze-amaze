# amaze-amaze-amaze

Personal portfolio website: a small static site in plain HTML and CSS, with no build step or dependencies.

## Pages

- `index.html`: home page with a short introduction
- `about.html`: background, experience and contact links
- `project.html`: embedded live Shiny dashboards (hosted on shinyapps.io)

All pages share `theme.css`. `photo.jpg` is the profile photo on the About page.

## Running locally

Open `index.html` in a browser, or serve the folder:

```
python -m http.server 8000
```

then visit http://localhost:8000.
