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
    ("maison.html", "maison.md", "Démarrer à la maison"),
    ("analyse-patisserie-general.html", "analyse-patisserie-general.md", "Analyse pâtisserie"),
    ("analyse-sans-gluten.html", "analyse-sans-gluten.md", "Analyse sans gluten"),
    ("analyse-sans-sucre.html", "analyse-sans-sucre.md", "Analyse sans sucre"),
    ("concurrence.html", "concurrence.md", "Concurrence"),
    ("tendances.html", "tendances.md", "Produits qui marchent"),
    ("marche-local.html", "marche-local.md", "Marché local"),
    ("glovo.html", "glovo.md", "Glovo Rabat et Casablanca"),
    ("sans-gluten-sucre-casa-rabat.html", "sans-gluten-sucre-casa-rabat.md", "Sans gluten et sans sucre Casa-Rabat"),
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


def cell(header, value, first=False):
    text = fmt(value)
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
        unsure = "Facebook" in headers and any(DOUTE.search(str(v)) for v in row)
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


def convert(md_text):
    headers, rows = PUBLICATIONS
    md_text = md_text.replace("{{nb_pub}}", str(len(rows)))
    md_text = md_text.replace("{{nb_comptes}}", str(len({r[0] for r in rows})))
    html_out = markdown.markdown(md_text, extensions=["tables", "sane_lists"])
    html_out = html_out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    html_out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', html_out)

    def repl(m):
        key = m.group(1)
        if key == "tendances":
            return table(*tendances())
        headers, rows = SHEETS[key]
        if m.group(2) == "reseaux":  # only sellers with an Instagram or Facebook page
            rows = [r for r in rows if has_social(headers, r)]
        return table(headers, rows)

    return re.sub(r"(?:<p>)?\{\{(?:table:)?([\w-]+)(?:\|(\w+))?\}\}(?:</p>)?", repl, html_out)


def nav(active):
    links = ['<a href="index.html"%s>Accueil</a>' % (' class="active"' if active == "index.html" else "")]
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


INDEX = """
<h1>Biscuiterie en ligne fait maison à Kénitra</h1>
<p class="lead">Cookies et biscuits, en gamme classique et en gamme healthy, produits à la maison
et vendus en ligne : Instagram, WhatsApp, expédition dans tout le Maroc, Glovo et revendeurs en complément.</p>
<p class="verdict"><strong>Commencer à la maison.</strong> Démarrer dans la cuisine
coûte ≈ 4 000 DH (four 849 DH et batteur 199 DH sur Jumia, le reste estimé).
Avec 3 boxes (cookies classiques, cookies healthy, brownies), il faut vendre ≈ 8 boîtes par semaine pour
rembourser le matériel en 3 mois, et ≈ 15 pour gagner ≈ 3 000 DH par mois. Avant de vendre : demander à l'ONSSA de Kénitra
ce qu'il exige pour une production à domicile, car les textes ne prévoient pas de règle particulière.</p>
<div class="cards">
  <a class="card" href="maison.html"><h2>Démarrer à la maison</h2>
    <p>3 boxes, matériel à ≈ 4 000 DH, coût et prix de chaque boîte, nombre de boîtes à vendre
    par semaine, règles ONSSA et premier mois semaine par semaine.</p></a>
  <a class="card" href="analyse-patisserie-general.html"><h2>Analyse pâtisserie</h2>
    <p>Pourquoi la pâtisserie, tendance, concurrence sur Glovo à Kénitra, statut
    et plan de test sur 6 semaines.</p></a>
  <a class="card" href="analyse-sans-gluten.html"><h2>Analyse sans gluten</h2>
    <p>Maladie cœliaque, règle du zéro farine de blé, label « Sans Gluten »,
    prix de la farine et le modèle Pâtisserie Katia.</p></a>
  <a class="card" href="analyse-sans-sucre.html"><h2>Analyse sans sucre</h2>
    <p>Diabète, « sans sucre ajouté » plutôt que « pour diabétiques »,
    coût et marge d'une boîte aux dattes ou à l'érythritol.</p></a>
  <a class="card" href="concurrence.html"><h2>Concurrence</h2>
    <p>40 pâtisseries sur commande avec leurs sites web, Instagram et pages Facebook, acteurs sans gluten / sans sucre
    à Kénitra, Rabat, Salé et Casablanca.</p></a>
  <a class="card" href="tendances.html"><h2>Produits qui marchent</h2>
    <p>109 publications Instagram de 15 comptes : produits les plus courants,
    ceux qui font réagir, et le poids des influenceurs.</p></a>
  <a class="card" href="marche-local.html"><h2>Marché local</h2>
    <p>Petits vendeurs en ligne, 46 nouveaux vendeurs, Instagram et Facebook de 63 vendeurs,
    comptes TikTok et YouTube, sites healthy avec prix, groupes Facebook et demandes des habitants.</p></a>
  <a class="card" href="glovo.html"><h2>Glovo Rabat et Casablanca</h2>
    <p>115 établissements des rayons Sucré et Boulangerie, dont 59 vraies pâtisseries,
    avec notes, avis, promotions, Instagram et Facebook.</p></a>
  <a class="card" href="sans-gluten-sucre-casa-rabat.html"><h2>Sans gluten et sans sucre Casa-Rabat</h2>
    <p>525 articles sans gluten ou sans sucre relevés sur les sites de 10 enseignes,
    sur 138 vérifiées à Casablanca et Rabat, avec prix et lien vers chaque produit.</p></a>
  <a class="card" href="fiches-techniques.html"><h2>Fiches techniques</h2>
    <p>10 articles (5 sans gluten, 5 sans sucre ajouté) : ingrédients en grammes,
    méthode, cuisson, coût matière estimé et prix du modèle.</p></a>
</div>
<h2>Prochaine étape : le premier mois</h2>
<ol>
<li><strong>Semaine 1 :</strong> acheter le four, le batteur et le petit matériel ; tester les 3 recettes ; demander les prix à 2 grossistes.</li>
<li><strong>Semaine 2 :</strong> appeler ou visiter l'ONSSA de Kénitra ; faire goûter 20 boîtes à la famille et aux amis.</li>
<li><strong>Semaine 3 :</strong> ouvrir Instagram et WhatsApp Business, faire les photos, fixer les prix.</li>
<li><strong>Semaine 4 :</strong> premières commandes des proches et de leurs contacts. Objectif : 8 boîtes dans la semaine.</li>
</ol>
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
    (OUT / "index.html").write_text(page("Accueil", INDEX, "index.html"), encoding="utf-8")


if __name__ == "__main__":
    main()
