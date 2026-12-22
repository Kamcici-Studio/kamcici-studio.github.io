#!/usr/bin/env python3
"""Builds the studio site (python3 build.py): the home page in English and Turkish and, for each app in APPS, /<slug>/,
/<slug>/support/ and /<slug>/privacy/ from the page bodies in src/<slug>/{index,support,privacy}.html.
An app with a "tr" entry also gets the same pages in Turkish at /<slug>/tr/..., from src/<slug>/tr/.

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
            ("cove", "Cloudberry Cove")],
    tr=dict(tagline="Bloklarla kendi kasabanızı kurduğunuz bir bulmaca oyunu.",
            shots=["Satır ve sütunları tamamlayın", "Can sistemi ve süre sayacı yok", "Yıldızlarla evler inşa edin",
                   "Her kat sizi hedefe yaklaştırır", "Her gün yeni bir bulmaca", "Vapurla yeni dünyalara geçin"],
            worlds=["Güneşli Liman", "Fenerli Sokaklar", "İnci Resifi", "Kayısı Vadisi", "Bulut Adaları",
                    "Çamlı Göl", "Böğürtlen Koyu"])),
  "dolumu": dict(  # accent: the red of its icon (the app's own light and dark signal colour)
    name="DoluMu", tagline="Hourly crowd forecasts for Istanbul's public transport.",
    icon="/img/icon-dolumu.webp", accent="#d6281f", accent_dark="#f26454",
    store="https://apps.apple.com/app/dolumu/id6818745436", app_id="6818745436", live=True,
    tr=dict(tagline="İstanbul’da toplu taşıma hatları için saatlik yoğunluk tahminleri.")),
}
STORE_APPS = [  # live apps with their own paid domain: the studio site only links to them
  dict(name="Handlez", tagline="A companion for fantasy basketball managers.", icon="/img/icon-handlez.webp",
       tr=dict(tagline="Fantezi basketbol takımınızı yönetmenize yardımcı olur."),
       url="https://apps.apple.com/app/handlez-fantasy-basketball/id6788372955"),
]
VER = hashlib.md5(open("style.css", "rb").read()).hexdigest()[:8]  # cache-bust when the CSS changes
TABS = [("index", ""), ("support", "support/"), ("privacy", "privacy/")]
TEXT = {
  "en": dict(index="Overview", support="Support", privacy="Privacy", games="Games", apps="Apps", contact="Contact",
             store="Get it on the App Store", soon="Coming soon to the App Store", switch="Türkçe", shots="Screenshots"),
  "tr": dict(index="Hakkında", support="Destek", privacy="Gizlilik", games="Oyunlar", apps="Uygulamalar", contact="İletişim",
             store="App Store’dan indirin", soon="Yakında App Store’da", switch="English", shots="Ekran görüntüleri"),
}


def store(a, lang="en", cls="store"):
    if a["live"]:
        return f'<a class="{cls}" href="{a["store"]}">{TEXT[lang]["store"]} <span aria-hidden="true">↗</span></a>'
    return f'<span class="{cls} soon"><i aria-hidden="true"></i>{TEXT[lang]["soon"]}</span>'


def labels(a, key, lang):
    if lang == "en":
        return a[key]
    return zip((k for k, _ in a[key]), a[lang][key], strict=True)


def shots(a, lang):
    figs = "".join(
        f'<figure><img src="/img/townblocks/shot-{k}.webp" width="540" height="928" alt="{a["name"]}: {c.lower() if lang == "en" else c}" '
        f'loading="lazy" decoding="async"><figcaption>{c}</figcaption></figure>'
        for k, c in labels(a, "shots", lang))
    return f'<div class="shots" tabindex="0" aria-label="{TEXT[lang]["shots"]}">{figs}</div>'


def worlds(a, lang):
    items = "".join(
        f'<li style="--i:{i}"><img src="/img/townblocks/isle-{k}.webp" width="280" height="305" alt="" '
        f'loading="lazy" decoding="async"><span>{n}</span></li>' for i, (k, n) in enumerate(labels(a, "worlds", lang)))
    return f'<ul class="worlds">{items}</ul>'


def fill(body, a, lang):
    for name, part in (("store", lambda: store(a, lang)), ("shots", lambda: shots(a, lang)), ("worlds", lambda: worlds(a, lang))):
        if "{{" + name + "}}" in body:
            body = body.replace("{{" + name + "}}", part())
    return body


def app_url(slug, lang="en"):
    return (f"/{slug}/" if slug else "/") + ("tr/" if lang == "tr" else "")


def language_links(slug, sub, lang):
    other = "en" if lang == "tr" else "tr"
    switch = (f'<a href="{app_url(slug, other)}{sub}" lang="{other}" hreflang="{other}" '
              f'style="margin-left:auto">{TEXT[lang]["switch"]}</a>')
    alternates = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{app_url(slug, l)}{sub}">\n' for l in TEXT)
    return switch, alternates


def page(title, body, path, desc, app=None, extra_head="", lang="en"):
    # Studio pages use the Plum accent from style.css; an app page brings its own (Town Blocks: terracotta).
    look = f' style="--app-accent:{app["accent"]};--app-accent-dark:{app["accent_dark"]}"' if app else ""
    t = TEXT[lang]
    home = app_url("", lang)
    switch = ""
    if not app:
        switch, extra_head = language_links("", "", lang)
    apps = "".join(f'<a href="{app_url(s, lang if lang in a else "en")}">{a["name"]}</a>' for s, a in APPS.items())
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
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
<header class="bar wrap"><a class="name" href="{home}">Kamcici Studio</a>
<nav><a href="{home}#games">{t["games"]}</a><a href="{home}#apps">{t["apps"]}</a><a href="{home}#contact">{t["contact"]}</a>{switch}</nav></header>
<main>
{body}
</main>
<footer class="wrap"><span>© 2026 Kamcici Studio</span>
<nav>{apps}<a href="mailto:{EMAIL}">{EMAIL}</a></nav></footer>
</body></html>
"""


def write(path, html):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w").write(html)


# ---- home ----
tb = APPS["townblocks"]
HOME = {
  "en": dict(
    title="Cozy games and small, useful apps.",
    intro="Kamcici Studio is a one-person studio in Istanbul. I make games you can settle into and apps that do one job well, and I take my time over the details.",
    desc="Kamcici Studio is a one-person studio making cozy games and small, useful apps.",
    game="A cozy block puzzle that builds a town. Clear lines on an 8×8 board and every building on them pays toward the level. Win stars, spend them on a sunny harbour town house by house, then take the ferry to the next world.",
    facts=["No lives, no timers", "A new board every day", "Plays offline"],
    about_game="About the game", about_app="About the app",
    alt="The lighthouse of Sunlit Harbour, the first town you build", worlds="Where the ferry sails",
    hello="Say hello", contact="Questions, bugs, ideas or press: write any time. I read every message."),
  "tr": dict(
    title="Sakin oyunlar, kullanışlı uygulamalar.",
    intro="Kamcici Studio, İstanbul’da tek kişilik bir stüdyo. Kendi hızınızda oynayabileceğiniz oyunlar ve tek bir işi iyi yapan küçük uygulamalar geliştirir. Her projede ayrıntılara zaman ayırır.",
    desc="Kamcici Studio, İstanbul’da sakin oyunlar ve küçük, kullanışlı uygulamalar geliştiren tek kişilik bir stüdyo.",
    game="Town Blocks’ta blokları 8×8’lik bir tahtaya yerleştirirsiniz. Bir satır veya sütun dolduğunda silinir. O sıradaki binaların her katı sizi bölümün hedefine yaklaştırır. Kazandığınız yıldızlarla Güneşli Liman’da evler inşa edip kasabanızı büyütürsünüz. Ardından vapurla bir sonraki dünyaya geçersiniz.",
    facts=["Can sistemi ve süre sayacı yok", "Her gün yeni bir bulmaca", "İnternetsiz oynanır"],
    about_game="Oyun hakkında", about_app="Uygulama hakkında",
    alt="Oyundaki ilk kasaba olan Güneşli Liman’ın deniz feneri", worlds="Vapurun uğradığı yerler",
    hello="İletişim", contact="Sorularınız, önerileriniz, hata bildirimleriniz ve basın talepleriniz için her zaman yazabilirsiniz. Her mesaj okunur."),
}
for lang, h in HOME.items():
    path = app_url("", lang)
    rows = [(app_url(slug, lang), a, h["about_app"], "→") for slug, a in APPS.items() if slug != "townblocks"]
    rows += [(a["url"], a, "App Store", "↗") for a in STORE_APPS]
    others = "".join(
        f'<li><a href="{url}"><img src="{a["icon"]}" width="160" height="160" alt="" loading="lazy">'
        f'<div><b>{a["name"]}</b><span>{a.get(lang, a)["tagline"]}</span></div><em>{label} <span aria-hidden="true">{arrow}</span></em></a></li>'
        for url, a, label, arrow in rows)
    facts = "".join(f"<li>{fact}</li>" for fact in h["facts"])
    home = f"""<section class="intro wrap">
<h1>{h["title"]}</h1>
<p>{h["intro"]}</p>
</section>

<section class="wrap" id="games">
<article class="feature">
<div class="feature-text">
<img class="feature-icon" src="{tb["icon"]}" width="160" height="160" alt="">
<h2>Town Blocks</h2>
<p class="lead">{h["game"]}</p>
<ul class="facts">{facts}</ul>
<div class="cta">{store(tb, lang)}<a class="more" href="{app_url("townblocks", lang)}">{h["about_game"]} <span aria-hidden="true">→</span></a></div>
</div>
<img class="feature-art" src="/img/townblocks/lighthouse.webp" width="640" height="725" alt="{h["alt"]}" fetchpriority="high">
</article>
{shots(tb, lang)}
<h3 class="sub">{h["worlds"]}</h3>
{worlds(tb, lang)}
</section>

<section class="wrap" id="apps"><div class="col">
<h2 class="label">{TEXT[lang]["apps"]}</h2>
<ul class="apps">{others}</ul>
</div></section>

<section class="wrap hello" id="contact"><div class="col">
<h2>{h["hello"]}</h2>
<p>{h["contact"]}</p>
<a class="button" href="mailto:{EMAIL}">{EMAIL}</a>
</div></section>"""
    write(path[1:] + "index.html", page("Kamcici Studio", home, path, h["desc"], lang=lang))

# ---- app pages ----
for slug, a in APPS.items():
    langs = ["en", "tr"] if "tr" in a else ["en"]
    banner = f'<meta name="apple-itunes-app" content="app-id={a["app_id"]}">\n' if a["live"] else ""
    for lang in langs:
        t, tagline = TEXT[lang], a[lang]["tagline"] if lang in a else a["tagline"]
        base, src = app_url(slug, lang), f"src{app_url(slug, lang)}"
        for key, sub in TABS:
            if not os.path.exists(f"{src}{key}.html"):
                continue
            tabs = "".join(f'<a href="{base}{s}"{" aria-current=page" if k == key else ""}>{t[k]}</a>'
                           for k, s in TABS if os.path.exists(f"{src}{k}.html"))
            alternates = ""
            if len(langs) > 1:  # the same page in the other language, one tap away on every page
                switch, alternates = language_links(slug, sub, lang)
                tabs += switch
            head = (f'<div class="app-head"><img src="{a["icon"]}" width="160" height="160" alt="">'
                    f'<div><h1>{a["name"]}</h1><p>{tagline}</p></div></div>')
            body = (f'<div class="wrap narrow">{head}<nav class="tabs">{tabs}</nav>'
                    f'<article class="prose">{fill(open(f"{src}{key}.html").read(), a, lang)}</article></div>')
            title = a["name"] if key == "index" else a["name"] + (" · " if lang == "tr" else " — ") + t[key]
            write(f"{base[1:]}{sub}index.html",
                  page(title, body, f"{base}{sub}", tagline, a, banner + alternates, lang))
print("built")
