<h2 id="grundausstattung">Was gehört auf einen neuen Gaming-PC?</h2>
<p><strong>Für die erste Runde brauchst du meist nur den passenden Grafiktreiber und den Launcher deines Spiels.</strong> Für Counter-Strike 2 ist das Steam, für Fortnite der <a href="https://store.epicgames.com/download?lang=de">Epic Games Launcher</a>.</p>
<p>Lass zuerst <a href="https://support.microsoft.com/de-de/windows/hardware/drivers/automatically-get-recommended-and-updated-hardware-drivers">Windows Update</a> durchlaufen. Fehlt danach noch der Grafiktreiber, hol ihn direkt bei Nvidia, AMD oder Intel. Einen separaten Treiber-Updater kannst du dir sparen.</p>
<p>Welche Tools dir darüber hinaus helfen, hängt davon ab, <strong>was beim Spielen hakt.</strong></p>
<nav class="gs-pick" aria-label="Nach Problem auswählen">
<a class="ep-link" href="#ruckler"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2 13h5l3-9 4 16 3-10 2 3h3"/></svg><span>Das Bild stockt<small>FPS und Frametimes</small></span></a>
<a class="ep-link" href="#eingabeverzoegerung"><svg aria-hidden="true" viewBox="0 0 24 24"><rect x="5" y="2" width="14" height="20" rx="7"/><path d="M5 10h14m-7 0V2"/></svg><span>Die Maus reagiert spät<small>Reflex und Anti-Lag 2</small></span></a>
<a class="ep-link" href="#ping"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2 8q10-9 20 0M5.5 12q6.5-6 13 0M9 16q3-3 6 0"/><circle cx="12" cy="19.5" r=".7"/></svg><span>Die Figur springt zurück<small>Ping und Paketverlust</small></span></a>
<a class="ep-link" href="#controller"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M8 6h8c3 0 4 2 5 6l1 5c.3 2-1.6 3.2-3.1 2l-3.1-3H8.2l-3.1 3c-1.5 1.2-3.4 0-3.1-2l1-5c1-4 2-6 5-6Z"/><path d="M6 11h4m-2-2v4m7-1h.1m2.4-2h.1"/></svg><span>Ich habe kein Gamepad<small>reWASD und Steam Input</small></span></a>
</nav>

<h2 id="ruckler">Warum ruckelt das Spiel trotz 120 FPS?</h2>
<p>Du lenkst in die Kurve ein, das Bild stockt kurz und schon landest du im Kiesbett. Dabei zeigt der Zähler immer noch 120 FPS an. Wie passt das zusammen?</p>
<p>Ob sich 120 FPS flüssig anfühlen, hängt davon ab, wie gleichmäßig die Bilder aufeinanderfolgen. Die Zeit zwischen zwei Bildern heißt <strong>Frametime</strong>. In der Grafik kannst du beide Fälle vergleichen.</p>
<fieldset class="gs-frame">
<legend class="sr">Verteilung von 120 Bildern in einer Sekunde</legend>
<input class="sr" type="radio" name="bildfolge" value="lauf" id="gs-even" aria-describedby="gs-even-txt">
<input class="sr" type="radio" name="bildfolge" value="stopp" id="gs-spike" aria-describedby="gs-spike-txt" checked>
<div class="gs-top"><div><span class="gs-over">Beispiel · 1 Sekunde</span><strong>120 FPS <small>im Schnitt</small></strong></div><div class="gs-choice"><label for="gs-even">Gleichmäßig</label><label for="gs-spike">Mit Ruckler</label></div></div>
<div class="gs-plot" aria-hidden="true">
<span>50 ms</span><span>25 ms</span><span>0 ms</span>
<div class="gs-curve">
<svg viewBox="0 0 119 50" preserveAspectRatio="none" fill="none">
<defs><linearGradient id="gs-light" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#c5fb68" stop-opacity=".45"/><stop offset="1" stop-color="#c5fb68" stop-opacity=".025"/></linearGradient></defs>
<g class="gs-stop"><path fill="url(#gs-light)" d="M0 50V42.017H59L60 0 61 42.017H119V50Z"/><path vector-effect="non-scaling-stroke" d="M0 42.017H59L60 0 61 42.017H119"/></g>
<g class="gs-smooth"><path fill="url(#gs-light)" d="M0 50V41.667H119V50Z"/><path vector-effect="non-scaling-stroke" d="M0 41.667H119"/></g>
</svg>
<span class="gs-pin"><b class="gs-stop">50 ms</b><b class="gs-smooth">8,33 ms</b></span>
</div>
<small>Bild 1</small><small>Bild 120</small>
</div>
<div class="gs-result" aria-live="polite">
<p id="gs-even-txt" class="gs-smooth">Etwa alle <strong>8,33 ms</strong> siehst du ein neues Bild. Die Abstände sind gleich, die Kurve bleibt flach.</p>
<p id="gs-spike-txt" class="gs-stop">Auf Bild 61 wartest du <strong>50 ms</strong>. In der Zeit würdest du sonst sechs Bilder sehen. Die übrigen 119 Bilder brauchen jeweils rund 7,98 ms.</p>
</div>
</fieldset>
<p>Öffne in Steam unter <strong>Einstellungen → Im Spiel → Overlay-Leistungsüberwachung</strong> das <a href="https://help.steampowered.com/de/faqs/view/3462-CD4C-36BD-5767">Leistungs-Overlay</a>. Dort kannst du neben den FPS auch die Auslastung von CPU und Grafikkarte einblenden.</p>
<p>Mit <a href="https://www.capframex.com/features">CapFrameX</a> kannst du die Frametimes aufzeichnen. Fahr dieselbe Strecke zweimal. Gibt es in derselben Kurve wieder einen Ausschlag? Dann stell die Schatten eine Stufe niedriger und fahr die Runde noch mal.</p>
<p>Vergleiche die Höhe der Ausschläge und wirf einen Blick auf die <a href="/ratgeber/gaming-pc-144-oder-240-fps/">1%-Lows</a>. Daran erkennst du, wie stark die Bildrate in den schwierigsten Szenen einbricht.</p>

<h2 id="eingabeverzoegerung">Was bringen Nvidia Reflex und AMD Anti-Lag 2?</h2>
<p>Du bewegst die Maus und das Fadenkreuz reagiert mit leichter Verzögerung? Wenn sich das Zielen auch im Offline-Training träge anfühlt, kannst du die Verbindung zum Server als Ursache ausschließen.</p>
<p>Probier in den Grafikeinstellungen <a href="https://www.nvidia.com/de-de/geforce/technologies/reflex/">Nvidia Reflex</a> oder <a href="https://www.amd.com/de/products/software/adrenalin/radeon-software-anti-lag.html">AMD Anti-Lag 2</a> aus, falls dein Spiel die Option anbietet. Beide stimmen CPU und Grafikkarte aufeinander ab, damit das Spiel schneller auf deine Eingaben reagiert.</p>
<table class="ep-bench gs-bench">
<caption>Von der Mausbewegung bis zum Bild <span>CS2 in 4K · Sehr hoch</span></caption>
<thead><tr><th scope="col">Grafikkarte</th><th scope="col">Aus</th><th scope="col">An</th></tr></thead>
<tbody><tr><th scope="row">RTX 4080 Super <small>Reflex</small></th><td>19,5 ms</td><td>15,3 ms</td></tr>
<tr><th scope="row">RX 7900 XTX <small>Anti-Lag 2</small></th><td>20,8 ms</td><td>15,1 ms</td></tr></tbody>
</table>
<p class="gs-foot">Quelle &nbsp;·&nbsp; <a href="https://www.computerbase.de/artikel/grafikkarten/counter-strike-2-amd-anti-lag-2-vs-nvidia-reflex-latenz-benchmark-test.88268/">ComputerBase, Mai 2024</a>. Gemessen mit LDAT. Niedrigere Werte sind besser.</p>
<p>In 4K war die Grafikkarte am Limit. Reflex sparte auf der GeForce 4,2 ms, Anti-Lag 2 auf der Radeon 5,7 ms. Im Full-HD-Test begrenzte die CPU die Bildrate. Dort war kein Vorteil messbar.</p>
<div class="ep-note"><p><strong>Und der Ping?</strong> Der gibt an, wie lange deine Daten zum Server und wieder zurück brauchen. Reflex und Anti-Lag 2 ändern daran nichts.</p></div>

<h2 id="ping">Kann Software deinen Ping in Fortnite senken?</h2>
<p>Du läufst in Fortnite durch eine Tür und stehst plötzlich wieder davor. Wenn du dich dabei flüssig umsehen kannst, lohnt sich ein Blick auf den Ping und den Paketverlust.</p>
<p>Öffne <strong>Einstellungen → Benutzeroberfläche im Spiel → HUD</strong>. Schalte die <a href="https://www.epicgames.com/help/c-34254770/c-38015632/a23914081?lang=de">Verbindungsstatistik</a> ein und bestätige mit „Anwenden“. Achte im Match darauf, was mit den Werten passiert, wenn deine Figur zurückspringt.</p>
<div class="gs-tests">
<section><h3>Erste Runde</h3><p>Spiel wie gewohnt. Liegt dein Ping meist bei 20 ms und schießt zwischendurch auf 150 ms? Notiere solche Spitzen und achte darauf, ob gleichzeitig Pakete verloren gehen.</p></section>
<section><h3>Zweite Runde</h3><p>Pausiere laufende Downloads und spiel in derselben Region weiter. Springt deine Figur immer noch zurück, teste eine weitere Runde mit LAN-Kabel statt <a href="/ratgeber/hat-mein-gaming-pc-wlan/">WLAN</a>.</p></section>
</div>
<details class="gs-ping">
<summary>Fortnite-Ping unter Windows messen</summary>
<div>
<p>Drücke <kbd>Windows</kbd> + <kbd>R</kbd>, gib <code>cmd</code> ein und drücke Enter. Kopiere den folgenden Befehl ins Fenster und bestätige erneut mit Enter. Dein PC schickt jetzt 50 Anfragen an einen deutschen Testserver von Epic.</p>
<pre><code>ping ping-de.ds.on.epicgames.com -n 50</code></pre>
<p>Vergleiche den höchsten Wert mit dem Durchschnitt. Bei 50 Anfragen entspricht schon eine fehlende Antwort 2 % Verlust. Wiederhole den Test, wenn das Spiel wieder flüssig läuft.</p>
<p>Die Werte aus <a href="https://www.epicgames.com/help/c-34254770/c-0/a22355516?lang=de">Epics Ping-Test</a> können von den Werten im Spiel abweichen. Dein Match läuft womöglich auf einem anderen Server und nutzt für die Datenübertragung ein anderes Protokoll.</p>
</div>
</details>
<h3 class="gs-sub">Wann lohnt sich ExitLag?</h3>
<p>Spielst du über LAN und hast nur in einer bestimmten Region einen hohen Ping? Dann nehmen deine Daten auf dem Weg zum Server vielleicht einen Umweg. <a href="https://www.exitlag.com/blog/packet-loss-test-how-to-run-and-fix-it/">ExitLag</a> sucht bei unterstützten Spielen nach einer günstigeren Route.</p>
<p>Eine andere Route kann aber auch <a href="https://partner.steamgames.com/doc/features/multiplayer/steamdatagramrelay">langsamer sein</a>. Spiel deshalb ein paar Runden in derselben Region, abwechselnd mit und ohne ExitLag. Erst wenn die Werte mit ExitLag zuverlässig besser sind, würde ich dafür zahlen.</p>

<h2 id="controller">Was, wenn das Spiel einen Controller verlangt?</h2>
<p>Du willst mit Maus und Tastatur spielen, aber das Spiel erkennt nur Controller? Dann kann <a href="https://help.rewasd.com/first-launch.html">reWASD</a> helfen. Das kostenpflichtige Programm übersetzt deine Eingaben so, als würdest du einen Controller benutzen.</p>
<p>Im Singleplayer kannst du so zum Beispiel mit WASD laufen und dich mit der Maus umsehen. Die Tasten übernehmen dabei die Funktion des linken Sticks, die Maus die des rechten.</p>
<p>Beim schnellen Umdrehen spürst du die <a href="https://help.rewasd.com/basic-functions/advanced-mouse-settings.html">Grenzen der Sticksteuerung</a>. Sobald der virtuelle Stick voll ausschlägt, dreht sich die Kamera mit maximalem Tempo, egal wie schnell du die Maus übers Pad ziehst.</p>
<p>Du hast schon einen Controller und möchtest zum Sprinten lieber eine Schultertaste drücken? In vielen Steam-Spielen kannst du die Tasten direkt über <a href="https://partner.steamgames.com/doc/features/steam_controller/concepts?l=german">Steam Input</a> neu belegen.</p>
<div class="ep-note"><p><strong>Vor dem ersten Online-Match</strong> solltest du die Spielregeln prüfen. In den Regeln für Call of Duty nennt <a href="https://support.activision.com/de/articles/call-of-duty-security-and-enforcement-policy">Activision</a> auch nicht zugelassene Programme zur Tastenbelegung. Bei einem Verstoß kann sich das Spiel schließen oder dein Konto gesperrt werden.</p></div>

<h2 id="clips">Was brauchst du für Voicechat, Clips und Streams?</h2>
<p>Mit <strong>Discord</strong> könnt ihr beim Wechsel von Fortnite zu CS2 einfach weiterquatschen. Klingst du für die anderen plötzlich weit weg? Prüfe mit dem <a href="https://support.discord.com/hc/de/articles/360020641332-Mikrofon-Test">Mikrofontest</a> unter „Sprache &amp; Video“, ob du übers Headset oder die Webcam sprichst.</p>
<p><strong>Für kurze Clips reicht oft Steam.</strong> Schalte unter „Einstellungen → Spielaufnahme“ die <a href="https://help.steampowered.com/de/faqs/view/23B7-49AD-4A28-9590">Hintergrundaufnahme</a> ein. So kannst du auch nach der Runde noch das entscheidende 1v3 ausschneiden und speichern.</p>
<p>Für einen Stream mit Facecam öffnest du in <strong>OBS Studio</strong> die Quellenliste. Zieh die <a href="https://obsproject.com/kb/game-capture-source">Spielaufnahme</a> unter die Webcam und mach eine kurze Testaufnahme. Versteht man dich auch mitten im Fight?</p>
<aside class="gs-dome" aria-label="Unser Projekt Software Dome">
<span>Auch von uns</span>
<h3>Du suchst Software für dein Unternehmen?</h3>
<p>Bei <a href="https://softwaredome.com/de/">Software Dome</a> helfen wir dir, die passende Lösung für dein Team zu finden. Wir vergleichen Angebote und verhandeln auf Wunsch den Preis direkt mit den Anbietern. Für dich ist die Beratung kostenlos.</p>
</aside>
