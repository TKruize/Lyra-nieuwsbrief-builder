# Lyra WMS Nieuwsbrief Builder

Een webformulier waarmee je de maandelijkse nieuwsbrief van Lyra WMS invult en direct de HTML krijgt voor het HTML-blok in HubSpot. Geen technische kennis nodig.

## Zo gebruik je het

1. Open de builder in je browser.
2. Vul de velden in. Rechts zie je meteen een preview (desktop en mobiel).
3. Kijk bij **Check** of er nog iets ontbreekt, zoals een afbeelding die niet in HubSpot staat.
4. Klik op **Kopieer HTML** en plak het in het HTML-blok van je HubSpot-marketingmail.

Wat je invult blijft bewaard in je browser. Met **Concept opslaan** download je je invoer als bestand, zodat een collega het met **Concept laden** kan openen en afmaken.

## Regels die de builder automatisch toepast

- Logo, hero en afsluiting staan er altijd in.
- Optionele secties (Nieuwe functies, Nieuws, Tip, Kaarten) verschijnen alleen als je ze invult.
- Afbeeldingen alleen als er een URL is. Upload ze in HubSpot Bestanden, 1040 px breed.
- Eén kaart wordt over de volle breedte getoond, twee kaarten naast elkaar.
- Doelgroep **Prospects**: lege knop wordt automatisch "Plan een gesprek" met de Calendly-link.
- Doelgroep **Klanten**: knoptekst en link vul je zelf in.
- Bijzondere tekens (é, ë, &, emoji) worden automatisch omgezet naar HTML-entiteiten.
- Een link verschijnt alleen als je zowel de link als de linktekst invult. Vul je er maar één in, dan laat de builder de link weg en meldt hij dat in de check.

## In cijfers (optioneel)

Het blok **In cijfers** staat tussen de intro en Nieuwe functies. Gebruik het voor cijfers die je wilt uitlichten, zoals een BFCM-analyse. Je vult in:

- een korte subtekst onder de kop (optioneel)
- een hoofdcijfer met een toelichting
- een top 3. Eindigt een waarde op %, dan komt er een balkje onder.
- een subkop met tekst

Laat je alles leeg, dan verdwijnt het blok.

## Changelog en blog

Begin van de maand zet de developer de updates in `changelogs/<jaar>/<maand>/<dag>/changes.json`. Daarna gebeurt dit vanzelf:

- **Blog:** een GitHub Action zet in dezelfde map drie bestanden klaar:
  - `blog.html`: de inhoud van het blogbericht. Plak die in WordPress via de code-editor (Ctrl+Shift+Alt+M).
  - `blog.json`: de titel, de slug en de samenvatting.
  - `changelog-<maand>-<jaar>.png`: de cover. Upload hem als uitgelichte afbeelding.
- **Builder:** de builder haalt de nieuwste changelog op, zet de belangrijkste updates in **Nieuwe functies** en vult het blok **Alle nieuwe functies en verbeteringen** met de cover en de link naar de blog.

Gebruik in WordPress precies de slug uit `blog.json`. Alleen dan klopt de link in de nieuwsbrief.

Je kunt de blog ook zelf maken: `python3 scripts/maak_blog.py changelogs/2026/12/01/changes.json`.

## Online zetten via GitHub Pages

1. Maak op GitHub een nieuwe repository aan, bijvoorbeeld `lyra-nieuwsbrief-builder`.
2. Upload `index.html` en `README.md` via **Add file → Upload files** en klik op **Commit changes**.
3. Ga naar **Settings → Pages**.
4. Kies bij **Source** voor **Deploy from a branch**, selecteer `main` en map `/ (root)`, en klik op **Save**.
5. Na een minuut staat de builder online op `https://<jouw-gebruikersnaam>.github.io/lyra-nieuwsbrief-builder/`. Deel die link met je collega's.

Let op: GitHub Pages is gratis voor openbare repositories. Bij een privé repository heb je een betaald GitHub-abonnement nodig. In de builder staan geen geheime gegevens, alleen de template, het logo en de Calendly-link.

## Aanpassen

Vaste gegevens staan bovenaan het script in `index.html`:

```js
const LOGO_URL = '...';
const CALENDLY = 'https://calendly.com/thies-lyrawms/30min';
const AFZENDER = 'Thies';
```

Wil een collega onder eigen naam versturen, pas dan `AFZENDER` aan. Wijzigingen aan de opmaak van de mail zelf doe je in de functie `generate()`.

## Onderwerpregel en preview-tekst

Die maakt de builder niet. Vul ze zelf in HubSpot in, of laat Claude in het project "Lyra WMS nieuwsbrief" een paar opties maken.
