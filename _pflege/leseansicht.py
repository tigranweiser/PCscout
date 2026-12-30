"""Gemeinsamer Artikelkopf und statische Kapitelnavigation für PCScout."""
from html import escape as q, unescape
from pathlib import Path
from string import Template
import json
import re

PFLEGE = Path(__file__).resolve().parent
KAPITEL = json.loads((PFLEGE/'kapitel.json').read_text(encoding='utf-8'))
NAV = Template((PFLEGE/'vorlagen/artikel-navigation.tpl').read_text(encoding='utf-8').strip())
H2 = re.compile(r'<h2\b([^>]*)>(.*?)</h2>',re.S)

def text(html):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', html)).split())

def inhaltsverzeichnis(route, body):
    # Vorhandene Sprungmarken bleiben gültig, auch innerhalb von Werkzeugen.
    ids, titel = [], []
    def mit_id(m):
        tag = m[0]
        id_attr = re.search(r'\bid="([^"]+)"',m[1])
        ziel = id_attr[1] if id_attr else f'kapitel-{len(ids)+1}'
        if not id_attr:
            tag = tag.replace('<h2',f'<h2 id="{ziel}"',1)
        ids.append(ziel)
        titel.append(text(m[2]))
        return tag
    body = H2.sub(mit_id, body)
    namen = KAPITEL.get(route,titel)
    if len(namen)!=len(ids) or not ids or any(body.count(f'id="{key}"')!=1 for key in ids):
        raise ValueError(f'Bitte Überschriften, Kapitel-IDs und kapitel.json für {route} prüfen.')
    bereich='In diesem Ratgeber' if route.startswith('/ratgeber/') else 'In diesem Vergleich'
    return kapitelmenue(list(zip(ids,namen)),bereich),body

def kapitelmenue(ziele,bereich):
    links = '\n    '.join(f'<a href="#{q(key)}">{q(name)}</a>' for key,name in ziele)
    return NAV.substitute(start=q(ziele[0][1]), anzahl=len(ziele), links=links, bereich=bereich)

def kaufberatung(content, sub):
    """Produktkarten und Datenvergleich bleiben in voller Breite. Nur der Leseteil erhält eine Randspalte."""
    trenn='<div class="prose budget-advice">'
    vorne,hinten=content.split(trenn,1)
    textteil,weitere=hinten.split('</div><aside class="related-line">',1)
    ziele=[('modelle','PCs im Überblick')]
    vorne=vorne.replace('<h1>','<h1 id="modelle">',1)
    if 'class="budget-compare"' in vorne:
        vorne=vorne.replace('<section class="budget-compare"><h2>', '<section class="budget-compare"><h2 id="direktvergleich">')
        ziele.append(('direktvergleich','Direktvergleich'))
    labels={
        'bis-1000-euro':['Ausstattung','Budget fürs Setup'],
        '1000-bis-1500-euro':['Ausstattung','Monitor und Zubehör'],
        '1500-bis-2000-euro':['Unterschiede','Passender Monitor'],
        'ab-2000-euro':['Lohnt sich der Aufpreis?','Passender Monitor']
    }
    teile=[('kauftipp','Unsere Empfehlung'),('ausstattung',labels[sub][0]),('setup',labels[sub][1]),('fragen','Häufige Fragen')]
    if len(H2.findall(textteil))==1:
        teile=[('kauftipp','Budget planen')]
    titel=iter(teile)
    def ziel(m):
        key,name=next(titel,('abschnitt-'+str(len(ziele)),text(m[2])))
        ziele.append((key,name))
        return f'<h2 id="{key}">{m[2]}</h2>'
    textteil=H2.sub(ziel,textteil)
    nav=kapitelmenue(ziele,'In dieser Kaufberatung')
    return (vorne+'<div class="pc-reading"><div class="pc-layout">'+nav+
            '<div class="prose budget-advice gear-prose">'+textteil+'</div></div></div>'
            '<aside class="related-line">'+weitere)

INFO={
    '/so-vergleichen-wir/': [('auswahl','Auswahl'),('budget','Budgetklassen'),('team','Über PCScout'),('empfehlungen','Empfehlungen')],
    '/datenschutz/': [('verantwortlich','Verantwortlicher'),('hosting','Hosting'),('cookies','Cookies und Links'),('kontakt','E-Mail'),('rechte','Deine Rechte')]
}

def infoseite(html,route):
    ziele=INFO[route]
    anfang='<div class="pc-layout">'
    marker='<div class="prose gear-prose">'
    ende='</div></div></article>'
    vorn,rest=html.split(anfang,1)
    body,nach=rest.split(marker,1)[1].rsplit(ende,1)
    if [m[1] for m in re.finditer(r'<h2 id="([^"]+)">',body)] != [z[0] for z in ziele]:
        raise ValueError(f'Bitte Überschriften auf {route} prüfen.')
    return vorn+anfang+kapitelmenue(ziele,'Auf dieser Seite')+marker+body+ende+nach

def formatieren(body):
    def quellenlink(m):
        if 'sponsored' in m[1] or 'btn' in m[1]:
            return m[0]
        return (m[1]+m[2]+'<span class="source-end">'+m[3]+
                '<svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.55">'
                '<path d="M3 13 13 3M4 3h9v9"/></svg></span></a>')
    return re.sub(r'(<a [^>]*href="https?://[^"]+"[^>]*>)([^<]*?)([^ <]+)</a>', quellenlink, body)

def typografie(zeile):
    return re.sub(r'(?<=\d) (?=€|GB\b|FPS\b|Bit\b|Hz\b)|(?<=RTX) (?=\d)|(?<=shinobee) (?=\d)', '\u00a0', zeile)

def beitrag(item, body, foto, klassen='', legende='', zeit=None):
    route=item['route']
    info=item.get('redaktion',{})
    titel=q(item['h1']).replace('Weihnachtsgeschenke','Weihnachts&shy;geschenke')
    titel=re.sub(r'(?:Gaming-PC|Fertig-PC|(?:RTX|RX) [0-9]+|[0-9.]+ €|[0-9]+ FPS)',
                 lambda m:'<span class="pc-keep">'+m[0]+'</span>',titel)
    titel=titel.replace(' unter <span',' unter&nbsp;<span')
    intro=item['einleitung'].strip()
    # Längere Einleitungen laufen im ersten Absatz unter dem Bild weiter.
    if len(intro)>240:
        ende=[m.end() for m in re.finditer(r'[.!?](?= [A-ZÄÖÜ0-9„])',intro) if 78<=m.end()<=226 and len(intro)-m.end()>42]
        if ende:
            teil=max(ende)
            body='<p class="article-rest">'+q(intro[teil:].strip())+'</p>'+body
            intro=intro[:teil]
    extra=''
    if info.get('rechner'):
        extra=(f'<a class="pc-jump" data-calc-jump hidden href="#rechner">'
               f'{q(info["rechner"])} <span aria-hidden="true">↓</span></a>')
    datum=info.get('aktualisiert') or info.get('datum')
    aktualitaet=''
    if datum:
        tage='.'.join(reversed(datum.split('-')))
        aktualitaet=f'<time datetime="{q(datum)}">{q(tage)}</time>'
    minuten=zeit or item.get("lesezeit") or max(1,round(len(text(re.sub(r'<script\b.*?</script>', '',body,flags=re.S)).split())/195))
    if info.get('budgetmodell'):
        body=re.sub(r'(?<=>)[^<]+(?=<)',lambda m:typografie(m[0]),body)
    body=formatieren(body)
    cover='foto'
    if item.get('bild',{}).get('motiv') == 'szene':
        cover='szene'
        legende=q(item['bild'].get('legende',''))
    elif re.search(r'(?:komponenten/|aw2524hf\.jpg|gaming-(?:mauspad|tastaturen|headsets|monitore)-|geschenke-fuer-streamer|beste-webcams-zum-streamen)',foto):
        cover='produkt'
    elif 'titelfoto.webp' in foto:
        cover='sport'
    elif 'guide-' in foto:
        cover='panorama'
    elif 'hero.webp' in foto:
        cover='turm'
    if info.get('budgetmodell') or info.get('rechner'):
        legende='KI-Symbolbild'
    caption=f'<figcaption>{legende}</figcaption>' if legende else ''
    breite=' lang' if len(item['h1'])>=60 else ''
    return (f'<article class="wrap mouse-page pc-pilot {klassen}">'
            f'<header class="pilot-head bild-{cover}{breite}"><div class="pilot-intro">'
            f'<h1>{titel}</h1><p>{q(typografie(intro))}</p>'
            f'<div class="pilot-meta"><a href="/so-vergleichen-wir/">PCScout</a>'
            f'{aktualitaet}<span>{int(minuten)} Min. Lesezeit</span></div>{extra}</div>'
            f'<figure>{foto}{caption}</figure></header>'
            f'<div class="pc-layout"><div class="gear-prose">{body}</div></div></article>')

def navigation(html, route):
    # Auch die älteren, direkt als HTML gepflegten Beiträge nutzen diese Navigation.
    start='<div class="pc-layout">'
    marker='<div class="gear-prose">'
    ende='</div></div></article>'
    if start not in html or 'pc-pilot' not in html:
        return html
    davor,teil=html.split(start,1)
    body,danach=teil.split(marker,1)[1].rsplit(ende,1)
    nav,body=inhaltsverzeichnis(route,body)
    return davor+start+nav+marker+body+ende+danach
