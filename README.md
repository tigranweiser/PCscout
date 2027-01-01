# PCScout auf GitHub Pages

Diese Website besteht aus fertigen HTML-Dateien. Die Startseite zeigt zuerst drei ausgewählte Fertig-PCs, anschließend Vergleiche und Ratgeber. Unter `gaming-pcs/` stehen die PC-Budgetseiten und PC-Duelle. Der Reiter Vergleiche bündelt das Zubehör. Neue Kaufvergleiche stehen unter `vergleiche/<kategorie>/<thema>/`.

## Das Update veröffentlichen

Entpacke das GitHub-Paket. Öffne dein Repository in GitHub Desktop auf dem Branch `main` und kopiere den entpackten Inhalt in den lokalen Repository-Ordner. Dort liegen dann `index.html`, `CNAME`, `.nojekyll` und die Ordner `assets`, `gaming-pcs`, `pc-teile`, `ratgeber`, `vergleiche` und `_pflege` nebeneinander. Übernimm die Änderungen mit **Commit to main** und **Push origin**. Die vorhandenen Einstellungen für GitHub Pages und die Domain gelten weiter.

Für den Upload im Browser kannst du **Add file → Upload files** nutzen und die Dateien in mehreren Durchgängen in ihre jeweiligen Ordner hochladen. GitHub erlaubt im Browser höchstens 100 Dateien pro Upload. [GitHub-Dokumentation](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)

Das ZIP enthält die aufrufbaren Seiten für Google und die lokalen Bilder, Schriften und Skripte.

## Einen Partnerlink oder ein Produktmerkmal ändern

Die zehn aktiven Fertig-PCs stehen in `_pflege/angebote/gaming-pcs.json` und die sechs Komponenten in `_pflege/angebote/pc-teile.json`. Suche das gewünschte Modell. `angebot.url` enthält den Partnerlink, `angebot.affiliate` bleibt auf `true`. Die ASIN identifiziert die genaue Variante. In `quelle.url` bleibt die Produktseite ohne Partnerkennung hinterlegt. Prüfe bei jedem Linkwechsel, ob genau die gewählte Variante geöffnet wird. Der Aufbau prüft die Eingaben lokal und ruft Amazon selbst nicht auf.

Das Modell CyberPowerPC Wyvern mit RTX 5060 ohne Ti steht ausschließlich im Direktvergleich unter `_pflege/vergleiche/gaming-pcs/rtx-5060-oder-rtx-5070-fertig-pcs.json`. Im Abschnitt `vergleichsmodelle` ist für die ASIN `B0FD9Y2H5G` unter `angebot` der Partnerlink für den Kaufbutton hinterlegt. Unter `quelle` steht der direkte Link zu den technischen Daten. Die Variante mit 5060 Ti in der Budgetliste hat eine eigene ASIN.

Die Gaming-Mäuse stehen in `_pflege/produkte/gaming-maeuse.json`. Suche den Modellnamen und ändere zum Beispiel den Eintrag `angebot.url`. Derselbe Datensatz speist Budgetvergleiche, Direktvergleiche und E-Sport-Artikel. `affiliate: true` kennzeichnet den Button für Leser und Suchmaschinen. Die Mäuse haben bewusst keinen laufend zu pflegenden Amazon-Preis.

Tastaturen, Monitore, Headsets, Webcams, Mauspads und die Produkte aus den Geschenkeratgebern stehen gemeinsam in `_pflege/produkte/zubehoer.json`. Dort werden Kaufbutton, Produktfoto, Bildmaße und Bildquelle gepflegt. Die Artikeltexte stehen in `_pflege/redaktion/`. Ihre Metadaten liegen in `_pflege/vergleiche/<kategorie>/` oder `_pflege/ratgeber/`. Mit `@@bild:produkt-id@@` und `@@angebot:produkt-id@@` greifen Artikel auf dasselbe Produktfoto und denselben Kaufbutton zu.

Der FPS-Rechner gruppiert die Monitore aus der Artikelauswahl anhand der Zahl in `bildwiederholrate`. Wenn du einen Monitor ergänzt, trage dort seine Hertz-Zahl ein.

Um die Seiten nach einer Datenänderung zu erzeugen, führe im entpackten Projekt mit Python 3.9 oder neuer einen Befehl aus.

```sh
python3 _pflege/bauen.py
```

Unter Windows funktioniert bei installiertem Python auch `py _pflege/bauen.py`. Zusätzliche Pakete sind für den Aufbau nicht erforderlich. Lade nach dem Durchlauf die geänderten Daten und HTML-Dateien sowie die Sitemap zusammen hoch. Nur das fertige Paket zu veröffentlichen erfordert kein Python.

## PC- und Teileangebote pflegen

Das Feld `budget_ab_euro` in den beiden Angebotsdateien ist eine redaktionelle Budgetempfehlung je Modell. Vergleiche die genaue Konfiguration mit dem Markt und runde den Planungswert auf volle zehn Euro auf. Für ein Budget ab ca. 1.300 € trägst du `1300` ein. Die Website nutzt den Wert für Startseite, Karten, Preissortierung, Detailseite und das PC-Duell. Auf den Karten führt „Details“ zur Modellseite. Dort öffnet „Zum Angebot“ den Partnerlink. Beim Neubau werden fehlende Beträge und falsche PC-Preisklassen gemeldet. Die Angabe ist kein Amazon-Angebotspreis. Setze keine manuell übernommenen Shoppreise oder Verfügbarkeiten in die Seite oder ihre strukturierten Daten ein. [Amazon-Partnerprogramm](https://partnernet.amazon.de/help/operating/policies)

1. Prüfe bei jeder Aktualisierung Preis, Lieferbarkeit, Versandkosten und technische Daten im Angebot. Erfasse das Datum in `geprueft` als JJJJ-MM-TT. PCScout verlinkt auf den aktuellen Preis und speichert keinen festen Amazon-Preis. Eine automatische Preis- oder Verfügbarkeitsabfrage findet nicht statt.
2. Passe `kategorie` dem tatsächlichen Gesamtpreis an. Bis einschließlich 1.000 € gilt `bis-1000-euro`, danach bis 1.500 € `1000-bis-1500-euro`, bis 2.000 € `1500-bis-2000-euro` und darüber `ab-2000-euro`. Für Teile gelten `ssds`, `arbeitsspeicher` und `grafikkarten`. Prüfe nach einem Wechsel auch die Texte in `_pflege/angebote/seiten.json`. Wenn ein dort unter `bezugsmodelle` genanntes Modell die Gruppe verlässt, ersetzt der Aufbau die konkrete Empfehlung durch allgemeine Hinweise.
3. Für neue Modelle kopierst du einen Datensatz. Gib dem Schlüssel und `anker` denselben neuen URL-Namen. Pflege auch `bild` und `kartenbild`, Maße, Alternativtext, Titel, Ausstattung, Beratung und `alternative`. Die aktuellen PC- und Teilebilder sind als Symbolbilder markierte Illustrationen. Für neue Abbildungen benötigst du die passenden Nutzungsrechte. Ergänze die URL-Liste in `redaktionsstand.json`, damit die Adresse bei weiteren Änderungen geschützt bleibt.
4. Bei einem ausverkauften Angebot setzt du `aktiv` auf `false` und wählst über `alternative` ein verfügbares Modell. Die Detailseite bleibt erhalten. In `archiv.json` liegen die älteren Fertig-PCs. Prüfe die drei Modelle unter `woche` und das Hauptmodell unter `fokus` in `wochenansicht.json`. Beim Wechsel der Modelle im RTX-Vergleich passe auch `_pflege/vergleiche/gaming-pcs/` an.
5. Baue die Website erneut mit `py _pflege/bauen.py` unter Windows oder `python3 _pflege/bauen.py`. Die generierten Seiten und die Sitemap gehören zusammen ins Repository. Aktualisiere `lastmod` nur bei inhaltlichen Änderungen.

## Einen Vergleich veröffentlichen

1. Ergänze die beteiligten Modelle in der Produktdatei der Kategorie. Ein Produkt kann in beliebig vielen Vergleichen vorkommen. Eintrag, Bild und Händlerlink werden über seine ID wiederverwendet.
2. Kopiere eine passende JSON-Datei aus `_pflege/vergleiche/gaming-maeuse/` in `_pflege/vergleiche/<kategorie>/`. Der Dateiname bildet die dauerhafte URL. Setze `typ` auf `direkt` für zwei Produkte, `top5` für fünf oder `budget` für eine Preisauswahl. Die Reihenfolge in `auswahl` ist die sichtbare Reihenfolge.
3. Formuliere Seitentitel, Beschreibung, Einleitung und Kaufempfehlungen für genau diese Entscheidung. Trage Merkmale der Produkte in der Produktdatei ein. Der Artikel enthält das Urteil und die Begründung pro Modell. In `abschnitte` und `fragen` kannst du Schwerpunkte frei setzen. `finder` ist ein optionaler Zusatz für den bestehenden Drei-Mäuse-Vergleich. Bei einer Kopie für ein anderes Thema lässt du das Feld weg. Als Abbildung ist ein eigenes Titelbild möglich. Ohne eigenes Titelbild nutzt die Vorlage die Abbildungen der ausgewählten Produkte. Für einen visuellen Größenvergleich mit vorbereiteten Mäusen setzt du im Artikel `groessenvergleich` auf `true`. Maße in Millimetern, Draufsicht und Kontur kommen aus dem gemeinsamen Produktkatalog. Die Fotos in `bild` nutzt die Redaktion für die Einzelporträts. Für Übersichtskarten mit eigenem Bild hinterlegst du im Artikel `bild.karte` mit Pfad, Breite und Höhe.
4. Verlinke in `weiter` einen passenden anderen Vergleich. Ergänze im thematisch passenden Ratgeber einen normalen HTML-Link, wenn dort die nächste Kaufentscheidung ansteht. Erzeuge die Seiten mit dem Befehl oben.

## Die vier E-Sport-Vergleiche pflegen

Unter `_pflege/vergleiche/gaming-maeuse/` liegen `fortnite.json`, `cs2.json`, `valorant.json` und `league-of-legends.json`. Pro Spiel stehen in `esport.gesamt` die Größe der Stichprobe und in `auswahl` die Spielerzahl pro Modell sowie die zugehörigen Profile. Der Aufbau berechnet die Prozentwerte und vergibt bei gleichen Zahlen denselben Platz. Überprüfe bei einer neuen Erhebung die Modellreihenfolge, die Beschreibungen und den Datenstand. Sondermodelle und Budgettipps lassen sich im Größenvergleich auswählen.

## Eine weitere Kategorie hinzufügen

Die Kategorien stehen in `_pflege/kategorien.json`. Die Rubrikenleiste der Vergleichsübersicht übernimmt ihre Reihenfolge. Über `filtername` kannst du einen kürzeren Namen wie „Mäuse“ anzeigen. Eine neue Zubehörkategorie erscheint mit ihrem ersten Vergleich in der Leiste und bekommt eine eigene öffentliche Seite. Lege dafür einen Katalog unter `_pflege/produkte/` oder über `katalog` einen Verweis auf vorhandene Daten an. Die Gaming-PCs verwenden `angebote/gaming-pcs.json` und ihre bestehende Kategorieseite. Ab dem 17. Vergleich verteilt der Aufbau die Beiträge auf mehrere verlinkte Kategorieseiten.

Die Zubehörübersicht zeigt alle veröffentlichten Zubehörvergleiche. Unter `zubehoer_auswahl` in `_pflege/start.json` legst du fest, welche Beiträge oben stehen. Der erste erhält das große Titelbild. Weitere Vergleiche erscheinen automatisch als kompakte Zeilen in der Reihenfolge der Rubriken. Die Auswahl der Startseite steht separat unter `vergleiche`.

Auf der jeweiligen Kategorieseite führen die Themenlinks direkt zum passenden Artikel. Spiele kommen aus den Artikeldaten. Für ein Budget trägst du unter `budgetlinks` den Dateinamen des Vergleichs ohne `.json` und die Beschriftung ein. Bei Mäusen führt „Bis 50 €“ so zum Vergleich der drei kabellosen Modelle.

Jeder öffentliche Vergleich erhält einen eigenen Titel, eine Beschreibung, eine Canonical-Adresse, strukturierte Daten und einen Sitemap-Eintrag. Dasselbe Modellpaar in umgekehrter Reihenfolge wird beim Bauen erkannt. Die vorhandenen Gaming-PC-Budgetseiten bleiben die Ziele für kaufnahe Suchanfragen dieser Preisklassen.

## Die Kaufhilfen pflegen

Die Ratgeber haben je eine JSON-Datei unter `_pflege/ratgeber/` und einen gleichnamigen Text unter `_pflege/redaktion/`. Die Übersicht liest `thema` (pcs, hardware, zubehoer), `kartentitel`, `teaser` und `reihenfolge`. Der erste Eintrag wird groß angezeigt. Bei den älteren Geschenketexten bleibt die Kategorie Geschenkideen erhalten. Die Links in den Textvorlagen beginnen mit einem Schrägstrich. Der Aufbau macht daraus relative Links und aktualisiert die Einträge in der Übersicht.

Die Platzhalter `@@mausformen@@`, `@@fps-check@@`, `@@platzcheck@@` und `@@webcam@@` verwenden dieselben Werkzeuge wie die Vergleiche. Die ersten beiden Einträge in `mausmodelle` sind beim Öffnen vorausgewählt. Weitere Modelle kommen aus dem Mauskatalog. Die Monitorgrößen und der SSD-Rechner verwenden `@@monitorformat@@` und `@@speicherbedarf@@`. Diese beiden Vorlagen stehen in `_pflege/vorlagen/`. Die Werkzeuge arbeiten lokal. Ein Zugangsschlüssel ist dafür nicht nötig.

Wenn sich ein vorgestelltes Modell ändert, aktualisiere auch die Beispiele und Maßangaben in den Texten. Der interaktive Grafikkartencheck liest die Maße aus den aktiven Teileangeboten. Die Modellbeispiele im Fließtext sind redaktionell gepflegt.

## Vier Ratgeber vom 26. Dezember 2026

Die Reihenfolge der vier Karten auf der Startseite kommt aus dem Feld `ratgeber` in `_pflege/start.json`. In der Ratgeberübersicht steuert `reihenfolge` die Sortierung. Alle vier Seiten haben ein eigenes Titelbild und eine kleinere WebP-Variante unter `assets/img/beitrag/`. Die KI-generierten Motive veranschaulichen die Themen. Die technischen Daten und die Messwerte sind separat im Text belegt.

Die Eingaben und voreingestellten Beispielwerte der drei Rechner stehen in den jeweiligen Vorlagen unter `_pflege/redaktion/`. Die Logik steckt in `assets/pc-planer.js`, die Gestaltung in `assets/pc-planer.css`. Alle Berechnungen laufen lokal. Der Rechner zur RTX 5060 liest die FPS aus der Tabelle im Artikel. Bei einer Änderung der Spiele bitte die Auswahl im Rechner in der gleichen Reihenfolge anpassen.

Für den 800-€-Ratgeber sind die Messwerte und Quellen in `_pflege/redaktion/gaming-pc-unter-800-euro.tpl` als HTML-Tabelle gepflegt. Bei einem Komponentenwechsel die Werte, die dazugehörige Erklärung und die Quelle neu prüfen.

## Gestaltung und Kapitelnavigation

Die gemeinsame Kopfzeile, die Suche und die Fußzeile entstehen in `_pflege/studio.py` aus den Vorlagen `_pflege/vorlagen/studio-*.tpl`. Der Seitenaufbau erzeugt den lokalen Suchindex in `assets/studio-suche.js` aus den Veröffentlichungen in der Sitemap. Die Gestaltung steckt in `assets/studio.css`. Je nach Seitentyp kommen `studio-start.css`, `studio-index.css`, `studio-produkte.css` oder `studio-leser.css` hinzu.

Die Wochenmodelle und ihre Preise stammen aus den Angebotsdaten. Beim Wechsel in einen Preisbereich sortiert `assets/studio-start.js` die passenden Modelle nach aufsteigendem Budget. Unter „Alle Budgets“ gilt wieder die redaktionelle Auswahl. In `_pflege/start.json` legt `aufmacher` den ersten der vier Ratgeber fest. Die Bilder für die Startseite liegen unter `assets/studio/`. Den FPS-Rechner findest du im Monitorvergleich.

Die Ratgeber und Einzelvergleiche verwenden den dunklen Artikelkopf. Auf den vier Budgetseiten stehen Produkte und Datenvergleich in voller Breite. Die Kapitelspalte beginnt dort neben der ausführlichen Beratung. Die Methodik und die Datenschutzhinweise verwenden ebenfalls die Lesespalte mit Kapitelmenü. Die Produktseiten, kurzen Listen und Übersichten behalten ihre Seitennavigation.

Ab 1.000 CSS-Pixeln sitzt die Übersicht rechts. Bis einschließlich 999 Pixeln öffnet „Kapitel“ in der vorhandenen Kopfzeile die Liste. Der grüne Punkt und die gefüllte Linie folgen der Leseposition zwischen den Kapiteln. Die hervorgehobene Zeile zeigt das aktive Kapitel an. Als Bezugspunkte dienen die tatsächlichen Überschriftenpositionen und die Mitte der zugehörigen Einträge. Bei geöffnetem Handy-Menü zeigt der Punkt dieselbe Position. Während des Lesens bleibt in der Kopfzeile nur die schmale Fortschrittslinie sichtbar. Die Sprungziele sind mit echten Links auch ohne JavaScript erreichbar. Bei deaktiviertem JavaScript steht die Liste auf kleinen Bildschirmen vor dem Lesetext.

Die Vorlage liegt in `_pflege/leseansicht.py`, das Markup der Navigation in `_pflege/vorlagen/artikel-navigation.tpl`. Die Darstellung und die Sprungnavigation liegen in `assets/einstieg.css` und `assets/einstieg.js`. Die vier Budgetseiten erhalten ihre Kapitel über `kaufberatung`, die beiden Infoseiten über `INFO` und `infoseite`. Den Kurztitel für eine budgetbezogene Empfehlung nach einem Modellwechsel inhaltlich prüfen.

Die Kurztitel in `_pflege/kapitel.json` stehen in der Reihenfolge der H2-Überschriften pro URL. Beim Hinzufügen, Umsortieren oder Löschen von Abschnitten die Liste anpassen. Setze bei neuen Abschnitten nach Möglichkeit eine feste, eindeutige ID direkt am H2-Element. Ohne Eintrag in der JSON nutzt die Navigation die vollständigen Überschriften. Der Build meldet fehlende oder doppelte Sprungziele und abweichende Kapitelzahlen. Die 14 ursprünglich direkt als HTML gepflegten Ratgeber behalten ihren Inhalt in der jeweiligen index.html. Auch hier baut der gleiche Befehl die Navigation neu.

Zum Veröffentlichen nur den Inhalt des entpackten GitHub-Pakets verwenden. Die separat gelieferte Einzeldatei zur Vorschau enthält alle regulären Seiten samt lokalen Medien und gehört nicht ins Repository. Zum Prüfen des Pakets vor dem Hochladen kann im entpackten Ordner ein lokaler Server mit `python3 -m http.server 8000` gestartet werden, unter Windows auch mit `py -m http.server 8000`. Die Website öffnet dann unter `http://localhost:8000/`.

