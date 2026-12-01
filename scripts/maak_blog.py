#!/usr/bin/env python3
"""Maakt van een changelog (changes.json) een blog die klaar is voor WordPress.

Per changelog-map komen er drie bestanden bij:
  blog.html                    -> inhoud van het bericht (plakken in de code-editor van WordPress)
  blog.json                    -> titel, slug, URL en samenvatting (gebruikt door de nieuwsbrief-builder)
  changelog-<maand>-<jaar>.png -> de cover, als uitgelichte afbeelding uploaden

Gebruik:
  python3 scripts/maak_blog.py changelogs/2026/12/01/changes.json [meer bestanden...]
  python3 scripts/maak_blog.py --alle        # alle changelogs zonder blog.html
Een bestaande blog.html wordt niet overschreven, tenzij je --opnieuw meegeeft.
"""
import html, json, re, sys, urllib.request
from pathlib import Path

SITE = "https://lyrawms.nl/blog/"
CALENDLY = "https://calendly.com/thies-lyrawms/30min"
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
           "augustus", "september", "oktober", "november", "december"]
SECTIES = [("feature", "Nieuwe functies"), ("improvement", "Verbeteringen"), ("fix", "Opgeloste problemen")]


def schoon(s):
    """Geen en/em dashes en tildes in de tekst."""
    s = str(s or "")
    s = re.sub(r"(\d)\s*[–—]\s*(\d)", r"\1 tot \2", s)
    s = re.sub(r"\s*[–—]\s*", ", ", s)
    s = re.sub(r"~\s*", "circa ", s)
    return s.replace("‑", "-").strip()


def klein(naam):
    """'Snellere picklists' -> 'snellere picklists', maar 'WeGrow vervoerder' en 'ASN' blijven zo."""
    naam = schoon(naam)
    eerste = naam.split(" ")[0]
    if len(eerste) > 1 and eerste[0].isupper() and eerste[1:].islower():
        return naam[0].lower() + naam[1:]
    return naam


def opsomming(delen):
    return delen[0] if len(delen) == 1 else ", ".join(delen[:-1]) + " en " + delen[-1]


def slugify(s):
    s = s.lower()
    for a, b in {"á": "a", "à": "a", "ä": "a", "é": "e", "è": "e", "ë": "e", "ê": "e", "ï": "i", "í": "i",
                 "ó": "o", "ö": "o", "ú": "u", "ü": "u", "&": " "}.items():
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def uitgelicht(items, n=3):
    """Zelfde volgorde als de builder: eerst de update met cover, dan nieuwe functies, dan verbeteringen."""
    score = lambda it: (0 if it.get("image") else 1, {"feature": 0, "improvement": 1}.get(it.get("type"), 2))
    kandidaten = [(score(it), i, it) for i, it in enumerate(items) if it.get("type") != "fix"]
    return [it for _, _, it in sorted(kandidaten, key=lambda x: (x[0], x[1]))[:n]]


# Zelfde inline opmaak als de eerdere changelog-blogs op lyrawms.nl
FONT = "font-family:'Poppins',Helvetica,Arial,Lucida,sans-serif;"
STIJL = {
    "wrap":  FONT + "color:#090909;line-height:1.6em;font-size:18px;",
    "intro": "font-size:18px;color:#444;font-style:italic;line-height:1.6em;margin-bottom:2rem;padding-bottom:1.5rem;border-bottom:1px solid #d6e6ff;" + FONT,
    "h3":    FONT + "font-weight:700;color:#081539;font-size:24px;line-height:1.3em;margin:2rem 0 0.75rem;",
    "h4":    FONT + "font-weight:700;color:#081539;font-size:20px;line-height:1.3em;margin:1.5rem 0 0.5rem;",
    "p":     "font-size:18px;color:#090909;line-height:1.6em;margin-bottom:1.25rem;" + FONT + "font-weight:400;",
    "cta":   "display:inline-block;background:#4286F6;color:#ffffff;padding:15px 30px;border-radius:5px;font-size:15px;font-weight:700;text-decoration:none;" + FONT,
}


def blok(tag, inhoud, stijl=None):
    return f'<{tag} style="{STIJL[stijl or tag]}">{inhoud}</{tag}>'


def maak(pad: Path, opnieuw=False):
    map_ = pad.parent
    if (map_ / "blog.html").exists() and not opnieuw:
        print(f"Overgeslagen (blog.html bestaat al): {map_}")
        return
    items = json.loads(pad.read_text(encoding="utf-8"))
    jaar, maand_nr, _ = map(int, map_.parts[-3:])
    # De changelog van begin deze maand gaat over de vorige maand
    maand_nr, jaar = (maand_nr - 1, jaar) if maand_nr > 1 else (12, jaar - 1)
    maand = MAANDEN[maand_nr - 1]

    top = uitgelicht(items)
    titel = f"{maand.capitalize()} {jaar}: {opsomming([klein(it['name']) for it in top])}"
    slug = slugify(titel)
    e = lambda s: html.escape(schoon(s), quote=False)

    intro = (f"Deze maand draait om {e(opsomming([klein(it['name']) for it in top[:2]]))}. "
             f"Daarnaast vind je hieronder alle andere nieuwe functies, verbeteringen en opgeloste problemen van {maand} op een rij.")
    delen = [f'<div style="{STIJL["wrap"]}">', blok("p", intro, "intro")]
    for type_, kop in SECTIES:
        groep = [it for it in items if it.get("type") == type_]
        if not groep:
            continue
        delen.append(blok("h3", kop))
        for it in groep:
            delen.append(blok("h4", e(it["name"])))
            tekst = e(it["text"])
            if it.get("link"):
                tekst += f' <a href="{html.escape(it["link"])}">Lees meer</a>'
            delen.append(blok("p", tekst))
    delen.append(blok("p", "Benieuwd hoe deze updates in jouw magazijn uitpakken? Plan een call en we lopen het samen door."))
    delen.append(f'<a href="{CALENDLY}" target="_blank" rel="noopener" style="{STIJL["cta"]}">Plan een call &rarr;</a>')
    delen.append("</div>")
    (map_ / "blog.html").write_text("\n".join(delen) + "\n", encoding="utf-8")

    cover_url = next((it["image"] for it in items if it.get("image")), None)
    cover_bestand = None
    if cover_url:
        cover_bestand = f"changelog-{maand}-{jaar}" + Path(cover_url).suffix
        try:
            with urllib.request.urlopen(cover_url, timeout=30) as r:
                (map_ / cover_bestand).write_bytes(r.read())
        except Exception as err:
            print(f"Cover downloaden mislukt ({err}); de URL staat in blog.json.")
            cover_bestand = None

    meta = {
        "titel": titel,
        "slug": slug,
        "url": SITE + slug + "/",
        "maand": maand,
        "jaar": jaar,
        "uitgelicht": [schoon(it["name"]) for it in top],
        "samenvatting": html.unescape(re.sub("<[^>]+>", "", intro)),
        "seo_titel": f"{maand.capitalize()} {jaar}: {opsomming([klein(it['name']) for it in top[:2]])} - Lyra WMS",
        "seo_beschrijving": f"{maand.capitalize()} {jaar} in Lyra WMS: {opsomming([klein(it['name']) for it in top] + ['meer verbeteringen'])}.",
        "seo_focuswoord": f"Lyra WMS {maand} {jaar}",
        "cover_alt": f"Changelog {maand} {jaar}",
        "cover_url": cover_url,
        "cover_bestand": cover_bestand,
    }
    (map_ / "blog.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Blog gemaakt: {map_ / 'blog.html'}  ({titel})")


if __name__ == "__main__":
    args = sys.argv[1:]
    opnieuw = "--opnieuw" in args
    paden = [Path(a) for a in args if not a.startswith("--")]
    if "--alle" in args:
        paden = sorted(Path("changelogs").glob("*/*/*/changes.json"))
    for p in paden:
        maak(p, opnieuw)
