# 🎲 Kniffel

Ein grafisch aufwendiges Kniffel (Yahtzee) für 1–10 Spieler mit eigenen Farben, klassischer Wertungskarte, virtuellem 3D-Würfelbecher (Three.js) und Modus für echte Würfel.

**Online spielen:** https://maglat.github.io/kniffel/

## ✨ Features

- **👥 1–10 Spieler**: Spielerzahl vor dem Start wählen, Namen eintragen, jeder Spieler bekommt eine eigene Farbe (Farbe per Klick änderbar)
- **🎲 Virtuell**: In Blender modellierter brauner Leder-Würfelbecher (Wildleder-Innenfläche, Randband, Steppnähte) und abgerundete 3D-Würfel (GLB), physikbasierte Wurf-Animation mit Schwerkraft, Tischaufprall, Rollen und sanftem Einschwingen in die Slots, Schatten und Glow. Bis zu 3 Würfe pro Zug, Würfel per Klick halten (3D oder Wert-Chips)
- **🎨 Würfel-Themes**: 🎲 Augen, 🐾 Tiere, 🍓 Früchte, 🎄 Weihnachten, 🚀 Weltraum, 🌊 Ozean, 🍩 Süßes – Motive auf allen sechs Würfelflächen inklusive Zahlen-Badge, auch im Echte-Würfel-Modus
- **✋ Echte Würfel**: Normale Kniffel-Karte zum Mitspielen – gewürfelte Werte über fünf Würfel-Slots und die 1–6-Leiste (oder Tastatur 1–6) eintragen, Punkte werden automatisch berechnet
- **📋 Klassische Kniffel-Karte**: Einser bis Sechser, Bonus ab 63 (+35), Dreierpasch, Viererpasch, Full House, Kleine/Große Straße, Kniffel, Chance, Gesamtpunkte
- **👀 Punkte-Vorschau**: Nach dem Wurf zeigt jede offene Kategorie den möglichen Punktwert; Klick trägt ihn ein
- **🏆 Spielende**: Rangliste mit allen Spielern, Farben und Gesamtpunkten, Konfetti und Sound
- **🎨 Optik**: Animierter Farbverlauf, Glas-Panels, angenehme dunkle Grün-/Blau-/Gold-Palette, Spielerfarben überall sichtbar
- **💾 Speicherung**: Spieler-Setup, Modus und Sound werden im Browser gemerkt

## 🕹️ Steuerung

- **Virtuell**: `🎲 Würfeln` (oder Leertaste), Würfel anklicken zum Halten, Kategorie mit Vorschau anklicken zum Eintragen
- **Echte Würfel**: Würfel-Slot anklicken, dann Zahl 1–6 über die Würfelleiste oder Tastatur wählen; `Leeren` setzt die Eingabe zurück
- **Spielerleiste**: Aktiver Spieler ist farbig hervorgehoben, Gesamtpunkte jedes Spielers sichtbar
- **🔄**: Neues Spiel mit gleichen Spielern · **⚙️**: zurück zum Setup · **🔊**: Sound an/aus

## 🛠️ Technologie

- **Blender-Modelle**: `tools/build_models.py` erzeugt einen braunen Leder-Würfelbecher mit Wildleder-Innenfläche, Randband, senkrechter Naht und Bodennaht inklusive cremefarbener Stiche und dunkler Einstichlöcher sowie abgerundete Würfel mit UV-Atlas pro Fläche, exportiert als `assets/cup.glb` und `assets/die.glb`
- Three.js (`vendor/three.module.min.js` + lokaler `GLTFLoader`) für Becher, Würfel, Licht und Schatten
- cannon-es (`vendor/cannon-es.js`) für die physikbasierte Würfel-Simulation (Schwerkraft, Box-Kollisionen mit dem Tisch, Reibung, Rotation)
- Canvas 2D für Konfetti und Würfel-Motiv-Atlasse
- Web Audio API für Würfel-/Punkt-Sounds
- Eine einzelne `index.html`, keine Build-Tools

## 📱 Deployment

- ✅ GitHub Pages: https://maglat.github.io/kniffel/
- Netlify / Vercel / eigener Webserver
- Lokal per Webserver öffnen (Three.js wird als ES-Modul geladen)

## 📝 License

Dieses Projekt ist kostenlos zur Verfügung gestellt.
