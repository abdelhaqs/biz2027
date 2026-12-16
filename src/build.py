"""Build the static site and the CSV data files.

pip install markdown
python3 src/build.py
"""
import csv
import html
import re
from collections import defaultdict
from pathlib import Path

import markdown

from data import PUBLICATIONS, SHEETS

with open(Path(__file__).parent / "glovo.csv", encoding="utf-8") as _f:
    _rows = list(csv.reader(_f))
SHEETS["glovo-patisseries-rabat-casablanca"] = (_rows[0], [
    r[:8] + [f"https://glovoapp.com/fr/ma/{r[0].lower()}/stores/{r[8]}"] for r in _rows[1:]])

# Feuilles du 15/12 (liens réseaux, nouveaux vendeurs, TikTok, YouTube, sites web)
FEUILLES = {
    "reseaux-sur-commande": "reseaux-sur-commande.csv",
    "reseaux-kenitra": "reseaux-kenitra.csv",
    "nouveaux-vendeurs-kenitra": "nouveaux-vendeurs-kenitra.csv",
    "tiktok-patisseries": "tiktok.csv",
    "youtube-chaines": "youtube.csv",
    "sites-web-patisseries": "sites-web.csv",
    "reseaux-glovo": "reseaux-glovo.csv",
    "sans-gluten-sucre-casa-rabat": "sans-gluten-sucre-casa-rabat.csv",
    "enseignes-sans-gluten-sucre-casa-rabat": "enseignes-sans-gluten-sucre-casa-rabat.csv",
}
for _key, _file in FEUILLES.items():
    with open(Path(__file__).parent / "feuilles" / _file, encoding="utf-8") as _f:
        _rows = list(csv.reader(_f))
    SHEETS[_key] = (_rows[0], [[int(v) if v.isdigit() else v for v in r] for r in _rows[1:]])

SRC = Path(__file__).parent
OUT = SRC.parent
DATA = OUT / "data"

PAGES = [
    ("index.html", "plan.md", "Le plan"),
    ("sans-gluten-sucre.html", "sans-gluten-sucre.md", "Sans gluten et sans sucre"),
    ("concurrence.html", "concurrence.md", "Concurrence"),
    ("marche-local.html", "marche-local.md", "Marché local et tendances"),
    ("fiches-techniques.html", "fiches-techniques.md", "Fiches techniques"),
]

FILTER_JS = """<script>
function filtrer(input){var q=input.value.toLowerCase();var el=input.parentElement;
while(el&&!(el.querySelector&&el.querySelector('table'))){el=el.nextElementSibling;}
if(!el)return;el.querySelectorAll('tbody tr').forEach(function(tr){
tr.style.display=tr.textContent.toLowerCase().indexOf(q)>-1?'':'none';});}
</script>"""

NUMERIC = {"Note", "Avis", "Note Google", "Avis Google", "Abonnés", "Likes", "Commentaires", "Fois cité", "Comptes", "Publications", "Likes cumulés", "Likes moyens"}


def fmt(value):
    if isinstance(value, (int, float)):
        return f"{value:,.0f}".replace(",", " ")
    return str(value)


def a(url, label):
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(label)}</a>'


def short(url):
    """Readable label for a link: @compte for Instagram, the domain for a site."""
    m = re.match(r"https?://(?:www\.)?instagram\.com/p/", url)
    if m:
        return "voir le post"
    m = re.match(r"https?://(?:www\.)?instagram\.com/([^/?#]+)", url)
    if m:
        return "@" + m.group(1)
    if "glovoapp.com" in url:
        return "page Glovo"
    m = re.match(r"https?://(?:www\.)?(tiktok|youtube)\.com/(@[^/?#]+)", url)
    if m:
        return m.group(2)
    if re.match(r"https?://(?:[a-z]+\.)?facebook\.com/", url):
        return "page Facebook"
    return re.sub(r"^https?://(www\.)?", "", url).rstrip("/")


def norm(name):
    name = re.sub(r"\(.*?\)|@", "", name.lower())
    return re.sub(r"[^a-z0-9]", "", name.replace("é", "e").replace("è", "e"))


# Name -> Instagram (or site) link, collected from every table that has one
NAME_LINKS = {}
# Names that have a Facebook page somewhere in the sheets
FB_NAMES = set()


def collect_links():
    for headers, rows in SHEETS.values():
        for col in ("Instagram", "Lien"):
            if col not in headers:
                continue
            i = headers.index(col)
            for r in rows:
                url = str(r[i])
                if "instagram.com/" in url and "/p/" not in url:
                    NAME_LINKS.setdefault(norm(str(r[0])), url)
    for headers, rows in SHEETS.values():
        if "Facebook" in headers:
            i = headers.index("Facebook")
            for r in rows:
                if "facebook.com/" in str(r[i]):
                    FB_NAMES.add(norm(str(r[0])))
    for headers, rows in SHEETS.values():
        if "Site web" in headers:
            i = headers.index("Site web")
            for r in rows:
                if str(r[i]).startswith("http"):
                    NAME_LINKS.setdefault(norm(str(r[0])), str(r[i]))
    for alias, key in {"healthyz": "healthyz", "nogluten house": "noglutenhousengh",
                       "koulhani": "koulhani", "alaouisgf": "alaouisgfmorocco",
                       "la brune": "labrunebrowniecookieshop",
                       "equilibri.store": "equilibri"}.items():
        if key in NAME_LINKS:
            NAME_LINKS.setdefault(norm(alias), NAME_LINKS[key])


URL = re.compile(r"https?://[^\s;,]+")
DOUTE = re.compile(r"à vérifier|à confirmer|à revoir", re.I)


def doute(escaped):
    """Show unsure matches (« à vérifier ») as unsure."""
    return DOUTE.sub(lambda m: f'<mark class="doute">{m.group(0)}</mark>', escaped)


def links_in_text(text):
    """« Glovo : https://… ; Wanderlog : https://… » -> one link per URL, named by its label."""
    out, last = [], 0
    for m in URL.finditer(text):
        before = text[last:m.start()]
        lab = re.search(r"\s*([^;:\s][^;:]*?)\s*:\s*$", before)
        if lab:
            out.append(doute(html.escape(before[:lab.start(1)])))
            out.append(a(m.group(0), lab.group(1).strip()))
        else:
            out.append(doute(html.escape(before)))
            out.append(a(m.group(0), short(m.group(0))))
        last = m.end()
    out.append(doute(html.escape(text[last:])))
    return "".join(out)


AT = re.compile(r"(?<![\w/])@([A-Za-z0-9_][A-Za-z0-9._]*[A-Za-z0-9_])")


PHONE = re.compile(r"(?:\+212[\s.-]?|\b0)[5-7](?:[\s.-]?\d){8}\b")


def no_phone(text):
    """Phone numbers stay in data/ only, never on the pages."""
    if not PHONE.search(text):
        return text
    text = PHONE.sub("", text)
    text = re.sub(r"\(\s*\)|(?:\s*[,;/·|]\s*){2,}", " ; ", text)
    text = re.sub(r"(?:WhatsApp|Tél\.?|Téléphone|tel)\s*:?\s*(?=$|[;,])", "", text, flags=re.I)
    return re.sub(r"^[\s,;/·|:-]+|[\s,;/·|:-]+$", "", text)


def cell(header, value, first=False):
    text = no_phone(fmt(value))
    if text.startswith("http") and not re.search(r"\s", text):
        return a(text, short(text))
    if "http" in text:
        return links_in_text(text)
    if header == "Lien" and re.fullmatch(r"[\w-]{8,}", text):
        return a(f"https://www.instagram.com/p/{text}/", "voir le post")
    if first and norm(text) in NAME_LINKS and "@" not in text:
        return a(NAME_LINKS[norm(text)], text)
    if "@" in text:
        out, last = [], 0
        for m in AT.finditer(text):
            out.append(html.escape(text[last:m.start()]))
            out.append(a(f"https://www.instagram.com/{m.group(1)}/", m.group(0)))
            last = m.end()
        out.append(html.escape(text[last:]))
        return doute("".join(out))
    if header == "Date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        y, m, d = text.split("-")
        return f'<span data-sort="{text}">{d}/{m}/{y}</span>'
    return doute(html.escape(text))


SOCIAL = re.compile(r"https?://(?:[a-z]+\.)?(?:instagram|facebook)\.com/")


def has_social(headers, row):
    """True when the row shows an Instagram or Facebook page (link, @compte, or a known account for its name)."""
    for h, v in zip(headers, row):
        text = str(v)
        if SOCIAL.search(text):
            return True
        if re.match(r"Oui \(.*Instagram", text):
            return True
        if not h.startswith("Note") and AT.search(text) and "tiktok.com" not in text and "youtube.com" not in text:
            return True
    name = norm(str(row[0]))
    if name in {"milleundeliceskenitrafacebook"}:
        name = "milleundeliceskenitra"
    return name in FB_NAMES or bool(SOCIAL.match(NAME_LINKS.get(name, "")))


def table(headers, rows):
    head = "".join(
        f'<th{" class=\"num\"" if h in NUMERIC else ""}>{html.escape(h)}</th>' for h in headers)
    body = []
    for row in rows:
        tds = "".join(
            f'<td{" class=\"num\"" if h in NUMERIC else ""}>{cell(h, v, i == 0 or h == "Compte")}</td>'
            for i, (h, v) in enumerate(zip(headers, row)))
        unsure = ("Facebook" in headers or "Lien sûr ?" in headers) and any(DOUTE.search(str(v)) for v in row)
        body.append(f'<tr class="doute">{tds}</tr>' if unsure else f"<tr>{tds}</tr>")
    return (f'<div class="table"><table><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def tendances():
    """Same formulas as the « Tendances produits » tab of the sheet."""
    headers, rows = PUBLICATIONS
    comptes, posts, likes = defaultdict(set), defaultdict(int), defaultdict(list)
    for compte, _, _, _, cat, nb_likes, *_ in rows:
        comptes[cat].add(compte)
        posts[cat] += 1
        if nb_likes != "":
            likes[cat].append(nb_likes)
    out = []
    for cat in comptes:
        total = sum(likes[cat])
        moyenne = int(total / len(likes[cat]) + 0.5) if likes[cat] else "—"
        out.append([cat, len(comptes[cat]), posts[cat], total, moyenne])
    out.sort(key=lambda r: (-r[1], -r[2]))
    return ["Catégorie de produit", "Comptes", "Publications", "Likes cumulés", "Likes moyens"], out


def write_csv(name, headers, rows):
    with open(DATA / f"{name}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


# ------------------------------------------------- fiches techniques ---

FICHES = DATA / "fiches-techniques"

FICHES_JS = """<script>
function toutesFiches(ouvrir){document.querySelectorAll('details.fiche').forEach(function(d){d.open=ouvrir;});}
function ouvrirFiche(){var d=document.getElementById(location.hash.slice(1));
if(d&&d.tagName==='DETAILS'){d.open=true;d.scrollIntoView();}}
window.addEventListener('hashchange',ouvrirFiche);ouvrirFiche();
</script>"""


def fiches_html():
    """One folded block per file in data/fiches-techniques/*.md (« # N. Titre » on line 1)."""
    out = ['<p class="fiche-actions"><button type="button" onclick="toutesFiches(true)">Tout ouvrir</button>'
           '<button type="button" onclick="toutesFiches(false)">Tout fermer</button></p>']
    for f in sorted(FICHES.glob("*.md")):
        first, rest = f.read_text(encoding="utf-8").split("\n", 1)
        m = re.match(r"#\s*(\d+)\.\s*(.+)", first)
        n, titre = m.group(1), m.group(2).strip()
        gamme = re.search(r"\*\*Gamme :\*\* ([^.\n]+)", rest)
        cout = re.search(r"soit \*\*(≈ [^*]+)\*\* \(prix du modèle : ([^)]+)\)", rest)
        meta = " · ".join(x for x in [gamme.group(1) if gamme else "",
                                      f"{cout.group(1)}, modèle à {cout.group(2)}" if cout else ""] if x)
        corps = markdown.markdown(rest, extensions=["tables", "sane_lists"])
        corps = corps.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
        corps = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', corps)
        lien = f'<p class="muted">Fichier : <a href="data/fiches-techniques/{f.name}">data/fiches-techniques/{f.name}</a></p>'
        out.append(f'<details class="fiche" id="fiche-{int(n)}"><summary><span>{n}. {html.escape(titre)}</span>'
                   f' <span class="muted">{html.escape(meta)}</span></summary>{corps}{lien}</details>')
    return "".join(out) + FICHES_JS


def convert(md_text):
    headers, rows = PUBLICATIONS
    md_text = md_text.replace("{{nb_pub}}", str(len(rows)))
    md_text = md_text.replace("{{nb_comptes}}", str(len({r[0] for r in rows})))
    html_out = markdown.markdown(md_text, extensions=["tables", "sane_lists"])
    html_out = html_out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    html_out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', html_out)

    def repl(m):
        kind, key, opt = m.group(1) or "table", m.group(2), m.group(3)
        if kind == "chart":
            return CHARTS[key]()
        if kind == "fiches":
            return fiches_html()
        if key == "tendances":
            return table(*tendances())
        headers, rows = VIEWS[key] if key in VIEWS else SHEETS[key]
        if opt == "reseaux":  # only sellers with an Instagram or Facebook page
            rows = [r for r in rows if has_social(headers, r)]
        if kind == "liste":
            return liste(headers, rows, LISTES.get(key, "nom, ville…"))
        return table(headers, rows)

    return re.sub(r"(?:<p>)?\{\{(?:(table|liste|chart|fiches):)?([\w-]+)(?:\|(\w+))?\}\}(?:</p>)?", repl, html_out)

# ---------------------------------------------------------------- charts ---

def num(value):
    """'2k+' -> 2000, '500+' -> 500, '98%' -> 98, '' -> 0."""
    text = str(value).replace(" ", "").replace(" ", "").replace("+", "").replace("%", "")
    mult = 1000 if text.lower().endswith("k") else 1
    text = text.rstrip("kK").replace(",", ".")
    try:
        return float(text) * mult
    except ValueError:
        return 0


def dh(v):
    return f"{v:,.0f}".replace(",", " ")


def bars(title, items, unit="", note="", tone=""):
    """Horizontal bar chart. items: (label_html, value[, shown_text])."""
    top = max(v for _, v, *_ in items) or 1
    rows = []
    for label, value, *shown in items:
        text = shown[0] if shown else dh(value) + unit
        rows.append(
            f'<div class="bar-row"><span class="bar-lab">{label}</span>'
            f'<span class="bar-track"><span class="bar{tone}" style="width:{max(value / top * 100, 1.5):.1f}%"></span></span>'
            f'<span class="bar-val">{text}</span></div>')
    note = f'<p class="chart-note">{note}</p>' if note else ""
    return f'<figure class="chart"><figcaption>{title}</figcaption>{"".join(rows)}{note}</figure>'


def stacked(title, items, legend, note=""):
    """Stacked bars. items: (label, [values], shown_text); legend: names of the parts."""
    top = max(sum(v) for _, v, _ in items) or 1
    rows = []
    for label, values, shown in items:
        segs = "".join(
            f'<span class="bar part{i}" style="width:{v / top * 100:.1f}%" title="{legend[i]} : {dh(v)}"></span>'
            for i, v in enumerate(values))
        rows.append(f'<div class="bar-row"><span class="bar-lab">{label}</span>'
                    f'<span class="bar-track stack">{segs}</span><span class="bar-val">{shown}</span></div>')
    keys = "".join(f'<span><i class="part{i}"></i>{name}</span>' for i, name in enumerate(legend))
    note = f'<p class="chart-note">{note}</p>' if note else ""
    return (f'<figure class="chart"><figcaption>{title}</figcaption><div class="legend">{keys}</div>'
            f'{"".join(rows)}{note}</figure>')


def ig(handle, label=None):
    return a(f"https://www.instagram.com/{handle}/", label or "@" + handle)


def chart_budget():
    return bars("Budget pour démarrer à la maison (≈ 3 830 DH)", [
        ("Premier stock d'ingrédients", 1000, "≈ 1 000 DH"),
        ("Four électrique 45 L (Jumia)", 849, "849 DH ✅"),
        ("100 boîtes + autocollants", 650, "≈ 650 DH"),
        ("Petit matériel (balance, plaques, bols, grille, boîtes)", 630, "≈ 630 DH"),
        ("Publicité Instagram, 1er mois", 500, "≈ 500 DH"),
        ("Batteur électrique (Jumia)", 199, "199 DH ✅"),
    ], note="✅ prix vu en ligne le 15/12/2026, ≈ estimation. Un four à chaleur tournante (1 030 à 1 650 DH) cuit plus régulièrement.")


def chart_boites():
    return stacked("Ce que coûte et ce que rapporte chaque boîte (vente directe)", [
        ("6 cookies classiques", [33, 57], "90 DH"),
        ("6 cookies healthy", [43, 67], "110 DH"),
        ("4 brownies", [30, 50], "80 DH"),
    ], ["Coût (ingrédients, boîte, énergie)", "Ce qui reste"],
        note="Coûts estimés, à vérifier chez un grossiste. Sur Glovo, la commission (≈ 25 à 30 %, non vérifiée) ne laisse qu'≈ 30 DH sur une box à 90 DH.")


def chart_objectifs():
    return bars("Boîtes à vendre par semaine (≈ 55 DH qui restent par boîte, ≈ 500 DH de frais par mois)", [
        ("Couvrir les frais du mois", 2.5, "2 à 3"),
        ("Rembourser les 4 000 DH en 3 mois", 8, "≈ 8"),
        ("Gagner ≈ 3 000 DH de plus par mois", 15, "≈ 15"),
    ], note="15 boîtes par semaine, c'est ≈ 2 à 3 heures de cuisson avec un four de 45 L.")


def chart_ingredients():
    return bars("Prix au kilo : ingrédients sans gluten et édulcorants", [
        ("Sucre", 8, "≈ 8 DH"),
        ("Farine de blé ordinaire", 8, "6 à 10 DH"),
        ("Farine de maïs sans gluten", 29, "29 DH ✅ promo"),
        ("Farine de riz sans gluten", 34, "34 DH ✅ promo (29 DH chez Goji, épuisée)"),
        ("Poudre d'amande", 150, "≈ 150 DH (≈ 196 DH en ligne)"),
        ("Cacao en poudre", 197, "197 DH ✅ promo"),
        ("Xylitol", 310, "310 DH ✅ promo"),
        ("Érythritol", 360, "360 DH ✅ promo"),
    ], note="✅ prix le plus bas trouvé en stock le 16/12/2026 sur Jumia, Marjane Mall ou Parachezvous, souvent en promotion, ≈ estimation. L'érythritol sucre ≈ 30 % moins que le sucre : il en faut ≈ 1,3 g pour 1 g de sucre.")


def chart_boite_healthy():
    return stacked("Boîte de 250 g de cookies sans gluten : dattes ou érythritol, vendue 70 DH", [
        ("Sucrée aux dattes (« sans sucre ajouté »)", [28, 42], "marge ≈ 42 DH"),
        ("Sucrée à l'érythritol", [44, 26], "marge ≈ 26 DH"),
    ], ["Coût", "Marge"],
        note="Estimations. À 90 DH la boîte, la marge passe à ≈ 62 DH (dattes) et ≈ 46 DH (érythritol).")


def chart_fiches():
    rows = [("Brownie sans gluten", 6.1, 18), ("Ghriba aux amandes", 29.8, 55), ("Fekkas aux amandes", 17.3, 60), ("Madeleines (12)", 26.4, 35), ("Cake citron", 24.7, 50), ("Cookies sans sucre", 32.3, 55), ("Cornes de gazelle au xylitol (6)", 12.0, 29), ("Cake marbré à l'érythritol", 51.7, 69), ("Brioche beldi à la stévia (6)", 16.6, 48), ("Cookies cacahuète à l'érythritol (8)", 76.3, 35)]
    items = [(f'<a href="fiches-techniques.html#fiche-{i}">{n}</a>', [min(c, p), max(p - c, 0)],
              f"{str(c).replace('.', ',')} / {p} DH") for i, (n, c, p) in enumerate(rows, 1)]
    return stacked("Les 10 fiches techniques : coût des ingrédients face au prix du modèle", items,
                   ["Coût des ingrédients", "Écart avec le prix du modèle"],
                   note="Coût des ingrédients seuls, sans emballage ni énergie. Prix des ingrédients relevés le 16/12/2026, souvent en promo. Les cookies au beurre de cacahuète coûtent plus cher (≈ 76 DH) que le prix du modèle (35 DH) : à revoir avant de vendre.")


def chart_casa_enseignes():
    from collections import Counter
    headers, rows = SHEETS["sans-gluten-sucre-casa-rabat"]
    count = Counter(r[0] for r in rows)
    return bars("Articles sans gluten ou sans sucre vus sur le site de chaque enseigne (Casablanca, Rabat, Salé)",
                [(html.escape(k), v) for k, v in count.most_common(10)], unit=" articles",
                note="Leonidas est un catalogue de marque, Espace Mahaj une épicerie de produits importés.")


def chart_casa_types():
    headers, rows = SHEETS["sans-gluten-sucre-casa-rabat"]
    sg = sum(1 for r in rows if r[6] == "oui")
    ss = sum(1 for r in rows if r[7] == "oui")
    both = sum(1 for r in rows if r[6] == "oui" and r[7] == "oui")
    return bars(f"Sur les {len(rows)} articles relevés", [
        ("Sans gluten", sg, f"{sg}"), ("Sans sucre (ou sans sucre ajouté)", ss, f"{ss}"),
        ("Les deux à la fois", both, f"{both}")], tone=" alt",
        note="D'après ce que dit chaque site ; les cas douteux (« sans sucre raffiné », « IG bas ») ne sont pas comptés.")


def chart_casa_categories():
    from collections import Counter
    headers, rows = SHEETS["sans-gluten-sucre-casa-rabat"]
    count = Counter(r[4] for r in rows if r[4] != "autre")
    return bars("Ce qu'on trouve en sans gluten ou sans sucre (articles par catégorie)",
                [(html.escape(k.capitalize()), v) for k, v in count.most_common(9)], unit="")


def name_link(name, label=None):
    url = NAME_LINKS.get(norm(name))
    return a(url, label or name) if url else html.escape(label or name)


def chart_kenitra_healthy():
    return bars("Acteurs sans gluten et sans sucre à Kénitra (abonnés Instagram, 14/12/2026)", [
        (name_link("MyDeliss"), 17000, "17 000"),
        (name_link("No Gluten House (NGH)", "No Gluten House"), 14000, "14 000"),
        (name_link("NGH Magasin (Aline)", "NGH Magasin (revendeur)"), 10400, "10 400"),
        (name_link("Sans Sucre Market"), 4700, "4 700"),
        (name_link("Magipain Bakery"), 4300, "4 300+"),
        (name_link("Healthy'Z"), 3850, "3 850"),
    ], note="Healthy'Z est le plus proche du projet : keto, sans sucre, sans gluten, vente en ligne et livraison dans tout le Maroc.")


def chart_rabat_healthy():
    headers, rows = SHEETS["rabat-sale-sans-gluten-sans-sucre"]
    items = [(html.escape(r[0]) + f' <span class="muted">({r[1].split(" (")[0]})</span>', num(r[4])) for r in rows
             if r[4] != "" and num(r[4]) < 50000]
    items.sort(key=lambda x: -x[1])
    return bars("Rabat et Salé : acteurs sans gluten et sans sucre (abonnés Instagram)", items[:10],
                note="Hors références nationales : Les Ateliers Professionnels (211 000) et Ari Gâteau (87 000).")


def chart_glovo_villes():
    from collections import Counter
    headers, rows = SHEETS["glovo-patisseries-rabat-casablanca"]
    c = Counter((r[0], r[3]) for r in rows)
    return stacked("Glovo : établissements des rayons Sucré et Boulangerie (14/12/2026)", [
        (v, [c[(v, "Oui")], c[(v, "Partiel")], c[(v, "À vérifier")] + c[(v, "Non")]],
         f"{c[(v, 'Oui')]} pâtisseries sur {sum(n for (vv, _), n in c.items() if vv == v)}")
        for v in ("Casablanca", "Rabat")], ["Pâtisserie", "En partie (cookies, crêpes, chocolat…)", "Autre ou à vérifier"])


def chart_glovo_top():
    headers, rows = SHEETS["glovo-patisseries-rabat-casablanca"]
    items = [(a(r[8], r[1]) + f' <span class="muted">({r[0]})</span>', num(r[6]), f"{r[6]} avis · {r[5]}")
             for r in rows if r[3] in ("Oui", "Partiel")]
    items.sort(key=lambda x: -x[1])
    return bars("Les plus commandées sur Glovo à Rabat et Casablanca (nombre d'avis)", items[:10])


def chart_glovo_kenitra():
    return bars("À Kénitra sur Glovo : les enseignes sucrées les plus notées (avis, 14/12/2026)", [
        ("Labrune (cookies et café)", 247, "247 · 98 %"), ("Mario Crepier", 131, "131 · 94 %"),
        ("La Crêperie", 128, "128 · 86 %"), ("La Contessa Prestige", 90, "90 · 95 %"),
        ("La Brune ValFleury", 82, "82 · 97 %"), ("Patata Club", 73, "73 · 83 %"),
        ("THE HUNGER", 70, "70 · 88 %"), ("Crêpes59", 47, "47 · 91 %")],
        note="18 enseignes sucrées sur 184 restaurants à Kénitra ; aucune ne se présente comme sans gluten ou sans sucre.")


def chart_commande_abonnes():
    headers, rows = SHEETS["patisseries-sur-commande-kenitra"]
    items = [(html.escape(str(r[0])) + f' <span class="muted">({r[1]})</span>', num(r[8])) for r in rows if num(r[8])]
    items.sort(key=lambda x: -x[1])
    return bars("Pâtisseries sur commande : les plus suivies sur Instagram", items[:10], unit=" abonnés")


def chart_likes():
    headers, rows = tendances()
    keep = [r for r in rows if r[4] != "—" and not r[0].startswith(("Autre", "Avis", "Menu"))]
    keep.sort(key=lambda r: -r[4])
    return bars("Likes moyens par publication, selon le produit montré (109 publications, 15 comptes)",
                [(html.escape(r[0]), r[4]) for r in keep[:10]],
                note="Les annonces (≈ 1 580 likes en moyenne) et les vidéos d'influenceurs ou avis clients (≈ 1 420) font 10 à 100 fois plus qu'une photo de produit.")


def chart_comptes():
    headers, rows = tendances()
    keep = [r for r in rows if not r[0].startswith(("Autre", "Avis", "Menu"))]
    keep.sort(key=lambda r: -r[1])
    return bars("Les produits proposés par le plus de comptes", [(html.escape(r[0]), r[1]) for r in keep[:8]],
                unit=" comptes", tone=" alt")


def chart_tiktok():
    headers, rows = SHEETS["tiktok-patisseries"]
    items = [(html.escape(str(r[0])), num(r[5])) for r in rows if has_social(headers, r) and num(r[5])]
    items.sort(key=lambda x: -x[1])
    return bars("Vendeurs sur TikTok qui ont aussi un Instagram (abonnés TikTok, 14/12/2026)", items[:8])


CHARTS = {
    "budget": chart_budget, "boites": chart_boites, "objectifs": chart_objectifs,
    "ingredients": chart_ingredients, "boite-healthy": chart_boite_healthy, "fiches": chart_fiches,
    "casa-enseignes": chart_casa_enseignes, "casa-types": chart_casa_types, "casa-categories": chart_casa_categories,
    "kenitra-healthy": chart_kenitra_healthy, "rabat-healthy": chart_rabat_healthy,
    "glovo-villes": chart_glovo_villes, "glovo-top": chart_glovo_top, "glovo-kenitra": chart_glovo_kenitra,
    "commande-abonnes": chart_commande_abonnes, "likes": chart_likes, "comptes": chart_comptes,
    "tiktok": chart_tiktok,
}


# ----------------------------------------------- merged views for the pages ---

def _by_name(key, col):
    headers, rows = SHEETS[key]
    i = headers.index(col)
    return {norm(str(r[0])): r[i] for r in rows}


def _short_note(note):
    return "à vérifier" if DOUTE.search(str(note)) else ""


def build_views():
    views = {}
    # Pâtisseries sur commande + their Facebook (same 40 rows), no phone column
    h, rows = SHEETS["patisseries-sur-commande-kenitra"]
    fb, ig2, nt = (_by_name("reseaux-sur-commande", c) for c in
                   ("Facebook", "Instagram (si absent de la feuille)", "Note (recherche du 15/12)"))
    views["sur-commande"] = (
        ["Nom", "Ville", "Spécialité", "Site web", "Instagram", "Facebook", "Comment commander", "Abonnés", "Note Google", "Avis Google", "Lien sûr ?"],
        [[r[0], r[1], r[2], r[3], r[4] or ig2.get(norm(str(r[0])), ""), fb.get(norm(str(r[0])), ""), r[6], r[8], r[9], r[10],
          _short_note(nt.get(norm(str(r[0])), ""))] for r in rows])
    # Glovo + Instagram/Facebook (same order)
    h, rows = SHEETS["glovo-patisseries-rabat-casablanca"]
    h2, rows2 = SHEETS["reseaux-glovo"]
    views["glovo"] = (
        ["Ville", "Nom", "Type (estimé)", "Pâtisserie ?", "Note", "Avis", "Promo (14 déc.)", "Instagram", "Facebook", "Lien sûr ?", "Lien"],
        [[r[0], r[1], r[2], r[3], r[5], r[6], r[7], s[2], s[3], _short_note(s[5]), r[8]] for r, s in zip(rows, rows2)])
    # Vendeurs de Kénitra: one list, with what they sell
    sells = {}
    for key, col in (("patisseries-en-ligne-kenitra", "Spécialités"), ("boutiques-kenitra", "Type"),
                     ("tiktok-patisseries", "Ce qu'ils vendent ou publient"), ("sans-gluten-sans-sucre-kenitra", "Ce qu'ils vendent")):
        for k, v in _by_name(key, col).items():
            sells.setdefault(k, v)
    h, rows = SHEETS["reseaux-kenitra"]
    out = [[r[0], r[1], sells.get(norm(str(r[0])), ""), r[3], r[4], r[5], _short_note(r[6])] for r in rows]
    h, rows = SHEETS["nouveaux-vendeurs-kenitra"]
    out += [[r[0], r[1], "", r[4], r[5], r[6], _short_note(r[7])] for r in rows]
    views["vendeurs-kenitra"] = (["Nom", "Type", "Ce qu'ils vendent", "Instagram", "Facebook", "Autres sites", "Lien sûr ?"], out)
    return views


VIEWS = build_views()

LISTES = {
    "sur-commande": "nom, ville, cookies…", "glovo": "ville, nom, Oui / Partiel…",
    "vendeurs-kenitra": "nom, cake, brownie, à vérifier…", "publications-instagram": "compte, produit, catégorie…",
    "sans-gluten-sucre-casa-rabat": "enseigne, article, oui…", "enseignes-sans-gluten-sucre-casa-rabat": "enseigne, ville…",
}


def liste(headers, rows, hint):
    return (f'<details class="liste"><summary>Voir la liste complète ({len(rows)} lignes)</summary>'
            f'<p><input class="filtre" type="search" placeholder="Filtrer ({html.escape(hint)})" oninput="filtrer(this)"></p>'
            f'{table(headers, rows)}</details>')


def nav(active):
    links = []
    for href, _, label in PAGES:
        cls = ' class="active"' if href == active else ""
        links.append(f'<a href="{href}"{cls}>{label}</a>')
    return '<nav class="top"><div class="wrap">' + "".join(links) + "</div></nav>"


def page(title, body, active):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Biscuiterie en ligne · Kénitra</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
{nav(active)}
<main class="wrap">
{body}
</main>
<footer class="wrap">Biscuiterie en ligne fait maison à Kénitra · études et relevés de décembre 2026 ·
données brutes dans le dossier <code>data/</code></footer>
</body>
</html>
"""




def main():
    collect_links()
    DATA.mkdir(exist_ok=True)
    for name, (headers, rows) in SHEETS.items():
        write_csv(name, headers, rows)
    write_csv("tendances-produits", *tendances())

    for href, src, label in PAGES:
        body = convert((SRC / src).read_text(encoding="utf-8"))
        if "filtrer(" in body:
            body += FILTER_JS
        (OUT / href).write_text(page(label, body, href), encoding="utf-8")


if __name__ == "__main__":
    main()
