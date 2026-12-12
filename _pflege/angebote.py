"""Statische Kataloge, Detailseiten und Startseitenauswahl für PCScout."""
from datetime import date
from html import escape as q
import re

BUDGETS = [
    ('bis-1000-euro', 'Bis 1.000 €', 1000),
    ('1000-bis-1500-euro', '1.000–1.500 €', 1500),
    ('1500-bis-2000-euro', '1.500–2.000 €', 2000),
    ('ab-2000-euro', 'Über 2.000 €', None),
]
TEILE = {'grafikkarten':'Grafikkarten', 'ssds':'SSDs', 'arbeitsspeicher':'Arbeitsspeicher'}
PCS = 'gaming-pcs'
GRUPPEN = {PCS:'Fertig-PCs', 'pc-teile':'PC-Teile'}
BEREICHE = {PCS:{s:t for s,t,_ in BUDGETS},'pc-teile':TEILE}
OFFENLEGUNG = 'Als Amazon-Partner verdiene ich an qualifizierten Verkäufen.'
GRID = ('<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">'
        + ''.join(f'<rect x="{x}" y="{y}" width="7" height="7" rx="1"/>' for x in (3,14) for y in (3,14)) + '</svg>')
BUCH = ('<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">'
        '<path d="M3 5c3-1 6-.5 9 1.5C15 4.5 18 4 21 5v14c-3-1-6-.5-9 1.5C9 18.5 6 18 3 19Zm9 2v13"/></svg>')


def slot(html, k, value):
    start = '<!-- pcscout:angebot-'+k+' -->'
    end = '<!-- /pcscout:angebot-'+k+' -->'
    if html.count(start)!=1 or html.count(end)!=1:
        raise ValueError('Vorlage enthält keinen eindeutigen Bereich: '+k)
    return html.split(start)[0]+start+value+end+html.split(end)[1]


def geld(p):
    """Gerundeter Budgetrichtwert, kein vom Händler übernommener Angebotspreis."""
    return 'ab ca. ' + format(p['budget_ab_euro'], ',d').replace(',', '.') + ' €'


def filterleiste(group, sub=''):
    name = 'Preisbereiche' if group==PCS else 'Komponentenarten'
    choices = {'':'Alle Budgets' if group==PCS else 'Alle Teile', **BEREICHE[group]}
    links=[]
    for val, label in choices.items():
        attr = 'class="chip selected" aria-current="page"' if sub==val else 'class="chip"'
        href = '/'+group+'/'+(val+'/' if val else '')
        links.append(f'<a {attr} href="{href}">{"" if val else GRID}{q(label)}</a>')
    return f'<nav class="filters" aria-label="{name}">' + ''.join(links) + '</nav>'


def foto(p):
    return (f'<img src="{q(p["bild"])}" alt="{q(p["alt"])}" width="{p["breite"]}" height="{p["hoehe"]}" '
            'fetchpriority="high" decoding="async">')


def karten(group, items, budgetberatung=False):
    cards = []
    for key,p in items:
        tag = BEREICHE[group][p['kategorie']]
        shop = p['angebot']['shop']
        if group == 'gaming-pcs':
            lines = ''.join(f'<p><span class="spec-label">{q(k)}</span>{q(v)}</p>' for k,v in p['karte'].items())
            label = shop
        else:
            lines = f'<p>{q(shop)}</p><p>{q(p["details"])}</p>'
            label = tag
        tags = ''.join(f'<span>{q(v)}</span>' for v in p['stichworte'])
        beratung = ''
        if budgetberatung:
            system = p['merkmale'].get('Betriebssystem', 'Keine Angabe')
            lines += f'<p><span class="spec-label">System</span>{q(system)}</p>'
            passt = p.get('passt', 'Einordnung auf der Angebotsseite.')
            abwaegen = p.get('abwägen', 'Lieferumfang beim Händler prüfen.')
            beratung = (f'<dl class="card-einordnung"><dt>Warum dieser PC?</dt><dd>{q(passt)}</dd>'
                        f'<dt>Vor dem Kauf</dt><dd>{q(abwaegen)}</dd></dl>')
        cards.append(f'<article class="offer-card" data-card data-price="{p["budget_ab_euro"]}"><a class="card-main" href="/{group}/angebote/{key}/">'
                     f'<div class="card-photo"><img src="{q(p["kartenbild"])}" alt="" width="{p["breite"]}" height="{p["hoehe"]}" loading="lazy" decoding="async">'
                     f'<span class="budget-tag">{q(tag)}</span><span class="illustration">Symbolbild</span></div><div class="card-body">'
                     f'<div class="store">{q(label)}</div><h3>{q(p["kurz"])}</h3>{lines}<div class="specs">{tags}</div>{beratung}</div>'
                     f'<div class="card-foot"><div class="amount">{q(geld(p))}</div><span class="card-details">Details</span></div></a></article>')
    if not cards:
        return '<p class="empty">Für diese Auswahl liegt in dieser Ausgabe kein geprüftes Angebot vor.</p>'
    return ('<div class="card-grid" data-cards>' + ''.join(cards) + '</div>'
            '<p class="affiliate">Die Beträge sind gerundete Richtwerte. Den aktuellen Preis findest du beim Händler.</p>')


def alternativlink(group,p,data):
    replacement=p.get('alternative')
    if not replacement or not data.get(replacement,{}).get('aktiv'):
        return f'<a class="text-link" href="/{group}/">Aktuelle {GRUPPEN[group]} ansehen</a>'
    lead='Auch interessant' if p['aktiv'] else 'Aktuelle Alternative'
    return (f'<div class="method-line"><span class="store">{lead}</span>'
            f'<a href="/{group}/angebote/{replacement}/" class="text-link">{q(data[replacement]["name"])} <span aria-hidden="true">→</span></a></div>')


def detail(group,p,data):
    label=BEREICHE[group][p['kategorie']]
    if p['aktiv']:
        head=label
        a=p['angebot']
        akc=(f'<div class="price-box"><div class="big-price">{q(geld(p))}</div></div>'
             f'<a class="btn btn-dark shop" href="{q(a["url"])}" rel="sponsored nofollow noopener" '
             f'aria-label="Preis prüfen – {q(p["kurz"])} bei Amazon">Preis prüfen</a> <small class="affiliate">Werbelink</small>'
             f'<div class="offer-meta"><span>Gerundeter Richtwert. Den aktuellen Preis inklusive Versand siehst du bei Amazon.</span>'
             f'<span>{OFFENLEGUNG}</span></div>')
        captions='Symbolbild · Das Produkt kann abweichen.'
        heading='Unsere Einschätzung' if group==PCS else 'Vor dem Einbau'
        paras=p['einordnung']
        nextlink=alternativlink(group,p,data)
    else:
        head='Archiv'
        akc=('<p class="availability-note">Dieses Modell gehört zu einer früheren Auswahl. Hier findest du die damalige Ausstattung.</p>'
             +alternativlink(group,p,data))
        captions='Symbolbild der früheren Konfiguration'
        heading='Die frühere Konfiguration'
        paras=p['einordnung']
        nextlink=''
    intro=''.join(f'<p>{q(t)}</p>' for t in paras)
    facts=''.join(f'<div><dt>{q(k)}</dt><dd>{q(v)}</dd></div>' for k,v in p['merkmale'].items())
    if group==PCS and p['aktiv']:
        intro+=('<p>Fehlt noch etwas für deinen Schreibtisch? Vergleiche '
                '<a class="text-link" href="/vergleiche/monitore/">Monitore</a>, '
                '<a class="text-link" href="/vergleiche/gaming-maeuse/">Mäuse</a> und '
                '<a class="text-link" href="/vergleiche/tastaturen/">Tastaturen</a> für deine Spiele.</p>')
    model_title=q(p['name'])
    back='Weitere Gaming-PCs'  if group==PCS else 'Weitere '+label
    return (f'<div class="wrap detail"><div class="detail-top"><figure class="product-figure">{foto(p)}'
            f'<figcaption>{captions}</figcaption></figure><div class="buy-side">'
            f'<div class="kicker"><span class="ticks" aria-hidden="true"></span>{GRUPPEN[group]} / {q(head)}</div>'
            f'<h1>{model_title}</h1><p class="detail-sub">{q(p["details"])}</p>{akc}</div></div>'
            f'<div class="detail-bottom"><section><h2>{heading}</h2>{intro}{nextlink}</section>'
            f'<section><h2>Ausstattung im Überblick</h2><dl class="fact-list">{facts}</dl>'
            f'<a class="text-link" href="/{group}/{p["kategorie"]}/">{back} ansehen</a></section></div></div>')


def beratung(group,sub,cfg,data):
    # Fallende oder steigende Preisgruppen dürfen keine falschen Tipps hinterlassen.
    current=all(k in data and data[k]['aktiv'] and data[k]['kategorie']==sub for k in cfg['bezugsmodelle'])
    parts=[]
    if current:
        for h,*paragraphs in cfg['abschnitte']:
            parts.append('<section><h2>'+q(h)+'</h2>'+''.join('<p>'+t+'</p>' for t in paragraphs)+'</section>')
    elif group!='gaming-pcs':
        parts.append('<section><h2>Was passt in deinen Rechner?</h2><p>Prüfe vor der Bestellung, ob die Maße und Anschlüsse zu deinem System passen. Die genauen Modellnummern findest du bei den technischen Daten.</p></section>')
    else:
        parts.append('<section><h2>Was gehört zum Budget?</h2><p>Plane Geld für einen <a href="/vergleiche/monitore/">Monitor</a> und das '
                     '<a href="/vergleiche/">passende Zubehör</a> ein. Vergleiche anschließend Grafikkarte, Speicher und Anschlüsse der PCs.</p></section>')
    guide,label=cfg['ratgeber']
    return ('<div class="prose budget-advice">'+''.join(parts)
            +'<p class="comparison-method">Wir vergleichen die angegebenen technischen Daten. Eigene Leistungsmessungen liegen uns für diese Auswahl nicht vor. '
             '<a href="/so-vergleichen-wir/">So vergleicht PCScout</a>.</p></div>'
            f'<aside class="related-line">{BUCH}<div><span class="store">Passender Ratgeber</span>'
            f'<a href="/ratgeber/{guide}/" class="text-link">{q(label)}</a></div></aside>')


def validieren(group,data,site,registry):
    missing=set(registry['urls'][group])-data.keys()
    if missing:
        raise ValueError('Bestehende URL erhalten. Bisherige Modelle mit aktiv=false markieren: '+str(sorted(missing)))
    seen=set()
    for key,p in data.items():
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',key) or p['anker']!=key:
            raise ValueError('Slug und Anker prüfen: '+key)
        if p['kategorie'] not in BEREICHE[group]:
            raise ValueError('Unbekannte Produktgruppe: '+key)
        for k in ['bild','kartenbild']:
            if not (site/p[k].lstrip('/')).is_file():
                raise ValueError('Fehlendes Bild: '+p[k])
        if not p['aktiv']:
            continue
        date.fromisoformat(p['geprueft'])
        budget = p.get('budget_ab_euro')
        if type(budget) is not int or budget <= 0:
            raise ValueError('Planungsbudget in ganzen Euro prüfen: '+key)
        if group == PCS and next(slug for slug, _, limit in BUDGETS if limit is None or budget <= limit) != p['kategorie']:
            raise ValueError('Planungsbudget und Preisbereich passen nicht zusammen: '+key)
        if not re.fullmatch(r'B[A-Z0-9]{9}',p['asin']) or p['quelle']['url']!='https://www.amazon.de/dp/'+p['asin']:
            raise ValueError('ASIN und Produktquelle prüfen: '+key)
        a=p['angebot']
        if not a.get('affiliate') or a['shop']!='Amazon' or not re.fullmatch(r'https://link\.amazon/[a-zA-Z0-9]+',a['url']):
            raise ValueError('Amazon-Partnerlink fehlt: '+key)
        if a['url'] in seen or p['asin'] in seen:
            raise ValueError('Doppelter Link oder doppelte ASIN: '+key)
        seen.update((a['url'],p['asin']))


def produktseiten(site,lesen,lokal,layout,origin):
    picks=lesen('angebote/wochenansicht.json')
    registry=lesen('angebote/redaktionsstand.json')
    themes=lesen('angebote/seiten.json')
    output={}
    for group,heading in GRUPPEN.items():
        data=lesen('angebote/'+group+'.json')
        if group==PCS:
            archiv=lesen('angebote/archiv.json')
            if set(archiv).intersection(data) or any(p['aktiv'] for p in archiv.values()):
                raise ValueError('Archiv und aktuelle PC-Modelle müssen getrennt bleiben.')
            data.update(archiv)
        validieren(group,data,site,registry)
        active={k:p for k,p in data.items() if p['aktiv']}
        active=dict(sorted(active.items(),key=lambda entry:entry[1]['budget_ab_euro']))
        first=[('Startseite','/'),(heading,'/'+group+'/')]
        for sub in ['',*BEREICHE[group]]:
            route='/'+group+'/'+(sub+'/' if sub else '')
            items=[(k,p) for k,p in active.items() if not sub or p['kategorie']==sub]
            crumbs=first+([(BEREICHE[group][sub],route)] if sub else [])
            cfg=themes[sub or group]
            sort=('<label class="sort" hidden>Sortierung <select data-sort>'
                  '<option value="price-up">Preis aufsteigend</option><option value="price-down">Preis absteigend</option>'
                  '</select></label>') if len(items)>1 else ''
            body=(f'<div class="wrap listing"><div class="page-intro"><h1>{q(cfg["h1"])}</h1><p>{q(cfg["einstieg"])}</p></div>'
                  f'<div class="listing-controls">{filterleiste(group,sub)}{sort}</div>'
                  +karten(group,items,group==PCS and bool(sub))+beratung(group,sub,cfg,data))
            if group==PCS and not sub:
                earlier=''.join(f'<li><a href="/{group}/angebote/{k}/">{q(p["name"])}</a></li>' for k,p in data.items() if not p['aktiv'])
                if earlier:
                    body+='<details class="catalog-archive affiliate"><summary>Frühere PC-Modelle</summary><ul>'+earlier+'</ul></details>'
            body+='</div>'
            if group==PCS and not sub:
                body+='<!-- pcscout:kategorie-vergleiche --><!-- /pcscout:kategorie-vergleiche -->'
            ogbild=items[0][1]['bild'] if items else '/assets/img/hero.webp'
            output[route]=layout(route,cfg['titel'],cfg['beschreibung'],crumbs,body,ogbild,
                                 liste=[(p['name'],f'{origin}/{group}/angebote/{k}/') for k,p in items])
        for k,p in data.items():
            route=f'/{group}/angebote/{k}/'
            sub=p['kategorie']
            crumbs=first+([(BEREICHE[group][sub],f'/{group}/{sub}/')] if p['aktiv'] else [])+[(p['kurz'],route)]
            output[route]=layout(route,p['seo_titel'],p['seo_beschreibung'],crumbs,detail(group,p,data),p['bild'],item={'typ':'angebot'})
        if group!=PCS:
            continue
        home=(site/'index.html').read_text(encoding='utf-8')
        keys=list(dict.fromkeys([k for k in picks['woche'] if k in active]+list(active)))[:3]
        home=slot(home,'liste',lokal(karten(group,[(k,data[k]) for k in keys]),'/'))
        primary=picks['fokus'] if picks['fokus'] in active else next(iter(keys),None)
        feature=''
        if primary:
            pick = data[primary]
            feature = (f'<a class="focus-config" href="/gaming-pcs/angebote/{primary}/">'
                       f'<span class="focus-title"><small>Im Wochenvergleich · Symbolbild</small><b>{q(pick["kurz"])}</b></span>'
                       f'<strong class="focus-price">{q(geld(pick))}</strong>'
                       '<span class="circle-arrow" aria-hidden="true">→</span></a>')
        home=slot(home,'fokus',lokal(feature,'/'))
        home=slot(home,'filter',lokal(filterleiste(PCS),'/'))
        output['/']=home
    return output
