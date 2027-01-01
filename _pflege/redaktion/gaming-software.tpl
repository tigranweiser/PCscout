<h2 id="grundausstattung">Was gehört auf einen neuen Gaming-PC?</h2>
<p>Für die erste Runde reichen meist <strong>Grafiktreiber und Launcher</strong>. Counter-Strike 2 startest du über Steam, Fortnite über den Epic Games Launcher.</p>
<p>Lass zuerst Windows Update laufen. Fehlt danach noch der Grafiktreiber, hol ihn direkt bei Nvidia, AMD oder Intel.</p>
<nav class="gs-pick read-links" aria-label="Direkt zum passenden Abschnitt">
<a href="#ruckler"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2 13h5l3-9 4 16 3-10 2 3h3"/></svg><span>Das Bild stockt</span><small>Steam und CapFrameX</small></a>
<a href="#eingabeverzoegerung"><svg aria-hidden="true" viewBox="0 0 24 24"><rect x="5" y="2" width="14" height="20" rx="7"/><path d="M5 10h14m-7 0V2"/></svg><span>Die Maus reagiert spät</span><small>Reflex und Anti-Lag 2</small></a>
<a href="#ping"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2 8q10-9 20 0M5.5 12q6.5-6 13 0M9 16q3-3 6 0"/><circle cx="12" cy="19.5" r=".7"/></svg><span>Die Figur springt zurück</span><small>Ping und Paketverlust</small></a>
<a href="#controller"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M8 6h8c3 0 4 2 5 6l1 5c.3 2-1.6 3.2-3.1 2l-3.1-3H8.2l-3.1 3c-1.5 1.2-3.4 0-3.1-2l1-5c1-4 2-6 5-6Z"/><path d="M6 11h4m-2-2v4m7-1h.1m2.4-2h.1"/></svg><span>Das Spiel verlangt ein Gamepad</span><small>reWASD und Steam Input</small></a>
<a href="#clips"><svg aria-hidden="true" viewBox="0 0 24 24"><rect x="2" y="5" width="14" height="14" rx="3"/><path d="m16 10 6-3v10l-6-3z"/></svg><span>Voicechat, Clips und Streams</span><small>Discord, Steam und OBS</small></a>
</nav>

<h2 id="ruckler">Warum ruckelt das Spiel trotz 120 FPS?</h2>
<p>Mitten in der Kurve hängt das Bild. Du landest im Kiesbett, obwohl der FPS-Zähler 120 anzeigt. Wie passt das zusammen?</p>
<p>Auch bei 120 FPS im Schnitt kann ein einzelnes Bild zu spät kommen. Das siehst du an der <strong>Frametime</strong>, der Zeit zwischen zwei Bildern.</p>
<h3 class="gs-sub">So findest du den Ruckler</h3>
<ol class="gs-steps">
<li><strong>FPS einblenden.</strong> Öffne in Steam „Einstellungen → Im Spiel“. Aktiviere dort die Leistungsüberwachung im Overlay.</li>
<li><strong>Dieselbe Szene wiederholen.</strong> Zeichne mit CapFrameX zwei Runden auf. Siehst du bei den Frametimes an derselben Stelle wieder eine Spitze?</li>
<li><strong>Eine Einstellung ändern.</strong> Stell zum Beispiel die Schatten eine Stufe niedriger. Wird der Ausschlag in der nächsten Runde kleiner?</li>
</ol>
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
<p id="gs-even-txt" class="gs-smooth">Alle <strong>8,33 ms</strong> erscheint ein neues Bild. Du fährst flüssig durch die Kurve.</p>
<p id="gs-spike-txt" class="gs-stop">Auf Bild 61 wartest du <strong>50 ms</strong>. Sonst siehst du in dieser Zeit sechs Bilder. Die übrigen Bilder kommen etwas schneller, darum bleibt der Schnitt bei 120 FPS.</p>
</div>
</fieldset>

<h2 id="eingabeverzoegerung">Warum reagiert meine Maus so spät?</h2>
<p>Zieht das Fadenkreuz auch im Offline-Training hinterher? Dann kannst du die Verbindung zum Spielserver als Ursache ausschließen.</p>
<p>Schau in den Grafikeinstellungen nach <strong>Nvidia Reflex</strong> oder <strong>AMD Anti-Lag 2</strong>. Wenn dein Spiel die passende Option anbietet, schalte sie ein und probier dieselbe Übung noch einmal.</p>
<table class="ep-bench gs-bench">
<caption>Eingabeverzögerung in CS2 <span>4K · Details auf „Sehr hoch“</span></caption>
<thead><tr><th scope="col">Grafikkarte</th><th scope="col">Aus</th><th scope="col">An</th></tr></thead>
<tbody><tr><th scope="row">RTX 4080 Super <small>Reflex</small></th><td>19,5 ms</td><td>15,3 ms</td></tr>
<tr><th scope="row">RX 7900 XTX <small>Anti-Lag 2</small></th><td>20,8 ms</td><td>15,1 ms</td></tr></tbody>
</table>
<p class="gs-foot">Messwerte von ComputerBase, Mai 2024. Je kleiner der Wert, desto früher siehst du die Bewegung.</p>
<p>Im 4K-Test war die Grafikkarte am Limit. Reflex sparte auf der GeForce 4,2 ms, Anti-Lag 2 auf der Radeon 5,7 ms. Im Full-HD-Test begrenzte die CPU die Bildrate. Dort war kein Vorteil messbar.</p>

<h2 id="ping">Was hilft bei hohem Ping in Fortnite?</h2>
<p>Du läufst durch eine Tür und stehst plötzlich wieder davor. Läuft das Bild dabei flüssig, prüf zuerst deine Verbindung.</p>
<p>Der <strong>Ping</strong> verrät dir, wie lange Daten zum Server und zurück brauchen. Bei <strong>Paketverlust</strong> kommen manche davon gar nicht an.</p>
<h3 class="gs-sub">So grenzt du die Ursache ein</h3>
<ol class="gs-steps">
<li><strong>Verbindungsstatistik einschalten.</strong> Du findest sie unter „Einstellungen → Benutzeroberfläche im Spiel → HUD“. Steigt der Ping oder der Paketverlust, wenn deine Figur zurückspringt?</li>
<li><strong>Downloads und Updates pausieren.</strong> Spiel noch eine Runde in derselben Region. Bleibt der Ping jetzt stabil, war die Leitung womöglich ausgelastet.</li>
<li><strong>Per LAN spielen.</strong> Verschwinden die Aussetzer mit dem Kabel, liegt es wahrscheinlich am WLAN.</li>
</ol>
<details class="gs-ping">
<summary>Zusatztest unter Windows</summary>
<div>
<p>Drücke <kbd>Windows</kbd> + <kbd>R</kbd>, tippe <code>cmd</code> ein und drücke Enter. Mit diesem Befehl schickst du 50 Anfragen an einen deutschen Testserver von Epic.</p>
<pre><code>ping ping-de.ds.on.epicgames.com -n 50</code></pre>
<p>Vergleiche den höchsten Wert mit dem Durchschnitt. Eine fehlende Antwort entspricht hier schon 2 % Verlust. Wiederhole die Messung, wenn das Spiel wieder flüssig läuft.</p>
<p>Die Werte können vom Match abweichen. Fortnite nutzt ein anderes Übertragungsprotokoll und kann dich mit einem anderen Server verbinden.</p>
</div>
</details>
<h3 class="gs-sub">Wann lohnt sich ExitLag?</h3>
<p>Ist der Ping selbst über LAN nur in einer bestimmten Region hoch, nehmen deine Daten womöglich einen Umweg. ExitLag kann bei unterstützten Spielen eine andere Route zum Server wählen.</p>
<p>Spiel in derselben Region abwechselnd mit und ohne ExitLag. Das Abo lohnt sich nur, wenn der Ping oder der Paketverlust über mehrere Runden spürbar sinkt.</p>

<h2 id="controller">Was tun, wenn das Spiel ein Gamepad verlangt?</h2>
<h3 class="gs-sub">Mit Maus und Tastatur spielen</h3>
<p>Mit <strong>reWASD</strong> kannst du ein Gamepad simulieren. Im kostenpflichtigen Programm legst du zum Beispiel den linken Stick auf WASD und den rechten auf die Maus.</p>
<p>Beim schnellen Umdrehen merkst du den Unterschied zur normalen Maussteuerung. Sobald der virtuelle Stick voll ausschlägt, dreht sich die Kamera nicht mehr schneller.</p>
<div class="ep-note"><p><strong>Vor dem Online-Match die Regeln prüfen.</strong> Activision kann in Call of Duty gegen unerlaubte Programme zur Tastenbelegung vorgehen. Bei Verstößen kann sich das Spiel schließen oder dein Konto gesperrt werden.</p></div>
<h3 class="gs-sub">Tasten am Controller ändern</h3>
<p>Du hast schon ein Gamepad und willst zum Sprinten lieber eine Schultertaste drücken? In vielen Steam-Spielen reicht dafür <strong>Steam Input</strong>. Ein zusätzliches Programm kannst du dir dann sparen.</p>

<h2 id="clips">Was brauche ich für Voicechat, Clips und Streams?</h2>
<dl class="gs-tools">
<div><dt>Voicechat <span>Discord</span></dt><dd>Mit Discord könnt ihr beim Wechsel von Fortnite zu CS2 weiterquatschen. Klingst du weit weg? Vielleicht ist unter „Sprache &amp; Video“ das Mikro der Webcam statt des Headsets ausgewählt.</dd></div>
<div><dt>Clips <span>Steam</span></dt><dd>Aktiviere unter „Einstellungen → Spielaufnahme“ die Hintergrundaufnahme. So kannst du dein 1v3 auch nach der Runde noch ausschneiden und speichern.</dd></div>
<div><dt>Streams <span>OBS Studio</span></dt><dd>Zieh die Spielaufnahme in der Quellenliste unter die Webcam, damit die Facecam sichtbar bleibt. Hör dir vor dem Stream eine Testaufnahme an. Versteht man dich auch mitten im Fight?</dd></div>
</dl>

<div class="gs-end">
<details class="gs-refs">
<summary>Quellen und Anleitungen</summary>
<div class="gs-list">
<section><h3>Erste Schritte</h3>
<ul><li><a href="https://store.epicgames.com/download?lang=de">Epic Games – Launcher für Windows</a></li>
<li><a href="https://support.microsoft.com/de-de/windows/hardware/drivers/automatically-get-recommended-and-updated-hardware-drivers">Microsoft – Treiber über Windows Update</a></li>
</ul></section>
<section><h3>Ruckler und FPS</h3>
<ul><li><a href="https://help.steampowered.com/de/faqs/view/3462-CD4C-36BD-5767">Steam – Leistungsanzeige im Spiel</a></li>
<li><a href="https://www.capframex.com/features">CapFrameX – Frametimes aufzeichnen und auswerten</a></li>
</ul></section>
<section><h3>Eingabeverzögerung</h3>
<ul><li><a href="https://www.nvidia.com/de-de/geforce/technologies/reflex/">Nvidia – Reflex</a></li>
<li><a href="https://www.amd.com/de/products/software/adrenalin/radeon-software-anti-lag.html">AMD – Radeon Anti-Lag 2</a></li>
<li><a href="https://www.computerbase.de/artikel/grafikkarten/counter-strike-2-amd-anti-lag-2-vs-nvidia-reflex-latenz-benchmark-test.88268/">ComputerBase – Latenztest in CS2 vom Mai 2024</a></li>
</ul></section>
<section><h3>Ping und Paketverlust</h3>
<ul><li><a href="https://www.epicgames.com/help/c-34254770/c-38015632/a23914081?lang=de">Epic Games – Verbindungsstatistik in Fortnite</a></li>
<li><a href="https://www.epicgames.com/help/c-34254770/c-0/a22355516?lang=de">Epic Games – Ping-Test unter Windows</a></li>
<li><a href="https://www.exitlag.com/blog/packet-loss-test-how-to-run-and-fix-it/">ExitLag – Wie die Routenwahl funktioniert</a></li>
<li><a href="https://partner.steamgames.com/doc/features/multiplayer/steamdatagramrelay">Valve – Wann eine alternative Route langsamer ist</a></li>
</ul></section>
<section><h3>Controller und Tastenbelegung</h3>
<ul><li><a href="https://help.rewasd.com/first-launch.html">reWASD – Virtuelles Gamepad einrichten</a></li>
<li><a href="https://help.rewasd.com/basic-functions/advanced-mouse-settings.html">reWASD – Mausbewegungen auf den Stick übertragen</a></li>
<li><a href="https://partner.steamgames.com/doc/features/steam_controller/concepts?l=german">Valve – Tasten mit Steam Input belegen</a></li>
<li><a href="https://support.activision.com/de/articles/call-of-duty-security-and-enforcement-policy">Activision – Regeln für Call of Duty</a></li>
</ul></section>
<section><h3>Voicechat, Clips und Streams</h3>
<ul><li><a href="https://support.discord.com/hc/de/articles/360020641332-Mikrofon-Test">Discord – Mikrofon testen</a></li>
<li><a href="https://help.steampowered.com/de/faqs/view/23B7-49AD-4A28-9590">Steam – Spielaufnahme einrichten</a></li>
<li><a href="https://obsproject.com/kb/game-capture-source">OBS Studio – Spielaufnahme unter Windows</a></li>
</ul></section>
</div>
</details>
<details class="gs-refs">
<summary>Passende PCScout-Ratgeber</summary>
<div class="gs-list gs-related"><ul>
<li><a href="/ratgeber/gaming-pc-144-oder-240-fps/">144 oder 240 FPS – was sagen die 1%-Lows aus?</a></li>
<li><a href="/ratgeber/hat-mein-gaming-pc-wlan/">Hat mein Gaming-PC WLAN?</a></li>
</ul></div>
</details>
</div>

<aside class="gs-dome" aria-label="Unser Projekt Software Dome">
<span>Auch von uns</span>
<h3>Du suchst Software für dein Unternehmen?</h3>
<p>Wir vergleichen Angebote für dein Team und verhandeln auf Wunsch den Preis. Die Beratung ist für dich kostenlos.</p>
<a href="https://softwaredome.com/de/">Software Dome</a>
</aside>
