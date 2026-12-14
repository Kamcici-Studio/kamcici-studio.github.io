#!/usr/bin/env python3
"""Builds the studio site (python3 build.py): the home page and, for each app in APPS, /<slug>/,
/<slug>/support/ and /<slug>/privacy/ from the page bodies in src/<slug>/{index,support,privacy}.html.

A body may use {{store}} (the App Store button, or "Coming soon" while the app is not live), {{shots}}
(the screenshot row) and {{worlds}} (Town Blocks' islands). Never touched here: townblocks/ota/
(written by the game repo's tools/ota-publish.sh) and app-ads.txt (AdMob reads it at the root).

Images come from the game repo and are committed as WebP: store screenshots (en-US/1320, the caption
card cropped off, 540 px wide), the climb islands (game/ui/climb, 280 px), the harbour landmark
(game/sprites/harbour/landmark.png) and the app icon (game/icon.png, the App Store icon: 160 px WebP,
256 px PNG at img/townblocks.png)."""
import os, hashlib

# At launch, flip this to True: every "Coming soon to the App Store" becomes the store link,
# and the Town Blocks pages get Safari's Smart App Banner.
TOWNBLOCKS_LIVE = False

SITE = "https://kamcici-studio.github.io"
EMAIL = "kamcicistudio@gmail.com"
APPS = {
  "townblocks": dict(
    name="Town Blocks", tagline="A cozy block puzzle that builds a town.",
    icon="/img/icon-townblocks.webp", accent="#c26b45", accent_dark="#e48c63",
    store="https://apps.apple.com/app/id6843376541", app_id="6843376541", live=TOWNBLOCKS_LIVE,
    shots=[("board", "Clear lines, build a town"), ("no-lives", "No lives, no timers"),
           ("stars", "Win stars, build it up"), ("floors", "Every floor counts"),
           ("today", "A new puzzle every day"), ("worlds", "Sail to new worlds")],
    worlds=[("harbour", "Sunlit Harbour"), ("canal", "Lantern Lanes"), ("reef", "Pearl Reef"),
            ("valley", "Apricot Valley"), ("sky", "Cloudroot Isles"), ("alpine", "Larch Lake"),
            ("cove", "Cloudberry Cove")]),
}
STORE_APPS = [  # live apps whose pages live on their own sites
  dict(name="DoluMu", tagline="Hourly crowd forecasts for Istanbul's public transport.", icon="/img/icon-dolumu.webp",
       url="https://apps.apple.com/app/dolumu/id6818745436"),
  dict(name="Handlez", tagline="A companion for fantasy basketball managers.", icon="/img/icon-handlez.webp",
       url="https://apps.apple.com/app/handlez-fantasy-basketball/id6788372955"),
]
VER = hashlib.md5(open("style.css", "rb").read()).hexdigest()[:8]  # cache-bust when the CSS changes
TABS = [("index", "Overview", ""), ("support", "Support", "support/"), ("privacy", "Privacy", "privacy/")]


def store(a, cls="store"):
    if a["live"]:
        return f'<a class="{cls}" href="{a["store"]}">Get it on the App Store <span aria-hidden="true">↗</span></a>'
    return f'<span class="{cls} soon"><i aria-hidden="true"></i>Coming soon to the App Store</span>'


def shots(a):
    figs = "".join(
        f'<figure><img src="/img/townblocks/shot-{k}.webp" width="540" height="928" alt="{a["name"]}: {c.lower()}" '
        f'loading="lazy" decoding="async"><figcaption>{c}</figcaption></figure>'
        for k, c in a["shots"])
    return f'<div class="shots" tabindex="0" aria-label="Screenshots">{figs}</div>'


def worlds(a):
    items = "".join(
        f'<li style="--i:{i}"><img src="/img/townblocks/isle-{k}.webp" width="280" height="305" alt="" '
        f'loading="lazy" decoding="async"><span>{n}</span></li>' for i, (k, n) in enumerate(a["worlds"]))
    return f'<ul class="worlds">{items}</ul>'


def fill(body, a):
    return body.replace("{{store}}", store(a)).replace("{{shots}}", shots(a)).replace("{{worlds}}", worlds(a))


def page(title, body, path, desc, app=None, extra_head=""):
    # Studio pages use the Plum accent from style.css; an app page brings its own (Town Blocks: terracotta).
    look = f' style="--app-accent:{app["accent"]};--app-accent-dark:{app["accent_dark"]}"' if app else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f3f1f2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#171218" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="{SITE}{path}"><link rel="icon" href="/img/favicon.svg">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/img/og.jpg"><meta name="twitter:card" content="summary_large_image">
{extra_head}<link rel="stylesheet" href="/style.css?v={VER}"></head>
<body{look}>
<header class="bar wrap"><a class="name" href="/">Kamcici Studio</a>
<nav><a href="/#games">Games</a><a href="/#apps">Apps</a><a href="/#contact">Contact</a></nav></header>
<main>
{body}
</main>
<footer class="wrap"><span>© 2026 Kamcici Studio</span>
<nav><a href="/townblocks/support/">Town Blocks support</a><a href="/townblocks/privacy/">Privacy</a><a href="mailto:{EMAIL}">{EMAIL}</a></nav></footer>
</body></html>
"""


def write(path, html):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w").write(html)


# ---- home ----
tb = APPS["townblocks"]
others = "".join(
    f'<li><a href="{a["url"]}"><img src="{a["icon"]}" width="160" height="160" alt="" loading="lazy">'
    f'<div><b>{a["name"]}</b><span>{a["tagline"]}</span></div><em>App Store <span aria-hidden="true">↗</span></em></a></li>'
    for a in STORE_APPS)
home = f"""<section class="intro wrap">
<h1>Cozy games and small, useful apps.</h1>
<p>Kamcici Studio is a one-person studio in Istanbul. I make games you can settle into and apps that do one job well, and I take my time over the details.</p>
</section>

<section class="wrap" id="games">
<article class="feature">
<div class="feature-text">
<img class="feature-icon" src="{tb["icon"]}" width="160" height="160" alt="">
<h2>Town Blocks</h2>
<p class="lead">A cozy block puzzle that builds a town. Clear lines on an 8×8 board and every building on them pays toward the level. Win stars, spend them on a sunny harbour town house by house, then take the ferry to the next world.</p>
<ul class="facts"><li>No lives, no timers</li><li>A new board every day</li><li>Plays offline</li></ul>
<div class="cta">{store(tb)}<a class="more" href="/townblocks/">About the game <span aria-hidden="true">→</span></a></div>
</div>
<img class="feature-art" src="/img/townblocks/lighthouse.webp" width="640" height="725" alt="The lighthouse of Sunlit Harbour, the first town you build" fetchpriority="high">
</article>
{shots(tb)}
<h3 class="sub">Where the ferry sails</h3>
{worlds(tb)}
</section>

<section class="wrap" id="apps"><div class="col">
<h2 class="label">Apps</h2>
<ul class="apps">{others}</ul>
</div></section>

<section class="wrap hello" id="contact"><div class="col">
<h2>Say hello</h2>
<p>Questions, bugs, ideas or press: write any time. I read every message.</p>
<a class="button" href="mailto:{EMAIL}">{EMAIL}</a>
</div></section>"""
write("index.html", page("Kamcici Studio", home, "/",
                         "Kamcici Studio is a one-person studio making cozy games and small, useful apps."))

# ---- app pages ----
for slug, a in APPS.items():
    banner = f'<meta name="apple-itunes-app" content="app-id={a["app_id"]}">\n' if a["live"] else ""
    for key, label, sub in TABS:
        src = f"src/{slug}/{key}.html"
        if not os.path.exists(src):
            continue
        tabs = "".join(f'<a href="/{slug}/{s}"{" aria-current=page" if k == key else ""}>{l}</a>'
                       for k, l, s in TABS if os.path.exists(f"src/{slug}/{k}.html"))
        head = (f'<div class="app-head"><img src="{a["icon"]}" width="160" height="160" alt="">'
                f'<div><h1>{a["name"]}</h1><p>{a["tagline"]}</p></div></div>')
        body = (f'<div class="wrap narrow">{head}<nav class="tabs">{tabs}</nav>'
                f'<article class="prose">{fill(open(src).read(), a)}</article></div>')
        title = a["name"] if key == "index" else f'{a["name"]} — {label}'
        write(f"{slug}/{sub}index.html", page(title, body, f"/{slug}/{sub}", a["tagline"], a, banner))
print("built")
