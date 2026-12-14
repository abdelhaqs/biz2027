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

SRC = Path(__file__).parent
OUT = SRC.parent
DATA = OUT / "data"

PAGES = [
    ("etude.html", "etude.md", "L'étude"),
    ("concurrence.html", "concurrence.md", "Concurrence"),
    ("tendances.html", "tendances.md", "Produits qui marchent"),
    ("marche-local.html", "marche-local.md", "Marché local"),
]

FILTER_JS = """<script>
function filtrer(q){q=q.toLowerCase();var t=document.querySelectorAll('table');var rows=t[t.length-1].querySelectorAll('tbody tr');
rows.forEach(function(tr){tr.style.display=tr.textContent.toLowerCase().indexOf(q)>-1?'':'none';});}
</script>"""

NUMERIC = {"Abonnés", "Likes", "Commentaires", "Fois cité", "Comptes", "Publications", "Likes cumulés", "Likes moyens"}


def fmt(value):
    if isinstance(value, (int, float)):
        return f"{value:,.0f}".replace(",", " ")
    return str(value)


def cell(header, value):
    text = fmt(value)
    if header == "Lien" and text:
        url = text if text.startswith("http") else f"https://www.instagram.com/p/{text}/"
        return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">ouvrir</a>'
    if header == "Date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        y, m, d = text.split("-")
        return f'<span data-sort="{text}">{d}/{m}/{y}</span>'
    return html.escape(text)


def table(headers, rows):
    head = "".join(
        f'<th{" class=\"num\"" if h in NUMERIC else ""}>{html.escape(h)}</th>' for h in headers)
    body = []
    for row in rows:
        tds = "".join(
            f'<td{" class=\"num\"" if h in NUMERIC else ""}>{cell(h, v)}</td>' for h, v in zip(headers, row))
        body.append(f"<tr>{tds}</tr>")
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
        return table(*SHEETS[key])

    return re.sub(r"(?:<p>)?\{\{(?:table:)?([\w-]+)\}\}(?:</p>)?", repl, html_out)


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
<title>{title} · Pâtisserie sans gluten et sans sucre ajouté · Kénitra</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
{nav(active)}
<main class="wrap">
{body}
</main>
<footer class="wrap">Projet de pâtisserie sans gluten et sans sucre ajouté à Kénitra · relevés de décembre 2026 ·
données brutes dans le dossier <code>data/</code></footer>
</body>
</html>
"""


INDEX = """
<h1>Pâtisserie sans gluten et sans sucre ajouté à Kénitra</h1>
<p class="lead">Cookies, brownies et gâteaux produits dans un garage de 40 m² à la maison,
vendus en précommande sur Instagram et WhatsApp, en expédition et chez des revendeurs.</p>
<p class="verdict"><strong>Verdict : bon premier pas, à quatre conditions.</strong> Un labo dans le garage
avec autorisation ONSSA, un garage 100 % sans gluten, dire « sans sucre ajouté » et non « pour diabétiques »,
et vendre au-delà de Kénitra. Le créneau existe déjà (No Gluten House, MyDeliss, Healthy'Z) :
il faudra se démarquer sur le prix, la livraison locale et le marocain du quotidien.</p>
<div class="cards">
  <a class="card" href="etude.html"><h2>L'étude</h2>
    <p>Demande, budget du garage (46 000 à 66 000 DH), coût d'une boîte de cookies (28 à 44 DH)
    et plan de test sur 6 semaines avant tout achat.</p></a>
  <a class="card" href="concurrence.html"><h2>Concurrence</h2>
    <p>Les acteurs sans gluten / sans sucre à Kénitra, Rabat, Salé et Casablanca,
    leurs produits, leurs prix et les revendeurs possibles.</p></a>
  <a class="card" href="tendances.html"><h2>Produits qui marchent</h2>
    <p>109 publications Instagram de 15 comptes : catégories les plus courantes,
    celles qui font réagir, et le poids des influenceurs.</p></a>
  <a class="card" href="marche-local.html"><h2>Marché local</h2>
    <p>Petits vendeurs en ligne, pâtissières recommandées dans les groupes Facebook,
    boutiques et demandes des habitants depuis 2019.</p></a>
</div>
<h2>Prochaine étape</h2>
<p>Test de 6 semaines : 4 recettes, 30 à 50 dégustations, 50 précommandes payées et 5 revendeurs démarchés.
Le garage n'est aménagé que si le test atteint ces objectifs.</p>
"""


def main():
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
