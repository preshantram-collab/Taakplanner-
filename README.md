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
