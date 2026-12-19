# Zweefvlieg taakplanner

Webbased taakplanner voor zweefvliegtaken, geïnspireerd op proSoar. Eén statisch bestand (`index.html`), geen server nodig.

## Functies
- Kaart (OpenTopoMap, OpenStreetMap, luchtfoto) met keerpunten
- Eigen keerpunten laden uit SeeYou `.cup` (slepen of kiezen), blijft in de browser
- Taak klikken: start (lijn/cilinder), keerpunten (cilinder, FAI-sector, keyhole), finish (lijn/cilinder)
- Racing task en AAT (min/max-afstand, nodige snelheid)
- Nominale en geoptimaliseerde afstand, taaktijd op kruissnelheid
- FAI-driehoekcontrole (28%-regel, en 25/45% vanaf 750 km) en FAI-gebied op de kaart
- Vrije punten (versleepbaar), ongedaan maken (Ctrl+Z), taken opslaan in de browser, deelcode
- Export naar XCSoar `.tsk` en SeeYou `.cup`

## Deployen op GitHub Pages
1. Zet `index.html` in de root van een repository.
2. Settings → Pages → Source: *Deploy from a branch* → `main` / `/ (root)`.
3. Na een minuut staat de planner op `https://preshantram-collab.github.io/taakplanner-/`.

Let op: de meegeleverde voorbeeld-keerpunten hebben posities bij benadering. Gebruik voor echte vluchten een officieel keerpuntbestand.

## Meegeleverde data
- `data/nl.cup`, `data/de.cup`: vliegvelden en keerpunten uit de XCSoar data-repository
- `data/de_air.txt`: luchtruim Duitsland (DFS, CC BY 4.0, via XCSoar data-repository)
- `data/nl_air.txt`: luchtruim Nederland (SoaringWeb), wordt opgehaald door de workflow *Data bijwerken*

De workflow `.github/workflows/update-data.yml` ververst deze bestanden elke maandag. Je kunt hem ook handmatig starten onder Actions → Data bijwerken → Run workflow.

Alleen bedoeld voor planning, niet voor navigatie. Controleer altijd de actuele AIP en NOTAMs.

## Automatisch bijwerken
De app vergelijkt `APP_VERSION` in `index.html` met `version.json`. Versies volgen het schema 1.0.x: verhoog bij elke wijziging het laatste getal in beide bestanden; geopende apps laden de nieuwe versie dan vanzelf.
