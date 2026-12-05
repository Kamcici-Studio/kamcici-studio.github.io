#!/usr/bin/env python3
"""Builds the studio site from src/ (python3 build.py). Each app: src/<app>/{index,support,privacy}.html
hold only the page body; APPS gives the head (name, tagline, icon, accent). Home lists APPS + STORE_APPS."""
import os, hashlib
APPS = {
  "townblocks": dict(name="Town Blocks", tagline="A cozy block puzzle that builds a clay harbour town.",
                     icon="/img/townblocks.png", accent="#c26b45", status="Coming soon"),
}
STORE_APPS = [  # live apps whose pages live on their own sites
  dict(name="DoluMu", tagline="Hourly crowd forecasts for Istanbul.", icon="/img/dolumu.png",
       url="https://apps.apple.com/app/dolumu/id6818745436"),
  dict(name="Handlez Fantasy Basketball", tagline="A companion for fantasy basketball managers.", icon="/img/handlez.png",
       url="https://apps.apple.com/app/handlez-fantasy-basketball/id6788372955"),
]
EMAIL = "kamcicistudio@gmail.com"
VER = hashlib.md5(open("style.css","rb").read()).hexdigest()[:8]  # cache-bust when the CSS changes
TABS = [("index", "Overview", ""), ("support", "Support", "support/"), ("privacy", "Privacy", "privacy/")]

def page(title, body, accent="#1d1b18", desc=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="color-scheme" content="light dark">
<link rel="icon" href="/img/favicon.svg"><link rel="stylesheet" href="/style.css?v={VER}"></head>
<body style="--accent:{accent}"><div class="wrap">
<header class="bar"><a class="mark" href="/"><i></i>Kamcici Studio</a><nav><a href="mailto:{EMAIL}">Contact</a></nav></header>
<main>
{body}
</main>
<footer><span>© 2026 Kamcici Studio</span><a href="mailto:{EMAIL}">{EMAIL}</a></footer>
</div></body></html>
"""

def write(path, html):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w").write(html)

rows = []
for slug, a in APPS.items():
    rows.append(f'<li><a href="/{slug}/"><img src="{a["icon"]}" alt=""><div><b>{a["name"]}</b><span>{a["tagline"]}</span></div><em>{a["status"]}</em></a></li>')
for a in STORE_APPS:
    rows.append(f'<li><a href="{a["url"]}"><img src="{a["icon"]}" alt=""><div><b>{a["name"]}</b><span>{a["tagline"]}</span></div><em>App Store ↗</em></a></li>')
home = f"""<section class="hero"><h1>Small apps,<br>made with care.</h1>
<p>Kamcici Studio is an independent, one-person studio making games and apps for iPhone.</p></section>
<p class="label">Apps</p>
<ul class="apps">{"".join(rows)}</ul>"""
write("index.html", page("Kamcici Studio", home, desc="Kamcici Studio makes small games and apps for iPhone."))

for slug, a in APPS.items():
    for key, label, sub in TABS:
        src = f"src/{slug}/{key}.html"
        if not os.path.exists(src):
            continue
        tabs = "".join(f'<a href="/{slug}/{s}"{" aria-current=page" if k == key else ""}>{l}</a>'
                       for k, l, s in TABS if os.path.exists(f"src/{slug}/{k}.html"))
        head = f'<div class="app-head"><img src="{a["icon"]}" alt=""><div><h1>{a["name"]}</h1><p>{a["tagline"]}</p></div></div>'
        body = f'{head}<nav class="tabs">{tabs}</nav><article class="prose">{open(src).read()}</article>'
        title = a["name"] if key == "index" else f'{a["name"]} — {label}'
        write(f"{slug}/{sub}index.html", page(title, body, a["accent"], a["tagline"]))
print("built")
