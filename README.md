# PCScout auf GitHub Pages

Diese Website besteht aus fertigen HTML-Dateien. Die Startseite zeigt zuerst die Fertig-PCs der Woche, anschließend Vergleiche und Ratgeber. Unter `gaming-pcs/` stehen die PC-Budgetseiten und PC-Duelle. Der Reiter Vergleiche bündelt das Zubehör. Neue Kaufvergleiche stehen unter `vergleiche/<kategorie>/<thema>/`.

## Das Update veröffentlichen

Entpacke das GitHub-Paket. Öffne dein Repository in GitHub Desktop auf dem Branch `main` und kopiere den entpackten Inhalt in den lokalen Repository-Ordner. Dort liegen dann `index.html`, `CNAME`, `.nojekyll` und die Ordner `assets`, `gaming-pcs`, `pc-teile`, `ratgeber`, `vergleiche` und `_pflege` nebeneinander. Übernimm die Änderungen mit **Commit to main** und **Push origin**. Die vorhandenen Einstellungen für GitHub Pages und die Domain gelten weiter.

Für den Upload im Browser kannst du **Add file → Upload files** nutzen und die Dateien in mehreren Durchgängen in ihre jeweiligen Ordner hochladen. GitHub erlaubt im Browser höchstens 100 Dateien pro Upload. [GitHub-Dokumentation](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)

Die einzelne HTML-Vorschau ist zum Öffnen auf deinem Rechner gedacht. Das ZIP enthält die aufrufbaren Seiten für Google und die lokalen Bilder, Schriften und Skripte.

## Einen Partnerlink oder ein Produktmerkmal ändern

Der Vergleich von fünf PCs mit RTX 5060 oder RTX 5070 verwendet die vorhandenen PC-Angebote. Die Gaming-Mäuse stehen in `_pflege/produkte/gaming-maeuse.json`. Suche den Modellnamen und ändere zum Beispiel den Eintrag `angebot.url`. Derselbe Datensatz speist Budgetvergleiche, Direktvergleiche und E-Sport-Artikel. `affiliate: true` kennzeichnet den Button für Leser und Suchmaschinen. Die Mäuse haben bewusst keinen laufend zu pflegenden Amazon-Preis.

Tastaturen, Monitore, Headsets, Webcams, Mauspads und die Produkte aus den Geschenkeratgebern stehen gemeinsam in `_pflege/produkte/zubehoer.json`. Dort werden Kaufbutton, Produktfoto, Bildmaße und Bildquelle gepflegt. Die Artikeltexte stehen in `_pflege/redaktion/`. Ihre Metadaten liegen in `_pflege/vergleiche/<kategorie>/` oder `_pflege/ratgeber/`. Mit `@@bild:produkt-id@@` und `@@angebot:produkt-id@@` greifen Artikel auf dasselbe Produktfoto und denselben Kaufbutton zu.

Der FPS-Rechner gruppiert die Monitore aus der Artikelauswahl anhand der Zahl in `bildwiederholrate`. Wenn du einen Monitor ergänzt, trage dort seine Hertz-Zahl ein.

Um die Seiten nach einer Datenänderung zu erzeugen, führe im entpackten Projekt mit Python 3.9 oder neuer einen Befehl aus.

```sh
python3 _pflege/bauen.py
```

Unter Windows funktioniert bei installiertem Python auch `py _pflege/bauen.py`. Zusätzliche Pakete sind für den Aufbau nicht erforderlich. Lade nach dem Durchlauf die geänderten Daten und HTML-Dateien sowie die Sitemap zusammen hoch. Nur das fertige Paket zu veröffentlichen erfordert kein Python.

## PC- und Teileangebote pflegen

Die bestehenden Angebote stehen modellweise in `_pflege/angebote/gaming-pcs.json` und `pc-teile.json`. Der geprüfte Gesamtpreis in `preis_euro` hat zwei Nachkommastellen mit Punkt, etwa `"979.80"`. Übernimm bei einer Prüfung auch den Stand in `geprueft` und die Lieferangabe in `lieferinfo`. Beim erneuten Bauen erscheinen Preis, Link und Ausstattung auf der Detailseite und in den passenden Listen. Bei PCs folgt die Preisklasse automatisch dem Preis. Genau 1.000 Euro gehören zur ersten Klasse, genau 1.500 Euro zur zweiten und genau 2.000 Euro zur dritten.

Für ein neues Modell kopierst du einen passenden Datensatz und vergibst einen neuen URL-Namen als Schlüssel. Trage eigene Angaben zu Ausstattung, Eignung, Kompromissen und Quellen ein. Auf der Detailseite erscheinen die Absätze aus `einordnung`. In den PC-Karten bis 1.500 € stehen zusätzlich die Texte `passt` und `abwägen`. Der Aufbau erzeugt die Angebotsseite und nimmt sie in die Sitemap auf. Für ausverkaufte Angebote setzt du `aktiv` auf `false`. Die frühere Adresse bleibt mit den Modellinformationen erreichbar. Eine Auswahl für die Startseite trägst du in `angebote/wochenansicht.json` ein.

Ausformulierte Einschätzungen können sich erübrigen, wenn ein anderes Gerät dazukommt. Die Redaktion hat die ursprünglichen Preisbeispiele deshalb mit ihrem damaligen Angebotsstand verknüpft. Weichen die Angebote davon ab, kennzeichnet der Aufbau diese Einordnungen mit ihrem Bezugsdatum. Der dokumentierte Stand in `angebote/redaktionsstand.json` gehört zu diesen Texten. Aktualisiere ihn erst, wenn du auch die zugehörigen Einordnungen wirklich geprüft hast.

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
