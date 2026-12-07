"""Build the portfolio's static HTML pages from content.json."""

import json
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FILTERS = (
    ("all", "All projects"),
    ("dashboards", "Dashboards"),
    ("data-quality", "Data quality"),
    ("applied-ai", "Applied AI"),
)


def external_link(label, url, class_name=""):
    return (
        f'<a class="{class_name}" href="{escape(url, quote=True)}">'
        f'{escape(label)} <span aria-hidden="true">↗</span></a>'
    )


def project_path(project, prefix=""):
    return f'{prefix}projects/{project["slug"]}/index.html'


def image_markup(visual, prefix="", *, eager=False):
    loading = "eager" if eager else "lazy"
    return (
        f'<img src="{prefix}assets/images/{escape(visual["image"], quote=True)}" '
        f'alt="{escape(visual["alt"], quote=True)}" width="{visual["width"]}" '
        f'height="{visual["height"]}" loading="{loading}" decoding="async">'
    )


def graphic(visual, prefix="", *, eager=False):
    kind = visual["kind"]
    if kind == "image":
        name = escape(visual["image"].removesuffix(".webp"), quote=True)
        return f'<div class="visual visual-image visual-{name}">{image_markup(visual, prefix, eager=eager)}</div>'

    theme = escape(visual["theme"], quote=True)
    label = escape(visual["label"])
    if kind == "bars":
        rows = []
        for name, value, display in visual["rows"]:
            width = value / visual["scale"] * 100
            rows.append(f"""
            <div class="bar-row">
              <span>{escape(name)}</span><strong>{escape(display)}</strong>
              <div class="bar-track" aria-hidden="true"><i style="--fill: {width:.1f}%"></i></div>
            </div>""")
        body = '<div class="bar-chart">' + "".join(rows) + '</div>'
    elif kind == "flow":
        body = '<ol class="flow-list">' + "".join(
            f'<li>{escape(step)}</li>' for step in visual["steps"]
        ) + '</ol>'
    else:
        raise ValueError(f"Unknown project visual: {kind}")

    return f'<div class="visual visual-{kind} theme-{theme}"><p>{label}</p>{body}</div>'


def skills(project, limit=None):
    labels = "".join(f'<li>{escape(skill)}</li>' for skill in project["skills"][:limit])
    return '<ul class="skills" aria-label="Skills used">' + labels + '</ul>'


def page(profile, title, description, content, prefix="", *, home=False):
    name = escape(profile["name"])
    full_name = escape(profile["fullName"])
    home_link = prefix + "index.html"
    script = '<script src="assets/site.js" defer></script>' if home else ""
    return f"""<!doctype html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f5f5ee">
  <meta name="description" content="{escape(description, quote=True)}">
  <meta property="og:title" content="{escape(title, quote=True)}">
  <meta property="og:description" content="{escape(description, quote=True)}">
  <meta property="og:type" content="website">
  <title>{escape(title)}</title>
  <link rel="icon" href="{prefix}assets/favicon.png" type="image/png">
  <link rel="stylesheet" href="{prefix}assets/site.css">
  {script}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="shell header-inner">
      <a class="brand" href="{home_link}" aria-label="{name} — portfolio home">
        <span class="monogram" aria-hidden="true">SK</span>
        <span>{name}<span class="brand-subtitle">Portfolio</span></span>
      </a>
      <nav aria-label="Main">
        <a href="{home_link}#projects">Projects</a>
        <a href="{home_link}#about">About</a>
        {external_link("GitHub", profile["github"], "nav-github")}
      </nav>
    </div>
  </header>
  <main id="main">
    {content}
  </main>
  <footer class="site-footer">
    <div class="shell footer-inner">
      <div><strong>{name}</strong><p>{full_name} · {escape(profile["location"])}</p></div>
      <div class="footer-links">
        {external_link("LinkedIn", profile["linkedin"])}
        {external_link("GitHub", profile["github"])}
      </div>
    </div>
  </footer>
</body>
</html>
"""


def card(project, *, eager=False):
    categories = " ".join(project["categories"])
    return f"""
    <article class="project-card" data-project data-categories="{escape(categories, quote=True)}">
      {graphic(project["visual"], eager=eager)}
      <div class="card-copy">
        <p class="label">{escape(project["type"])}</p>
        <h3><a href="{project_path(project)}">{escape(project["title"])}</a></h3>
        <p class="card-summary">{escape(project["summary"])}</p>
        {skills(project, 3)}
      </div>
    </article>"""


def home_page(data):
    profile = data["profile"]
    featured = data["featured"]
    featured_project = next(project for project in data["projects"] if project["slug"] == featured["project"])
    filters = "\n".join(
        f'<button type="button" data-filter="{key}" aria-pressed="{str(key == "all").lower()}">{label}</button>'
        for key, label in FILTERS
    )
    education = "\n".join(
        f"<li><strong>{escape(programme)}</strong><span>{escape(university)} · {escape(year)}</span></li>"
        for programme, university, year in profile["education"]
    )
    cards = "\n".join(card(project, eager=index < 3) for index, project in enumerate(data["projects"]))
    content = f"""
    <section class="shell hero" aria-labelledby="hero-title">
      <div class="hero-copy">
        <p class="label location"><span aria-hidden="true"></span>{escape(profile["location"])}</p>
        <h1 id="hero-title">Data analytics <span>&amp; applied AI.</span></h1>
        <p class="intro">{escape(profile["intro"])}</p>
        <div class="hero-links">
          <a class="button" href="#projects">Explore projects <span aria-hidden="true">↓</span></a>
          {external_link("LinkedIn", profile["linkedin"], "text-link")}
        </div>
      </div>
      <a class="feature" href="{project_path(featured_project)}">
        <p class="label">Featured dashboard</p>
        <h2>{escape(featured["title"])}</h2>
        <div class="feature-image">{image_markup(featured["visual"], eager=True)}</div>
        <span class="feature-cta">Read the case study <span aria-hidden="true">↗</span></span>
      </a>
    </section>
    <section class="shell projects-section" id="projects" aria-labelledby="projects-title">
      <div class="section-heading">
        <h2 id="projects-title">Projects</h2>
        <div class="filters" role="group" aria-label="Filter projects" data-filters hidden>
          {filters}
        </div>
      </div>
      <p class="sr-only" role="status" data-count></p>
      <div class="project-grid">{cards}
      </div>
    </section>
    <section class="shell about-section" id="about" aria-labelledby="about-title">
      <div>
        <p class="label">{escape(profile["fullName"])}</p>
        <h2 id="about-title">About {escape(profile["name"])}</h2>
        <p>{escape(profile["about"])}</p>
      </div>
      <div>
        <h3>Education</h3>
        <ul class="education-list">{education}</ul>
      </div>
    </section>"""
    return page(profile, f'{profile["name"]} | Data analytics and applied AI', profile["intro"], content, home=True)


def detail_page(profile, project, next_project):
    prefix = "../../"
    links = "\n".join(
        external_link(label, url, "button" if index == 0 else "secondary-button")
        for index, (label, url) in enumerate(project["links"])
    )
    actions = f'<div class="detail-links" aria-label="Project resources">{links}</div>' if links else ""
    metrics = "".join(
        f'<div class="metric"><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
        for value, label in project.get("metrics", [])
    )
    summary = f'<dl class="metrics">{metrics}</dl>' if metrics else ""
    sections = "\n".join(
        f'<section><h2>{escape(title)}</h2><p>{escape(body)}</p></section>'
        for title, body in project["sections"]
    )
    figures = "\n".join(
        f'<figure><img src="{prefix}assets/images/{escape(asset, quote=True)}" alt="{escape(alt, quote=True)}" '
        f'loading="lazy"><figcaption>{escape(caption)}</figcaption></figure>'
        for asset, alt, caption in project.get("figures", [])
    )
    gallery = f'<div class="detail-gallery" aria-label="More dashboard views">{figures}</div>' if figures else ""
    content = f"""
    <article class="shell detail">
      <a class="back-link" href="{prefix}index.html#projects"><span aria-hidden="true">←</span> All projects</a>
      <header class="detail-header">
        <p class="label">{escape(project["type"])}</p>
        <h1>{escape(project["title"])}</h1>
        <p class="detail-summary">{escape(project["summary"])}</p>
        {skills(project)}
        {actions}
      </header>
      {graphic(project["visual"], prefix, eager=True)}
      {summary}
      <div class="detail-body">{sections}
      </div>
      {gallery}
      <nav class="next-project" aria-label="Next project">
        <a href="{project_path(next_project, prefix)}">
          <span class="label">Next project</span>
          <strong>{escape(next_project["title"])}</strong>
          <span class="next-arrow" aria-hidden="true">→</span>
        </a>
      </nav>
    </article>"""
    return page(profile, f'{project["title"]} | {profile["name"]}', project["summary"], content, prefix)


def main():
    data = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
    projects = data["projects"]
    (ROOT / "index.html").write_text(home_page(data), encoding="utf-8")
    for index, project in enumerate(projects):
        destination = ROOT / project_path(project)
        destination.parent.mkdir(parents=True, exist_ok=True)
        following = projects[(index + 1) % len(projects)]
        destination.write_text(detail_page(data["profile"], project, following), encoding="utf-8")


if __name__ == "__main__":
    main()
