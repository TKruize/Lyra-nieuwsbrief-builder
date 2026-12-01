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


def blok(tag, inhoud, niveau=None):
    if tag == "h":
        attrs = ' {"level":%d}' % niveau if niveau != 2 else ""
        return f'<!-- wp:heading{attrs} -->\n<h{niveau} class="wp-block-heading">{inhoud}</h{niveau}>\n<!-- /wp:heading -->'
    return f"<!-- wp:paragraph -->\n<p>{inhoud}</p>\n<!-- /wp:paragraph -->"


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

    delen = [blok("p", f"Deze maand draait om {e(opsomming([klein(it['name']) for it in top[:2]]))}. "
                       f"Hieronder lees je alle nieuwe functies, verbeteringen en opgeloste problemen van {maand} op een rij.")]
    for type_, kop in SECTIES:
        groep = [it for it in items if it.get("type") == type_]
        if not groep:
            continue
        delen.append(blok("h", kop, 2))
        for it in groep:
            delen.append(blok("h", e(it["name"]), 3))
            tekst = e(it["text"])
            if it.get("link"):
                tekst += f' <a href="{html.escape(it["link"])}">Lees meer</a>'
            delen.append(blok("p", tekst))
    delen.append(blok("p", "Benieuwd hoe deze updates in jouw magazijn uitpakken? Plan een call en we lopen het samen door."))
    delen.append(blok("p", f'<a href="{CALENDLY}">Plan een call &rarr;</a>'))
    (map_ / "blog.html").write_text("\n\n".join(delen) + "\n", encoding="utf-8")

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
        "samenvatting": f"Alle nieuwe functies, verbeteringen en opgeloste problemen in Lyra WMS van {maand} {jaar}.",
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
