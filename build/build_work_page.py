"""Write work.html, the full film library, from gallery.json and index.html's head and nav.
Usage: python build/build_work_page.py   (run from the site root)"""
import html, json, re
from pathlib import Path

LABELS = {
    "wedding-decoration": "Wedding", "birthday-decoration": "Birthday", "name-ceremony": "Naming ceremony, barse",
    "javal-decoration": "Jawal", "couple-entry": "Couple entry", "baby-welcome": "Baby welcome",
    "baby-shower": "Baby shower, dohale jevan", "haldi-decoration": "Haldi", "mehandi-decoration": "Mehandi",
    "anniversary": "Anniversary", "car-decoration": "Wedding car",
}
PLAY = '<span class="film__play" aria-hidden="true"><svg viewBox="0 0 18 18"><path d="M4.5 2.6v12.8c0 .8.9 1.3 1.6.9l10.3-6.4c.6-.4.6-1.3 0-1.7L6.1 1.7c-.7-.4-1.6.1-1.6.9Z" fill="currentColor"/></svg></span>'


def build(root: Path) -> str:
    index = (root / "index.html").read_text(encoding="utf-8")
    gallery = json.loads((root / "gallery.json").read_text(encoding="utf-8"))
    head = index.split("</head>")[0]
    head = re.sub(r"<title>.*?</title>", "<title>Nik'sart Decoration: all decoration films</title>", head)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="Every decoration film by Nik\'sart Decoration of Yelur, Sangli, by function: weddings, birthdays, baby showers, naming ceremonies, haldi, mehandi and wedding cars.">', head)
    head = head.replace('href="https://niksartstudio.com/"', 'href="https://niksartstudio.com/work.html"')
    head = re.sub(r'<link rel="modulepreload"[^>]*>\n?', "", head)
    head = head.replace("</style>", """.library { height: auto !important; min-height: 0; padding-top: calc(var(--nav) + var(--s-8)); padding-bottom: var(--s-8); }
.library + .library { padding-top: var(--s-8); }
.library .grid { row-gap: var(--s-6); }
.jump { display: flex; flex-wrap: wrap; gap: var(--s-3) var(--s-5); margin-top: var(--s-6); }
@media (max-width: 639px) { .library .grid > * { grid-column: span 6; } }
@media (min-width: 640px) and (max-width: 1023px) { .library .grid > * { grid-column: auto / span 4; } }
</style>""")
    nav = index.split("<header", 1)[1].split("</header>")[0]
    nav = "<header" + nav.replace('href="#', 'href="index.html#') + "</header>"
    nav = nav.replace('href="index.html#top"', 'href="index.html"')
    footer = index.split("<footer", 1)[1].split("</footer>")[0]
    footer = "<footer" + footer.replace('href="#', 'href="index.html#').replace(" g2m", "") + "</footer>"
    footer = footer.replace('href="work.html"', 'href="#top"')
    total = sum(len(c["videos"]) for c in gallery)

    out = [head, "</head>\n<body>", nav, '<main id="top">']
    jumps = "".join(f'<a class="link" href="#{c["slug"]}">{html.escape(LABELS.get(c["slug"], c["label"]))}</a>' for c in gallery)
    out.append(f'''  <section class="library" aria-labelledby="lib-h"><div class="wrap">
    <div class="section-head"><h1 id="lib-h">All {total} decoration films</h1><p>Every setup we have filmed, by function. Tap a film to play it.</p></div>
    <nav class="jump" aria-label="Functions">{jumps}</nav>
  </div></section>''')
    for c in gallery:
        label = html.escape(LABELS.get(c["slug"], c["label"]))
        tiles = []
        for i, v in enumerate(c["videos"], 1):
            tiles.append(f'<div class="span-3"><button class="film" type="button" data-film="{v["src"]}" aria-label="Play {label.lower()} film {i}">'
                         f'<img src="{v["poster"]}" alt="{label} decoration by Nik\'sart Decoration, film {i}" loading="lazy">{PLAY}</button></div>')
        n = len(c["videos"])
        out.append(f'''  <section class="library" id="{c["slug"]}" aria-labelledby="{c["slug"]}-h"><div class="wrap">
    <div class="section-head section-head--row"><h2 id="{c["slug"]}-h">{label}</h2><p class="muted">{n} film{"s" if n != 1 else ""}</p></div>
    <div class="grid">{"".join(tiles)}</div>
  </div></section>''')
    out += ["</main>", footer, '<script type="module" src="assets/system.js"></script>',
            '<script type="module" src="assets/motion/motion.js"></script>', '<script src="films.js" defer></script>', "</body>\n</html>\n"]
    return "\n".join(out)


if __name__ == "__main__":
    root = Path(".")
    (root / "work.html").write_text(build(root), encoding="utf-8")
    print("work.html written")
