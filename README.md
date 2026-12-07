# Shiro’s portfolio

A static portfolio for Ksheeraja K S, with dashboards, data quality projects, applied AI case studies and an earlier engineering project. The site runs on plain HTML, CSS and a small project filter. Project pages link to the source files and reports on GitHub.

## Preview

Open `index.html` in a browser, or serve the folder with Python.

```sh
python -m http.server 8000
```

## Edit

- Update the biography, links, projects or skills in `content.json`.
- Run `python build.py` to regenerate the homepage and project pages.
- Commit the updated content and generated pages. Style changes go in `assets/site.css`.

The generator uses Python’s standard library. The committed HTML is ready to serve directly.

## Publish with GitHub Pages

Use the `kshero18.github.io` repository to publish at `https://kshero18.github.io`. In **Settings → Pages**, choose **Deploy from a branch**, then select **main** and **/(root)**. GitHub Pages serves the committed pages and assets. The `.nojekyll` file skips Jekyll processing.

## Assets

Dashboard previews are from the linked portfolio projects. The Adelaide Metro image is an earlier Power BI export and retains its map credits. The Manrope font is distributed under the [SIL Open Font License](assets/fonts/Manrope-OFL.txt).
