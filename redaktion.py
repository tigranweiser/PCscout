"""Gemeinsame Artikelvorlage für Zubehörvergleiche und Ratgeber."""
from html import escape
from pathlib import Path
from string import Template
import re


PFLEGE = Path(__file__).resolve().parent
RATGEBER = "/ratgeber/"
MARKER = "<!-- pcscout:ratgeber-erganzungen -->"
END_MARKER = "<!-- /pcscout:ratgeber-erganzungen -->"
SLOT = re.compile(r"@@(bild|angebot):([a-z0-9]+)@@")


def ratgeber_daten(lesen, check_slug):
    for path in sorted((PFLEGE / "ratgeber").glob("*.json")):
        check_slug(path.stem)
        yield dict(lesen(path), route=RATGEBER + path.stem + "/")


def fps_werkzeug(item, katalog):
    gruppen = {}
    for auswahl in item["auswahl"]:
        monitor = katalog[auswahl["produkt"]]
        link = f'<a href="#{escape(monitor["anker"])}">{escape(monitor["name"])}</a>'
        gruppen.setdefault(monitor["bildwiederholrate"], []).append(link)

    raten = []
    for hz, links in sorted(gruppen.items()):
        modelle = ' <span aria-hidden="true">·</span> '.join(links)
        raten.append(
            f'<li class="fps-rate" data-hz="{hz}">'
            f'<div class="fps-rate-top"><strong>{hz} Hz</strong><span data-fps-share></span></div>'
            '<div class="fps-track" aria-hidden="true"><span data-fps-bar></span></div>'
            '<p class="fps-count" data-fps-count></p>'
            f'<div class="fps-models">{modelle}</div></li>'
        )

    beispiele = dict.fromkeys((60, 144, 240, max(gruppen)))
    tasten = ''.join(
        f'<button type="button" data-fps-example="{fps}" aria-pressed="false">{fps} FPS</button>'
        for fps in beispiele
    )
    vorlage = Template((PFLEGE / "vorlagen/fps-check.tpl").read_text(encoding="utf-8"))
    return vorlage.substitute(raten='\n'.join(raten), beispiele=tasten)


def artikel(item, katalog, photo, bild, button):
    details = item["redaktion"]
    raw = (PFLEGE / "redaktion" / details["fragment"]).read_text(encoding="utf-8")

    def ausfuellen(match):
        kind, key = match.groups()
        product = katalog[key]
        return bild(product) if kind == "bild" else button(
            product,
            "Beim Hersteller ansehen" if product["angebot"]["shop"] == "Hersteller" else None,
        )

    body = SLOT.sub(ausfuellen, raw)
    if "@@fps-check@@" in body:
        body = body.replace("@@fps-check@@", fps_werkzeug(item, katalog))
    anzeigetitel = escape(item["h1"]).replace("Weihnachtsgeschenke", "Weihnachts&shy;geschenke")
    return (
        '<article class="wrap mouse-page gear-article">'
        f'<header class="mouse-hero gear-hero"><div class="mouse-heading">'
        f'<span class="cmp-label">{escape(details["rubrik"])}</span>'
        f'<h1>{anzeigetitel}</h1><p>{escape(item["einleitung"])}</p></div>'
        f'<figure>{photo}</figure></header>'
        f'<div class="gear-prose">{body}</div>'
        '</article>'
    )


def ratgeber_karten(items, foto):
    cards = []
    for item in items:
        cards.append(
            f'<article class="guide-card gear-guide-card" data-topic="geschenke"><a href="{escape(item["route"])}">'
            f'<div class="guide-pic">{foto(item)}</div>'
            f'<div class="guide-text"><h2>{escape(item.get("kartentitel", item["kurztitel"]))}</h2>'
            f'<p>{escape(item["teaser"])}</p>'
            '<span class="guide-more">Artikel lesen</span></div></a></article>'
        )
    return ''.join(cards)


def ratgeber_uebersicht(site, items, foto, lokal):
    index = site / "ratgeber/index.html"
    text = index.read_text(encoding="utf-8")
    filter_end = '<button type="button" class="chip" data-topic="aktionen" aria-pressed="false">Aktionen</button>'
    gifts = '<button type="button" class="chip" data-topic="geschenke" aria-pressed="false">Geschenkideen</button>'
    if gifts not in text:
        text = text.replace(filter_end, filter_end + gifts, 1)
    # Rebuild the seasonal block from its data on every run.
    text = re.sub(re.escape(MARKER) + r'.*?' + re.escape(END_MARKER), '', text, flags=re.S)
    text = text.replace('class="guide-card featured-guide"','class="guide-card"')
    cards = lokal(ratgeber_karten(items, foto), RATGEBER)
    cards = cards.replace('class="guide-card gear-guide-card"', 'class="guide-card gear-guide-card featured-guide"', 1)
    cards = cards.replace('loading="lazy"', 'loading="eager" fetchpriority="high"', 1)
    grid = '<div class="guide-grid mag-grid">'
    text = text.replace(grid, grid + MARKER + cards + END_MARKER, 1)
    total = text.count('<article class="guide-card')
    return re.sub(r'(<span class="guide-count" aria-live="polite">)\d+ Artikel',
                  rf'\g<1>{total} Artikel', text, count=1)
